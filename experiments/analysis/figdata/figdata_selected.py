#!/usr/bin/env python3
"""Selected-figure data layer (2026-11-28): score every committed cell that the paper's selected figures need,
with the committed per-cell scorer (figdata.cell_core -> canon.py, pipeline 298d8315). Writes ONE new table,
reports/figdata/selected/cells.csv, plus its schema. Committed tables (reports/figdata/F*.csv) are NOT rewritten.

OFFLINE, CPU only, read-only on every cell. Seeds 4-7 only (seeds 0-3 and HOLDOUT are never read as evaluation;
seed 0 cells are excluded). Device-only rows are emitted from each scored cell's device_only block, as figdata does.

Every row: arm (raw run name family), display arm, n_devices, seed, cond (memory tag, deadline, reask, mix, network,
extras, parsed by figdata.parse_condition), tag, run_dir, run_commit, pipeline_sha, the cell_core metrics, status.
Status is the figdata status: 'valid' for a cell that passes _scorable, else 'provisional'. D346 flags are applied
later, at figure level, from reports/OLD_DATA_cells_D346.md.

usage: python3 -I figdata_selected.py
"""
import csv
import glob
import json
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figdata as FD  # noqa: E402  (committed producer: cell_core, parse_condition, run_commit, PIPELINE_SHA)

OUT_DIR = os.path.join(FD.ROOT, "reports/figdata/selected")
OUT = os.path.join(OUT_DIR, "cells.csv")
SEEDS = {4, 5, 6, 7}
NAME_RE = re.compile(r"^(?P<arm>.+?)_n(?P<n>\d+)_s(?P<seed>\d+)_1200s_h27_3t(?P<tag>.*?)$")

# Arms the selected figures use: COVEX candidate family (cand-tl and its diagnostic arms), the rung 3 stand-in and
# earlier rungs, and every baseline with cells on the committed grid.
ARMS = {
    "covex-v6-fair-final-cand-tl", "covex-v6-fair-final-cand-tl-sync", "covex-v6-fair-final-cand-tl-sync-eager",
    "covex-v6-fair-final-cand-tl-sync-cf", "covex-v6-fair-final-cand-tl-sync-cf-a", "covex-v6-fair-final",
    "covex-v6-fair-final-cand", "covex-v6-fair-final-la", "covex-v6-fair-final-la-er",
    "covex-v6-fair-final-la-er-pwire", "covex-v6-base", "covex-v6-rules", "covex-v6-state-uo-c5attr",
    "covex-v6-fair-c5attr", "covex-v6-fair-c5attr-rr",
    "edf", "llf", "b7-edf-feasibility", "always-cloud-fcfs", "simplestream", "querystream-proactive", "mooncake",
    "attentionstore-prefetch", "warm-all-lru", "hybrid-F-lhreq", "v5-rules", "lmcache", "streamscout", "eco-llm",
    "kvflow-prefetch", "confidence-cascade",
}
# Cells whose names are never used as evaluation: seed 0 and any REFUSED or stdout sidecar.
SKIP_SUBSTR = ("REFUSED", ".stdout", "HOLDOUT")


def cell_rows(path, arm_raw, n, seed, tag, rerun):
    info = {"path": path, "raw": arm_raw, "n": n, "seed": seed, "tag": tag, "rerun": rerun,
            "cond": FD.parse_condition(tag), "run_commit": FD.run_commit(path),
            "reldir": os.path.relpath(path, FD.ROOT)}
    out = []
    try:
        core = FD.cell_core(info)
    except Exception as exc:  # a cell that cannot be scored is reported, not dropped
        return [{"arm": arm_raw, "n_devices": n, "seed": seed, "tag": tag, "run_dir": info["reldir"],
                 "status": "unscorable", "note": f"{type(exc).__name__}: {exc}"[:200]}]
    base = {k: v for k, v in core.items() if not k.startswith("_")}
    cond = info["cond"]
    common = {"n_devices": n, "seed": seed, "tag": tag, "run_dir": info["reldir"], "rerun": rerun,
              "run_commit": info["run_commit"], "pipeline_sha": FD.PIPELINE_SHA,
              "cond_memory": cond.get("memory") if isinstance(cond, dict) else None,
              "status": "valid"}
    out.append(dict(common, arm=arm_raw, row_kind="system", **base))
    score = core.get("_score") or {}
    if score.get("device_only") is not None:
        dinfo = dict(info, device_only=True, raw="device-only")
        try:
            dcore = FD.cell_core(dinfo)
            dbase = {k: v for k, v in dcore.items() if not k.startswith("_")}
            out.append(dict(common, arm="device-only", row_kind="device", **dbase))
        except Exception as exc:
            out.append(dict(common, arm="device-only", row_kind="device", status="unscorable",
                            note=f"{type(exc).__name__}: {exc}"[:200]))
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    runs = FD.RUNS
    chosen = {}
    for d in sorted(glob.glob(os.path.join(runs, "*_1200s_h27_3t*"))):
        if not os.path.isdir(d) or not os.path.exists(os.path.join(d, "cell.json")):
            continue
        name = os.path.basename(d)
        if any(s in name for s in SKIP_SUBSTR):
            continue
        rerun = name.endswith("_rerun")
        base = name[:-6] if rerun else name
        m = NAME_RE.match(base)
        if not m or m.group("arm") not in ARMS:
            continue
        seed = int(m.group("seed"))
        if seed not in SEEDS:
            continue
        tag = m.group("tag")
        if not re.search(r"_epg_(rq30|ls\d+|rq\d+)", tag):
            continue
        key = (m.group("arm"), int(m.group("n")), seed, tag)
        if key not in chosen or (rerun and not chosen[key][1]):
            chosen[key] = (d, rerun)
    rows = []
    for (arm, n, seed, tag), (d, rerun) in sorted(chosen.items()):
        rows.extend(cell_rows(d, arm, n, seed, tag, rerun))
    keys = sorted({k for r in rows for k in r})
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    schema = {"table": "reports/figdata/selected/cells.csv", "date": date(2026, 11, 28).isoformat(),
              "pipeline_sha": FD.PIPELINE_SHA, "n_rows": len(rows), "n_cells": len(chosen),
              "seeds": sorted(SEEDS), "arms": sorted(ARMS),
              "note": "one row per (arm, cell) plus device-only rows from each cell's device block; committed "
                      "reports/figdata/F*.csv are not rewritten"}
    with open(os.path.join(OUT_DIR, "cells.schema.json"), "w") as fh:
        json.dump(schema, fh, indent=1)
    print(f"cells {len(chosen)} rows {len(rows)} -> {OUT}")


if __name__ == "__main__":
    main()
