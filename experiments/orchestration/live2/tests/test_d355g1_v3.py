#!/usr/bin/env python3
"""`lmcache-v3` unit tests. CPU only. Run: python -I test_d355g1_v3.py"""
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


def _obs(now, gpu=(), host=(), recall=(), live="all"):
    cloud = types.SimpleNamespace(queued_by_class={}, gpu_warm_sessions=tuple(gpu),
                                  host_warm_sessions=tuple(host))
    o = types.SimpleNamespace(now_s=now, cloud=cloud, recall=tuple(recall), streams=())
    if live != "none":
        o.live_sessions = tuple(sorted(set(gpu) | set(host))) if live == "all" else tuple(live)
    return o


def _q(sid, dl=100.0):
    return RecallQuery(query_id="q" + sid, session_id=sid, category="recall", arrival_s=0.0,
                       deadline_s=dl, evidence=(), readiness="COLD", readiness_tokens=1000)


def _acts(act):
    return sorted((s.session_id, s.action) for s in act.sessions)


def _mk(name, slots=1):
    a = A.make_arm(name)
    a.gpu_slots = slots
    return a


class V3(unittest.TestCase):
    def test_registry(self):
        self.assertIn("lmcache-v3", A.ARMS)
        self.assertNotIn("outage", "lmcache-v3")
        a = A.make_arm("lmcache-v3")
        self.assertEqual(a.name, "lmcache-v3")
        self.assertTrue(a.live2_recall_residency)
        self.assertTrue(a.live2_describe()["d355g1"]["skip_ended_sessions"])

    def test_identity_while_all_sessions_open(self):
        v, d = _mk("lmcache-v3", 2), _mk("lmcache-v2-dedup", 2)
        seq = [_obs(1.0, gpu=["a", "b", "c"], recall=[_q("a")]),
               _obs(2.0, gpu=["a", "b", "c"], recall=[_q("a")]),
               _obs(3.0, gpu=["a", "b"], host=["c"], recall=[_q("c")]),
               _obs(4.0, gpu=["a", "b"], host=["c"])]
        for o in seq:
            self.assertEqual(_acts(v.decide(o)), _acts(d.decide(o)))

    def test_ended_session_never_addressed_and_frees_its_slot(self):
        v, d = _mk("lmcache-v3", 1), _mk("lmcache-v2-dedup", 1)
        o1 = _obs(1.0, gpu=["a", "b"], recall=[_q("a")])
        self.assertEqual(_acts(v.decide(o1)), _acts(d.decide(o1)))
        o2 = _obs(2.0, gpu=["a", "b"], recall=[_q("b")], live=["b"])
        got = _acts(v.decide(o2))
        self.assertNotIn("a", [s for s, _ in got])
        self.assertEqual(got, [("b", "KEEP_GPU_WARM")])
        self.assertEqual(v.pool_stats["v3_ended_filtered"], 1)

    def test_ended_pending_recall_does_not_rank(self):
        v = _mk("lmcache-v3", 1)
        o = _obs(1.0, gpu=["a", "b"], recall=[_q("a", 1.0)], live=["b"])
        self.assertEqual(_acts(v.decide(o)), [("b", "KEEP_GPU_WARM")])

    def test_ended_session_forgotten_by_dedup(self):
        v = _mk("lmcache-v3", 1)
        v.decide(_obs(1.0, gpu=["a"], recall=[_q("a")]))
        v.decide(_obs(2.0, gpu=["a"], live=[]))
        self.assertEqual(v._last_emit, {})

    def test_no_live_sessions_attribute_means_no_filter(self):
        v, d = _mk("lmcache-v3"), _mk("lmcache-v2-dedup")
        o = _obs(1.0, gpu=["a", "b"], recall=[_q("a")], live="none")
        self.assertEqual(_acts(v.decide(o)), _acts(d.decide(o)))

    def test_v2_arms_unchanged(self):
        d = _mk("lmcache-v2-dedup")
        o = _obs(1.0, gpu=["a", "b"], recall=[_q("a")], live=["b"])
        self.assertIn("a", [s for s, _ in _acts(d.decide(o))])


if __name__ == "__main__":
    unittest.main()
