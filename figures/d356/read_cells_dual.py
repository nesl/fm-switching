#!/usr/bin/env python3
"""D356 cell reader over TWO roots: origin/main (committed runs) and origin/overnight-results (the H100's side branch,
read by git archive, extracted only for the D356 cells). Scores with the committed per-cell scorer (experiments/analysis/figdata,
unchanged) and writes its tables under figures/paper/selected/d356_data/ (no change under experiments/ or reports/).

Plan: research/d356_lists/ALL_keys_untagged_seedmajor.txt, seeds 4 and 5 (a queued key runs as
<arm>_n<n>_s<seed>_1200s_h27_3t<tag>_d356). Reuse: research/d356_lists/reused.txt (ON ORIGIN lines, read from main).
A planned cell is taken from main if present and valid, else from overnight-results if present and valid.
Missing, invalid and pending cells are listed in planned.csv; nothing is substituted by an older cell.

usage: python3 -I read_cells_dual.py
"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../.."))
FIG = os.path.join(REPO, "experiments/analysis/figdata")
sys.path.insert(0, FIG)
import figdata as FD  # noqa: E402  committed scorer, read-only

MAIN_RUNS = os.path.join(REPO, "results/orchestration/live2/frozen_test/runs")
RUNS_REL = "results/orchestration/live2/frozen_test/runs"
WT = os.path.expanduser("~/.cache/fm-overnight-cells")   # only the D356 cell dirs are extracted here (disk is nearly full)
BRANCH = "origin/overnight-results"
PLAN = os.path.join(REPO, "research/d356_lists/ALL_keys_untagged_seedmajor.txt")
REUSED = os.path.join(REPO, "research/d356_lists/reused.txt")
OUT = os.path.join(REPO, "figures/paper/selected/d356_data")
SEEDS = (4, 5)
SUFFIX = "_d356"


def git(*args, cwd=REPO):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def overnight_cells():
    """D356 cell dirs present on origin/overnight-results (names only; read from the branch, nothing checked out)."""
    out = git("ls-tree", "-d", "--name-only", BRANCH, RUNS_REL + "/")
    return {os.path.basename(p.rstrip("/")) for p in out.splitlines() if p.endswith("_d356")}


def extract_overnight(name):
    """Extract one cell dir from origin/overnight-results into WT (git archive; read-only on the branch)."""
    dest = os.path.join(WT, RUNS_REL)
    target = os.path.join(dest, name)
    if os.path.exists(os.path.join(target, "cell.json")):
        return target
    os.makedirs(dest, exist_ok=True)
    tar = subprocess.run(["git", "archive", BRANCH, f"{RUNS_REL}/{name}"], cwd=REPO, capture_output=True, check=True)
    subprocess.run(["tar", "-x", "-C", WT], input=tar.stdout, check=True)
    return target


def read_plan():
    keys, seed = [], None
    for raw in open(PLAN):
        if raw.startswith("# ===== SEED"):
            seed = int(re.search(r"SEED (\d+)", raw).group(1))
            continue
        line = raw.split("#", 1)[0].strip()
        if not line or seed not in SEEDS:
            continue
        parts = line.split()
        if len(parts) < 4:
            continue
        arm, n, s, tag = parts[0], int(parts[1]), int(parts[2]), parts[3]
        if s == seed:
            keys.append((arm, n, s, tag, "PENDING" in tag))
    return keys


def read_reused():
    paths = []
    for raw in open(REUSED):
        if raw.startswith("ON ORIGIN"):
            paths.append(os.path.join(REPO, raw.split()[2]))
    return paths


def cell_state(path):
    cj = os.path.join(path, "cell.json")
    if not os.path.exists(cj):
        return "missing", "no cell.json"
    try:
        c = json.load(open(cj))
    except Exception as exc:
        return "invalid", f"cell.json unreadable: {exc}"
    if not c.get("run_valid") or c.get("err") not in (None, ""):
        return "invalid", f"run_valid={c.get('run_valid')} err={c.get('err')}"
    if c.get("digests_equal") is False:
        return "invalid", "digests_equal False"
    return "ok", ""


def locate(name):
    """Return (state, path, source) choosing main first, then overnight-results, among valid cells."""
    cands = []
    main = os.path.join(MAIN_RUNS, name)
    if os.path.isdir(main):
        cands.append((main, "main"))
    if name in OVERNIGHT:
        cands.append((extract_overnight(name), "overnight-results"))
    if not cands:
        return "missing", None, None, "not on either branch yet"
    results = [(cell_state(p), p, s) for p, s in cands]
    for (st, why), p, s in results:
        if st == "ok":
            return "ok", p, s, ""
    (st, why), p, s = results[0]
    return st, p, s, why


def score(path, arm, n, seed, tag, source):
    info = {"path": path, "raw": arm, "n": n, "seed": seed, "tag": tag, "rerun": False,
            "cond": FD.parse_condition(tag), "run_commit": FD.run_commit(path),
            "reldir": (f"{BRANCH}:{RUNS_REL}/{os.path.basename(path)}" if source == "overnight-results"
                       else os.path.relpath(path, REPO))}
    core = FD.cell_core(info)
    base = {k: v for k, v in core.items() if not k.startswith("_")}
    meta = dict(arm=arm, n_devices=n, seed=seed, tag=tag, source=source, format="B", fix="on",
                run_dir=info["reldir"], run_commit=info["run_commit"], pipeline_sha=FD.PIPELINE_SHA, status="ok")
    rows = [dict(meta, row_kind="system", **base)]
    if (core.get("_score") or {}).get("device_only") is not None:
        dcore = FD.cell_core(dict(info, device_only=True, raw="device-only"))
        rows.append(dict(meta, arm="device-only", row_kind="device",
                         **{k: v for k, v in dcore.items() if not k.startswith("_")}))
    return rows


OVERNIGHT = set()


def main():
    ap = argparse.ArgumentParser()
    ap.parse_args()
    global OVERNIGHT
    OVERNIGHT = overnight_cells()
    planned, rows = [], []
    for arm, n, seed, tag, pending in read_plan():
        name = f"{arm}_n{n}_s{seed}_1200s_h27_3t{tag}{SUFFIX}"
        if pending:
            planned.append(dict(arm=arm, n_devices=n, seed=seed, tag=tag, cell=name, source="",
                                status="pending", note="evidence token not yet assigned"))
            continue
        st, path, src, why = locate(name)
        planned.append(dict(arm=arm, n_devices=n, seed=seed, tag=tag, cell=name, source=src or "",
                            status=st, note=why))
        if st == "ok":
            rows.extend(score(path, arm, n, seed, tag, src))
    for path in read_reused():
        name = os.path.basename(path)
        m = re.match(r"^(?P<arm>.+?)_n(?P<n>\d+)_s(?P<seed>\d+)_1200s_h27_3t(?P<tag>.*)$", name)
        if not m:
            continue
        st, why = cell_state(path)
        planned.append(dict(arm=m.group("arm"), n_devices=int(m.group("n")), seed=int(m.group("seed")),
                            tag=m.group("tag"), cell=name, source="main",
                            status=("reused" if st == "ok" else st),
                            note=why or "reused from the seed-4 format-B fix-ON set"))
        if st == "ok":
            rows.extend(score(path, m.group("arm"), int(m.group("n")), int(m.group("seed")), m.group("tag"), "reused"))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "planned.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(planned[0].keys()))
        w.writeheader()
        w.writerows(planned)
    keys = sorted({k for r in rows for k in r}) if rows else ["arm"]
    with open(os.path.join(OUT, "cells.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    counts = {}
    for p in planned:
        counts[p["status"]] = counts.get(p["status"], 0) + 1
    json.dump({"date": date.today().isoformat(), "roots": ["origin/main", BRANCH], "counts": counts,
               "pipeline_sha": FD.PIPELINE_SHA, "n_rows": len(rows)},
              open(os.path.join(OUT, "cells.schema.json"), "w"), indent=1)
    print(json.dumps(counts), "rows", len(rows))


if __name__ == "__main__":
    main()
