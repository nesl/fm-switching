#!/usr/bin/env python3
"""D355 group 1 log-volume fix: `mooncake-v2-dedup` and `lmcache-v2-dedup`. NEW names; `mooncake-v2` and
`lmcache-v2` are untouched.

PROBLEM. The LRU pool of `arms_d355g1._LruPool` returns one KEEP_GPU_WARM or OFFLOAD_TO_HOST for EVERY
known session EVERY epoch. Each one is a `state_action` decision row with the full belief record
(13 to 24 KB live); a seed 4 n16 live cell wrote 8.86 GB and crashed with the D346 signature.

WHY A REPEAT IS A NO-OP (read sites, not write sites). `coordinator._enact` only sets
`SessionRec.desired_tier` ("gpu" or "host"); nothing else writes it (never reset on build, eviction,
recall completion or session end). `cstate.enact_placement` re-reads `desired_tier` EVERY epoch and
re-applies it: host and measured gpu moves down, gpu and measured gpu refreshes `last_touch_s`
(the eviction order). So the persisted `desired_tier` carries the KEEP refresh and the offload with no
repeat action, and a repeat only adds a log row, a counter increment and a decision id. With
`live2_touch_requests` on, a KEEP would also issue a real touch request, so KEEP is then never
dropped (off for both arms; guarded anyway).

RULE. Emit only CHANGES: a session's first action, a flip KEEP<->OFFLOAD, or a re-entry after the
session left the known set (its remembered action is forgotten when it is absent from a pool
result). Repeats are dropped. `-nodedupe` reproduces the parent v2 arm (modulo the arm name); `-offonly` drops only repeated OFFLOAD_TO_HOST
(KEEP repeats stay), the conservative fallback.
Counters (in the arm's `pool_stats`, written to `live2_describe()["d355g1"]["pool"]`):
`dedup_OFFLOAD_TO_HOST`, `dedup_KEEP_GPU_WARM`, `pool_changes` (flips), `pool_first`.
"""
from __future__ import annotations

from typing import Any, Dict, List

from interface import SessionAction
from arms_d355g1 import LMCacheV2Arm, MooncakeV2Arm

D355G1_DEDUP_VERSION = "d355g1-dedup-1.0"


class _Dedup:
    def _dd_init(self, dedupe: bool, keep: bool = True) -> None:
        self.dedupe = bool(dedupe)
        self.dedupe_keep = bool(keep)
        self._last_emit: Dict[str, str] = {}
        self.arm_version = D355G1_DEDUP_VERSION

    def _pool_sessions(self, obs: Any, pending_order: List[str]) -> List[SessionAction]:
        out = super()._pool_sessions(obs, pending_order)
        if not self.dedupe:
            return out
        present = {a.session_id for a in out}
        for sid in [s for s in self._last_emit if s not in present]:
            del self._last_emit[sid]
        touch = bool(getattr(self, "live2_touch_requests", False))
        res = []
        for a in out:
            prev = self._last_emit.get(a.session_id)
            if prev == a.action and (a.action == "OFFLOAD_TO_HOST" or (self.dedupe_keep and not touch)):
                self.pool_stats["dedup_" + a.action] = self.pool_stats.get("dedup_" + a.action, 0) + 1
                continue
            k = "pool_first" if prev is None else "pool_changes"
            self.pool_stats[k] = self.pool_stats.get(k, 0) + 1
            self._last_emit[a.session_id] = a.action
            res.append(a)
        return res


class MooncakeV2DedupArm(_Dedup, MooncakeV2Arm):
    def __init__(self, *a: Any, dedupe: bool = True, keep: bool = True, **kw: Any) -> None:
        super().__init__(*a, **kw)
        self.name = "mooncake-v2-dedup" + ("" if dedupe else "-nodedupe") + ("" if keep else "-offonly")
        self._dd_init(dedupe, keep)

    def reset(self, seed: int = 0) -> None:
        super().reset(seed)
        self._last_emit = {}

    def live2_describe(self) -> Dict[str, Any]:
        d = dict(super().live2_describe())
        d.update(arm_version=D355G1_DEDUP_VERSION)
        d["d355g1"] = dict(d["d355g1"], dedupe=self.dedupe)
        return d


class LMCacheV2DedupArm(_Dedup, LMCacheV2Arm):
    def __init__(self, *a: Any, dedupe: bool = True, keep: bool = True, **kw: Any) -> None:
        super().__init__(*a, **kw)
        self.name = "lmcache-v2-dedup" + ("" if dedupe else "-nodedupe") + ("" if keep else "-offonly")
        self._dd_init(dedupe, keep)

    def reset(self, seed: int = 0) -> None:
        super().reset(seed)
        self._last_emit = {}

    def live2_describe(self) -> Dict[str, Any]:
        d = dict(super().live2_describe())
        d.update(arm_version=D355G1_DEDUP_VERSION)
        d["d355g1"] = dict(d["d355g1"], dedupe=self.dedupe)
        return d


D355G1_DEDUP_ARMS = {}
for _base, _cls in (("mooncake-v2-dedup", MooncakeV2DedupArm), ("lmcache-v2-dedup", LMCacheV2DedupArm)):
    D355G1_DEDUP_ARMS[_base] = (lambda cls=_cls: (lambda **kw: cls(**kw)))()
    D355G1_DEDUP_ARMS[_base + "-offonly"] = (lambda cls=_cls: (lambda **kw: cls(keep=False, **kw)))()
    D355G1_DEDUP_ARMS[_base + "-nodedupe"] = (lambda cls=_cls: (lambda **kw: cls(dedupe=False, **kw)))()
