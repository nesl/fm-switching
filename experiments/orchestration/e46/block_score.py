#!/usr/bin/env python3
"""Block scorer: COVEX plus its baselines, one seed, one experiment type, scored with the F01 scorer.

usage: python3 -I block_score.py <seed> <block-label> <cells.txt> [--out DIR] [--alerts LOGFILE]
                                 [--ci] [--repo PATH]

cells.txt lines (| separated, '#' comments):  label | branch | cell_dir_name | role
  role: covex | baseline   (device-only is derived from each cell's own score.device_only block)
Read-only on the repo: cells are read with `git show origin/<branch>:<path>` into a private mirror
(ROOT below) together with the scorer code from origin/main, then scored with
experiments/analysis/figdata/figdata.py cell_core (same scorer as the F01 builder, D209 canon).
CIs (paired, question-clustered bootstrap, 2000 reps, rng seed 7) are computed only with --ci.
No git writes, no GPU, no network. No em dashes.
"""
import argparse, gzip, json, os, re, subprocess, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("FM_BLOCKSCORE_ROOT", "/tmp/fm_blockscore_root")
RUNS = "results/orchestration/live2/frozen_test/runs"
REPO = os.environ.get("FM_REPO", "/home/pragya/Desktop/FM-switching")
NEED = ("cell.json", "harness.json", "run_meta.json", "header.json", "outcomes.jsonl", "outcomes.jsonl.gz",
        "request.jsonl", "request.jsonl.gz", "requests.jsonl", "requests.jsonl.gz")
CODE = ["experiments/analysis/canon", "experiments/analysis/episodic", "experiments/analysis/figdata",
        "experiments/orchestration/live2/d179_rung2_verdict.py",
        "results/orchestration/live2/d201_score_channels/d201_superseded_cells.json"]
SS2 = ["realworldqa_device", "realworldqa_cloud32b", "refspatial_device", "refspatial_cloud32b"]
POOLED_N = {16: 489}


def git(*a, text=True):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=text)


def ensure_code():
    """Mirror the scorer code and the four SS2 files from origin/main once (read-only git show/archive)."""
    if os.path.exists(os.path.join(ROOT, "experiments/analysis/figdata/figdata.py")):
        return
    os.makedirs(ROOT, exist_ok=True)
    p = subprocess.run(f"git -C {REPO} archive origin/main {' '.join(CODE)} | tar x -C {ROOT}", shell=True)
    assert p.returncode == 0
    d = os.path.join(ROOT, "results/casestudy/study_ss2")
    os.makedirs(d, exist_ok=True)
    for f in SS2:
        open(os.path.join(d, f + ".json"), "wb").write(
            git("show", f"origin/main:results/casestudy/study_ss2/{f}.json", text=False).stdout)


def fetch_cell(branch, name):
    """Copy the small files a cell needs from origin/<branch> into the mirror. Returns path or None."""
    dst = os.path.join(ROOT, RUNS, name)
    if os.path.exists(os.path.join(dst, "cell.json")):
        return dst
    ls = git("ls-tree", "--name-only", f"origin/{branch}", f"{RUNS}/{name}/")
    files = [os.path.basename(l) for l in ls.stdout.split() if os.path.basename(l) in NEED]
    if "cell.json" not in files:
        return None
    os.makedirs(dst, exist_ok=True)
    for f in files:
        open(os.path.join(dst, f), "wb").write(
            git("show", f"origin/{branch}:{RUNS}/{name}/{f}", text=False).stdout)
    return dst


def load_modules():
    sys.path.insert(0, os.path.join(ROOT, "experiments/analysis/figdata"))
    import figdata as FD
    return FD


def validity(path):
    c = json.load(open(os.path.join(path, "cell.json")))
    h = {}
    hp = os.path.join(path, "harness.json")
    if os.path.exists(hp):
        raw = json.load(open(hp))
        h = raw.get("harness_pid_env") or {}
        if not h:  # flat form (H100-pushed cells): fix_env text, FM_HELDOUT "unset"
            fe = str(raw.get("fix_env", ""))
            h = {k: raw.get(k) for k in ("FM_SS_FORMAT", "FAIR_TABLE", "LIVE2_SS_TEXT_LOG")}
            on = "fix ON" in fe and "unset" in fe
            h["LIVE2_BELIEF_MEMO"] = "unset (default ON)" if on else "NOT UNSET: " + fe
            h["LIVE2_DECISION_BUF"] = h["LIVE2_BELIEF_MEMO"]
            h["FM_HELDOUT"] = "" if raw.get("FM_HELDOUT") in ("", "unset", None) else raw.get("FM_HELDOUT")
    err, rv, de, ne = c.get("err"), c.get("run_valid"), c.get("digests_equal"), c.get("n_errors")
    ok = (err in (None, "")) and rv is True and de is True
    env_ok = (h.get("FM_SS_FORMAT") == "B" and h.get("FAIR_TABLE") == "v2" and h.get("LIVE2_SS_TEXT_LOG") == "1"
              and "unset" in str(h.get("LIVE2_BELIEF_MEMO", "")) and "unset" in str(h.get("LIVE2_DECISION_BUF", ""))
              and h.get("FM_HELDOUT", "") == "")
    return dict(err=err, run_valid=rv, digests_equal=de, n_errors=ne, valid=ok, env=h, env_ok=env_ok,
                arm=c.get("arm"), seed=c.get("seed"), n_devices=c.get("n_devices"))


