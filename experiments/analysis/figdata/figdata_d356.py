#!/usr/bin/env python3
"""D356 figure data layer: score the CONTENDED-workload cells the paper uses (seeds 4 and 5, n16, format B,
per-action fix ON), with the committed per-cell scorer (figdata.cell_core -> canon.py).

OFFLINE, CPU only, read-only on every cell, no policy runs. Writes:
  reports/figdata/d356/cells.csv          one row per scored cell (system rows) plus device-only rows
  reports/figdata/d356/planned.csv        one row per planned cell with its status (ok | reused | missing | invalid | pending)

Plan: research/d356_lists/ALL_keys_untagged_seedmajor.txt (seeds 4 and 5 blocks; a queued key runs as
<arm>_n<n>_s<seed>_1200s_h27_3t<tag>_d356). Reuse: research/d356_lists/reused.txt (ON ORIGIN lines only;
the H100-only cand-tl _qp_actionfix reference is listed as missing until it is on origin).

Rules (never silently fall back):
  - a planned cell that is missing or not valid is reported in planned.csv and is NOT replaced by an old cell;
  - only seeds 4 and 5 are read; seeds 0-3 and HOLDOUT are never evaluation inputs;
  - the superseded letter-format cells, D346-flagged cells and INVALID cells are never read as D356 rows.

usage: python3 -I figdata_d356.py
"""
import csv
import json
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figdata as FD  # noqa: E402  committed scorer wrapper (cell_core, run_commit, PIPELINE_SHA)

OUT_DIR = os.path.join(FD.ROOT, "reports/figdata/d356")
PLAN = os.path.join(FD.ROOT, "research/d356_lists/ALL_keys_untagged_seedmajor.txt")
REUSED = os.path.join(FD.ROOT, "research/d356_lists/reused.txt")
SEEDS = (4, 5)
SUFFIX = "_d356"


def read_plan():
    """Planned keys for seeds 4 and 5: (arm, n, seed, tag). PENDING tags are kept as pending."""
    keys, seed = [], None
    for raw in open(PLAN):
        line = raw.split("#", 1)[0].strip()
        if raw.startswith("# ===== SEED"):
            seed = int(re.search(r"SEED (\d+)", raw).group(1))
            continue
        if not line or seed not in SEEDS:
            continue
        parts = line.split()
        if len(parts) < 4:
            continue
        arm, n, s, tag = parts[0], int(parts[1]), int(parts[2]), parts[3]
        if s != seed:
            continue
        keys.append((arm, n, s, tag, "PENDING" in tag))
    return keys


def read_reused():
    """Reused seed-4 cells that are ON ORIGIN (run dirs), plus the names listed as NOT ON ORIGIN."""
    on, off = [], []
    for raw in open(REUSED):
        if raw.startswith("ON ORIGIN"):
            path = raw.split()[2]
            on.append(os.path.join(FD.ROOT, path))
        elif raw.startswith("NOT ON ORIGIN"):
            off.append(raw.strip())
    return on, off


def cell_status(path):
    """ok when cell.json exists, run_valid is true, err is empty and digests match; else the reason."""
    cj = os.path.join(path, "cell.json")
    if not os.path.exists(cj):
        return "missing", "no cell.json"
    try:
        c = json.load(open(cj))
    except Exception as exc:  # unreadable cell is reported, never used
        return "invalid", f"cell.json unreadable: {exc}"
    if not c.get("run_valid") or c.get("err") not in (None, ""):
        return "invalid", f"run_valid={c.get('run_valid')} err={c.get('err')}"
    if c.get("digests_equal") is False:
        return "invalid", "digests_equal False"
    return "ok", ""


def score(path, arm, n, seed, tag, source):
    info = {"path": path, "raw": arm, "n": n, "seed": seed, "tag": tag, "rerun": False,
            "cond": FD.parse_condition(tag), "run_commit": FD.run_commit(path),
            "reldir": os.path.relpath(path, FD.ROOT)}
    core = FD.cell_core(info)
    base = {k: v for k, v in core.items() if not k.startswith("_")}
    meta = dict(arm=arm, n_devices=n, seed=seed, tag=tag, source=source, format="B", fix="on",
                run_dir=info["reldir"], run_commit=info["run_commit"], pipeline_sha=FD.PIPELINE_SHA,
                status="ok")
    rows = [dict(meta, row_kind="system", **base)]
    score_blk = (core.get("_score") or {})
    if score_blk.get("device_only") is not None:
        dcore = FD.cell_core(dict(info, device_only=True, raw="device-only"))
        rows.append(dict(meta, arm="device-only", row_kind="device",
                         **{k: v for k, v in dcore.items() if not k.startswith("_")}))
    return rows


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    planned, rows = [], []
    for arm, n, seed, tag, pending in read_plan():
        name = f"{arm}_n{n}_s{seed}_1200s_h27_3t{tag}{SUFFIX}"
        path = os.path.join(FD.RUNS, name)
        if pending:
            st, why = "pending", "evidence token not yet assigned"
        elif not os.path.isdir(path):
            st, why = "missing", "not on origin yet"
        else:
            st, why = cell_status(path)
        planned.append(dict(arm=arm, n_devices=n, seed=seed, tag=tag, cell=name, status=st, note=why))
        if st == "ok":
            rows.extend(score(path, arm, n, seed, tag, "d356"))
    on, off = read_reused()
    for path in on:
        name = os.path.basename(path)
        m = re.match(r"^(?P<arm>.+?)_n(?P<n>\d+)_s(?P<seed>\d+)_1200s_h27_3t(?P<tag>.*)$", name)
        if not m:
            continue
        st, why = cell_status(path)
        planned.append(dict(arm=m.group("arm"), n_devices=int(m.group("n")), seed=int(m.group("seed")),
                            tag=m.group("tag"), cell=name, status=("reused" if st == "ok" else st),
                            note=why or "reused from the seed-4 format-B fix-ON set"))
        if st == "ok":
            rows.extend(score(path, m.group("arm"), int(m.group("n")), int(m.group("seed")),
                              m.group("tag"), "reused"))
    for line in off:
        planned.append(dict(arm="covex-v6-fair-final-cand-tl", n_devices=16, seed=4, tag="_L3_epg_rq30_qp_actionfix",
                            cell="covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix",
                            status="missing", note="H100-only reference (research/d356_lists/reused.txt): not on origin"))
    with open(os.path.join(OUT_DIR, "planned.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(planned[0].keys()))
        w.writeheader()
        w.writerows(planned)
    keys = sorted({k for r in rows for k in r}) if rows else ["arm"]
    with open(os.path.join(OUT_DIR, "cells.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    counts = {}
    for p in planned:
        counts[p["status"]] = counts.get(p["status"], 0) + 1
    schema = {"table": "reports/figdata/d356/cells.csv", "date": date.today().isoformat(),
              "pipeline_sha": FD.PIPELINE_SHA, "n_rows": len(rows), "planned_status_counts": counts,
              "seeds": list(SEEDS), "format": "B", "fix": "on", "suffix": SUFFIX}
    json.dump(schema, open(os.path.join(OUT_DIR, "cells.schema.json"), "w"), indent=1)
    print(json.dumps(counts), "rows", len(rows))


if __name__ == "__main__":
    main()
