#!/usr/bin/env python3
"""D355 group 1 dedup arms unit tests. CPU only. Run: python -I test_d355g1_dedup.py"""
import sys
import types
import unittest
from pathlib import Path

L = Path(__file__).resolve().parents[1]
for p in (L, L / "hybrid", L / "tests", L / ".." / "baselines", L / ".." / "sim"):
    sys.path.insert(0, str(p))

import run_live2_real  # noqa: F401,E402
import arms as A  # noqa: E402
from interface import RecallQuery  # noqa: E402


def _obs(now, gpu=(), host=(), recall=()):
    cloud = types.SimpleNamespace(queued_by_class={}, gpu_warm_sessions=tuple(gpu),
                                  host_warm_sessions=tuple(host))
    return types.SimpleNamespace(now_s=now, cloud=cloud, recall=tuple(recall), streams=())


def _q(sid, dl=100.0):
    return RecallQuery(query_id="q" + sid, session_id=sid, category="recall", arrival_s=0.0,
                       deadline_s=dl, evidence=(), readiness="COLD", readiness_tokens=1000)


def _acts(act):
    return sorted((s.session_id, s.action) for s in act.sessions)


def _mk(name):
    a = A.make_arm(name)
    if hasattr(a, "gpu_slots"):
        a.gpu_slots = 1
    else:
        a.gpu_warm_slots = 1
    return a


class Dedup(unittest.TestCase):
    def test_registry(self):
        for base in ("mooncake-v2", "lmcache-v2"):
            for suf in ("-dedup", "-dedup-nodedupe", "-dedup-offonly"):
                self.assertIn(base + suf, A.ARMS)
                self.assertNotIn("outage", base + suf)
            self.assertEqual(A.make_arm(base + "-dedup").name, base + "-dedup")
            self.assertTrue(A.make_arm(base + "-dedup").live2_recall_residency)

    def test_only_changes_are_emitted(self):
        for base in ("mooncake-v2", "lmcache-v2"):
            d, p = _mk(base + "-dedup"), _mk(base)
            o1 = _obs(1.0, gpu=["a", "b"], recall=[_q("a")])
            self.assertEqual(_acts(d.decide(o1)), _acts(p.decide(o1)))
            o2 = _obs(2.0, gpu=["a", "b"], recall=[_q("a")])
            self.assertEqual(_acts(d.decide(o2)), [])
            self.assertEqual(len(p.decide(o2).sessions), 2)
            self.assertEqual(d.pool_stats["dedup_KEEP_GPU_WARM"], 1)
            self.assertEqual(d.pool_stats["dedup_OFFLOAD_TO_HOST"], 1)
            o3 = _obs(3.0, gpu=["a", "b"], recall=[_q("b")])
            self.assertEqual(_acts(d.decide(o3)), [("a", "OFFLOAD_TO_HOST"), ("b", "KEEP_GPU_WARM")])
            self.assertEqual(d.pool_stats["pool_changes"], 2)

    def test_reentry_after_absence_reemits(self):
        d = _mk("mooncake-v2-dedup")
        d.decide(_obs(1.0, gpu=["a"], recall=[_q("a")]))
        self.assertEqual(_acts(d.decide(_obs(2.0, gpu=["a"], recall=[_q("a")]))), [])
        d.decide(_obs(3.0, gpu=[]))
        self.assertEqual(_acts(d.decide(_obs(4.0, gpu=["a"], recall=[_q("a")]))), [("a", "KEEP_GPU_WARM")])

    def test_nodedupe_equals_parent_and_offonly_keeps_keeps(self):
        n, p, f = _mk("mooncake-v2-dedup-nodedupe"), _mk("mooncake-v2"), _mk("mooncake-v2-dedup-offonly")
        for t in (1.0, 2.0, 3.0):
            o = _obs(t, gpu=["a", "b"], recall=[_q("a")])
            self.assertEqual(_acts(n.decide(o)), _acts(p.decide(o)))
            got = _acts(f.decide(o))
            self.assertEqual(got, _acts(p.decide(o)) if t == 1.0 else [("a", "KEEP_GPU_WARM")])

    def test_touch_arm_never_drops_keep(self):
        d = _mk("mooncake-v2-dedup")
        d.live2_touch_requests = True
        o = _obs(1.0, gpu=["a", "b"], recall=[_q("a")])
        d.decide(o)
        self.assertIn(("a", "KEEP_GPU_WARM"), _acts(d.decide(o)))

    def test_reset_clears(self):
        d = _mk("lmcache-v2-dedup")
        o = _obs(1.0, gpu=["a"], recall=[_q("a")])
        d.decide(o)
        d.reset(0)
        self.assertEqual(_acts(d.decide(o)), [("a", "KEEP_GPU_WARM")])


if __name__ == "__main__":
    unittest.main()
