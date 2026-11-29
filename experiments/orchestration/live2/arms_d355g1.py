#!/usr/bin/env python3
"""D355 group 1: corrected `mooncake` and `lmcache`, as NEW names. The committed arms are untouched.

`mooncake-v2` and `lmcache-v2` differ from their parents in exactly two ways.

1. `live2_recall_residency = True` (read at `coordinator.py` `__init__`, consumed in `_settle`).
   A session only became resident in the residency model through MATERIALIZE, so a published arm
   that never materializes left KEEP_GPU_WARM and OFFLOAD_TO_HOST with nothing to act on:
   `mooncake` emitted 463 KEEP_GPU_WARM at seed 4 n16 and 0 of 272 sessions had `built_tokens > 0`.
   Mooncake's KVCache pool is filled by the output of every served prefill, and so is the engine's
   prefix cache, so a completed cloud recall now registers its KV.
2. The session rule is an LRU pool of `gpu_warm_slots` (capacity-scaled for mooncake, as ruled
   2026-11-23) and is the only place the two arms touch placement:
     * pending recalls first, in the arm's own reuse-first order; then the most recently used;
     * the first `slots` are KEEP_GPU_WARM, the rest OFFLOAD_TO_HOST (the DRAM tier of the pool).
   The parent `mooncake` offloaded EVERY known session that had no pending question, which demotes
   a freshly served prefix one epoch after it was built; the pool of the paper only demotes under
   capacity pressure.
   `lmcache-v2` drops the parent's MATERIALIZE: LMCache stores the KV of work it has computed and
   retrieves on a hit, it never prefills ahead (that is warm-ahead, the `warm-all-lru` instrument).

Recall decisions, early rejection and `order` are the parents' code, called through super().
"""
from __future__ import annotations

from typing import Any, Dict, List

from interface import Action, Observation, SessionAction
from arms_published import LMCacheArm, MooncakeArm

D355G1_VERSION = "d355g1-1.0"


class _LruPool:
    """Shared session rule. State is derived only from past observations (last pending recall)."""

    def _pool_reset(self) -> None:
        self._last_use: Dict[str, float] = {}

    def _pool_sessions(self, obs: Observation, pending_order: List[str]) -> List[SessionAction]:
        if not hasattr(self, "_last_use"):
            self._pool_reset()
        for sid in pending_order:
            self._last_use[sid] = obs.now_s
        for q in obs.recall:
            k = "pending_" + q.readiness
            self.pool_stats[k] = self.pool_stats.get(k, 0) + 1
        known = set(obs.cloud.gpu_warm_sessions) | set(obs.cloud.host_warm_sessions) | set(pending_order)
        for sid in known:
            self._last_use.setdefault(sid, -1.0)
        rest = sorted((s for s in known if s not in set(pending_order)),
                      key=lambda s: (-self._last_use[s], s))
        ranked = list(dict.fromkeys(pending_order)) + rest
        keep = set(ranked[:int(self.gpu_warm_slots)])
        self.pool_stats["keep"] = self.pool_stats.get("keep", 0) + len(keep)
        self.pool_stats["offload"] = self.pool_stats.get("offload", 0) + len(known) - len(keep & known)
        return [SessionAction(s, "KEEP_GPU_WARM" if s in keep else "OFFLOAD_TO_HOST")
                for s in sorted(known)]


class MooncakeV2Arm(_LruPool, MooncakeArm):
    live2_recall_residency = True

    def __init__(self, *a: Any, **kw: Any) -> None:
        super().__init__(*a, **kw)
        self.name = "mooncake-v2"
        self.pool_stats: Dict[str, int] = {}
        self._pool_reset()

    def reset(self, seed: int = 0) -> None:
        self._pool_reset()
        self.pool_stats = {}

    def decide(self, obs: Observation) -> Action:
        act = super().decide(obs)
        pending = [q.session_id for q in sorted(
            obs.recall, key=lambda q: ({"GPU-WARM": 0, "HOST-WARM": 1, "COLD": 2}[q.readiness],
                                       q.deadline_s))]
        act.sessions = self._pool_sessions(obs, pending)
        return act

    def live2_describe(self) -> Dict[str, Any]:
        d = dict(super().live2_describe())
        d.update(arm=self.name, arm_version=D355G1_VERSION, d355g1=dict(
            parent="mooncake", recall_residency=True, pool=dict(self.pool_stats)))
        return d


class LMCacheV2Arm(_LruPool, LMCacheArm):
    live2_recall_residency = True

    def __init__(self, *a: Any, **kw: Any) -> None:
        super().__init__(*a, **kw)
        self.name = "lmcache-v2"
        self.pool_stats: Dict[str, int] = {}
        self._pool_reset()

    @property
    def gpu_warm_slots(self) -> int:
        return int(self.gpu_slots)

    def reset(self, seed: int = 0) -> None:
        super().reset(seed)
        self._pool_reset()
        self.pool_stats = {}

    def decide(self, obs: Observation) -> Action:
        act = super().decide(obs)
        pending = [q.session_id for q in sorted(obs.recall, key=lambda q: q.deadline_s)]
        act.sessions = self._pool_sessions(obs, pending)
        return act

    def live2_describe(self) -> Dict[str, Any]:
        d = dict(super().live2_describe())
        d.update(arm=self.name, arm_version=D355G1_VERSION, d355g1=dict(
            parent="lmcache", recall_residency=True, materialize_dropped=True,
            pool=dict(self.pool_stats)))
        return d


D355G1_ARMS = {
    "mooncake-v2": MooncakeV2Arm,
    "lmcache-v2": LMCacheV2Arm,
}
