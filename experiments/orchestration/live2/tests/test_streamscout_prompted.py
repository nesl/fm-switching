#!/usr/bin/env python3
"""D355: the StreamScout-style prompted stop rule. NOTHING HERE IS A MEASUREMENT.

Drives the REAL `Live2Coordinator` (dry) on hand-built robot and SS recalls.

  1  marker parse, including partial first tokens and a truncated final marker
  2  prompt line: on a robot RECENT recall of the new arm only; not on SS, not on the D2 re-ask,
     not on the nomarker control, not on any other arm
  3  forwarding suppression at the first token and at completion (no answer reaches the fleet)
  4  marker -> D2 re-ask (counters, second request, state, decision rows, one delivered answer)
  5  budget: the re-ask is charged the D2 price; a re-ask the budget refuses leaves the device answer
  6  deadline: marker after the deadline -> no re-ask; re-ask landing late -> committed late path
  7  scorer two-request join (outcome carries the re-ask id; last-row-wins would pick the other)
  8  negative control: nomarker arm, synthetic marker armed, zero escalations; positive control:
     the same cell with the marker arm escalates
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE2 = HERE.parent
ROOT = LIVE2.parents[2]
for _p in (str(LIVE2), str(LIVE2 / "fleet"), str(LIVE2 / "hybrid"), str(LIVE2 / "v5"),
           str(LIVE2 / "scorer"),
           str(ROOT / "experiments/orchestration/live"),
           str(ROOT / "experiments/orchestration/baselines"),
           str(ROOT / "experiments/lib")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import arms as A                                                        # noqa: E402
import cachekeys as CK                                                  # noqa: E402
import cstate as CS                                                     # noqa: E402
import streamscout_prompted as SSP                                      # noqa: E402
from coordinator import Live2Coordinator                                # noqa: E402
from interface import Action, RecallAction                              # noqa: E402
from test_live2_coord import GPU_KV, HOST_GIB, HOST_TOK                 # noqa: E402

ROBO, ASST = "robo000", "asst000"


class _Fx:
    def __init__(self, arm_name="streamscout-prompted", synth="1.0", dev=ROBO, tokens=8000,
                 deadline_s=60.0, t_ask=100.0):
        os.environ[SSP.SYNTH_ENV] = synth
        self.tmp = Path(tempfile.mkdtemp())
        arm = A.make_arm(arm_name)
        arm.live2_configure(gpu_kv_tokens=GPU_KV, host_tier_gib=HOST_GIB,
                            host_tier_tokens=HOST_TOK, targets=CS.TARGETS)
        self.co = Live2Coordinator(arm, None, [], gpu_kv_tokens=GPU_KV, host_tier_gib=HOST_GIB,
                                   host_tier_tokens=HOST_TOK, upload_mode="A", window_s=600.0,
                                   drain_s=5.0, seed=1, dry_run=True,
                                   run_tag=CK.run_tag(1, "d355"), frames_root=self.tmp)
        self.co._ingest(dict(kind="device_register", device_id=dev,
                             type="robot" if dev == ROBO else "assistance", uplink_mbps=13.6,
                             rtt_ms=50.0, start_t=0.0), 0.0)
        sid = "%s|s000" % dev
        self.co._ingest(dict(kind="session_start", session_id=sid, device_id=dev, t=t_ask - 1.0),
                        t_ask - 1.0)
        self.s = self.co.st.sessions[sid]
        self.s.est_tokens = int(tokens)
        self.s.frames = ["f%d" % i for i in range(20)]
        self.oid = "q000"
        self.co._ingest(dict(kind="recall_question", opportunity_id=self.oid, device_id=dev,
                             t_ask=t_ask, deadline_s=deadline_s, t_arrive=t_ask, session_id=sid,
                             question="Which?", options=["A. x", "B. y"], question_id="qid0",
                             category="recall"), t_ask)
        self.o = self.co.st.opps[self.oid]
        self.t = t_ask

    def release(self, rep="RECENT"):
        act = Action(recall=[RecallAction(self.oid, "CLOUD", representation=rep)])
        self.co.st.now = self.t
        self.co._enact(act, self.t, 0.0)

    def subs(self):
        return [sub for _f, sub in self.co.futures]

    def advance(self, t):
        self.co.st.now = t
        self.co._collect(t)

    @staticmethod
    def text(sub):
        return sub.body["messages"][0]["content"][-1]["text"]


class TestParse(unittest.TestCase):
    def test_marker_and_partial_first_tokens(self):
        f = SSP.marker_state
        for t in ("<need_more_context/>", "  <need_more_context/>\n", "<need_more_context/> sorry"):
            self.assertEqual(f(t, True), "marker", t)
            self.assertEqual(f(t, False), "marker", t)
        for t in ("", "  ", "<", "<need", "<need_more_", "<need_more_context/"):
            self.assertEqual(f(t, False), "prefix", repr(t))
        for t in ("", "<need", "<need_more_context/", "A", "B.", "The answer is C", "<think>", "<needle>"):
            self.assertEqual(f(t, True), "none", repr(t))
        for t in ("A", "B.", "<think>", "<needle>", "X <need_more_context/>"):
            self.assertEqual(f(t, False), "none", repr(t))

    def test_synth_switch_is_deterministic_and_default_off(self):
        self.assertFalse(SSP.synth_marker("opp1", 0.0))
        self.assertTrue(SSP.synth_marker("opp1", 1.0))
        self.assertEqual(SSP.synth_marker("opp7", 0.5), SSP.synth_marker("opp7", 0.5))
        n = sum(SSP.synth_marker("o%d" % i, 0.3) for i in range(2000))
        self.assertTrue(500 < n < 700, n)
        os.environ.pop(SSP.SYNTH_ENV, None)
        self.assertEqual(SSP.synth_rate(), 0.0)


class TestPromptLine(unittest.TestCase):
    def test_line_only_where_it_belongs(self):
        f = _Fx()
        f.release("RECENT")
        sub, = f.subs()
        self.assertIn(SSP.PROMPT_LINE, f.text(sub))
        self.assertTrue(sub.meta.get("ssp_marker"))
        self.assertTrue(f.text(sub).rstrip().endswith(SSP.PROMPT_LINE))
        g = _Fx(dev=ASST)
        g.release("RECENT")
        s2, = g.subs()
        self.assertNotIn(SSP.PROMPT_LINE, g.text(s2))
        self.assertFalse(s2.meta.get("ssp_marker"))
        h = _Fx(arm_name="streamscout-prompted-nomarker")
        h.release("RECENT")
        s3, = h.subs()
        self.assertNotIn(SSP.PROMPT_LINE, h.text(s3))
        k = _Fx(arm_name="always-cloud-fcfs")
        k.release("RECENT")
        s4, = k.subs()
        self.assertNotIn(SSP.PROMPT_LINE, k.text(s4))
        self.assertNotIn("ssp_marker", s4.meta)

    def test_a_d2_request_never_carries_the_line(self):
        f = _Fx()
        f.release("D2")
        sub, = f.subs()
        self.assertNotIn(SSP.PROMPT_LINE, f.text(sub))


class TestForwarding(unittest.TestCase):
    def _r(self, sub, text, total):
        return dict(request_id=sub.request_id, kind="recall", sent_s=sub.sent_s, ttft_s=0.2,
                    total_s=total, http_status=200, usage={}, text=text, chunks=[], sub=sub)

    def test_first_token_and_completion_suppression(self):
        f = _Fx(synth="0")
        f.release("RECENT")
        sub, = f.subs()
        for part in ("", "<", "<need", SSP.MARKER):
            self.assertIsNone(f.co.answer_on_first(self._r(sub, part, None)), repr(part))
        self.assertEqual(f.co.forwarded, {})
        self.assertIsNone(f.co.answer_on_completion(self._r(sub, SSP.MARKER, 0.4)))
        self.assertEqual(f.co.forwarded, {})
        ev = f.co.answer_on_first(self._r(sub, "B", None))
        self.assertIsNotNone(ev)
        self.assertEqual(ev["payload"]["cloud_letter"], "B")

    def test_a_first_token_prefix_that_is_not_a_marker_is_delivered_at_completion(self):
        f = _Fx(synth="0")
        f.release("RECENT")
        sub, = f.subs()
        self.assertIsNone(f.co.answer_on_first(self._r(sub, "<", None)))
        ev = f.co.answer_on_completion(self._r(sub, "<think> hmm. C", 0.4))
        self.assertIsNotNone(ev)
        self.assertEqual(ev["payload"]["cloud_letter"], "C")

    def test_other_arms_are_untouched(self):
        f = _Fx(arm_name="always-cloud-fcfs", synth="0")
        f.release("RECENT")
        sub, = f.subs()
        self.assertIsNotNone(f.co.answer_on_first(self._r(sub, "<", None)))


class TestReask(unittest.TestCase):
    def test_marker_triggers_one_d2_reask_and_one_delivered_answer(self):
        f = _Fx()
        f.release("RECENT")
        first, = f.subs()
        recent_tokens = first.est_tokens
        self.assertEqual(recent_tokens, CS.RECENT_WINDOW_TOKENS)
        f.advance(f.t + 30.0)
        c = f.co.counts
        self.assertEqual((c["streamscout_marker"], c["streamscout_reask"]), (1, 1))
        self.assertEqual(f.co.cloud_answers, [])
        self.assertFalse([a for a in f.co.answers if a["decision"] == "CLOUD"])
        second, = f.subs()
        self.assertNotEqual(second.request_id, first.request_id)
        self.assertEqual(second.est_tokens, 8000)
        self.assertNotIn(SSP.PROMPT_LINE, f.text(second))
        self.assertEqual(f.o.state, "in_flight")
        self.assertEqual(f.co._ssp_state[f.oid]["reask_request_id"], second.request_id)
        f.advance(f.t + 90.0)
        self.assertEqual(c["streamscout_reask_answered"], 1)
        self.assertEqual(len(f.co.cloud_answers), 1)
        ev = f.co.cloud_answers[0]
        self.assertEqual(ev["payload"]["request_id"], second.request_id)
        self.assertEqual(ev["payload"]["representation"], "D2")
        self.assertEqual(c["submitted_recall"], 2)

    def test_the_reask_cannot_loop(self):
        f = _Fx()
        f.release("RECENT")
        f.advance(f.t + 30.0)
        f.advance(f.t + 90.0)
        self.assertEqual(f.co.counts["streamscout_marker"], 1)
        self.assertEqual(f.co.counts["submitted_recall"], 2)

    def test_a_vacuous_reask_is_not_sent(self):
        f = _Fx(tokens=300)
        f.release("RECENT")
        f.advance(f.t + 30.0)
        self.assertEqual(f.co.counts["streamscout_marker_vacuous"], 1)
        self.assertEqual(f.co.counts["submitted_recall"], 1)
        self.assertEqual(f.o.state, "declined")
        self.assertEqual(f.co.cloud_answers, [])

    def test_negative_control_and_positive_control(self):
        pos = _Fx()
        pos.release("RECENT"); pos.advance(pos.t + 30.0); pos.advance(pos.t + 90.0)
        neg = _Fx(arm_name="streamscout-prompted-nomarker")
        neg.release("RECENT"); neg.advance(neg.t + 30.0)
        self.assertEqual(pos.co.counts["streamscout_reask"], 1)
        self.assertEqual(neg.co.counts["streamscout_marker"], 0)
        self.assertEqual(neg.co.counts["submitted_recall"], 1)
        self.assertEqual(len(neg.co.cloud_answers), 1)
        self.assertEqual(neg.co.cloud_answers[0]["payload"]["representation"], "RECENT")

    def test_off_by_default_keys_absent_for_other_arms(self):
        f = _Fx(arm_name="always-cloud-fcfs")
        f.release("RECENT"); f.advance(f.t + 30.0)
        self.assertFalse([k for k in f.co.counts if k.startswith("streamscout")])


class TestBudgetAndDeadline(unittest.TestCase):
    def test_reask_is_charged_the_d2_price(self):
        f = _Fx()
        f.release("RECENT")
        s0 = f.co.st.budget.spent_gpu_seconds
        n0 = f.co.budget_log["n_charges_by_path"]["recall"]
        f.advance(f.t + 30.0)
        s1 = f.co.st.budget.spent_gpu_seconds
        self.assertEqual(f.co.budget_log["n_charges_by_path"]["recall"], n0 + 1)
        import costs as C
        self.assertAlmostEqual(s1 - s0, C.recall_gpu_s(8000, f.s.residency_readiness()), places=6)

    def test_a_reask_the_budget_refuses_leaves_the_device_answer(self):
        f = _Fx()
        f.release("RECENT")
        f.co.st.budget.gpu_seconds = f.co.st.budget.spent_gpu_seconds + 1e-6
        f.advance(f.t + 30.0)
        c = f.co.counts
        self.assertEqual((c["streamscout_marker"], c["streamscout_reask"], c["streamscout_reask_refused"]),
                         (1, 0, 1))
        self.assertEqual(c["budget_refusal_recall"], 1)
        self.assertEqual(f.o.state, "declined")
        self.assertEqual(f.co.cloud_answers, [])
        last = [a for a in f.co.answers if a["opportunity_id"] == f.oid][-1]
        self.assertEqual((last["decision"], last["served_by"]), ("DEVICE-on-refusal", "device"))

    def test_marker_after_the_deadline_sends_nothing_more(self):
        f = _Fx(deadline_s=0.5)
        f.release("RECENT")
        f.advance(f.t + 30.0)
        self.assertEqual(f.co.counts["streamscout_marker_late"], 1)
        self.assertEqual(f.co.counts["submitted_recall"], 1)
        self.assertEqual(f.o.state, "late")
        self.assertEqual(f.co.cloud_answers, [])
        a = [a for a in f.co.answers if a["opportunity_id"] == f.oid][-1]
        self.assertEqual((a["decision"], a["served_by"], a["on_time"]), ("CLOUD-marker-late", "device", False))

    def test_a_reask_that_lands_late_takes_the_committed_late_path(self):
        probe = _Fx()
        probe.release("RECENT")
        s1 = probe.co._dry_service_s(probe.subs()[0])
        f = _Fx(deadline_s=s1 + 0.5)
        f.release("RECENT")
        f.advance(f.t + s1 + 0.01)
        self.assertEqual(f.co.counts["streamscout_reask"], 1)
        s2 = f.co._dry_service_s(f.subs()[-1])
        self.assertGreater(s2, 0.5)
        f.advance(f.t + 200.0)
        self.assertEqual(f.o.state, "late")
        a = [a for a in f.co.answers if a["opportunity_id"] == f.oid][-1]
        self.assertEqual((a["decision"], a["served_by"], a["on_time"]), ("CLOUD", "device", False))


class TestScorerJoin(unittest.TestCase):
    def _run_dir(self, with_file, order):
        import score as SCORE
        d = Path(tempfile.mkdtemp())
        tr, ru = d / "trace", d / "run"
        tr.mkdir(); ru.mkdir()
        (tr / "trace_meta.json").write_text(json.dumps(dict(mode="A")))
        (tr / "trace.jsonl").write_text("")
        (tr / "device_answers.jsonl").write_text("")
        (ru / "run_meta.json").write_text(json.dumps(dict(mode="A")))
        (ru / "outcomes.jsonl").write_text(json.dumps(dict(
            opportunity_id="o1", kind="recall", t_delivered=5.0, t_cloud_done=4.9,
            cloud_payload=dict(request_id="r2", cloud_letter="B"))) + "\n")
        rows = [dict(request_id="r1", opportunity_id="o1", t_done=3.0, http_status=200, prompt_tokens=10,
                     output_tokens=2, cache_path="cold"),
                dict(request_id="r2", opportunity_id="o1", t_done=6.0, http_status=200, prompt_tokens=90,
                     output_tokens=2, cache_path="warm")]
        if order == "first_last":
            rows = rows[::-1]
        (ru / "request.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        (ru / "decision.jsonl").write_text("")
        if with_file:
            (ru / SSP.LOG_FILE).write_text(json.dumps(dict(opportunity_id="o1", first_request_id="r1")) + "\n")
        return SCORE.load(tr, ru)

    def test_join_picks_the_reask_in_either_row_order(self):
        for order in ("first_first", "first_last"):
            lo = self._run_dir(True, order)
            self.assertAlmostEqual(lo.outcomes["o1"]["t_delivered"], 6.0 + 0.1, places=9)
            self.assertEqual(lo.ss_marker_rids, frozenset(["r1"]))

    def test_without_the_sidecar_nothing_changes(self):
        lo = self._run_dir(False, "first_first")
        self.assertAlmostEqual(lo.outcomes["o1"]["t_delivered"], 6.1, places=9)
        lo = self._run_dir(False, "first_last")
        self.assertAlmostEqual(lo.outcomes["o1"]["t_delivered"], 3.1, places=9)   # last row wins, as before
        self.assertEqual(lo.ss_marker_rids, frozenset())


if __name__ == "__main__":
    unittest.main()
