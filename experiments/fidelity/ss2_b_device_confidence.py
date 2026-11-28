#!/usr/bin/env python3
"""Orin 4B answer confidence for SS format B (and RWQ as in A), on the staged JPEG bytes.

Modes (run from the repo root on the Orin, server = orin3_serve.sh, qwen3vl4b, port 8000):
  run      logprobs pass: ss2_prompt_profile.py with its send() swapped for one that adds
           logprobs=true, top_logprobs=20 and keeps the per-token records. Everything else
           (body, prompts, seed 0, temperature 0, one request at a time, frames-root) is the D345 pass.
  control  positive control: the OFFLINE wrap format A on 20 qids, compared with the committed
           ss2_device_confidence.json rows (proves the definition is the committed one).
  build    per-token records -> device-confidence table in the committed schema, using the
           COMMITTED functions of experiments/casestudy/ss2_device_confidence.py (imported).
  validate answer equality against the D345 frames-based pass (determinism check).
No em dashes.
"""
import argparse, importlib.util, json, math, statistics, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
D345 = REPO / "results/fidelity/ss2_prompt_profile_2026-11-28/orin_frames_by_ref"
OUTD = REPO / "results/fidelity/ss2_prompt_profile_2026-11-28/orin_frames_logprobs"
COMMITTED = REPO / "results/casestudy/study_ss2/ss2_device_confidence.json"
TABLE_B = REPO / "results/casestudy/study_ss2/ss2_device_confidence_B.json"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def send_lp(server, body, timeout=300.0):
    import requests
    body = dict(body, logprobs=True, top_logprobs=20)
    t0 = time.monotonic()
    ttft_line = ttft_content = None
    parts, lp, usage, finish = [], [], {}, None
    with requests.post(server.rstrip("/") + "/chat/completions", json=body, stream=True, timeout=timeout) as r:
        if r.status_code != 200:
            return dict(http_status=r.status_code, error=r.text[:300], total_s=time.monotonic() - t0)
        for line in r.iter_lines(decode_unicode=True):
            if not line or not line.strip():
                continue
            if ttft_line is None:
                ttft_line = time.monotonic() - t0
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            d = json.loads(payload)
            if isinstance(d.get("usage"), dict):
                usage = d["usage"]
            for ch in d.get("choices") or ():
                piece = (ch.get("delta") or {}).get("content") or ""
                if piece:
                    ttft_content = ttft_content or time.monotonic() - t0
                    parts.append(piece)
                c = (ch.get("logprobs") or {}).get("content")
                if c:
                    lp.extend(c)
                if ch.get("finish_reason"):
                    finish = ch["finish_reason"]
    return dict(http_status=200, text="".join(parts), ttft_line_s=ttft_line, ttft_s=ttft_content,
                total_s=time.monotonic() - t0, prompt_tokens=usage.get("prompt_tokens"),
                output_tokens=usage.get("completion_tokens"), finish_reason=finish, token_logprobs=lp)


def cmd_run(a):
    pp = _load("ss2pp", REPO / "experiments/fidelity/ss2_prompt_profile.py")
    pp.send = send_lp
    av = ["pp", "--repo", str(REPO), "--format", a.format, "--wrap", a.wrap, "--model", "device",
          "--server", a.server, "--frames-root", a.frames_root, "--data-root", a.data_root,
          "--subsets", *a.subsets, "--out", str(a.out)]
    if a.n:
        av += ["--n", str(a.n)]
    sys.argv = av
    pp.main()


def rows_for_build(pq_files):
    for p in pq_files:
        for ln in Path(p).read_text().splitlines():
            r = json.loads(ln)
            if r.get("http_status") != 200 or not r.get("token_logprobs"):
                continue
            sub = r["subset"]
            if sub == "refspatial" and r.get("format") != "B":
                continue
            yield dict(qid=r["qid"], dataset="refspatial" if sub == "refspatial" else "realworldqa",
                       token_logprobs=r["token_logprobs"], answer=r.get("text"),
                       score=dict(subset={"rwq_mcq": "mcq", "rwq_ff": "free_form"}.get(sub)))


