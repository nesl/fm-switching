#!/usr/bin/env python3
"""D345 SS FORMAT B: switch validation, letter-mode body unchanged, B bodies equal the profile runner's harness-wrap B bodies.
CPU only. No em dashes."""
import importlib.util
import json
import os
import sys
import types
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE2 = HERE.parent
ROOT = LIVE2.parents[2]
for _p in (str(LIVE2), str(LIVE2 / "fleet"), str(ROOT / "experiments/orchestration/live"),
           str(ROOT / "experiments/orchestration/baselines"), str(ROOT / "experiments/lib")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bodies as B                                                         # noqa: E402
import ss_format as SSF                                                    # noqa: E402


def _profile():
    spec = importlib.util.spec_from_file_location("ss2_prompt_profile", ROOT / "experiments/fidelity/ss2_prompt_profile.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class SwitchValidation(unittest.TestCase):
    def test_resolve(self):
        self.assertEqual(SSF.resolve(""), "letter")
        self.assertEqual(SSF.resolve("letter"), "letter")
        self.assertEqual(SSF.resolve("B"), "B")
        for bad in ("b", "C", "A", "Letter", "1", "true"):
            with self.assertRaises(ValueError):
                SSF.resolve(bad)

    def test_env(self):
        old = os.environ.get(SSF.ENV)
        try:
            os.environ[SSF.ENV] = "B"
            self.assertEqual(SSF.resolve(), "B")
            os.environ[SSF.ENV] = "nope"
            with self.assertRaises(ValueError):
                SSF.resolve()
            del os.environ[SSF.ENV]
            self.assertEqual(SSF.resolve(), "letter")
        finally:
            if old is not None:
                os.environ[SSF.ENV] = old
            else:
                os.environ.pop(SSF.ENV, None)


class Bodies(unittest.TestCase):
    def _body(self, qid, question, ss_b):
        return B.build_body(kind="recall", device_id="asst-x", session_id="asst-x|ss0", run_tag="t", salt="s",
                            header="D2 history", frames=[dict(frame_ref=qid + "|img", path=None)],
                            question=question, options=(), max_tokens=512, est_tokens=100,
                            **({} if ss_b is None else dict(ss_b=ss_b)))

    def test_letter_unchanged(self):
        a = self._body("q", "What colour?", None)
        b = B.build_body(kind="recall", device_id="asst-x", session_id="asst-x|ss0", run_tag="t", salt="s",
                         header="D2 history", frames=[dict(frame_ref="q|img", path=None)], question="What colour?",
                         options=(), max_tokens=512, est_tokens=100)
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))
        self.assertEqual(a["max_tokens"], 512)
        self.assertEqual(a["seed"], 42)
        self.assertIn("Reply with only the letter", a["messages"][0]["content"][-1]["text"])

    def test_b_vs_profile_runner(self):
        P = _profile()
        K, BD, CK, S2, header = P.setup_imports(ROOT)
        rows = P.load_questions(ROOT, K)
        a = types.SimpleNamespace(served_model=None, model="cloud")
        n = 0
        for sub in P.SUBSETS:
            for r in [x for x in rows if x["_subset"] == sub][:5]:
                pb, ptext, pmt, pseed = P.build_request("B", "harness", r, a, K, BD, CK, header, "ssprof-DRY", None, None, dry=True)
                spec = SSF.spec_for(r["qid"])
                ours = BD.strip_internal(self._body(r["qid"], r["_harness_question"], spec), strip_hints=True)
                self.assertEqual(P.content_digest(pb), P.content_digest(ours), r["qid"])
                self.assertEqual(ours["messages"][0]["content"][-1]["text"], ptext)
                self.assertEqual((ours["max_tokens"], ours["seed"], ours["temperature"], ours["stream"]), (pmt, pseed, 0.0, True))
                self.assertEqual(sorted(ours), sorted(pb))
                self.assertNotIn("Reply with only the letter", ptext)
                n += 1
        self.assertEqual(n, 15)

    def test_caps_all_rows(self):
        t = SSF.table()
        self.assertEqual(len(t), 1042)
        for q, s in t.items():
            self.assertEqual(s["max_tokens"], 24 if s["subset"] == "refspatial" else 16)
            self.assertEqual(s["seed"], 0)

    def test_unknown_qid_raises(self):
        with self.assertRaises(KeyError):
            SSF.spec_for("nope/0")


