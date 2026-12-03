#!/usr/bin/env python3
"""`mooncake-v3`: `mooncake-v2-dedup` plus the Mooncake paper's PREDICTION-BASED EARLY REJECTION. NEW NAME;
`mooncake-v2-dedup` and every other arm are untouched.

PAPER (Qin et al., arXiv:2407.00079, ACM TOS 2025 / FAST '25).
  Algorithm 1 (section 6.1), lines 7 to 26: for each prefill instance the Conductor estimates
  `TTFT = Tqueue + Tprefill` (plus `Ttransfer` when the prefix is migrated), takes the smallest, and
      "25: if TTFT > TTFT_SLO or TBT > TBT_SLO then 26: reject R; return".
  Section 7.1: "we use SLO satisfaction as a direct load measurement. Specifically, we define l_ttft
  and l_tbt as the TTFT and TBT SLO constraints for requests, respectively. The load for prefill and
  decoding instances is then determined by comparing the predicted maximum TTFT and TBT on an
  instance against l_ttft and l_tbt."
  Section 7.2 (Early Rejection): the decision is taken "upon the arrival of a request", before the
  prefill starts. Section 7.4 (Early Rejection Based on Prediction): the TBT side is predicted at the
  time the prefill would finish, with a SYSTEM-LEVEL model (a uniform decoding time t_d per request).
  Thresholds in the paper: fixed per deployment; in its evaluation TTFT P90 = 10x and TBT P90 = 5x of
  the single-request value (sections 2 and 8.1).

PORTED. The TTFT half of line 25: predicted TTFT = queue time ahead + own prefill time, rejected when it
exceeds the SLO. Our SLO is each request's OWN DEADLINE SLACK (recall: `RecallQuery.slack_s`; monitor:
the alert deadline `share_admission.DEADLINE_S["alert"]`). The rule applies to EVERY request type.
  queue ahead   = sum of `uncached_tokens` over `obs.cloud.in_flight_work` (the W register, every row
                  including background work, requires the arm-scoped switch
                  `live2_d249_queue_visibility`) divided by `costs.PREFILL_TOK_S["32BI"]` = 5,600 tok/s,
                  PLUS the predicted service time of every request this arm admitted earlier in the same
                  epoch.
  own prefill   = recall: `costs.recall_ttft_s(readiness_tokens, readiness)`; monitor: the arm's running
                  mean of the uncached tokens of the alert rows it has seen, divided by 5,600 (prior 378).
ADAPTATIONS (state wherever this arm is described).
  A1 In the paper a rejection DROPS the request. Here a rejected request FALLS BACK TO THE DEVICE ANSWER:
     recall -> `RecallAction(REJECT)` (coordinator: state declined, served_by device); monitor ->
     `StreamAction(stream, "local")` for that epoch, so `_serve_monitor` is not called and the window is
     answered by the device (which delivers at capture). More generous than the paper.
  A2 The TBT SLO and the section 7.4 decoding-load prediction have no analogue: our requests are prefill
     dominated (max_tokens 1 to a few), the single replica has no separate decoding pool.
  A3 Single replica: the minimum over prefill instances in Algorithm 1 is over one instance. No
     prefix migration (Ttransfer = 0).
  A4 The arm cannot see a pending monitor window (`Observation` carries no monitor opportunity), so the
     monitor gate is applied to every dashcam stream every epoch. A "local" stream with no pending
     window is a no-op. The monitor's slack is the alert deadline at a `stream_arrival` epoch and the
     alert deadline minus the time since the last `stream_arrival` epoch otherwise. Monitor service times
     are NOT accumulated across streams within an epoch (the arm cannot tell which streams have a window).
  A5 The paper's TTFT is the instance's own estimate; ours is the committed first-token profile, not
     calibrated on any seed.

`-noreject` returns the parent's action unchanged and leaves the queue switch off: byte-identical to
`mooncake-v2-dedup` (modulo the arm name).
"""
from __future__ import annotations

from typing import Any, Dict, List

import costs as C
import share_admission as SA
from interface import Action, Observation, RecallAction, StreamAction
from arms_d355g1_dedup import MooncakeV2DedupArm

MOONCAKE_V3_VERSION = "mooncake-v3-1.0"
PREFILL_TOK_S = float(C.PREFILL_TOK_S["32BI"])          # 5,600 tok/s, StudyD7 / D7b saturated
MONITOR_PRIOR_TOKENS = int(C.PROMPT_TOK[1])             # 378 until an alert row has been seen
ALERT_DEADLINE_S = float(SA.DEADLINE_S["alert"])


