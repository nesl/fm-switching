#!/usr/bin/env python3
"""D355 group 1 unit tests: arms_d355g1 (mooncake-v2, lmcache-v2) and the coordinator's recall
residency switch. CPU only. Run: python -I test_d355g1.py"""
import sys
import types
import unittest
from collections import Counter
from pathlib import Path

L = Path(__file__).resolve().parents[1]
for p in (L, L / "hybrid", L / "tests", L / ".." / "baselines", L / ".." / "sim"):
    sys.path.insert(0, str(p))

import run_live2_real  # noqa: F401,E402
import arms as A  # noqa: E402
import cstate as CS  # noqa: E402
import coordinator as CO  # noqa: E402
from interface import RecallQuery  # noqa: E402


def _obs(now, gpu=(), host=(), recall=()):
    cloud = types.SimpleNamespace(queued_by_class={}, gpu_warm_sessions=tuple(gpu),
                                  host_warm_sessions=tuple(host))
    return types.SimpleNamespace(now_s=now, cloud=cloud, recall=tuple(recall), streams=())


def _q(sid, ready="COLD", dl=100.0):
    return RecallQuery(query_id="q" + sid, session_id=sid, category="recall", arrival_s=0.0,
                       deadline_s=dl, evidence=(), readiness=ready, readiness_tokens=1000)


class RegistryAndDefaults(unittest.TestCase):
    def test_new_names_registered_parents_untouched(self):
        for n in ("mooncake-v2", "lmcache-v2", "mooncake", "lmcache"):
            self.assertIn(n, A.ARMS)
        self.assertNotIn("outage", "mooncake-v2lmcache-v2")
        self.assertFalse(getattr(A.make_arm("mooncake"), "live2_recall_residency", False))
        self.assertFalse(getattr(A.make_arm("lmcache"), "live2_recall_residency", False))
        self.assertTrue(A.make_arm("mooncake-v2").live2_recall_residency)
        self.assertTrue(A.make_arm("lmcache-v2").live2_recall_residency)

    def test_parent_decide_is_called_unchanged(self):
        a, b = A.make_arm("mooncake"), A.make_arm("mooncake-v2")
        o = _obs(10.0, recall=[_q("s1", "COLD", 11.0), _q("s2", "GPU-WARM", 50.0)])
        x, y = a.decide(o), b.decide(o)
        self.assertEqual([(r.query_id, r.decision) for r in x.recall],
                         [(r.query_id, r.decision) for r in y.recall])
        self.assertEqual(x.order, y.order)


class PoolRule(unittest.TestCase):
    def test_pending_first_then_lru_and_slots(self):
        b = A.make_arm("mooncake-v2")
        b.gpu_warm_slots = 2
        b.decide(_obs(1.0, gpu=["old", "mid"], recall=[_q("mid")]))
        act = b.decide(_obs(5.0, gpu=["old", "mid", "new"], recall=[_q("new")]))
        keep = {s.session_id for s in act.sessions if s.action == "KEEP_GPU_WARM"}
        off = {s.session_id for s in act.sessions if s.action == "OFFLOAD_TO_HOST"}
        self.assertEqual(keep, {"new", "mid"})
        self.assertEqual(off, {"old"})

    def test_parent_offloads_idle_session_immediately_v2_does_not(self):
        o = _obs(5.0, gpu=["idle"], recall=[_q("p1")])
        pa = {s.session_id: s.action for s in A.make_arm("mooncake").decide(o).sessions}
        v2 = A.make_arm("mooncake-v2"); v2.gpu_warm_slots = 4
        pb = {s.session_id: s.action for s in v2.decide(o).sessions}
        self.assertEqual(pa["idle"], "OFFLOAD_TO_HOST")
        self.assertEqual(pb["idle"], "KEEP_GPU_WARM")

    def test_lmcache_v2_never_materializes(self):
        c = A.make_arm("lmcache-v2")
        act = c.decide(_obs(5.0, recall=[_q("c1"), _q("c2")]))
        self.assertNotIn("MATERIALIZE", Counter(s.action for s in act.sessions))
        self.assertIn("MATERIALIZE", Counter(
            s.action for s in A.make_arm("lmcache").decide(_obs(5.0, recall=[_q("c1")])).sessions))


class SettleResidency(unittest.TestCase):
    def _co(self, on):
        arm = types.SimpleNamespace(live2_recall_residency=on)
        co = CO.Live2Coordinator.__new__(CO.Live2Coordinator)
        co._recall_residency = bool(getattr(arm, "live2_recall_residency", False))
        co.st = types.SimpleNamespace()
        co.st.sessions = {"s": CS.SessionRec(session_id="s", device_id="d", est_tokens=1000)}
        co.st.opps = {}
        co.counts = Counter()
        return co

    def _sub(self):
        return types.SimpleNamespace(kind="recall", session_id="s", est_tokens=1000,
                                     opportunity_id=None, request_id="r")

    def test_off_changes_nothing_on_registers_and_reloads(self):
        co = self._co(False)
        CO.Live2Coordinator._settle(co, self._sub(), 1.0, 2.0, None, 2.0)
        s = co.st.sessions["s"]
        self.assertEqual((s.built_tokens, s.believed_tier()), (0, "cold"))
        co = self._co(True)
        CO.Live2Coordinator._settle(co, self._sub(), 1.0, 2.0, None, 2.0)
        s = co.st.sessions["s"]
        self.assertEqual((s.built_tokens, s.believed_tier()), (1000, "gpu"))
        s.measured_tier = "host"
        s.belief = {"gpu": 0.0, "host": 1.0, "cold": 0.0}
        CO.Live2Coordinator._settle(co, self._sub(), 1.0, 2.0, None, 3.0)
        self.assertEqual((s.measured_tier, s.believed_tier()), ("gpu", "gpu"))
        self.assertEqual(co.counts["recall_residency_reloaded"], 1)

    def test_non_200_does_not_register(self):
        co = self._co(True)
        CO.Live2Coordinator._settle(co, self._sub(), 1.0, 2.0, None, 2.0, http_status=400)
        self.assertEqual(co.st.sessions["s"].built_tokens, 0)


if __name__ == "__main__":
    unittest.main()
