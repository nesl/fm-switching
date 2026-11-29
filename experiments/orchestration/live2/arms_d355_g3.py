#!/usr/bin/env python3
"""D355 group 3: `eco-llm-slo`, ECO-LLM with the three port faults corrected. NEW NAME; `eco-llm`
is untouched and stays for the dev matrix (covex-v2 also builds on it).

ECO-LLM (arXiv:2507.09003, section 3.3.4 / Algorithm 3) selects, per query, the path maximising
predicted accuracy among paths whose predicted Latency(q,P) <= Lmax and Cost(q,P) <= Cmax. The
port `ecollm_adapted.ECOLLMAdapted` keeps that rule (D138: lexicographic, stays) but feeds it three
wrong inputs for the device/cloud tier choice, which is why DEVICE was 0 of 489:

  F1 device quality. The port used `0.5 * quality(RECENT)` = 0.198, an invented constant. The
     committed StudyR1 cell for the device 4B-I on RECENT is 0.3278 (`cascade_routing_adapted.
     Q_DEVICE`, imported, not retyped).
  F2 device latency. The port used 0.0. A device answer costs `costs.DEV_LAT_S` (0.567 s,
     StudyD8), the same charge `cascade_routing` and `coordinator.DEVICE_ANSWER_CHARGE_S` use.
  F3 cloud latency. The port used the zero-load table TTFT. The paper's Latency is the TTFT of the
     path at the runtime's current state. Here: table TTFT + `d162_price.PER_QUEUE_S` times the
     uncached tokens already in flight ahead (D249 (a) `obs.cloud.in_flight_work`, switch
     `live2_d249_queue_visibility`, data only), accumulated over the cloud picks already made in
     this epoch. A cloud path whose device link is DOWN (`obs.device_links`, link_events switch)
     has no reachable cloud and gets the sentinel latency LINK_DOWN_S.

Everything else (episodic selection, the representation tokens, the cost constraint on the pooled
GPU-second budget, the tuple rule, EDF order) is the base class's, called, not copied.
"""
from __future__ import annotations

from typing import Any, Dict, List

from arms import Live2ArmMixin
import costs as C
import d162_price as DP
from ecollm import SLO, explore, select
from ecollm_adapted import REPS, ECOLLMAdapted
from cascade_routing_adapted import Q_DEVICE as Q_DEVICE_R1
from interface import Action, Observation, RecallAction

LINK_DOWN_S = 1.0e6


def _device_of(session_id: str) -> str:
    return str(session_id).split("|", 1)[0]


class ECOLLMSLOAdapted(ECOLLMAdapted):
    name = "eco-llm-slo"
    live2_d249_queue_visibility = False         # instance-scoped in __init__ (class-level ON raises)

    def __init__(self, *a: Any, queue_term: bool = True, link_term: bool = True,
                 **kw: Any) -> None:
        super().__init__(*a, **kw)
        # `queue_term` / `link_term` False are the NEGATIVE CONTROL of F3: with both off and F1, F2
        # in place the recall decisions equal `eco-llm`'s (the device stays dominated).
        self.queue_term, self.link_term = bool(queue_term), bool(link_term)
        self.live2_d249_queue_visibility = self.queue_term
        self.stats: Dict[str, Any] = dict(
            arm=self.name, cloud_picks=0, device_picks=0, device_picks_link_down=0,
            device_picks_queue=0, link_down_seen=0, epochs_link_down=0, queue_delay_s_sum=0.0)

    def reset(self, seed: int = 0) -> None:
        for k, v in list(self.stats.items()):
            if isinstance(v, int):
                self.stats[k] = 0
            elif isinstance(v, float):
                self.stats[k] = 0.0

    def decide(self, obs: Observation) -> Action:
        act = super().decide(obs)
        act.recall = self._recall(obs)
        return act

    def _recall(self, obs: Observation) -> List[RecallAction]:
        links = ({lk.device_id: bool(lk.connected) for lk in obs.device_links}
                 if self.link_term else {})
        self.stats["epochs_link_down"] += int(any(v is False for v in links.values()))
        ahead = (sum(int(r.uncached_tokens) for r in obs.cloud.in_flight_work)
                 if self.queue_term else 0)
        left = obs.budget_remaining_gpu_s
        rec: List[RecallAction] = []
        for q in sorted(obs.recall, key=lambda x: x.deadline_s):
            have = {e.representation for e in q.evidence} or {"RECENT"}
            ev_tok = {e.representation: int(e.tokens) for e in q.evidence}
            down = links.get(_device_of(q.session_id), True) is False
            delay = DP.PER_QUEUE_S * ahead
            self.stats["link_down_seen"] += int(down)
            space, tab = [], {}
            for rep in REPS:
                if rep not in have:
                    continue
                tok = self._rep_tokens(q, rep, ev_tok)
                lat = LINK_DOWN_S if down else C.recall_ttft_s(tok, q.readiness) + delay
                tab[("cloud", rep)] = (self._quality(rep), C.recall_gpu_s(tok, q.readiness), lat)
                space.append(dict(tier="cloud", rep=rep))
            tab[("device", "RECENT")] = (Q_DEVICE_R1, 0.0, C.DEV_LAT_S)
            space.append(dict(tier="device", rep="RECENT"))
            pts = explore(space, lambda cfg: tab[(cfg["tier"], cfg["rep"])])
            slack = max(q.slack_s(obs.now_s), 0.0)
            c, feas = select(pts, SLO(max_latency_s=slack, max_cost_gpu_s=max(left, 0.0)))
            k = dict(c.knobs)
            if k["tier"] == "cloud":
                left -= c.cost_gpu_s
                ahead += max(int(q.readiness_tokens) if k["rep"] != "RECENT"
                             else ev_tok.get("RECENT", 467), 0)
                self.stats["cloud_picks"] += 1
                rec.append(RecallAction(q.query_id, "CLOUD", representation=k["rep"]))
            else:
                self.stats["device_picks"] += 1
                if down:
                    self.stats["device_picks_link_down"] += 1
                elif delay > 0.0:
                    self.stats["device_picks_queue"] += 1
                self.stats["queue_delay_s_sum"] += delay
                rec.append(RecallAction(q.query_id, "DEVICE"))
        return rec


from arms_published import _wrap                                        # noqa: E402

ECOLLMSLOArm = _wrap("ECOLLMSLOArm", ECOLLMSLOAdapted, "eco-llm-slo", "ecollm.md",
                     "live2/arms_d355_g3.py::ECOLLMSLOAdapted")

G3_ARMS = {"eco-llm-slo": ECOLLMSLOArm}
