#!/usr/bin/env python3
"""D355 group 2: corrected `attentionstore-prefetch` and `kvflow-prefetch`. NEW LABELLED ARMS.

PORT BUG (a). Both D155 arms widen their queue / node set to `roster["session_device"]`, the D100
roster of every session that has ever uploaded. The roster is never pruned and a session that has
ended (`cstate.session_end`: `open=False`, `built_tokens=0`, belief cold) stays in it. Measured on
seed 4 dry, 100 percent of what `plan_warm_ahead` reports as `unexpressible` is a CLOSED session
(247 distinct for attentionstore, 6 for kvflow, 0 open): the LRU tail ranks the most recently
asked sessions first and those are exactly the sessions that just ended, so the top
`gpu_warm_slots` slots go to dead sessions every epoch. `validate_action` is right to refuse them
(`Observation.live_sessions` lists open sessions only); nothing about the harness is missing.

FIX. `*-livefix` keeps the roster entries whose session is in `obs.live_sessions`, then runs the
committed D155 code UNCHANGED. `*-livefix-nofilter` is the negative control and is byte-identical
to the D155 arm (modulo the arm_version label).

(b), OPTIONAL `*-livefix-touch`. A MATERIALIZE of a session whose prefix is already fully built is
a no-op in `coordinator._advance_build` (`s.built_tokens >= target` returns None), so a host-resident
session is never actually reloaded ahead. The harness already has the channel: an arm that declares
`live2_touch_requests` has KEEP_GPU_WARM issue a REAL touch request (touch_policy, D150 component 2,
arm-scoped, default off). The touch variant declares it and rewrites a MATERIALIZE for a believed
host-warm session into KEEP_GPU_WARM. No harness file changes.
"""
from __future__ import annotations

from typing import Any

from arms_kvprefetch import AttentionStorePrefetchArm, KVFlowPrefetchArm
from interface import SessionAction

FIX_VERSION = "kv-prefetch-livefix-1.0"


class _LiveFilter:
    drop_closed = True
    touch = False

    def _fix_init(self, drop_closed: bool, touch: bool, dedupe: bool = True) -> None:
        self.dedupe = bool(dedupe)
        self._last_sa: dict = {}
        self.drop_closed = bool(drop_closed)
        self.touch = bool(touch)
        self.live2_touch_requests = self.touch
        self.arm_version = FIX_VERSION

    def decide(self, obs):
        full = self._roster
        sd = (full or {}).get("session_device", {})
        if self.drop_closed:
            live = set(obs.live_sessions or ())
            kept = {k: v for k, v in sd.items() if k in live}
            self._bump("roster_closed_dropped", len(sd) - len(kept))
            self._roster = dict(full or {}, session_device=kept)
        try:
            act = super().decide(obs)
        finally:
            self._roster = full
        if self.touch:
            host = set(obs.cloud.host_warm_sessions)
            pend = {q.session_id for q in obs.recall}
            out = []
            for a in act.sessions:
                if a.action == "MATERIALIZE" and a.session_id in host and a.session_id not in pend:
                    out.append(SessionAction(a.session_id, "KEEP_GPU_WARM"))
                    self._bump("reload_touch_emitted")
                else:
                    out.append(a)
            act.sessions = out
        if self.dedupe:
            # A repeat of the SAME placement action for a session is state already set: OFFLOAD only
            # writes `desired_tier="host"`, which persists (`cstate.enact_placement` re-reads it every
            # epoch), and a touch is a real request that costs budget and wire. KEEP is deduped only
            # when it is a touch. The arm-side load is what saturated cell 9 (1.17M actions); this
            # removes repeats only and never a first action or a change of action.
            keep_ok = {"OFFLOAD_TO_HOST"} | ({"KEEP_GPU_WARM"} if self.touch else set())
            out = []
            for a in act.sessions:
                if a.action in keep_ok and self._last_sa.get(a.session_id) == a.action:
                    self._bump("dedup_" + a.action)
                    continue
                self._last_sa[a.session_id] = a.action
                out.append(a)
            act.sessions = out
        return act


class AttentionStorePrefetchLiveArm(_LiveFilter, AttentionStorePrefetchArm):
    def __init__(self, name: str, drop_closed: bool = True, touch: bool = False,
                 dedupe: bool = True, **kw: Any) -> None:
        AttentionStorePrefetchArm.__init__(self, name=name, **kw)
        self._fix_init(drop_closed, touch, dedupe)


class KVFlowPrefetchLiveArm(_LiveFilter, KVFlowPrefetchArm):
    def __init__(self, name: str, drop_closed: bool = True, touch: bool = False,
                 dedupe: bool = True, **kw: Any) -> None:
        KVFlowPrefetchArm.__init__(self, name=name, **kw)
        self._fix_init(drop_closed, touch, dedupe)


FIX_ARMS = {}
for _base, _cls in (("attentionstore-prefetch", AttentionStorePrefetchLiveArm),
                    ("kvflow-prefetch", KVFlowPrefetchLiveArm)):
    for _suf, _o in (("-livefix", {}), ("-livefix-touch", {"touch": True}),
                     ("-livefix-nodedupe", {"dedupe": False}),
                     ("-livefix-nofilter", {"drop_closed": False, "dedupe": False})):
        FIX_ARMS[_base + _suf] = (lambda cls=_cls, nm=_base + _suf, o=_o: (lambda **kw: cls(name=nm, **{**o, **kw})))()