class WireDump(unittest.TestCase):
    """The backend's wire dump + finish_reason capture, and ss_format_wire_diff.py on it (mock transport, synthetic staged images)."""

    def test_dump_and_diff(self):
        import tempfile
        import httpx
        import asyncbackend as AB
        from backend import Live2Submission
        sse = (b'data: {"choices":[{"index":0,"delta":{"content":"(412, 77)"},"finish_reason":null}]}\n\n'
               b'data: {"choices":[{"index":0,"delta":{"content":""},"finish_reason":"stop"}],'
               b'"usage":{"prompt_tokens":5,"completion_tokens":6,"total_tokens":11}}\n\ndata: [DONE]\n\n')
        sent = []

        def h(request):
            sent.append(json.loads(request.content))
            return httpx.Response(200, content=sse, headers={"Content-Type": "text/event-stream"})

        class Shim:
            Limits, Timeout = httpx.Limits, httpx.Timeout

            def AsyncClient(self, **kw):
                return httpx.AsyncClient(transport=httpx.MockTransport(h), limits=kw["limits"], timeout=kw["timeout"])

        P = _profile()
        K, BD, CK, S2, header = P.setup_imports(ROOT)
        rows = P.load_questions(ROOT, K)
        tmp = Path(tempfile.mkdtemp())
        fr, dump = tmp / "frames", tmp / "dump.jsonl"
        picks = [r for sub in P.SUBSETS for r in [x for x in rows if x["_subset"] == sub][:3]]
        old = {k: os.environ.get(k) for k in ("LIVE2_SS_BODY_DUMP", "LIVE2_SS_TEXT_LOG")}
        os.environ["LIVE2_SS_BODY_DUMP"], os.environ["LIVE2_SS_TEXT_LOG"] = str(dump), "1"
        try:
            be = AB.AsyncLive2Backend("http://mock.invalid", http_client="perdevice")
            be._httpx = Shim()
            for i, r in enumerate(picks):
                f = fr / f"{r['qid']}|img"
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(b"\xff\xd8" + bytes([i]) * (50 + i) + b"\xff\xd9")
                dev = f"asst{i:03d}"
                body = B.build_body(kind="recall", device_id=dev, session_id=dev + "|ss0", run_tag="t", salt="s",
                                    header="D2 history", frames=[dict(frame_ref=r["qid"] + "|img", path=f)],
                                    question=r["_harness_question"], options=(), max_tokens=512, est_tokens=100,
                                    ss_b=SSF.spec_for(r["qid"]))
                sub = Live2Submission(request_id=f"r{i}", decision_id="d", kind="recall", device_id=dev, session_id=dev + "|ss0",
                                      opportunity_id=f"o{i}", body=body, est_tokens=100, sent_s=0.0, cache_salt="s")
                res = be.submit_live2(sub).result(20)
                self.assertEqual(res["finish_reason"], "stop")
                self.assertEqual(res["text"], "(412, 77)")
            be.close()
        finally:
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        self.assertEqual(len(dump.read_text().splitlines()), 9)
        self.assertEqual(len(sent), 9)
        self.assertTrue(all("fm_kind" not in w and "_live2" not in w for w in sent))
        import ss_format_wire_diff as WD
        argv = sys.argv
        sys.argv = ["x", "--repo", str(ROOT), "--dump", str(dump), "--frames-root", str(fr), "--per-subset", "3"]
        try:
            self.assertEqual(WD.main(), 0)
            ls = dump.read_text().splitlines()
            r0 = json.loads(ls[0])
            r0["body"]["max_tokens"] = 512                       # negative control: a letter-format cap must be refused
            dump.write_text("\n".join([json.dumps(r0)] + ls[1:]) + "\n")
            self.assertEqual(WD.main(), 1)
        finally:
            sys.argv = argv

    def test_dump_off_by_default_and_no_finish_reason(self):
        import httpx
        import asyncbackend as AB
        from backend import Live2Submission
        os.environ.pop("LIVE2_SS_BODY_DUMP", None)
        os.environ.pop("LIVE2_SS_TEXT_LOG", None)
        sse = b'data: {"choices":[{"delta":{"content":"B"},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n'

        class Shim:
            Limits, Timeout = httpx.Limits, httpx.Timeout

            def AsyncClient(self, **kw):
                return httpx.AsyncClient(transport=httpx.MockTransport(lambda rq: httpx.Response(200, content=sse)),
                                         limits=kw["limits"], timeout=kw["timeout"])
        be = AB.AsyncLive2Backend("http://mock.invalid", http_client="perdevice")
        be._httpx = Shim()
        sub = Live2Submission(request_id="r0", decision_id="d", kind="recall", device_id="asst000", session_id="s", opportunity_id="o",
                              body={"messages": [{"role": "user", "content": [{"type": "text", "text": "q"}]}], "max_tokens": 1},
                              est_tokens=5, sent_s=0.0, cache_salt="s")
        res = be.submit_live2(sub).result(20)
        be.close()
        self.assertNotIn("finish_reason", res)


