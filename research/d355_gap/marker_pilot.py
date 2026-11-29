#!/usr/bin/env python3
"""[v2: --endpoint mode, no study_x_vllm.Server / session_check / gpu3_pids; server is started by hand] D355 prompt-only PILOT for the StreamScout-style prompted stop rule. NOT RUN; needs the H100.

Question it answers BEFORE any harness cell is spent: does the real Qwen3-VL-32B-Instruct ever emit
`<need_more_context/>` when shown the RECENT window with the added prompt line, how often, on which
questions, and is the escalation worth its second request?

  pass A  every sampled committed robot question (StudyR1 / S-EMBER manifest, the E7 / D87 set) as
          RECENT, committed prompt + one added line (`streamscout_prompted.PROMPT_LINE`), greedy,
          max_tokens 512 (the harness's RECALL_GEN). Records the FIRST streamed piece, the final
          text, `marker_state`, the parsed letter, correctness.
  pass B  only the questions whose pass-A answer was the marker: the committed RICH prompt (no
          marker line), the harness's D2 stand-in (whole history), greedy.
  report  marker rate (with Wilson 95 percent CI) overall and per question category; first-piece
          histogram (how partial the first token is: this is what the live suppression has to
          survive); accuracy of pass A on the non-escalated; accuracy of pass B on the escalated;
          composite = non-escalated RECENT + escalated RICH; against the COMMITTED answer-only
          RECENT (K3) and RICH (K1) per-question results when
          results/sember/study_r1/study_r1_requests_h100nvl.jsonl is present; escalation
          precision = share of escalated questions the committed RECENT answer got wrong.
          Verdict line: marker_rate 0 -> "the prompted stop rule never fires: the 12 + 2 cells
          would measure answer-only RECENT" and the cells should not be spent.

HOW TO RUN (DO NOT RUN unattended): a standalone server pass on the H100, so the cron watchdog that
restarts queue A / the vLLM server must be PAUSED first (touch the STOP file the watchdog reads, as
done at the v2 boundary), the GPU must be free (GPU 3 preferred, research/HOST_H100.md), and the
frozen-grid queue must not be mid-cell. Estimated 0.5 H100 GPU-h at --limit 300 (one RECENT pass at
concurrency 8 plus a RICH pass on the escalated subset; the committed K3 pass took far less than K1).

  python marker_pilot.py --repo /path/to/FM-switching --model 32BI --limit 300 --seed 0
  python marker_pilot.py --selftest        (CPU, no server: accounting and parse checks only)
"""
import argparse
import gzip
import os
import urllib.request
import asyncio
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


def _wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def summarise(rowsA, rowsB, committed_k3=None, committed_k1=None):
    """Pure function over the two passes; the self-test drives it with synthetic rows."""
    n = len(rowsA)
    esc = [r for r in rowsA if r["marker_state"] == "marker"]
    non = [r for r in rowsA if r["marker_state"] != "marker"]
    bmap = {r["question_id"]: r for r in rowsB}
    acc = lambda rs: (round(sum(1 for r in rs if r["correct"]) / len(rs), 4) if rs else None)
    out = dict(n=n, n_marker=len(esc), marker_rate=round(len(esc) / n, 4) if n else None,
               marker_rate_ci95=_wilson(len(esc), n),
               n_truncated_or_garbled_marker=sum(1 for r in rowsA if r["text"].lstrip().startswith("<")
                                                 and r["marker_state"] != "marker"),
               first_piece_hist=dict(Counter(r["first_piece"] for r in rowsA).most_common(15)),
               acc_recent_nonescalated=acc(non), n_nonescalated=len(non),
               acc_rich_on_escalated=acc(
                   [bmap[r["question_id"]] for r in esc if r["question_id"] in bmap]),
               n_escalated_with_pass_b=sum(1 for r in esc if r["question_id"] in bmap))
    comp = [r for r in non] + [bmap[r["question_id"]] for r in esc if r["question_id"] in bmap]
    out["composite_acc_over_answered"] = acc(comp)
    cat = defaultdict(lambda: [0, 0])
    for r in rowsA:
        cat[r["question_category"]][1] += 1
        cat[r["question_category"]][0] += r["marker_state"] == "marker"
    out["marker_rate_by_category"] = {k: dict(marker=v[0], n=v[1], rate=round(v[0] / v[1], 4))
                                      for k, v in sorted(cat.items())}
    if committed_k3 is not None:
        ids = [r["question_id"] for r in rowsA if r["question_id"] in committed_k3]
        out["committed_recent_acc_same_questions"] = (round(sum(committed_k3[q] for q in ids) / len(ids), 4)
                                                      if ids else None)
        e = [r["question_id"] for r in esc if r["question_id"] in committed_k3]
        out["escalation_precision_recent_wrong_share"] = (round(sum(1 - committed_k3[q] for q in e) / len(e), 4)
                                                          if e else None)
        out["base_rate_recent_wrong"] = (round(sum(1 - committed_k3[q] for q in ids) / len(ids), 4)
                                         if ids else None)
    if committed_k1 is not None:
        ids = [r["question_id"] for r in rowsA if r["question_id"] in committed_k1]
        out["committed_rich_acc_same_questions"] = (round(sum(committed_k1[q] for q in ids) / len(ids), 4)
                                                    if ids else None)
    out["verdict"] = ("marker_rate 0: the prompted stop rule never fires; the harness cells would measure "
                      "answer-only RECENT, do not spend them" if out["n_marker"] == 0 else
                      "marker fires: read marker_rate, escalation precision and the composite accuracy")
    return out


