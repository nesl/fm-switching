#!/usr/bin/env python3
"""Leave-one-out arms (`-loo-noadm`, `-loo-noplantl`) unit tests. CPU only. Run: python -I test_v6loo.py"""
import sys
import unittest
from pathlib import Path

L = Path(__file__).resolve().parents[1]
for p in (L, L / "hybrid", L / "tests", L / ".." / "baselines", L / ".." / "sim"):
    sys.path.insert(0, str(p))

import run_live2_real  # noqa: F401,E402
import arms as A  # noqa: E402
import arms_v6ablate as AB  # noqa: E402
import arms_v6loo as LOO  # noqa: E402

CAND = "covex-v6-fair-final-cand-tl"


def _diff(a, b):
    sa, sb = AB.read_switches(a), AB.read_switches(b)
    return {k: (sb[k], sa[k]) for k in sa if sa[k] != sb[k]}


class Registry(unittest.TestCase):
    def test_names_registered_and_accepted_by_make_arm(self):
        for n in (LOO.NOADM, LOO.NOPLANTL):
            self.assertIn(n, A.ARMS)
            self.assertEqual(A.make_arm(n).name, n)

    def test_no_pre_existing_name_shadowed(self):
        self.assertEqual(set(LOO.LOO_ARMS), {LOO.NOADM, LOO.NOPLANTL})
        self.assertIn(CAND, A.ARMS)
        self.assertIn("covex-v6-fair-final-noplan", A.ARMS)
        self.assertNotIn("covex-v6-fair-final-loo-noplan", A.ARMS)


class Switches(unittest.TestCase):
    def test_cand_tl_unchanged(self):
        c = A.make_arm(CAND)
        got = AB.read_switches(c)
        self.assertEqual({k: got[k] for k in AB.SWITCHES}, AB.EXPECT["candtl"])

    def test_noadm_differs_from_cand_tl_only_in_la_arrival(self):
        self.assertEqual(_diff(A.make_arm(LOO.NOADM), A.make_arm(CAND)), {"la_arrival": (True, False)})

    def test_noplantl_differs_from_cand_tl_only_in_plan_state(self):
        d = _diff(A.make_arm(LOO.NOPLANTL), A.make_arm(CAND))
        self.assertEqual(d, {"plan_state": (True, False)})

    def test_noplantl_keeps_P_0b_B_and_the_declared_guard(self):
        s = AB.read_switches(A.make_arm(LOO.NOPLANTL))
        for k in ("predictive_belief", "engine_resync", "pb_wire_tokens", "pb_host_engine_model",
                  "book_belief", "la_arrival", "pb_touch_guard", "offload_controls",
                  "touch_requests", "state_priced_costs", "belief_apply"):
            self.assertIs(s[k], True, k)
        self.assertIs(s["plan_state"], False)

    def test_noadm_keeps_P_0b_planner_guard(self):
        s = AB.read_switches(A.make_arm(LOO.NOADM))
        for k in ("predictive_belief", "engine_resync", "pb_wire_tokens", "pb_host_engine_model",
                  "book_belief", "pb_touch_guard", "plan_state"):
            self.assertIs(s[k], True, k)
        self.assertIs(s["la_arrival"], False)

    def test_caller_cannot_rebuild_a_removed_component(self):
        with self.assertRaises(AB.AblationSwitchError):
            A.make_arm(LOO.NOADM, la_arrival=True)
        with self.assertRaises(AB.AblationSwitchError):
            A.make_arm(LOO.NOPLANTL, plan_state=True)
        with self.assertRaises(AB.AblationSwitchError):
            A.make_arm(LOO.NOPLANTL, pb_touch_guard=False)

    def test_verify_raises_on_a_mismatch(self):
        with self.assertRaises(LOO.LooSwitchError):
            LOO._verify(A.make_arm(CAND), "noadm")
        with self.assertRaises(LOO.LooSwitchError):
            LOO._verify(A.make_arm(CAND), "noplantl")


class PublishedZeros(unittest.TestCase):
    def test_noadm_zeros_on_the_base_hybrid_stats(self):
        a = A.make_arm(LOO.NOADM)
        st = a._rules._base.stats
        for k in LOO.NOADM_SEED_HYBRID:
            self.assertIn(k, st)
            self.assertEqual(st[k], 0)
            self.assertIs(type(st[k]), int)

    def test_noplantl_zeros_on_arm_stats(self):
        a = A.make_arm(LOO.NOPLANTL)
        for k in LOO.NOPLANTL_SEED_ARM:
            self.assertEqual(a.stats.get(k, "absent"), 0, k)

    def test_cand_tl_is_not_seeded(self):
        c = A.make_arm(CAND)
        self.assertNotIn("la_arrival_evals", c._rules._base.stats)
        self.assertNotIn("state_decisions", c.stats)

    def test_seed_refuses_to_overwrite_a_real_count(self):
        with self.assertRaises(AB.AblationSwitchError):
            AB._seed({"state_decisions": 5}, ("state_decisions",), "x")


class Label(unittest.TestCase):
    def test_describe_says_what_was_removed(self):
        d = A.make_arm(LOO.NOPLANTL).live2_describe()
        self.assertEqual(d["arm"], LOO.NOPLANTL)
        self.assertIn("planner and tl", d["loo"]["removed"])
        self.assertEqual(d["loo"]["reference"], CAND)
        self.assertIn("la_arrival", A.make_arm(LOO.NOADM).live2_describe()["loo"]["removed"])
        self.assertNotIn("loo", A.make_arm(CAND).live2_describe())


if __name__ == "__main__":
    unittest.main()
