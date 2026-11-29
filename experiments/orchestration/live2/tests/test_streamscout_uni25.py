#!/usr/bin/env python3
"""D356 item 3: `streamscout-prompted-uni25`. NOTHING HERE IS A MEASUREMENT.

  1  subsample: counts, determinism, first and last kept, order, ~25 percent, agreement with the
     reference definition in research/d355_gap/reduced_history_check.py
  2  arm: the re-ask carries the 25 percent view and is charged for it; the first pass is the same as
     streamscout-prompted; the old arm still re-asks with the full D2 history; no loop
"""
import importlib.util
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from test_streamscout_prompted import _Fx, CS, SSP                      # noqa: E402,F401

REF = HERE.parents[3] / "research/d355_gap/reduced_history_check.py"


def _frames(sub):  # image parts in the body
    return [c for c in sub.body["messages"][0]["content"] if c.get("type") == "image_url"]


class TestSubsample(unittest.TestCase):
    def test_counts_determinism_ends_order(self):
        for n in (1, 2, 3, 4, 5, 7, 20, 41, 100, 237):
            a = SSP.uniform_indices(n)
            self.assertEqual(a, SSP.uniform_indices(n))
            self.assertEqual(len(a), max(1, min(n, int(n * 0.25 + 0.5))))
            self.assertEqual(a[-1], n - 1)
            if len(a) > 1:
                self.assertEqual(a[0], 0)
            self.assertEqual(a, sorted(set(a)))
        self.assertEqual(SSP.uniform_indices(0), [])
        self.assertEqual(len(SSP.uniform_indices(20)), 5)
        self.assertTrue(abs(len(SSP.uniform_indices(237)) / 237 - 0.25) < 0.01)

    def test_matches_reference_definition(self):
        if not REF.exists():
            self.skipTest("reference script not in this tree")
        spec = importlib.util.spec_from_file_location("rhc_ref", str(REF))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        for n in range(1, 300):
            self.assertEqual(SSP.uniform_indices(n), [int(t) for t in m.select_uniform(list(range(n)), 0.25)], n)


class TestArm(unittest.TestCase):
    def _run(self, name):
        f = _Fx(arm_name=name)
        f.release("RECENT")
        first, = f.subs()
        f.advance(f.t + 30.0)
        second, = f.subs()
        return f, first, second

    def test_reask_carries_the_25_percent_view(self):
        f, first, second = self._run("streamscout-prompted-uni25")
        self.assertIn(SSP.PROMPT_LINE, f.text(first))
        self.assertNotIn(SSP.PROMPT_LINE, f.text(second))
        self.assertEqual(len(_frames(second)), 5)
        self.assertEqual(second.est_tokens, 2000)
        c = f.co.counts
        self.assertEqual((c["streamscout_marker"], c["streamscout_reask"],
                          c["streamscout_reask_uni25_frames"], c["streamscout_reask_uni25_full_frames"]),
                         (1, 1, 5, 20))
        st = f.co._ssp_state[f.oid]
        self.assertEqual((st["reask_frames"], st["reask_full_frames"], st["reask_tokens"]), (5, 20, 2000))
        f.advance(f.t + 90.0)
        self.assertEqual(f.co.counts["streamscout_marker"], 1)
        self.assertEqual(f.co.counts["submitted_recall"], 2)
        self.assertEqual(f.co.cloud_answers[0]["payload"]["representation"], "D2")

    def test_the_reask_frames_are_the_selected_refs_in_order_with_the_last_kept(self):
        f, _first, second = self._run("streamscout-prompted-uni25")
        idx = SSP.uniform_indices(20)
        sel = [f.s.frames[i] for i in idx]
        self.assertEqual(second.body["_live2"]["frame_refs"], sel)
        self.assertEqual(sel[-1], f.s.frames[-1])

    def test_old_arm_still_reasks_with_the_full_history(self):
        f, first, second = self._run("streamscout-prompted")
        self.assertEqual(len(_frames(second)), 20)
        self.assertEqual(second.est_tokens, 8000)
        self.assertFalse([k for k in f.co.counts if "uni25" in k])
        self.assertNotIn("reask_frames", f.co._ssp_state[f.oid])

    def test_first_pass_identical_to_old_arm(self):
        _f1, a, _ = self._run("streamscout-prompted")
        _f2, b, _ = self._run("streamscout-prompted-uni25")
        self.assertEqual((a.est_tokens, len(_frames(a))), (b.est_tokens, len(_frames(b))))
        self.assertEqual(_f1.text(a), _f2.text(b))

    def test_budget_charge_is_the_subsample_price(self):
        f = _Fx(arm_name="streamscout-prompted-uni25")
        f.release("RECENT")
        s0 = f.co.st.budget.spent_gpu_seconds
        f.advance(f.t + 30.0)
        import costs as C
        self.assertAlmostEqual(f.co.st.budget.spent_gpu_seconds - s0,
                               C.recall_gpu_s(2000, f.s.residency_readiness()), places=6)


if __name__ == "__main__":
    unittest.main()
