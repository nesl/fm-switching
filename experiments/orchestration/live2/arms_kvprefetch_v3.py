#!/usr/bin/env python3
"""`kvflow-prefetch-livefix-v3`: `kvflow-prefetch-livefix` that does not address ENDED sessions. NEW name;
every committed kvflow arm is untouched.

DEFECT (dry, seed 4, n16 and n20 outage): `kvflow-prefetch-livefix` emits KEEP_GPU_WARM every epoch to ONE
ended session (`robo001|s000`, 7,331 actions; 17 percent of n16 actions). It is NOT the roster: the
livefix roster filter already runs. The base `KVFlowAdapted.decide` builds its node set from
`obs.cloud.gpu_warm_sessions + host_warm_sessions` and emits KEEP_GPU_WARM for every RESIDENT node that
survives `evict`. A MATERIALIZE piece submitted before `session_end` completes after it;
`coordinator._settle`'s build branch (`s.built_tokens += piece_tokens ... belief = gpu`) has no `open`
check, so it re-registers `built_tokens` and a gpu belief for the ended session and nothing resets it. The
session then sits in `obs.cloud.gpu_warm_sessions` for the rest of the run and the base keeps it. (The
same `_settle` race as lmcache's, through the build branch rather than the recall branch.)

FIX, ARM SIDE. `gpu_warm_sessions` and `host_warm_sessions` are intersected with `obs.live_sessions` before
the committed code runs, so an ended session is not a node: it is never emitted, never holds a KEEP slot,
and is not counted in `evict`'s resident-token total. `obs.recall`, the arm's own EWMA memory
(`_last`, `_gap`) and the roster filter are untouched. If the observation carries no `live_sessions`
(a bare test double, or the empty default), nothing is filtered.
"""
from __future__ import annotations

import dataclasses
from typing import Any, Dict

from arms_kvprefetch_fix import KVFlowPrefetchLiveArm

KVPREFETCH_V3_VERSION = "kv-prefetch-v3-1.0"


class KVFlowPrefetchV3Arm(KVFlowPrefetchLiveArm):
    def __init__(self, *a: Any, **kw: Any) -> None:
        super().__init__(*a, **kw)
        self.arm_version = KVPREFETCH_V3_VERSION

    def decide(self, obs):
        live = getattr(obs, "live_sessions", None)
        if not live:
            return super().decide(obs)
        live = set(live)
        cl = obs.cloud
        gpu = tuple(s for s in cl.gpu_warm_sessions if s in live)
        host = tuple(s for s in cl.host_warm_sessions if s in live)
        n_end = (len(cl.gpu_warm_sessions) - len(gpu)) + (len(cl.host_warm_sessions) - len(host))
        self._bump("v3_ended_filtered", n_end)
        if not n_end:
            return super().decide(obs)
        if dataclasses.is_dataclass(cl):
            view = dataclasses.replace(obs, cloud=dataclasses.replace(
                cl, gpu_warm_sessions=gpu, host_warm_sessions=host))
        else:
            import copy
            cv = copy.copy(cl)
            cv.gpu_warm_sessions, cv.host_warm_sessions = gpu, host
            view = copy.copy(obs)
            view.cloud = cv
        return super().decide(view)

    def live2_describe(self) -> Dict[str, Any]:
        d = dict(super().live2_describe())
        d.update(arm=self.name, arm_version=KVPREFETCH_V3_VERSION)
        d["kv_prefetch_v3"] = dict(parent="kvflow-prefetch-livefix", skip_ended_sessions=True)
        return d


KVPREFETCH_V3_ARMS = {"kvflow-prefetch-livefix-v3": lambda **kw: KVFlowPrefetchV3Arm(
    name="kvflow-prefetch-livefix-v3", **kw)}