def cmd_build(a):
    sdc = _load("sdc", REPO / "experiments/casestudy/ss2_device_confidence.py")
    tmp = Path(a.out_table).with_suffix(".runs.json")
    rows = list(rows_for_build(a.perquestion))
    tmp.write_text(json.dumps(dict(rows=rows)))
    sdc.OUT = Path(a.out_table)
    sys.argv = ["sdc", "--runs", str(tmp)]
    sdc.main()
    doc = json.loads(Path(a.out_table).read_text())
    doc["format"] = a.format_label
    doc["sources"] = [str(p) for p in a.perquestion]
    doc["label"] = ("StudySS2 device answer confidence under SS format %s, Orin qwen3vl4b, staged JPEG bytes "
                    "(harness wrap), committed rule per type" % a.format_label)
    Path(a.out_table).write_text(json.dumps(doc, indent=1))
    tmp.unlink()


def cmd_validate(a):
    out = {}
    for tag in a.tags:
        old = {}
        for ln in (D345 / f"ss2_prompt_profile_{tag}harness_qwen3vl4b_jetson_orin_perquestion.jsonl").read_text().splitlines():
            r = json.loads(ln)
            old[r["qid"]] = r.get("text")
        new = {}
        for ln in (OUTD / f"ss2_prompt_profile_{tag}harness_qwen3vl4b_jetson_orin_perquestion.jsonl").read_text().splitlines():
            r = json.loads(ln)
            if r.get("http_status") == 200:
                new[r["qid"]] = r.get("text")
        both = sorted(set(old) & set(new))
        diff = [q for q in both if old[q] != new[q]]
        out[tag] = dict(n_old=len(old), n_new=len(new), n_both=len(both), n_equal=len(both) - len(diff),
                        first_mismatches=[(q, old[q], new[q]) for q in diff[:5]])
        print(tag, out[tag])
    return out


def cmd_control(a):
    """Compare the offline-wrap format-A logprob pass with the committed confidences."""
    sdc = _load("sdc", REPO / "experiments/casestudy/ss2_device_confidence.py")
    lpfn, _ = sdc.committed_letter_probs()
    com = {r["qid"]: r for r in json.loads(COMMITTED.read_text())["rows"]}
    res, bad = [], 0
    for ln in Path(a.perquestion[0]).read_text().splitlines():
        r = json.loads(ln)
        if r.get("http_status") != 200:
            continue
        row = next(rows_for_build_one(r))
        q = row["qid"]
        sub = row["score"]["subset"]
        if sub == "mcq":
            pr = lpfn(row["token_logprobs"]); tok = pr["first_token"]; v = pr["mass"].get(str(tok).strip())
        else:
            v = sdc.geometric_mean_prob(row["token_logprobs"])
        c = com[q]["confidence"]
        res.append((q, c, v, abs(c - v)))
    mx = max(x[3] for x in res)
    n_ok = sum(x[3] <= a.tol for x in res)
    print(f"control: n={len(res)} within tol {a.tol}: {n_ok}  max abs diff {mx:.5f}  median {statistics.median(x[3] for x in res):.5f}")
    for x in sorted(res, key=lambda z: -z[3])[:5]:
        print("  worst", x)
    if n_ok != len(res):
        print("control: FAIL (%d of %d outside tol)" % (len(res) - n_ok, len(res)))
        raise SystemExit(2)


def rows_for_build_one(r):
    sub = r["subset"]
    yield dict(qid=r["qid"], token_logprobs=r.get("token_logprobs"),
               score=dict(subset={"rwq_mcq": "mcq", "rwq_ff": "free_form"}.get(sub)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run")
    r.add_argument("--format", required=True, choices=("A", "B"))
    r.add_argument("--wrap", default="harness", choices=("harness", "offline"))
    r.add_argument("--subsets", nargs="+", required=True)
    r.add_argument("--server", default="http://127.0.0.1:8000/v1")
    r.add_argument("--frames-root", default=str(Path("~/ss2_restaged").expanduser()))
    r.add_argument("--data-root", default="/dev/shm/ss2_data")
    r.add_argument("--out", default=str(OUTD))
    r.add_argument("--n", type=int, default=0)
    b = sp.add_parser("build")
    b.add_argument("--perquestion", nargs="+", required=True)
    b.add_argument("--out-table", default=str(TABLE_B))
    b.add_argument("--format-label", default="B")
    v = sp.add_parser("validate")
    v.add_argument("--tags", nargs="+", default=["A", "B"])
    c = sp.add_parser("control")
    c.add_argument("--perquestion", nargs="+", required=True)
    c.add_argument("--tol", type=float, default=0.02)
    a = ap.parse_args()
    {"run": cmd_run, "build": cmd_build, "validate": cmd_validate, "control": cmd_control}[a.cmd](a)
