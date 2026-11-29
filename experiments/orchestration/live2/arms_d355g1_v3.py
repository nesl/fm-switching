#!/usr/bin/env python3
"""`lmcache-v3`: `lmcache-v2-dedup` that does not address ENDED sessions. NEW name; every v2 arm is untouched.

DEFECT (dry, seed 4, n20 outage): `lmcache-v2-dedup` still sent actions to sessions that had ended
(47; 4,086 of 24,538 for `lmcache-v2`). A recall that completes AFTER `session_end` runs
`coordinator._settle`'s residency branch, which has no `open` check, so it re-registers
`built_tokens` and a gpu belief for an ended session and nothing resets it; the session then sits in
`obs.cloud.gpu_warm_sessions` for the rest of the run, which is the pool's `known` set.

FIX, ARM SIDE. Every session the pool would address, and every pending recall that ranks a session,
is intersected with `obs.live_sessions` (the coordinator's open sessions) before the pool and the
dedup run. An ended session therefore (a) is never emitted, (b) never holds one of the
`gpu_warm_slots` KEEP slots, and (c) is forgotten by the dedup memory like any session absent from a
pool result. The coordinator is untouched: it still registers residency for the ended session, which
is inert for placement, eviction and KV occupancy because `cstate.enact_placement` only reads
`open` sessions (`live = [x ... if x.open and x.built_tokens > 0]`).

IDENTITY. While every known session is open, the filter is the identity, so `lmcache-v3` and
`lmcache-v2-dedup` emit the same actions. If the observation carries no `live_sessions` (a bare
test double), nothing is filtered.
"""
from __future__ import annotations

import types
from typing import Any, Dict, List

from interface import SessionAction
from arms_d355g1_dedup import LMCacheV2DedupArm

D355G1_V3_VERSION = "d355g1-v3-1.0"


class LMCacheV3Arm(LMCacheV2DedupArm):
    def __init__(self, *a: Any, **kw: Any) -> None:
        super().__init__(*a, **kw)
        self.name = "lmcache-v3"
        self.arm_version = D355G1_V3_VERSION

    def _pool_sessions(self, obs: Any, pending_order: List[str]) -> List[SessionAction]:
        live = getattr(obs, "live_sessions", None)
        if live is None:
            return super()._pool_sessions(obs, pending_order)
        live = set(live)
        cl = obs.cloud
        view = types.SimpleNamespace(
            now_s=obs.now_s, recall=obs.recall,
            cloud=types.SimpleNamespace(
                gpu_warm_sessions=tuple(s for s in cl.gpu_warm_sessions if s in live),
                host_warm_sessions=tuple(s for s in cl.host_warm_sessions if s in live)))
        n_end = (sum(1 for s in set(cl.gpu_warm_sessions) | set(cl.host_warm_sessions) | set(pending_order)
                     if s not in live))
        self.pool_stats["v3_ended_filtered"] = self.pool_stats.get("v3_ended_filtered", 0) + n_end
        return super()._pool_sessions(view, [s for s in pending_order if s in live])

    def live2_describe(self) -> Dict[str, Any]:
        d = dict(super().live2_describe())
        d.update(arm=self.name, arm_version=D355G1_V3_VERSION)
        d["d355g1"] = dict(d["d355g1"], parent="lmcache-v2-dedup", skip_ended_sessions=True)
        return d


D355G1_V3_ARMS = {"lmcache-v3": lambda **kw: LMCacheV3Arm(**kw)}
