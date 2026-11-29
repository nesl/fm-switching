#!/usr/bin/env python3
"""P3 queue trace (proposal analysis, not a figure): cloud-server queue and per-type timing on the SAME window
for the seed-4 n16 cloud-first baseline (mooncake-v2-dedup) and COVEX (cand-tl actionfix reference).

OFFLINE, CPU only, read-only on the two cells. Per 10 s bin of the run clock:
  - inflight: requests submitted and not yet done at the bin midpoint (queue depth proxy: waiting plus running);
  - per request type (dash = dashcam monitor, robo = robot recall, asst = single-shot):
      submitted count, median and p90 of (t_first_token - t_submit) in seconds (queueing plus prefill, not separable
      in the log), median cached_fraction, and the late fraction from outcomes.jsonl.gz (within_L False).
Writes reports/figdata/d356/p3_queue_trace.json. Not a figure; the window is a proposal for the user to confirm.

usage: python3 -I p3_queue_trace.py [--lo 60 --hi 240]
"""
import argparse
import gzip
import json
import os
import statistics
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../.."))
RUNS = os.path.join(REPO, "results/orchestration/live2/frozen_test/runs")
CELLS = {
    "cloud-first (mooncake-v2-dedup)": "mooncake-v2-dedup_n16_s4_1200s_h27_3t_L3_epg_rq30",
    "COVEX (cand-tl actionfix)": "covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix",
}
OUT = os.path.join(REPO, "reports/figdata/d356/p3_queue_trace.json")


def jl(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as fh:
        for line in fh:
            yield json.loads(line)


def ffloat(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def trace(cell, lo, hi):
    d = os.path.join(RUNS, cell)
    reqs = list(jl(os.path.join(d, "request.jsonl.gz")))
    outs = list(jl(os.path.join(d, "outcomes.jsonl.gz")))
    bins = defaultdict(lambda: defaultdict(list))
    edges = list(range(int(lo), int(hi), 10))
    for r in reqs:
        ts, tf, td = ffloat(r.get("t_submit")), ffloat(r.get("t_first_token")), ffloat(r.get("t_done"))
        if ts is None or not (lo <= ts < hi):
            continue
        b = int((ts - lo) // 10)
        typ = str(r.get("device_id", ""))[:4]
        bins[b]["n_" + typ].append(1)
        if tf is not None:
            bins[b]["ttft_" + typ].append(tf - ts)
        if ffloat(r.get("cached_fraction")) is not None:
            bins[b]["cached"].append(ffloat(r["cached_fraction"]))
    out = []
    for b, lo_t in enumerate(edges):
        mid = lo_t + 5.0
        inflight = sum(1 for r in reqs if ffloat(r.get("t_submit")) is not None and ffloat(r["t_submit"]) <= mid
                       and (ffloat(r.get("t_done")) is None or ffloat(r["t_done"]) > mid))
        row = {"t0": lo_t, "inflight_mid": inflight}
        for typ in ("dash", "robo", "asst"):
            t = bins[b].get("ttft_" + typ, [])
            row[typ + "_n"] = len(bins[b].get("n_" + typ, []))
            if t:
                t_sorted = sorted(t)
                row[typ + "_ttft_med"] = round(statistics.median(t_sorted), 3)
                row[typ + "_ttft_p90"] = round(t_sorted[min(len(t_sorted) - 1, int(0.9 * len(t_sorted)))], 3)
        c = bins[b].get("cached", [])
        row["cached_frac_med"] = round(statistics.median(c), 3) if c else None
        out.append(row)
    late = defaultdict(lambda: [0, 0])
    for o in outs:
        t = ffloat(o.get("t_opportunity"))
        if t is None or not (lo <= t < hi):
            continue
        typ = str(o.get("device_id", ""))[:4]
        late[typ][0] += 1
        if str(o.get("within_L")) != "True":
            late[typ][1] += 1
    late_frac = {k: {"n": v[0], "late": v[1], "late_frac": round(v[1] / v[0], 3) if v[0] else None}
                 for k, v in late.items()}
    return {"cell": cell, "window": [lo, hi], "bins": out, "late_by_type": late_frac}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lo", type=float, default=60.0)
    ap.add_argument("--hi", type=float, default=240.0)
    a = ap.parse_args()
    res = {label: trace(cell, a.lo, a.hi) for label, cell in CELLS.items()}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"window": [a.lo, a.hi], "traces": res,
               "note": "queue depth = inflight requests at bin midpoint (request log); ttft = t_first_token - t_submit "
                       "(queueing plus prefill, not separable); late = outcomes within_L False"},
              open(OUT, "w"), indent=1)
    for label, t in res.items():
        print(label, "late", t["late_by_type"])
        for r in t["bins"][::3]:
            print("  ", r)


if __name__ == "__main__":
    main()