def _selftest():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    mk = lambda q, st, c, cat="a", fp="A", t=None: dict(question_id=q, marker_state=st, correct=c,
                                                         question_category=cat, first_piece=fp,
                                                         text=t if t is not None else fp)
    A = [mk("1", "none", True), mk("2", "none", False), mk("3", "marker", False, fp="<", t="<need_more_context/>"),
         mk("4", "marker", False, "b", "<need", "<need_more_context/>"), mk("5", "none", True, "b", "<", "<think> C")]
    B = [mk("3", "none", True), mk("4", "none", False)]
    s = summarise(A, B, {"1": 1, "2": 0, "3": 0, "4": 1, "5": 1}, {"1": 1, "2": 1, "3": 1, "4": 1, "5": 1})
    assert s["n_marker"] == 2 and s["marker_rate"] == 0.4, s
    assert s["acc_recent_nonescalated"] == round(2 / 3, 4) and s["acc_rich_on_escalated"] == 0.5, s
    assert s["n_truncated_or_garbled_marker"] == 1, s
    assert s["escalation_precision_recent_wrong_share"] == 0.5 and s["base_rate_recent_wrong"] == 0.4, s
    assert summarise(A[:2], [])["n_marker"] == 0 and "never fires" in summarise(A[:2], [])["verdict"]
    print("selftest ok")


async def _send(R, base, client, b, row, first_piece_out):
    t0 = time.time()
    chunks, usage, finish, err, first = [], None, None, None, None
    try:
        async with client.stream("POST", f"{base}/chat/completions", json=b) as r:
            if r.status_code != 200:
                err = f"HTTP {r.status_code}: {(await r.aread())[:400]!r}"
            else:
                async for line in r.aiter_lines():
                    if not line.startswith("data: ") or line == "data: [DONE]":
                        continue
                    j = json.loads(line[6:])
                    if j.get("usage"):
                        usage = j["usage"]
                    for ch in j.get("choices", []):
                        d = ch.get("delta") or {}
                        c = d.get("content")
                        if c:
                            if first is None:
                                first = c
                            chunks.append(c)
                        if ch.get("finish_reason"):
                            finish = ch["finish_reason"]
    except Exception as e:  # noqa: BLE001
        err = f"{type(e).__name__}: {e}"
    text = "".join(chunks)
    return text, first, usage, finish, err, round(time.time() - t0, 3)