class HeldOutGuard(unittest.TestCase):
    def test_guard(self):
        ok = {"FM_SS_FORMAT": "B", "LIVE2_SS_TEXT_LOG": "1", "FAIR_TABLE": "v2"}
        for seed in (1, 2, 3, 8):
            for env in ({}, {"FM_SS_FORMAT": "letter", "LIVE2_SS_TEXT_LOG": "1", "FAIR_TABLE": "v2"}, {"FM_SS_FORMAT": "B"},
                        {"FM_SS_FORMAT": "B", "LIVE2_SS_TEXT_LOG": "0", "FAIR_TABLE": "v2"}, {"LIVE2_SS_TEXT_LOG": "1"},
                        {"FM_SS_FORMAT": "B", "LIVE2_SS_TEXT_LOG": "1"}, {"FM_SS_FORMAT": "B", "LIVE2_SS_TEXT_LOG": "1", "FAIR_TABLE": "v1"}):
                with self.assertRaises(SystemExit):
                    SSF.heldout_guard(seed, env)
            self.assertTrue(SSF.heldout_guard(seed, ok))
        with self.assertRaises(SystemExit):
            SSF.heldout_guard(4, dict(FM_HELDOUT="1"))
        self.assertTrue(SSF.heldout_guard(4, dict(ok, FM_HELDOUT="1")))
        for seed in (0, 4, 5, 6, 7):
            self.assertFalse(SSF.heldout_guard(seed, {}))
            self.assertFalse(SSF.heldout_guard(seed, {"FM_SS_FORMAT": "letter"}))

    def test_run_queue_refuses(self):
        import subprocess
        import tempfile
        tmp = Path(tempfile.mkdtemp())
        cells = tmp / "CELLS"
        conf = tmp / "q.conf"
        conf.write_text("\n".join(["A_REPO=/tmp", "A_GPU_UUID=GPU-4f1d7e47-e769-a289-4860-e71c0d97267c", "A_PORT=8031", "A_CPUS=0",
                                   "A_RAW=/tmp/r", "A_LOGNAME=x.log", "A_HOLD=/tmp/h", "A_PILOT_OUT=o", "A_PILOT_WORK=/tmp/w",
                                   f"A_CELLS={cells}", ""]))
        script = ROOT / "experiments/orchestration/run_queue.sh"

        def run(seedline, env):
            cells.write_text(seedline + "\n")
            e = {"PATH": os.environ["PATH"], "QUEUES_CONF": str(conf), "DRY": "1", "HOME": str(tmp)}
            e.update(env)
            return subprocess.run(["bash", str(script), "A"], env=e, capture_output=True, text=True)
        for env in ({}, {"FM_SS_FORMAT": "letter", "LIVE2_SS_TEXT_LOG": "1", "FAIR_TABLE": "v2"}, {"FM_SS_FORMAT": "B"},
                    {"FM_SS_FORMAT": "B", "LIVE2_SS_TEXT_LOG": "0", "FAIR_TABLE": "v2"}, {"FM_SS_FORMAT": "B", "LIVE2_SS_TEXT_LOG": "1"},
                    {"FM_SS_FORMAT": "B", "LIVE2_SS_TEXT_LOG": "1", "FAIR_TABLE": "v1"}):
            r = run("mooncake 16 2 _L3_epg_rq30", env)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn("held-out seed", r.stderr)
        r = run("mooncake 16 2 _L3_epg_rq30", {"FM_SS_FORMAT": "B", "LIVE2_SS_TEXT_LOG": "1", "FAIR_TABLE": "v2"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ss_format B ss_text_log 1 fair_table v2", r.stdout)
        r = run("mooncake 16 4 _L3_epg_rq30", {})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ss_format letter", r.stdout)
        r = run("mooncake 16 4 _L3_epg_rq30", {"FM_SS_FORMAT": "nope"})
        self.assertEqual(r.returncode, 2)
        r = run("mooncake 16 4 _L3_epg_rq30", {"FAIR_TABLE": "v3"})
        self.assertEqual(r.returncode, 2)

    def test_provenance_records_fair_table(self):
        p = SSF.provenance()
        import link_sync as LS
        self.assertEqual(p["fair_table"], LS.FAIR_TABLE)
        self.assertEqual(p["fair_table_tag"], LS.FAIR_TABLE_TAG)
        self.assertEqual(len(p["fair_table_sha256"]), 64)


class DeviceConfidenceUnderB(unittest.TestCase):
    def _fresh(self, env):
        import device_confidence as DC
        old = {k: os.environ.get(k) for k in ("FM_SS_FORMAT", "FM_SS_CONF_B_PATH")}
        for k in old:
            os.environ.pop(k, None)
        os.environ.update(env)
        DC._SS2 = None
        return DC, old

    def _restore(self, DC, old):
        for k, v in old.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v
        DC._SS2 = None

    def test_letter_reads_the_letter_table_and_never_raises(self):
        DC, old = self._fresh({})
        try:
            a = DC._load_ss2()
            DC._SS2 = None
            os.environ["FM_SS_FORMAT"] = "letter"
            os.environ["FM_SS_CONF_B_PATH"] = "/nonexistent/b.json"
            self.assertEqual(DC._load_ss2(), a)
        finally:
            self._restore(DC, old)

    def test_b_without_the_file_raises(self):
        DC, old = self._fresh({"FM_SS_FORMAT": "B"})
        ph = DC.SS2_B_PLACEHOLDER
        DC.SS2_B_PLACEHOLDER = Path("/nonexistent/ss2_device_confidence_B.json")
        try:
            with self.assertRaises(RuntimeError) as cm:
                DC._load_ss2()
            self.assertIn("FM_SS_CONF_B_PATH", str(cm.exception))
            DC._SS2 = None
            os.environ["FM_SS_CONF_B_PATH"] = "/nonexistent/b.json"
            with self.assertRaises(RuntimeError):
                DC._load_ss2()
        finally:
            DC.SS2_B_PLACEHOLDER = ph
            self._restore(DC, old)

    def test_b_reads_the_b_table(self):
        import tempfile
        f = Path(tempfile.mkdtemp()) / "b.json"
        f.write_text(json.dumps({"confidence": {"realworldqa/0001": 0.25, "x/2": 7}}))
        DC, old = self._fresh({"FM_SS_FORMAT": "B", "FM_SS_CONF_B_PATH": str(f)})
        try:
            self.assertEqual(DC._load_ss2(), {"realworldqa/0001": 0.25, "x/2": 1.0})
        finally:
            self._restore(DC, old)


class FloorsUnderB(unittest.TestCase):
    """D345: the per-type floors switch with the format; the robot floor never moves; B without its file raises; letter untouched."""

    def _fresh(self, env):
        import device_confidence as DC
        old = {k: os.environ.get(k) for k in ("FM_SS_FORMAT", "FM_SS_CONF_B_PATH")}
        oldp = DC.CALIBRATION_B
        for k in old:
            os.environ.pop(k, None)
        os.environ.update(env)
        DC._FLOORS = None
        DC._FLOORS_PATH = None
        return DC, old, oldp

    def _restore(self, DC, old, oldp):
        for k, v in old.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v
        DC.CALIBRATION_B = oldp
        DC._FLOORS = None
        DC._FLOORS_PATH = None

    def test_letter_reads_the_committed_file_even_if_b_file_is_absent(self):
        DC, old, oldp = self._fresh({})
        try:
            DC.CALIBRATION_B = Path("/nonexistent/cascade_thresholds_B.json")
            a = DC.fitted_floors()
            self.assertEqual(DC.floors_path(), DC.CALIBRATION)
            self.assertEqual(a, json.loads(DC.CALIBRATION.read_text())["confidence_floors"])
        finally:
            self._restore(DC, old, oldp)

    def test_b_without_the_floors_file_raises(self):
        DC, old, oldp = self._fresh({"FM_SS_FORMAT": "B"})
        try:
            DC.CALIBRATION_B = Path("/nonexistent/cascade_thresholds_B.json")
            with self.assertRaises(RuntimeError) as cm:
                DC.fitted_floors()
            self.assertIn("cascade_thresholds_B.json", str(cm.exception))
        finally:
            self._restore(DC, old, oldp)

    def test_b_reads_the_b_file_and_robot_floor_is_the_committed_one(self):
        import tempfile
        DC, old, oldp = self._fresh({"FM_SS_FORMAT": "B"})
        try:
            base = json.loads(DC.CALIBRATION.read_text())["confidence_floors"]
            f = Path(tempfile.mkdtemp()) / "b.json"
            f.write_text(json.dumps({"confidence_floors": dict(base, ss_point=0.5)}))
            DC.CALIBRATION_B = f
            got = DC.fitted_floors()
            self.assertEqual(got["ss_point"], 0.5)
            self.assertEqual(got["robot"], base["robot"])
            DC._FLOORS = None
            DC._FLOORS_PATH = None
            f.write_text(json.dumps({"confidence_floors": dict(base, robot=0.1)}))
            with self.assertRaises(RuntimeError):
                DC.fitted_floors()
        finally:
            self._restore(DC, old, oldp)


class DeviceTable(unittest.TestCase):
    def _ds(self):
        import data_sources as DS
        return DS

    def test_b_table_matches_profile_and_letter_unchanged(self):
        DS = self._ds()
        old = os.environ.get(SSF.ENV)
        try:
            os.environ.pop(SSF.ENV, None)
            DS._ORIN_B = None
            L = {q["qid"]: q for q in DS.ss2_questions("eval") + DS.ss2_questions("dev")}
            lat_l = DS.single_shot_total_s()
            self.assertEqual(len(L), 1042)
            os.environ[SSF.ENV] = "B"
            Bq = {q["qid"]: q for q in DS.ss2_questions("eval") + DS.ss2_questions("dev")}
            lat_b = DS.single_shot_total_s()
            self.assertEqual(set(Bq), set(L))
            self.assertEqual(set(lat_b), set(L))
            rows = {}
            for fn in ("ss2_prompt_profile_Bharness_qwen3vl4b_jetson_orin_perquestion.jsonl",
                       "ss2_prompt_profile_Aharness_qwen3vl4b_jetson_orin_perquestion.jsonl"):
                for ln in (DS.SS2_ORIN_B_DIR / fn).read_text().splitlines():
                    r = json.loads(ln)
                    rows[(fn[:len("ss2_prompt_profile_B")], r["qid"])] = r
            nref = nmcq = nff = 0
            for q, x in Bq.items():
                ds = "ss2_prompt_profile_B" if q.startswith("refspatial") else "ss2_prompt_profile_A"
                r = rows[(ds, q)]
                self.assertEqual(x["device_answer"], r["text"])
                self.assertEqual(x["device_score"], r["score"])
                self.assertAlmostEqual(lat_b[q], r["total_s"])
                self.assertEqual(x["device_model"], "qwen3vl4b")
                self.assertEqual(x["device_host"], "jetson_orin")
                self.assertEqual(x["prompt_tokens"], L[q]["prompt_tokens"])
                self.assertEqual((x["qid"], x["question"]), (L[q]["qid"], L[q]["question"]))
                key = "point_accuracy" if q.startswith("refspatial") else "exact_match"
                c = float(x["device_score"][key]) >= 0.5
                if q.startswith("refspatial"):
                    nref += c
                elif r["subset"] == "rwq_mcq":
                    nmcq += c
                else:
                    nff += c
            self.assertEqual((nref, nmcq, nff), (91, 315, 232))
            self.assertNotEqual(lat_b, lat_l)
            os.environ.pop(SSF.ENV)
            DS._SS2 = None
            L2 = {q["qid"]: q for q in DS.ss2_questions("eval") + DS.ss2_questions("dev")}
            self.assertEqual(json.dumps(L, sort_keys=True), json.dumps(L2, sort_keys=True))
            self.assertEqual(DS.single_shot_total_s(), lat_l)
        finally:
            if old is not None:
                os.environ[SSF.ENV] = old
            else:
                os.environ.pop(SSF.ENV, None)
            DS._SS2 = None

    def test_missing_row_raises(self):
        import shutil
        import tempfile
        DS = self._ds()
        tmp = Path(tempfile.mkdtemp())
        for f in DS.SS2_ORIN_B_DIR.iterdir():
            shutil.copy(f, tmp / f.name)
        fn = tmp / "ss2_prompt_profile_Aharness_qwen3vl4b_jetson_orin_perquestion.jsonl"
        ls = fn.read_text().splitlines()
        fn.write_text("\n".join(ls[:-1]) + "\n")
        old_dir, old_b = DS.SS2_ORIN_B_DIR, DS._ORIN_B
        try:
            DS.SS2_ORIN_B_DIR, DS._ORIN_B = tmp, None
            with self.assertRaises(DS.MissingInput):
                DS.ss2_orin_b_rows()
        finally:
            DS.SS2_ORIN_B_DIR, DS._ORIN_B = old_dir, old_b


if __name__ == "__main__":
    unittest.main()