def score_cell(FD, path, name):
    info = {"path": path, "raw": name}
    core = FD.cell_core(info)
    dev = FD.cell_core(dict(info, device_only=True))
    return core, dev


def units(FD, path):
    """Per-question correct-in-time units for one cell, same definition as canon.collect_units but by path."""
    C, E = FD.C, FD.C.E
    cell = E.load_cell(path)
    rr = (((cell.get("score") or {}).get("score") or {}).get("robot_rows")) or []
    over = C.over32k_oids(path)
    u = {}
    for r in rr:
        oid = r.get("opportunity_id")
        if oid is None or oid in over:
            continue
        u[("R", oid)] = 1 if r.get("standing_correct_by_deadline") else 0
    corr = E.ss2_correctness()
    refused, present = C.refused_and_present(path)
    for o in E.read_jsonl_gz(os.path.join(path, "outcomes.jsonl")):
        if not str(o.get("device_id", "")).startswith("asst"):
            continue
        qid = o.get("question_id")
        c = corr.get(qid)
        if c is None:
            continue
        cp = o.get("cloud_payload") or {}
        verified = E.delivery_status(o, refused, present) == "delivered"
        on_time = (bool(cp.get("on_time")) or bool(o.get("within_L"))) and verified
        u[("S", qid)] = 1 if (c.get("cloud") if on_time else c.get("device")) else 0
    return u


def paired_ci(ua, ub, nb=2000, rng_seed=7):
    """Paired question-clustered bootstrap of (sum A - sum B) in pooled correct units over the questions
    present in both cells. Returns (point, lo95, hi95, n_common). Single seed: a question is one cluster."""
    import numpy as np
    common = sorted(set(ua) & set(ub), key=str)
    if len(common) < 5:
        return None
    a = np.array([ua[k] for k in common], float)
    b = np.array([ub[k] for k in common], float)
    d = a - b
    rng = np.random.default_rng(rng_seed)
    m = len(d)
    boots = np.array([d[rng.integers(0, m, m)].sum() for _ in range(nb)])
    return float(d.sum()), float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5)), m


def alerts_for(logfile, name):
    if not logfile or not os.path.exists(logfile):
        return None
    return sum(1 for l in open(logfile, errors="replace")
               if name in l and re.search(r"ALERT|WARN|FAIL|CRASH", l))


def main():
    global REPO
    ap = argparse.ArgumentParser()
    ap.add_argument("seed", type=int)
    ap.add_argument("label")
    ap.add_argument("cells")
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--alerts")
    ap.add_argument("--ci", action="store_true")
    ap.add_argument("--repo", default=REPO)
    a = ap.parse_args()
    REPO = a.repo
    git("fetch", "-q")
    ensure_code()
    FD = load_modules()
    rows, missing = [], []
    for line in open(a.cells):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        label, branch, name, role = [x.strip() for x in line.split("|")]
        path = fetch_cell(branch, name)
        if not path:
            missing.append((label, branch, name))
            continue
        core, dev = score_cell(FD, path, name)
        v = validity(path)
        dash = core.get("dash_attain_per_episode")
        rows.append(dict(label=label, role=role, cell=name, branch=branch, path=path, core=core, dev=dev,
                         v=v, dash=dash, alerts=alerts_for(a.alerts, name)))
    # device-only floor of the seed: mode over the cells, with the spread reported
    def _pool(d):
        # single-type compositions (robots only, assistive only, dashcam only): the pooled count is the sum of the unit types that exist; None when the composition has no robot or SS units
        pc = d.get("pooled_correct")
        if pc is not None:
            return pc
        parts = [d.get("robot_correct")] + [d.get("ss_correct") if (d.get("ss_n") or 0) > 0 else None]
        parts = [x for x in parts if x is not None]
        return sum(parts) if parts else None
    for r in rows:
        r["dev"] = dict(r["dev"]); r["dev"]["pooled_correct"] = _pool(r["dev"])
    floors = Counter(r["dev"]["pooled_correct"] for r in rows if r["dev"]["pooled_correct"] is not None)
    floor = floors.most_common(1)[0][0] if floors else None
    for r in rows:
        r["pooled"] = _pool(r["core"])
        r["gain"] = None if (r["pooled"] is None or floor is None) else r["pooled"] - floor
    cov = [r for r in rows if r["role"] == "covex"]
    base = [r for r in rows if r["role"] == "baseline"]
    # ranking: valid baselines only, by gain; ties are detected, never broken silently
    rk = sorted([r for r in base if r["v"]["valid"] and r["gain"] is not None], key=lambda r: -r["gain"])
    res = dict(seed=a.seed, label=a.label, floor=floor, floors=dict(floors), rows=rows, missing=missing, ranking=rk)
    if a.ci and cov and rk:
        ucov = units(FD, cov[0]["path"])
        res["ci"] = {r["label"]: paired_ci(ucov, units(FD, r["path"])) for r in rk}
    make_report(res, a)
    return res