async def _pass(R, base, SSP, rows, order, cons, with_line, conc):
    import httpx
    out = []
    sem = asyncio.Semaphore(conc)
    model, _, params = R.CELLS["K3" if cons == "RECENT" else "K1"]
    async with httpx.AsyncClient(timeout=None) as c:
        async def one(q):
            async with sem:
                row = dict(rows[(q, cons)])
                if with_line:
                    row["text"] = row["text"] + "\n" + SSP.PROMPT_LINE
                b, _, _ = await asyncio.to_thread(R.body, row, "pilot", model, params)
                text, first, usage, finish, err, lat = await _send(R, base, c, b, row, None)
                _, pred = R.score(text, False)
                st = SSP.marker_state(text, final=True)
                out.append(dict(question_id=q, construction=cons, question_category=row["question_category"],
                                text=text, first_piece=first, marker_state=st, pred=pred,
                                correct_letter=row["correct_letter"],
                                correct=bool(st != "marker" and pred == row["correct_letter"]),
                                prompt_tokens=usage and usage["prompt_tokens"],
                                completion_tokens=usage and usage["completion_tokens"],
                                finish_reason=finish, latency_s=lat, error=err, with_line=with_line))
        await asyncio.gather(*(one(q) for q in order))
    return out


def _committed(req_path, cell):
    if not req_path.exists():
        return None
    d = {}
    for r in map(json.loads, open(req_path)):
        if r.get("cell") == cell and r.get("mode") == "batched" and not r.get("error"):
            d[r["question_id"]] = 1 if r.get("correct") else 0
    return d or None


def _manifest(R):
    # same as study_r1_vllm.py manifest() (origin/main experiments/sember/study_r1_vllm.py:66-71); falls back to
    # the committed .gz in memory when the uncompressed file is absent (nothing is written to the repo)
    p = R.MANIFEST
    gz = p.with_name(p.name + ".gz")
    fh = open(p) if p.exists() else gzip.open(gz, "rt")
    rows = {}
    for r in map(json.loads, fh):
        rows[(r["question_id"], r["construction"])] = r
    order = sorted({(r["video_id"], r["question_id"]) for r in rows.values()})
    return rows, [q for _, q in order]


def _check_endpoint(base, model):
    with urllib.request.urlopen(f"{base}/models", timeout=20) as r:
        j = json.load(r)
    ids = [m["id"] for m in j.get("data", [])]
    if ids != [model]:
        raise SystemExit(f"REFUSING: endpoint {base} serves {ids}, expected exactly ['{model}']")
    return dict(endpoint=base, served_models=ids, started_by="hand (--endpoint mode; no Server class)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo")
    ap.add_argument("--model", default="32BI", choices=["32BI"])
    ap.add_argument("--limit", type=int, default=300)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--conc", type=int, default=8)
    ap.add_argument("--out", default="results/orchestration/streamscout_marker_pilot")
    ap.add_argument("--endpoint", default="http://127.0.0.1:8031/v1")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    repo = Path(a.repo).resolve()
    sys.path[:0] = [str(repo / "experiments/sember"), str(repo / "experiments/cost"),
                    str(repo / "experiments/lib"), str(repo / "experiments/orchestration/live2")]
    os.chdir(repo)
    import study_r1_vllm as R
    import streamscout_prompted as SSP
    rows, order = _manifest(R)
    order = sorted(order)
    random.Random(a.seed).shuffle(order)
    order = order[:a.limit]
    out_dir = repo / a.out
    out_dir.mkdir(parents=True, exist_ok=True)
    base = a.endpoint.rstrip("/")
    info = _check_endpoint(base, a.model)
    t0 = time.time()
    rowsA = asyncio.run(_pass(R, base, SSP, rows, order, "RECENT", True, a.conc))
    esc = [r["question_id"] for r in rowsA if r["marker_state"] == "marker"]
    rowsB = asyncio.run(_pass(R, base, SSP, rows, esc, "RICH", False, a.conc)) if esc else []
    wall = time.time() - t0
    req = repo / "results/sember/study_r1/study_r1_requests_h100nvl.jsonl"
    summ = summarise(rowsA, rowsB, _committed(req, "K3"), _committed(req, "K1"))
    summ.update(wall_s=round(wall, 1), n_requests=len(rowsA) + len(rowsB), seed=a.seed, limit=a.limit,
                server=info, at=datetime.now().isoformat())
    (out_dir / "pilot_passA.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rowsA))
    (out_dir / "pilot_passB.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rowsB))
    from _provenance import stamp
    summ["_provenance"] = stamp(script="marker_pilot.py", model=a.model, device=R.X.DEV, n=len(rowsA), args=a)
    (out_dir / "pilot_summary.json").write_text(json.dumps(summ, indent=1, default=str))
    print(json.dumps({k: v for k, v in summ.items() if k not in ("server", "_provenance")}, indent=1, default=str))


if __name__ == "__main__":
    main()