class MooncakeV3Arm(MooncakeV2DedupArm):
    def __init__(self, *a: Any, reject: bool = True, slack_scale: float = 1.0, **kw: Any) -> None:
        super().__init__(*a, **kw)
        self.name = "mooncake-v3" + ("" if reject else "-noreject")
        self.reject_on = bool(reject)
        # Admission slack multiplier: reject when predicted TTFT > slack_scale x slack. 1.0 is mooncake-v3.
        self.slack_scale = float(slack_scale)
        if self.slack_scale != 1.0:
            self.name += "-slk%03d" % int(round(self.slack_scale * 100))
        self.arm_version = MOONCAKE_V3_VERSION
        self.live2_d249_queue_visibility = bool(reject)
        self._v3_reset()

    def _v3_reset(self) -> None:
        self.stats = dict(v3_epochs=0, recall_CLOUD=0, recall_REJECT=0, monitor_CLOUD=0, monitor_REJECT=0,
                          monitor_REJECT_streaks=0, recall_REJECT_isolated=0, recall_REJECT_load=0,
                          ahead_tokens_max=0, ahead_tokens_sum=0, alert_rows_seen=0)
        self.reject_by_class: Dict[str, int] = {}
        self.reject_by_minute: Dict[str, Dict[str, int]] = {}
        self._alert_tok_sum = 0
        self._alert_seen: set = set()
        self._t_arrival = 0.0
        self._mon_local: Dict[str, bool] = {}

    def reset(self, seed: int = 0) -> None:
        super().reset(seed)
        self._v3_reset()

    def _alert_tokens(self) -> float:
        n = self.stats["alert_rows_seen"]
        return (self._alert_tok_sum / n) if n else float(MONITOR_PRIOR_TOKENS)

    def _note(self, cls: str, now: float) -> None:
        self.reject_by_class[cls] = self.reject_by_class.get(cls, 0) + 1
        m = self.reject_by_minute.setdefault(str(int(now // 60.0)), {})
        m[cls] = m.get(cls, 0) + 1

    def _pred(self, p: float, cls: str) -> None:
        for k in ("pred_ttft", "pred_ttft_" + cls):
            self.stats[k + "_n"] = self.stats.get(k + "_n", 0) + 1
            self.stats[k + "_sum_s"] = self.stats.get(k + "_sum_s", 0.0) + p
            self.stats[k + "_max_s"] = max(self.stats.get(k + "_max_s", 0.0), p)

    def queue_ahead_tokens(self, obs: Observation) -> int:
        return sum(int(r.uncached_tokens) for r in (getattr(obs.cloud, "in_flight_work", ()) or ()))

    def decide(self, obs: Observation) -> Action:
        act = super().decide(obs)
        if not self.reject_on:
            return act
        now = float(obs.now_s)
        self.stats["v3_epochs"] += 1
        rows = tuple(getattr(obs.cloud, "in_flight_work", ()) or ())
        for r in rows:
            if str(r.qtype) == "alert" and r.has_deadline and r.request_id not in self._alert_seen:
                self._alert_seen.add(r.request_id)
                self._alert_tok_sum += int(r.uncached_tokens)
                self.stats["alert_rows_seen"] += 1
        ahead_tok = sum(int(r.uncached_tokens) for r in rows)
        self.stats["ahead_tokens_max"] = max(self.stats["ahead_tokens_max"], ahead_tok)
        self.stats["ahead_tokens_sum"] += ahead_tok
        ahead_s = ahead_tok / PREFILL_TOK_S
        order = sorted(obs.recall, key=lambda q: ({"GPU-WARM": 0, "HOST-WARM": 1, "COLD": 2}[q.readiness],
                                                  q.deadline_s))
        rec: List[RecallAction] = []
        for q in order:
            own = C.recall_ttft_s(max(q.readiness_tokens, 1), q.readiness)
            pred = ahead_s + own
            self._pred(pred, "recall")
            limit = self.slack_scale * q.slack_s(now)
            if pred > limit:
                self.stats["recall_REJECT_isolated" if own > limit else "recall_REJECT_load"] += 1
                rec.append(RecallAction(q.query_id, "REJECT"))
                self.stats["recall_REJECT"] += 1
                self._note("recall", now)
            else:
                rec.append(RecallAction(q.query_id, "CLOUD"))
                self.stats["recall_CLOUD"] += 1
                ahead_s += own
        act.recall = rec
        if str(getattr(obs, "epoch", "tick")) == "stream_arrival":
            self._t_arrival = now
        slack = ALERT_DEADLINE_S if str(getattr(obs, "epoch", "tick")) == "stream_arrival" \
            else max(ALERT_DEADLINE_S - (now - self._t_arrival), 0.0)
        pred_m = ahead_s + self._alert_tokens() / PREFILL_TOK_S
        streams: List[StreamAction] = []
        for s in obs.streams:
            if pred_m > self.slack_scale * slack:
                streams.append(StreamAction(s.stream_id, "local"))
                self.stats["monitor_REJECT"] += 1
                self._note("monitor", now)
                if not self._mon_local.get(s.stream_id, False):
                    self.stats["monitor_REJECT_streaks"] += 1
                self._mon_local[s.stream_id] = True
            else:
                streams.append(StreamAction(s.stream_id, "cloud"))
                self.stats["monitor_CLOUD"] += 1
                self._mon_local[s.stream_id] = False
            self._pred(pred_m, "monitor")
        act.streams = streams
        return act

    def live2_describe(self) -> Dict[str, Any]:
        d = dict(super().live2_describe())
        d.update(arm=self.name, arm_version=MOONCAKE_V3_VERSION)
        d["mooncake_v3"] = dict(
            reject=self.reject_on, prefill_tok_s=PREFILL_TOK_S, alert_deadline_s=ALERT_DEADLINE_S,
            monitor_prior_tokens=MONITOR_PRIOR_TOKENS, reject_by_class=dict(self.reject_by_class),
            reject_by_minute={k: dict(v) for k, v in sorted(self.reject_by_minute.items(), key=lambda kv: int(kv[0]))},
            stats=dict(self.stats))
        if self.slack_scale != 1.0:
            d["mooncake_v3"]["slack_scale"] = self.slack_scale
        return d


MOONCAKE_V3_ARMS = {
    "mooncake-v3": (lambda **kw: MooncakeV3Arm(**kw)),
    "mooncake-v3-noreject": (lambda **kw: MooncakeV3Arm(reject=False, **kw)),
    "mooncake-v3-slk050": (lambda **kw: MooncakeV3Arm(slack_scale=0.5, **kw)),
    "mooncake-v3-slk150": (lambda **kw: MooncakeV3Arm(slack_scale=1.5, **kw)),
}
