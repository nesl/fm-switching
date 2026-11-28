#!/usr/bin/env python3
"""The coordinator's own state, and the `interface.Observation` every arm sees. CPU only.

StudyLIVE2-coord. This module holds no policy: it is the bookkeeping the arms read and the
coordinator charges.

WHAT IS LIVE HERE, AND WHERE IT COMES FROM

| observation field | live source |
|---|---|
| `streams[]` | one stream per DASHCAM device; `delivered_scores` is what the application has received (a cloud answer when its request completed, the device's own answer otherwise) |
| `streams[].cadence_s`, `frame_count`, `on_cloud` | the coordinator's current setting for that device |
| `recall[]` | robot recall questions that have arrived, are not yet answered, and are not withheld by a DEFER |
| `recall[].readiness` | the coordinator's believed tier for that session's history |
| `recall[].readiness_tokens` | the session's history size in tokens, from the fleet's `est_tokens` |
| `cloud.queued_by_class`, `running_by_class` | the coordinator's in-flight bookkeeping. CORRECTED 2026-11-24: this line previously said "cross-checked against `/metrics`". IT IS NOT. UPDATED 2026-11-24 (D216 (2), D222 (1) g, D227): `metrics()` NOW MERGES `scrape_metrics()`, so a live cell with the scrape on does cross-check against `/metrics`. The merge is an ALLOW-LIST (`asyncbackend.PUBLISHED_ENGINE_KEYS`) and `vllm:num_requests_waiting` is NOT in it, so the read below keeps the coordinator's own in-flight count exactly as before: that omission is what makes E1 byte-identical for every arm that does not read the KV gauge, and it is also D218 (3). Cells written before E1, and any cell run with `--no-metrics-scrape`, carry `cell.json -> metrics_health.state` of `never_scraped` and nothing is cross-checked in them. `vllm:num_requests_waiting` also stays UNPUBLISHED by ruling D218 (3). |
| `cloud.gpu_kv_fraction` | the KV-usage gauge under the CANONICAL key `vllm:gpu_cache_usage_perc`. CORRECTED 2026-11-24: the previous wording, "the server's `vllm:gpu_cache_usage_perc`", was misleading in BOTH halves. (a) THE ENGINE DOES NOT EMIT THAT KEY: the committed raw scrape `frozen_test/engine_probe_hit26/metrics_scrape_h100.txt` contains `vllm:kv_cache_usage_perc` THREE times and `vllm:gpu_cache_usage_perc` ZERO times. The scrape path reads EITHER spelling (`adapter.py:204` `KV_KEYS`) and REPUBLISHES under this older canonical name so no reader changes (`adapter.py:205` `KV_CANONICAL_KEY`, aliasing counted by `n_kv_key_aliased`), so the read at `cstate.py` below is correct BY DESIGN. (b) IT IS NOT "the server's" IN ANY CELL RUN TO DATE, because nothing calls the scraper: this field is IDENTICALLY 0.0 in every live2 cell, live as well as dry, and the committed ladder cells confirm the consequence with `pd_kv_bound_by_engine_metric` ABSENT at all four seeds (the engine metric bound ZERO of 1,153 rung-4 decisions). UPDATED 2026-11-24: the wiring LANDED (D216 (2), D222 (1) g, E3 by D227). This field is now the engine's own gauge in any live cell whose `cell.json -> metrics_health.state` is `scraped_ok`, and is still identically 0.0 in a dry cell and in a cell run with `--no-metrics-scrape`. The THREE states are distinguishable per cell (`never_scraped`, `scraped_and_failed`, `scraped_ok`) through `live2/metrics_trust.py`, so a zero `pd_kv_bound_by_engine_metric` can no longer be read as a result when it is an absence. |
| `cloud.gpu_warm_sessions`, `host_warm_sessions` | the believed tiers |
| `cloud.latency_estimate_s` | an EWMA of MEASURED TTFTs of completed requests, per class |
| `budget_remaining_gpu_s` | the harness's budget, identical for every arm |

CAPACITIES ARE INPUTS (D56, D76): `gpu_kv_tokens` and `host_tier_gib` arrive on the command line
and are passed to every arm that uses them. Nothing here hard-codes a capacity.
"""
import sys
from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# The committed device-answer confidence table, loaded once per process. It is MODULE level and
# not a CoordState attribute on purpose: CoordState is a dataclass, so an annotated class
# attribute there would silently become a dataclass FIELD and change its constructor signature.
_DEV_CONF_CACHE: Optional[Dict[str, float]] = None
_DEV_CONF_SS2: Optional[Dict[str, float]] = None   # D159 (D), the single-shot table

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for _p in (str(ROOT / "experiments/orchestration/baselines"),
           str(ROOT / "experiments/orchestration/baselines/reconstructed"),
           str(ROOT / "experiments/orchestration/sim"), str(ROOT / "experiments/lib"),
           str(ROOT / "experiments/dashcam")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from interface import (CloudState, DeviceLink, EpisodicStream, EvidenceItem, NetworkState,  # noqa: E402
                       Observation, RecallQuery)

try:
    sys.path.insert(0, str(HERE / "fleet"))
    from data_sources import D2_HEADER_TOK, D2_TOK_PER_IMG         # noqa: E402
except Exception:                                                   # noqa: BLE001
    D2_TOK_PER_IMG, D2_HEADER_TOK = 90, 31                          # StudyRH4, same values

EWMA = 0.3
RECENT_WINDOW_TOKENS = 467          # StudyF4 Part A median input size at N = 1
GIB = 1024 ** 3

# D71 as amended by D82. Passed to every arm identically and never changed per arm.
TARGETS = dict(
    dashcam=dict(L_s=1.0, p=0.25, scope="per_device", min_opportunities=200),
    robot=dict(L_s=5.0, p=0.90, scope="pooled", min_opportunities=20),
)


def host_tokens_from_gib(host_tier_gib: float, bytes_per_token: float) -> int:
    return int(host_tier_gib * GIB / max(bytes_per_token, 1e-9))


@dataclass
class DeviceRec:
    device_id: str
    type: str
    uplink_mbps: float
    rtt_ms: float
    start_t: float
    salt: str = ""
    cadence_s: float = 0.5
    frame_count: int = 1
    on_cloud: bool = True
    # `delivered` is the APPLICATION-VISIBLE stream: the device's own answer at the capture
    # instant, with a cloud answer appended on top of it when one arrives. `delivered_device`
    # is the DEVICE'S OWN stream and nothing else, with the EPISODE KEY beside each score.
    #
    # D201: THE TWO ARE KEPT APART BECAUSE TWO PUBLISHED METHODS NEED THE DEVICE ONE.
    # `inarvl_adapted` reads the trajectory as its image-signal substitute (card A1) and
    # `hybrid_llm_adapted` reads it as the router features x (card A4); both are statistics of
    # q(S), the SMALL model. Hybrid LLM's router emits p_w(x) ~ Pr[q(S) >= q(L)] and routes
    # BEFORE either model answers, so it may not see q(L) - the same reading that made
    # StudyB-baselines amendment 2 item 3b take `device_answer_confidence` away from its recall
    # path. Feeding either arm the application-visible stream would hand it the CLOUD's score
    # for every instant the cloud answered in time, which is q(L).
    delivered: deque = field(default_factory=lambda: deque(maxlen=40))
    delivered_device: deque = field(default_factory=lambda: deque(maxlen=40))
    device_score_unknown: int = 0
    sessions: List[str] = field(default_factory=list)
    frame_bytes: int = 0


@dataclass
class SessionRec:
    session_id: str
    device_id: str
    frames: List[str] = field(default_factory=list)       # every frame_ref on cloud-side disk
    # D158 (2). ONE SET WAS DOING TWO JOBS and only one of them could wait for a 200, so it is
    # now two sets. The names are meant to be read at the call site: "sent" is the wire,
    # "confirmed" is the engine's answer, and the gap between them is one request's flight time.
    #
    #   sent_bytes_for       frames whose bytes this session has PUT ON THE WIRE, answered or
    #                        not. This drives BUILD PROGRESS: `coordinator._advance_build` reads
    #                        its length to pick the next piece's frames. It advances at
    #                        SUBMISSION, exactly as the single set did, so no decision moves.
    #   confirmed_bytes_for  frames whose carrying request RETURNED 200, so the engine has
    #                        registered the piece holding their bytes. This drives REFERENCE
    #                        ELIGIBILITY: only these may go out as uuid-only references. It
    #                        advances in `coordinator._collect`.
    #
    # THE BUG THE SPLIT FIXES. Both jobs used to read the submission-time set, so a frame added
    # at submission was referenced by uuid alone by the next request on the same session before
    # the engine had registered the piece carrying its bytes, and the engine answered HTTP 400.
    # On CAL1F `warm-all-lru` that was 226 400s, of which ZERO had a previous request on the same
    # session that had completed 200 before this one was sent (192 were still in flight, median
    # gap 0.12 s). Once one request fails, every later reference on that session points at bytes
    # the engine never received, so it cascades.
    #
    # `confirmed_bytes_for` is kept a SUBSET of `sent_bytes_for` by the promoter, which is why
    # nothing here needs the old prefix assumption; see `_advance_build` and `_submit_recall`.
    sent_bytes_for: set = field(default_factory=set)
    confirmed_bytes_for: set = field(default_factory=set)
    est_tokens: int = 0
    preloaded_tokens: int = 0     # D101: tokens the cloud already held, cold, at run start
    open: bool = True
    built_tokens: int = 0
    belief: Dict[str, float] = field(default_factory=lambda: {"gpu": 0.0, "host": 0.0,
                                                              "cold": 1.0})
    desired_tier: str = "cold"
    last_telemetry_cached_tokens: Optional[int] = None
    # D133 Part A. `desired_tier` was declared here with TWO WRITES and NO READ anywhere in live2,
    # so `KEEP_GPU_WARM` and `OFFLOAD_TO_HOST` were dispatched, counted, handled and INERT. These
    # three fields make placement observable and enactable.
    #
    # `measured_tier` is the RESIDENCY MODEL: where the KV actually is, as distinct from `belief`,
    # which is what the policy thinks. The required test has two halves and the second one is
    # "changes the measured tier", which needs a measured quantity that is not the belief.
    measured_tier: str = "cold"
    last_touch_s: float = 0.0
    placement_events: int = 0
    # D261 (user ruling 2026-11-25 item 2), ARM-SCOPED: written and read ONLY while
    # `d261_cold_unlatch.arm_enables` is true, so every other arm leaves both at the default and
    # no decision of theirs can see them. `cold_provisional_from` is the tier the belief held
    # before a demotion to cold that came from a SINGLE telemetry zero and has not been re-tested
    # by any later reading; None means there is no untested cold mark. See
    # `d261_cold_unlatch.note_telemetry` (the write) and `clear_on_reject` (the read that
    # restores the belief the arm then reads back as readiness).
    cold_provisional_from: Optional[str] = None
    cold_provisional_s: float = -1.0

    def believed_tier(self) -> str:
        return max(self.belief, key=lambda k: self.belief[k])

    def residency_readiness(self) -> str:
        """Readiness for COSTING: the committed belief, OVERRIDDEN only where placement moved the KV.

        D133 Part A. The first version read `measured_tier` directly, which LAGS the belief in one
        path and made recalls more expensive rather than less. `built_tokens` is increased in
        completion handling, and `_submit_recall` is also called from that same completion path,
        so a chained recall is costed BEFORE the next `observation()` has run `enact_placement`.
        There `measured_tier` is still "cold" while the belief has already promoted to GPU-WARM,
        and the recall was charged a full cold rebuild instead of a warm answer. Measured: 0 of 35
        recalls served and dashcam 0.0821 at 16 devices seed 0, against a committed 14 of 35 and
        0.8164.

        So residency OVERRIDES the belief only where a placement action actually moved the KV down
        to host. Everywhere else the committed belief-based readiness stands, which keeps the
        baseline exact while still charging offload and eviction for the first time.
        """
        if self.measured_tier == "host":
            return "HOST-WARM"
        return self.readiness()

    @staticmethod
    def frame_time_s(ref: str) -> Optional[float]:
        """A frame ref's stream timestamp: the `|f<seconds>` suffix the trace writes (e.g.
        `..._end_599.995|f00134.00` is 134.0 s), or None if the ref carries none."""
        tail = str(ref).rsplit("|f", 1)
        if len(tail) != 2:
            return None
        try:
            return float(tail[1])
        except ValueError:
            return None

    def window_frame_count(self, window_s: float) -> Optional[int]:
        """Hit 7: how many of the session's most recent frames fall within `window_s` seconds of
        its newest frame (at least 1). None if any frame has no timestamp, so a caller falls back
        to the committed RECENT budget rather than guessing."""
        ts = [self.frame_time_s(r) for r in self.frames]
        if not ts or any(t is None for t in ts):
            return None
        newest = max(ts)
        return max(1, sum(1 for t in ts if t >= newest - float(window_s) - 1e-9))

    def tokens_for_representation(self, rep: Optional[str], window_s: Optional[float] = None) -> int:
        """How many tokens a recall actually sends for representation `rep`.

        D133 Part A second field. `RecallAction.representation` is written by arms, declared in
        `decides`, and READ NOWHERE: `_submit_recall` sends and charges `max(est_tokens, 1)`, the
        full believed history, whatever was asked for. So a RECENT-choosing arm pays full-history
        cost and earns full-history accuracy, and the two cannot be told apart.

        RECENT sends the recent window only, which is the committed `RECENT_WINDOW_TOKENS`; any
        other representation sends the whole history. The cap keeps a short history from being
        inflated by asking for RECENT.

        Hit 7 (user ruling 2026-11-23): a RECENT recall that names `window_s` sends the frames
        within that window of the newest frame, charged at the session's mean tokens per frame:
        ceil(k x whole / len(frames)), capped at the whole history. `window_s` None is the
        committed path above, byte for byte.
        """
        whole = max(int(self.est_tokens), 1)
        if str(rep or "").upper() == "RECENT":
            if window_s is not None and self.frames:
                k = self.window_frame_count(window_s)
                if k is not None:
                    return max(min(-(-k * whole // len(self.frames)), whole), 1)
            return max(min(int(RECENT_WINDOW_TOKENS), whole), 1)
        return whole

    def set_tier(self, tier: str, now: float) -> bool:
        """Move the KV to `tier`, updating belief and the residency model together.

        Returns True if anything moved, so a caller can count real placement events rather than
        attempted ones. This is the ONE shared path: mooncake's reuse-first retention, kvflow's
        flow-aware residency, lmcache's offload, pensieve's eviction ordering and attentionstore's
        keep-warm all steer placement through it rather than through five separate mechanisms.
        """
        if tier not in ("gpu", "host", "cold"):
            raise ValueError("unknown tier %r" % (tier,))
        if self.measured_tier == tier:
            return False
        self.measured_tier = tier
        # The BELIEF is what the policy reads as readiness, and the committed semantics only
        # promote it on a COMPLETE build. Moving the belief for a partially built history would
        # tell an arm its history is HOST-WARM when it is a fragment, so the belief follows the
        # residency only once the history is whole. The residency moves either way.
        if self.built_tokens >= self.est_tokens and self.est_tokens > 0:
            self.belief = {"gpu": 0.0, "host": 0.0, "cold": 0.0}
            self.belief[tier] = 1.0
        self.last_touch_s = float(now)
        self.placement_events += 1
        return True

    def readiness(self) -> str:
        return {"gpu": "GPU-WARM", "host": "HOST-WARM", "cold": "COLD"}[self.believed_tier()]


_INDEXED_FIELDS = frozenset(("state", "kind", "device_id"))
_LIVE_STATES = ("arrived", "offered")


@dataclass
class Opportunity:
    # D96: `opp_id` IS the trace generator's opportunity_id, copied unchanged. The coordinator
    # never constructs, derives or parses one; `instant_id` and `question_id` are kept beside it
    # because they are what the device and the recordings call the same thing.
    opp_id: str
    device_id: str
    kind: str                       # monitor | recall
    t_event: float                  # t_capture for monitoring, t_ask for recall
    deadline_s: float               # the bound, measured from t_event
    t_arrive: Optional[float] = None
    session_id: Optional[str] = None
    frame_ref: Optional[str] = None
    frame_bytes: int = 0
    question: Optional[str] = None
    options: List[str] = field(default_factory=list)
    state: str = "offered"          # offered | arrived | in_flight | answered | declined | late
    defer_until: float = -1.0
    n_defers: int = 0
    instant_id: Optional[str] = None
    question_id: Optional[str] = None
    pulled_at: Optional[float] = None
    served_at: Optional[float] = None
    # D201: the DEVICE's own committed score for this instant, copied off the wire event
    # unchanged. The coordinator derives nothing: `fleet/emulator` reads it from the trace's
    # answer table and `traces.pull_responder` forwards it when it rebuilds the event.
    device_score: Optional[float] = None
    cache_path: Optional[str] = None

    # D133 Part A second field. `RecallAction.representation` is written by arms and read nowhere,
    # so it needs somewhere to live between the action loop and the submit path. The coordinator
    # sets this when it processes the action; `_submit_recall` reads it. See the report section
    # "H100 wiring for placement" for the exact two-line change.
    requested_representation: Optional[str] = None
    representation_defaulted: bool = False
    # Hit 7 (user ruling 2026-11-23): RecallAction.window_s, carried from the action loop to the
    # submit path exactly as requested_representation is. None = the committed RECENT budget.
    requested_window_s: Optional[float] = None
    # The S-EMBER question category, carried from the trace. It was emitted by
    # `fleet/trace.py:421` as `category=q.category` all along and DROPPED here, which is why
    # `arms_policy` pinned a single type: the field the observation offers was documented as the
    # question category and filled with the literal "recall", so it carried no information.
    qtype: Optional[str] = None

    def deadline_abs(self) -> float:
        return self.t_event + self.deadline_s

    def __setattr__(self, k: str, v: Any) -> None:
        # D346: a write to a field the live index is keyed on re-files this opportunity, so the index
        # is complete for every writer (coordinator, arms, tests), not only the ones audited.
        if k in _INDEXED_FIELDS:
            idx = self.__dict__.get("_idx")
            if idx is not None:
                idx._unfile(self)
                object.__setattr__(self, k, v)
                idx._file(self)
                return
        object.__setattr__(self, k, v)

    def slack_s(self, now: float) -> float:
        return self.deadline_abs() - now


@dataclass
class CoordState:
    gpu_kv_tokens: int
    host_tier_gib: float
    host_tier_tokens: int
    upload_mode: str = "A"
    now: float = 0.0
    devices: Dict[str, DeviceRec] = field(default_factory=dict)
    sessions: Dict[str, SessionRec] = field(default_factory=dict)
    opps: Dict[str, Opportunity] = field(default_factory=dict)
    order: List[str] = field(default_factory=list)          # arrival order of opportunities
    # D346: the live index. `_live` holds the ids of the opportunities whose state is "arrived" or
    # "offered" (the only ones `_expire`, `_serve_monitor` and the offer views can act on), `_mon`
    # the monitor subset per device, `_pos` each id's index in `order`. They are kept by
    # `Opportunity.__setattr__` and `_add`, and read through `live_ids` / `live_monitor_ids`, which
    # return ids in `order` sequence, so a scan over them visits items in the same order as a scan
    # over `order`, restricted to the items that can pass the state test.
    _live: Set[str] = field(default_factory=set, init=False, repr=False, compare=False)
    _mon: Dict[str, Set[str]] = field(default_factory=dict, init=False, repr=False, compare=False)
    _pos: Dict[str, int] = field(default_factory=dict, init=False, repr=False, compare=False)
    in_flight: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    lat: Dict[str, float] = field(default_factory=lambda: {"episodic": 0.0, "recall": 0.0})
    metrics: Dict[str, float] = field(default_factory=dict)
    budget: Any = None
    targets: Dict[str, Any] = field(default_factory=lambda: dict(TARGETS))
    counts: Dict[str, int] = field(default_factory=lambda: defaultdict(int))

    # ---- fleet events
    def register(self, ev: Dict[str, Any], salt: str) -> DeviceRec:
        d = DeviceRec(device_id=ev["device_id"], type=ev["type"],
                      uplink_mbps=float(ev["uplink_mbps"]), rtt_ms=float(ev["rtt_ms"]),
                      start_t=float(ev["start_t"]), salt=salt)
        self.devices[d.device_id] = d
        if self.link_events:
            self.links[d.device_id] = DeviceLink(device_id=d.device_id, connected=True)
        return d

    def link_event(self, ev: Dict[str, Any]) -> DeviceLink:
        """link_events (A3): apply one `connectivity` event to the link table.

        Refused (raises) when the switch is off, when the device is unknown, when an event goes
        backwards in time for its device, or when a start carries an end or a backlog.
        """
        if not self.link_events:
            raise RuntimeError("a connectivity event reached a coordinator whose link_events "
                               "switch is off")
        did = ev["device_id"]
        prev = self.links.get(did)
        if prev is None:
            raise KeyError(f"connectivity event for unregistered device {did!r}")
        t = float(ev["t"])
        if ev["connected"]:
            if prev.connected or prev.offline_since is None:
                raise ValueError(f"{did}: reconnect with no outage open")
            lk = DeviceLink(device_id=did, connected=True, offline_since=prev.offline_since,
                            back_online_at=t, backlog_frames=int(ev["backlog_frames"]),
                            backlog_tokens=int(ev["backlog_tokens"]))
        else:
            if not prev.connected:
                raise ValueError(f"{did}: outage start while already offline")
            if ev.get("back_online_at") is not None or ev["backlog_frames"] or ev["backlog_tokens"]:
                raise ValueError(f"{did}: an outage start must not carry the end or a backlog")
            lk = DeviceLink(device_id=did, connected=False, offline_since=t)
        self.links[did] = lk
        self.counts["link_events_applied"] += 1
        return lk

    def session_start(self, ev: Dict[str, Any]) -> SessionRec:
        # D101: a robot joins its first session PART-WAY, and the `history_preload` that declares
        # the frames the cloud already holds can be ingested before the `session_start` that
        # marks the join (both carry t = 0, and the loop batches a period's events). A
        # session_start must therefore not wipe a cold history already declared for the same
        # session; it only re-opens it.
        prev = self.sessions.get(ev["session_id"])
        if prev is not None and prev.preloaded_tokens > 0:
            prev.open = True
            return prev
        s = SessionRec(session_id=ev["session_id"], device_id=ev["device_id"])
        self.sessions[s.session_id] = s
        self.devices[ev["device_id"]].sessions.append(s.session_id)
        return s

    def session_end(self, ev: Dict[str, Any]) -> None:
        s = self.sessions.get(ev["session_id"])
        if s is None:
            return
        s.open = False
        # D56: the KV may be released, the FRAMES STAY. "cold" is rebuild-from-frames, not delete.
        s.belief = {"gpu": 0.0, "host": 0.0, "cold": 1.0}
        s.built_tokens = 0

    def history_preload(self, ev: Dict[str, Any]) -> SessionRec:
        """D101: frames the cloud ALREADY HOLDS as cold history at run start.

        Identical to an ingested batch on the coordinator side (D56: frames on disk, no KV), so
        the first question on this session still pays a cold rebuild of the joined-into prefix.
        No uplink time is charged: the holding predates the run clock.
        """
        s = self.sessions.get(ev["session_id"])
        if s is None:
            s = self.session_start(dict(device_id=ev["device_id"],
                                        session_id=ev["session_id"], t=float(ev["t"])))
        s.frames.extend(ev["frame_refs"])
        # `est_tokens` is the session's CUMULATIVE history tokens after this event, so the
        # belief IS that value. The old `max(...)` was harmless here only because a preload is
        # the session's first holding; it is removed so one rule covers both producers.
        s.est_tokens = int(ev["est_tokens"])
        s.preloaded_tokens = int(ev["est_tokens"])
        s.belief = {"gpu": 0.0, "host": 0.0, "cold": 1.0}
        s.built_tokens = 0
        return s

    def history_append(self, ev: Dict[str, Any]) -> SessionRec:
        s = self.sessions.get(ev["session_id"])
        if s is None:
            s = self.session_start(dict(device_id=ev["device_id"],
                                        session_id=ev["session_id"], t=ev["t_arrive"]))
        s.frames.extend(ev["frame_refs"])
        # THE FIX (2026-11-18). This kept `max(batch, so_far)`, which on a stream of per-batch
        # increments leaves the belief at the LARGEST SINGLE BATCH rather than the running
        # total: 1,381 tokens for robo002's 17,581-token second session on the seed-10 trace.
        # `est_tokens` is now the session's CUMULATIVE total after this append (CONTRACT.md
        # "history size"), so the belief is that value, not a maximum and not a sum. The
        # fallback when the field is absent is unchanged and was already cumulative, being
        # derived from the frames accumulated so far.
        s.est_tokens = int(ev["est_tokens"]) if ev.get("est_tokens") \
            else len(s.frames) * D2_TOK_PER_IMG + D2_HEADER_TOK
        return s

    def link_sync_release(self, ev: Dict[str, Any]) -> None:
        """link_sync: a held record older than frames the cloud already holds has arrived, so the
        session's cached prefix is valid only up to the first held record. Idempotent."""
        s = self.sessions.get(ev["session_id"])
        if s is None:
            return
        ft = int(ev["from_tokens"])
        if s.built_tokens > ft:
            self.counts["link_sync_prefix_invalidations"] += 1
            self.counts["link_sync_prefix_tokens_invalidated"] += s.built_tokens - ft
            s.built_tokens = ft
        self.counts["link_sync_release_events"] += 1

    def monitor_offer(self, ev: Dict[str, Any]) -> Opportunity:
        o = Opportunity(opp_id=ev["opportunity_id"], device_id=ev["device_id"], kind="monitor",
                        t_event=float(ev["t_capture"]), deadline_s=float(ev["deadline_s"]),
                        frame_bytes=int(ev["frame_bytes"]), state="offered",
                        instant_id=ev["instant_id"],
                        device_score=ev.get("device_score"))
        self.devices[o.device_id].frame_bytes = o.frame_bytes
        self._add(o)
        return o

    def monitor_frame(self, ev: Dict[str, Any]) -> Opportunity:
        o = self.opps.get(ev["opportunity_id"])
        if o is None:
            o = Opportunity(opp_id=ev["opportunity_id"], device_id=ev["device_id"],
                            kind="monitor", t_event=float(ev["t_capture"]),
                            deadline_s=float(ev["deadline_s"]),
                            instant_id=ev["instant_id"],
                            device_score=ev.get("device_score"))
            self._add(o)
        o.t_arrive = float(ev["t_arrive"])
        if ev.get("device_score") is not None:
            o.device_score = float(ev["device_score"])
        o.frame_ref = ev["frame_ref"]
        o.frame_bytes = int(ev["frame_bytes"])
        self.devices[o.device_id].frame_bytes = o.frame_bytes
        if o.state in ("offered", "arrived"):
            o.state = "arrived"
        return o

    def recall_question(self, ev: Dict[str, Any]) -> Opportunity:
        o = Opportunity(opp_id=ev["opportunity_id"], device_id=ev["device_id"], kind="recall",
                        t_event=float(ev["t_ask"]), deadline_s=float(ev["deadline_s"]),
                        t_arrive=float(ev["t_arrive"]), session_id=ev["session_id"],
                        question=ev["question"], options=list(ev["options"] or []),
                        state="arrived", question_id=ev["question_id"],
                        qtype=ev.get("category"))
        self._add(o)
        return o

    def _add(self, o: Opportunity) -> None:
        if o.opp_id in self.opps:
            raise ValueError(f"duplicate opportunity id {o.opp_id!r}")
        self.opps[o.opp_id] = o
        self._pos[o.opp_id] = len(self.order)
        self.order.append(o.opp_id)
        object.__setattr__(o, "_idx", self)
        self._file(o)

    def _file(self, o: "Opportunity") -> None:
        if self.opps.get(o.opp_id) is not o or o.state not in _LIVE_STATES:
            return
        self._live.add(o.opp_id)
        if o.kind == "monitor":
            self._mon.setdefault(o.device_id, set()).add(o.opp_id)

    def _unfile(self, o: "Opportunity") -> None:
        if self.opps.get(o.opp_id) is not o:
            return
        self._live.discard(o.opp_id)
        m = self._mon.get(o.device_id)
        if m is not None:
            m.discard(o.opp_id)

    def live_ids(self) -> List[str]:
        """ids of the opportunities in a live state, in `order` sequence (a snapshot list)."""
        return sorted(self._live, key=self._pos.__getitem__)

    def live_monitor_ids(self, device_id: str) -> List[str]:
        m = self._mon.get(device_id)
        return sorted(m, key=self._pos.__getitem__) if m else []

    # ---- views
    def visible(self, now: float) -> Tuple[List[Opportunity], List[Opportunity]]:
        """(monitor, recall) opportunities an arm may act on now: arrived, undecided, not
        withheld by a DEFER (amendment 2, D90), not past their deadline."""
        mon, rec = [], []
        for oid in self.order:
            o = self.opps[oid]
            if o.state not in ("arrived", "offered"):
                continue
            if o.defer_until > now + 1e-9:
                continue
            if o.deadline_abs() < now - 1e-9:
                continue
            (mon if o.kind == "monitor" else rec).append(o)
        return mon, rec

    def dashcams(self) -> List[DeviceRec]:
        return [d for d in self.devices.values() if d.type == "dashcam"]

    def session_of_device(self, device_id: str) -> Optional[SessionRec]:
        for sid in reversed(self.devices[device_id].sessions):
            s = self.sessions.get(sid)
            if s is not None and s.open:
                return s
        return None

    def ewma(self, cls: str, v: Optional[float]) -> None:
        if v is None:
            return
        self.lat[cls] = v if self.lat.get(cls, 0.0) <= 0 else EWMA * v + (1 - EWMA) * self.lat[cls]

    def traffic_mix(self) -> Dict[str, int]:
        """D63: the mix in flight at submit time."""
        return {k: int(self.in_flight.get(k, 0)) for k in ("monitor", "piece", "whole", "recall")}

    # ---- the observation every arm sees
    # D133 Part A: the placement switches. `placement_enacted` makes `desired_tier` READ and
    # enacted, which changes outcomes ONLY for arms that issue placement actions and leaves every
    # other arm byte-identical. `kv_capacity_enforced` additionally enforces `gpu_kv_tokens`,
    # which creates memory pressure for EVERY arm and would change every committed baseline at
    # once, so it is OFF by default and is decision PA-4.
    placement_enacted: bool = True
    kv_capacity_enforced: bool = False
    # D134: the SINGLE SWITCH for the question-category change, at the one boundary where the
    # value is populated. Off, every consumer downstream sees the literal "recall" exactly as
    # before; on, every consumer sees the real category. This exists because the change is NOT
    # confined to the policy: `baselines/constructed.py:96` branches on `cat in self.LONG` /
    # `cat in self.SHORT` and `baselines/naive.py:166` reads `class_share.get(q.category, ...)`,
    # so b7, b10 and the naive arms change behaviour too. Gating it per consumer would be
    # RECONSTRUCTING the before-state, which is what produced two invalid controls today; gating
    # it once here disables the whole change.
    category_enabled: bool = True
    # ---- D249 (a): THE PUBLISHED IN-FLIGHT REGISTER, written by the coordinator -------------
    # Only the coordinator knows what is in flight, and only `observation` builds what the arm
    # sees, so the two are joined by this one field. It is EMPTY unless the coordinator's D249
    # switch is on, which is what keeps every committed arm's observation byte-identical: an
    # empty tuple reaches `CloudState.in_flight_work`, whose default is also empty.
    inflight_work: Tuple[Any, ...] = ()
    # ---- link_events switch (DEFAULT OFF): the per-device LINK TABLE ---------------------------
    # Written by `link_event` (the coordinator's `_ingest` of a `connectivity` wire event), read
    # by `observation`, which publishes it as `Observation.device_links`. Off, the table is never
    # populated and `observation` builds exactly what it built before.
    link_events: bool = False
    links: Dict[str, DeviceLink] = field(default_factory=dict)

    def enact_placement(self, now: float) -> Dict[str, int]:
        """Read `desired_tier` and enact it. The one shared steering path (D133 Part A).

        Residency cannot be COMMANDED in vLLM (D44), so this STEERS: an offload request moves the
        KV down, a keep-warm request protects a session in eviction order and refreshes its touch
        time, and eviction order is what the capacity sweep consults. Nothing here pins a session
        on the GPU.
        """
        counts = {"offloaded": 0, "kept_warm": 0, "evicted": 0, "resident": 0}
        # D134 item 2 instrumentation. A PEAK and a SUSTAINED overage read identically in a table
        # and have opposite implications: a 120 per cent spike lasting one epoch means LRU evicts
        # and the history is re-materialised almost immediately, which is THRASHING and shows up
        # as cost without changing admission; a 105 per cent plateau lasting half the run means
        # histories genuinely stay cold. So the epoch count above cap and the duration of each
        # over-cap interval are recorded, not only the maximum.
        self.pressure = getattr(self, "pressure", None) or {
            "epochs": 0, "epochs_over_cap": 0, "peak_tokens": 0, "intervals": [],
            "_open": 0, "host_peak_tokens": 0, "host_epochs_over_cap": 0,
        }
        live = [x for x in self.sessions.values() if x.open and x.built_tokens > 0]
        # RESIDENCY IS NOT THE BELIEF, and this is the distinction decision PA-5 turns on. The
        # only write of `gpu` in live2 is in the coordinator's completion handling and requires a
        # COMPLETE build (`built_tokens >= est_tokens`), so a session with a partial prefix reads
        # as `cold` to the policy forever. But its prefill IS on the GPU: that is what makes the
        # next piece cheap. Measured at 10 devices, every session stayed `cold` and mooncake's 10
        # KEEP_GPU_WARM actions therefore had nothing to act on.
        #
        # So the residency model records the KV where it actually is, from the first built token,
        # independently of what the policy believes.
        for x in live:
            if x.measured_tier == "cold":
                x.measured_tier = "gpu"
                x.last_touch_s = float(now)
                counts["resident"] += 1
        # RESIDENCY IS PHYSICAL AND IS ALWAYS TRACKED. Only the STEERING below is switched, so
        # placement off against on is a clean comparison of the steering alone. Gating the
        # residency marking too would have left `measured_tier` at cold while costing read it,
        # which silently charged a warm history as a cold rebuild: measured as attentionstore
        # moving 8 of 10 to 9 of 10 for a reason that had nothing to do with placement.
        if not self.placement_enacted:
            return counts
        for x in live:
            if x.desired_tier == "host" and x.measured_tier == "gpu":
                if x.set_tier("host", now):
                    counts["offloaded"] += 1
            elif x.desired_tier == "gpu" and x.measured_tier == "gpu":
                # Steering, not commanding: refresh the touch so the capacity sweep below ranks
                # this session as recently wanted. It does NOT make it unevictable.
                x.last_touch_s = float(now)
                counts["kept_warm"] += 1
        # Residency is recorded EVERY epoch, whether or not enforcement is on, so the
        # time-above-cap series exists for the unenforced regime too and the two are comparable.
        on_gpu_all = [x for x in live if x.measured_tier == "gpu"]
        used_all = sum(int(x.built_tokens) for x in on_gpu_all)
        on_host = [x for x in live if x.measured_tier == "host"]
        host_used = sum(int(x.built_tokens) for x in on_host)
        p = self.pressure
        p["epochs"] += 1
        p["peak_tokens"] = max(p["peak_tokens"], used_all)
        p["host_peak_tokens"] = max(p["host_peak_tokens"], host_used)
        if int(self.host_tier_tokens) > 0 and host_used > int(self.host_tier_tokens):
            p["host_epochs_over_cap"] += 1
        over = int(self.gpu_kv_tokens) > 0 and used_all > int(self.gpu_kv_tokens)
        if over:
            p["epochs_over_cap"] += 1
            p["_open"] += 1
        elif p["_open"]:
            p["intervals"].append(p["_open"])
            p["_open"] = 0
        if self.kv_capacity_enforced and int(self.gpu_kv_tokens) > 0:
            on_gpu = on_gpu_all
            used = used_all
            cap = int(self.gpu_kv_tokens)
            if used > cap:
                # EVICTION ORDER, which is the third steering mechanism the cards describe.
                # Sessions asking to go to host go first; then least recently touched; a
                # keep-warm request sorts last and is therefore evicted only under real pressure.
                order = sorted(on_gpu, key=lambda x: (x.desired_tier == "gpu",
                                                      float(x.last_touch_s), x.session_id))
                for x in order:
                    if used <= cap:
                        break
                    if x.set_tier("host", now):
                        used -= int(x.built_tokens)
                        counts["evicted"] += 1
        return counts

    def _device_confidence(self, o) -> Optional[float]:
        """The committed DEVICE answer confidence for this opportunity, or None.

        User ruling 2026-11-20: the five cascade-style arms must receive what they declare. Before
        it, `observation` hard-coded this field to None, ignored its own `reads_device_answer`
        parameter, and the coordinator never passed that parameter, so an arm declaring
        `reads_device_answer` paid StudyD8's 0.567 s wait (coordinator.py, the two `reads_device`
        reads) and was handed None. See reports/study_ss2.md section 12.

        The value is the committed per-question table and nothing else
        (`baselines/device_confidence.py`: StudyE7 Job A `letter_probs` mass on the letter the 4B
        actually emitted, the harness's own DEVICE answer configuration). NOTHING IS SYNTHESIZED.

        Two failure modes are kept apart on purpose, because conflating them is the defect this
        fixes. A TABLE that cannot be loaded raises, because returning None then would reproduce
        the silent absence. A QUESTION absent from the table returns None and is counted: single
        shot questions have no committed answer probability at all (StudySS1 / StudySS2 ran greedy
        with no `logprobs`), so None is the honest value for them and every arm already handles it.
        """
        qid = getattr(o, "question_id", None)
        if qid is None:
            self.counts["device_conf_no_question_id"] = \
                self.counts.get("device_conf_no_question_id", 0) + 1
            return None
        global _DEV_CONF_CACHE, _DEV_CONF_SS2
        if _DEV_CONF_CACHE is None:
            import device_confidence as DC          # on sys.path via run_live2_cell
            _DEV_CONF_CACHE = dict(DC._load_primary())
            if not _DEV_CONF_CACHE:
                raise RuntimeError(
                    "device_confidence's committed table is EMPTY; an arm declaring "
                    "reads_device_answer would be charged the device-answer wait and handed None "
                    "for every question, which is the defect this supplier exists to fix. "
                    "Check results/sember/study_e7/e7_requests_h100nvl.jsonl.")
            # D159 (D): the SINGLE-SHOT table as well. Before this, only `_load_primary` (the
            # robot StudyE7 table) was consulted, so every single-shot question returned None even
            # though `device_confidence.confidence()` already consulted both and
            # `ss2_device_confidence.json` already existed. Measured consequence: 357 of the 377
            # recall decisions per cell, 94.7 percent, were decided by each cascade arm's
            # MISSING-DATA DEFAULT rather than by its published mechanism
            # (`reports/study_saturation_knee.md`, the cascade correction). The two key spaces are
            # disjoint by construction, a 64-hex digest against "<dataset>/<id>", so neither can
            # mask the other. SS2 absence stays NON-FATAL, unlike the robot table: StudySS1 and
            # StudySS2 recorded no probabilities, so None was the honest value until the
            # re-recorded pass existed.
            _DEV_CONF_SS2 = dict(DC._load_ss2())
        v = _DEV_CONF_CACHE.get(qid)
        if v is None:
            v = _DEV_CONF_CACHE.get(str(qid).lower())
        src = "robot" if v is not None else None
        if v is None and _DEV_CONF_SS2:
            v = _DEV_CONF_SS2.get(qid)
            if v is None:
                v = _DEV_CONF_SS2.get(str(qid).lower())
            if v is not None:
                src = "single_shot"
        key = "device_conf_supplied" if v is not None else "device_conf_absent"
        self.counts[key] = self.counts.get(key, 0) + 1
        if src is not None:
            k2 = "device_conf_from_" + src
            self.counts[k2] = self.counts.get(k2, 0) + 1
        return v

    def observation(self, now: float, epoch: str, reads_device_answer: bool = False
                    ) -> Observation:
        # Placement is enacted BEFORE the observation is built, so an arm sees the tier its own
        # previous placement action produced (decision PA-1).
        self.enact_placement(now)
        mon, rec = self.visible(now)
        by_dev: Dict[str, Opportunity] = {}
        for o in mon:
            by_dev.setdefault(o.device_id, o)
        streams = []
        for d in self.dashcams():
            streams.append(EpisodicStream(
                stream_id=d.device_id,
                delivered_scores=tuple(v for _t, v in d.delivered),
                delivered_times_s=tuple(round(t, 3) for t, _v in d.delivered),
                # D201: None, not a short tuple, once ANY instant on this device arrived
                # with no committed device score. A shortened tuple would read as "this
                # stream has had fewer instants", which is the shape that let a constant
                # pass for a trajectory in the first place; None makes the two arms that
                # read q(S) raise instead of deciding on a partial history.
                device_scores=(None if d.device_score_unknown else
                               tuple(v for _t, v, _e in d.delivered_device)),
                device_times_s=(None if d.device_score_unknown else
                                tuple(round(t, 3) for t, _v, _e in d.delivered_device)),
                device_episode_ids=(None if d.device_score_unknown else
                                    tuple(e for _t, _v, e in d.delivered_device)),
                cadence_s=d.cadence_s, frame_count=d.frame_count, on_cloud=d.on_cloud,
                network=NetworkState(connected=(True if not self.link_events
                                                else self.links[d.device_id].connected),
                                     uplink_bps=d.uplink_mbps * 1e6 / 8.0,
                                     rtt_s=d.rtt_ms / 1000.0)))
        queries = []
        for o in rec:
            s = self.sessions.get(o.session_id)
            if s is None:
                continue
            tok = max(int(s.est_tokens), 1)
            ready = s.readiness()
            ev = (EvidenceItem("RECENT", "device", RECENT_WINDOW_TOKENS,
                               RECENT_WINDOW_TOKENS * 4),
                  EvidenceItem("D2", "gpu" if ready == "GPU-WARM" else
                               ("host" if ready == "HOST-WARM" else "device"), tok, tok * 4))
            queries.append(RecallQuery(
                query_id=o.opp_id, session_id=o.session_id,
                # `RecallQuery.category` is documented as the S-EMBER question category. It was
                # populated with the literal "recall", the OPPORTUNITY KIND, so the field was
                # correctly named, correctly documented, non-empty, and of the wrong kind.
                category=((o.qtype or "recall") if self.category_enabled else "recall"),
                arrival_s=round(o.t_arrive if o.t_arrive is not None else o.t_event, 3),
                deadline_s=round(o.deadline_abs(), 3), evidence=ev, readiness=ready,
                readiness_tokens=tok,
                question_id=getattr(o, "question_id", None),
                device_answer_confidence=(self._device_confidence(o)
                                          if reads_device_answer else None)))
        gpu = tuple(sorted(k for k, v in self.sessions.items() if v.believed_tier() == "gpu"))
        host = tuple(sorted(k for k, v in self.sessions.items() if v.believed_tier() == "host"))
        cloud = CloudState(
            queued_by_class=dict(recall=len(queries),
                                 episodic=int(self.metrics.get("vllm:num_requests_waiting",
                                                               self.in_flight.get("monitor", 0)))),
            running_by_class=dict(recall=int(self.in_flight.get("recall", 0)
                                             + self.in_flight.get("piece", 0)
                                             + self.in_flight.get("whole", 0)),
                                  episodic=int(self.in_flight.get("monitor", 0))),
            gpu_kv_fraction=float(self.metrics.get("vllm:gpu_cache_usage_perc", 0.0)),
            host_kv_fraction=self._host_fraction(), gpu_warm_sessions=gpu,
            host_warm_sessions=host, latency_estimate_s=dict(self.lat),
            in_flight_work=tuple(self.inflight_work))
        return Observation(now_s=round(now, 3), epoch=epoch, streams=tuple(streams),
                           recall=tuple(queries), cloud=cloud,
                           budget_remaining_gpu_s=(self.budget.remaining_gpu_s()
                                                   if self.budget is not None else 0.0),
                           live_sessions=tuple(sorted(k for k, v in self.sessions.items()
                                                      if v.open)),
                           device_links=(tuple(self.links[k] for k in sorted(self.links))
                                         if self.link_events else ()))

    def _host_fraction(self) -> float:
        if self.host_tier_tokens <= 0:
            return 0.0
        used = sum(s.est_tokens for s in self.sessions.values()
                   if s.believed_tier() == "host")
        return min(used / float(self.host_tier_tokens), 1.0)