def fmt_alerts(r):
    return "n/a" if r["alerts"] is None else str(r["alerts"])


def make_report(res, a):
    rows, floor = res["rows"], res["floor"]
    L = []
    pn = rows[0]["core"]["pooled_n"] if rows else None
    L.append(f"# Block {res['label']}, seed {res['seed']}\n")
    L.append(f"Scorer: figdata.cell_core (canon D209), pooled = robot + SS correct-by-deadline over {pn} units; "
             f"gain = pooled minus the device-only floor of the same seed ({floor}; device-only pooled over the cells: {res['floors']}). "
             "Dashcam = on-time attainment per episode (canon.dash_attainment). Single-seed counts; CIs only with --ci.\n")
    L.append("| arm | role | robot | SS | pooled | gain over device | dashcam | valid (err/run_valid/digests/n_err) | harness env (B/v2/log/fixON) | alerts |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        c, v = r["core"], r["v"]
        dash = "n/a" if r["dash"] is None else f"{r['dash']:.3f}"
        vs = f"{'OK' if v['valid'] else 'INVALID'} ({v['err']}/{v['run_valid']}/{v['digests_equal']}/{v['n_errors']})"
        es = "OK" if v["env_ok"] else ("no harness.json env (pre-D356 cell)" if not v["env"] else "CHECK ") + json.dumps(v["env"])
        L.append(f"| {r['label']} | {r['role']} | {c['robot_correct']}/{c['robot_n']} | {c['ss_correct']}/{c['ss_n']} | "
                 f"{'n/a' if r['pooled'] is None else r['pooled']} | {'n/a' if r['gain'] is None else format(r['gain'], '+d')} | {dash} | {vs} | {es} | {fmt_alerts(r)} |")
    L.append("")
    cov = [r for r in rows if r["role"] == "covex"]
    rk = res["ranking"]
    L.append("## Ranking of baselines by pooled gain over device (valid cells only; COVEX variants and device-only excluded)\n")
    for i, r in enumerate(rk, 1):
        L.append(f"{i}. {r['label']}: gain {r['gain']:+d} (pooled {r['pooled']})")
    ties = [g for g, n in Counter(r["gain"] for r in rk).items() if n > 1]
    L.append(f"\nTies: {'at gain ' + ', '.join(f'{g:+d}' for g in ties) if ties else 'none'}.")
    if len(rk) >= 3:
        cut = rk[2]["gain"]
        tied_at_cut = [r["label"] for r in rk if r["gain"] == cut]
        L.append(f"**PICK (3 strongest): {', '.join(r['label'] for r in rk[:3])}**"
                 + (f"; the third place is tied at gain {cut:+d} with {', '.join(tied_at_cut)} (ordering within the tie is arbitrary)"
                    if len(tied_at_cut) > 1 else "") + ".")
    else:
        L.append(f"PICK: only {len(rk)} valid baselines scored so far.")
    L.append("")
    if cov and rk:
        cv, b = cov[0], rk[0]
        ratio = (cv["gain"] / b["gain"]) if b["gain"] else float("nan")
        L.append(f"## COVEX ratio to the best baseline\n\n{cv['label']} pooled gain {cv['gain']:+d} (pooled {cv['pooled']}) / "
                 f"{b['label']} pooled gain {b['gain']:+d} (pooled {b['pooled']}) = **{ratio:.2f}**; floor {floor}.\n")
    elif not cov:
        L.append("## COVEX ratio to the best baseline\n\nno COVEX cell in the list.\n")
    if res.get("ci"):
        L.append("## Paired question-clustered 95% CI, COVEX minus arm (pooled correct units, 2000 reps, rng seed 7)\n")
        for k, v in res["ci"].items():
            L.append(f"- {k}: " + ("n/a" if v is None else f"{v[0]:+.0f} [{v[1]:+.1f}, {v[2]:+.1f}] over {v[3]} questions"))
        L.append("")
    if res["missing"]:
        L.append("## Missing cells\n")
        for m in res["missing"]:
            L.append(f"- {m[0]}: {m[2]} not found on origin/{m[1]}")
        L.append("")
    out = os.path.join(a.out, f"{a.label}.md")
    open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
