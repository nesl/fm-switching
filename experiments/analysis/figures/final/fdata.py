"""Data layer for the final paper figures (seed-4 D356 data, optionally seeds 5 and 7).

Read-only on the repo. Cells are mirrored from origin/main (pinned to one literal sha) into a private mirror under
FIGS_WORK and scored with figdata.cell_core (canon D209) from the same sha. Archived sources fail loud.
usage as a library: import fdata; fdata.score(cell_name)
"""
import gzip
import json
import os
import re
import subprocess
import sys

REPO = os.environ.get("FIGS_REPO", "/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/figs/repo")
WORK = os.environ.get("FIGS_WORK", "/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/figs")
ROOT = os.path.join(WORK, "root")
RUNS = "results/orchestration/live2/frozen_test/runs"
HERE = os.path.dirname(os.path.abspath(__file__))
CELLS_DIR = os.path.join(HERE, "cells")
SCORE_FILES = ("cell.json", "harness.json", "run_meta.json", "header.json", "outcomes.jsonl.gz", "outcomes.jsonl", "request.jsonl.gz", "request.jsonl")
CODE = ["experiments/analysis/canon", "experiments/analysis/episodic", "experiments/analysis/figdata",
        "experiments/orchestration/live2/d179_rung2_verdict.py",
        "results/orchestration/live2/d201_score_channels/d201_superseded_cells.json"]
SS2 = ["realworldqa_device", "realworldqa_cloud32b", "refspatial_device", "refspatial_cloud32b"]
ARCHIVE_MARKERS = ("archive/pre_d356", "selected/legacy", "pre_d356")
LEGACY_SEEDS_ALLOWED = (4, 5, 7)


def guard(path):
    p = str(path)
    for m in ARCHIVE_MARKERS:
        if m in p:
            raise RuntimeError(f"archived or pre-D356 source refused: {p}")
    return p


def git(*a, text=True):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=text)


_SHA = None


def sha():
    global _SHA
    if _SHA is None:
        git("fetch", "-q")
        _SHA = git("rev-parse", "origin/main").stdout.strip()
    return _SHA


def ensure_code():
    if os.path.exists(os.path.join(ROOT, "experiments/analysis/figdata/figdata.py")):
        return
    os.makedirs(ROOT, exist_ok=True)
    p = subprocess.run(f"git -C {REPO} archive {sha()} {' '.join(CODE)} | tar x -C {ROOT}", shell=True)
    assert p.returncode == 0
    d = os.path.join(ROOT, "results/casestudy/study_ss2")
    os.makedirs(d, exist_ok=True)
    for f in SS2:
        open(os.path.join(d, f + ".json"), "wb").write(
            git("show", f"{sha()}:results/casestudy/study_ss2/{f}.json", text=False).stdout)


def cell_dir(name):
    return os.path.join(ROOT, RUNS, name)


_ALLOWED = None


def allowed():
    global _ALLOWED
    if _ALLOWED is None:
        _ALLOWED = set()
        for fn in os.listdir(CELLS_DIR):
            for line in open(os.path.join(CELLS_DIR, fn)):
                line = line.split("#", 1)[0].strip()
                if line:
                    _ALLOWED.add(re.sub(r"_s\d+_", "_sN_", line.split("|")[2].strip()))
    return _ALLOWED


def fetch(name, files=SCORE_FILES):
    """Copy the named files of a cell from origin/main (pinned sha) into the mirror. Returns the dir or None."""
    guard(name)
    if re.sub(r"_s\d+_", "_sN_", name) not in allowed():
        raise RuntimeError(f"cell is not in the D356 cell lists, refused: {name}")
    d = cell_dir(name)
    os.makedirs(d, exist_ok=True)
    for f in files:
        dst = os.path.join(d, f)
        if os.path.exists(dst):
            continue
        r = git("show", f"{sha()}:{RUNS}/{name}/{f}", text=False)
        if r.returncode != 0:
            if f == "cell.json":
                return None
            continue
        open(dst, "wb").write(r.stdout)
    return d if (os.path.exists(os.path.join(d, "cell.json")) or "cell.json" not in files) else None


def jl(name, fn):
    d = fetch(name, (fn,))
    p = os.path.join(d, fn)
    if not os.path.exists(p):
        alt = p[:-3] if p.endswith(".gz") else p + ".gz"
        fetch(name, (os.path.basename(alt),))
        if not os.path.exists(alt):
            return []
        p, fn = alt, os.path.basename(alt)
    op = gzip.open if fn.endswith(".gz") else open
    return [json.loads(l) for l in op(p, "rt")]


_FD = None


def FD():
    global _FD
    if _FD is None:
        ensure_code()
        sys.path.insert(0, os.path.join(ROOT, "experiments/analysis/figdata"))
        import figdata
        _FD = figdata
    return _FD


def valid(name):
    c = json.load(open(os.path.join(fetch(name), "cell.json")))
    ok = (c.get("err") in (None, "")) and c.get("run_valid") is True and c.get("digests_equal") is True
    return ok, c


_CACHE = {}


def score(name):
    """cell_core for the cell and for its device-only twin, plus validity. Never scores an invalid cell."""
    if name in _CACHE:
        return _CACHE[name]
    d = fetch(name)
    if d is None:
        raise FileNotFoundError(f"cell not on origin/main {sha()[:8]}: {name}")
    ok, c = valid(name)
    if not ok:
        raise RuntimeError(f"INVALID cell refused: {name} err={c.get('err')} run_valid={c.get('run_valid')}")
    fd = FD()
    info = {"path": d, "raw": name}
    core = fd.cell_core(info)
    dev = fd.cell_core(dict(info, device_only=True))
    pooled = core.get("pooled_correct")
    dpooled = dev.get("pooled_correct")

    def pool(x):
        parts = [x.get("robot_correct")] + [x.get("ss_correct") if (x.get("ss_n") or 0) > 0 else None]
        parts = [p for p in parts if p is not None]
        return sum(parts) if parts else None
    if pooled is None:
        pooled = pool(core)
    if dpooled is None:
        dpooled = pool(dev)
    out = dict(cell=name, core=core, dev=dev, pooled=pooled, floor=dpooled,
               gain=None if pooled is None or dpooled is None else pooled - dpooled,
               n_errors=c.get("n_errors"), n_devices=c.get("n_devices"), seed=c.get("seed"), arm=c.get("arm"),
               commit=sha())
    _CACHE[name] = out
    return out


def read_cells(fn):
    out = []
    for line in open(os.path.join(CELLS_DIR, fn)):
        line = line.split("#", 1)[0].strip()
        if line:
            lab, br, name, role = [x.strip() for x in line.split("|")]
            out.append((lab, name, role))
    return out


def for_seed(name, seed):
    return re.sub(r"_s4_", f"_s{seed}_", name) if seed != 4 else name
