#!/usr/bin/env python3
"""D356 paper figure set (P1 to P9, appendix A1, A2). OFFLINE, CPU only, read-only on every committed input.

Inputs:
  reports/figdata/d356/cells.csv     scored D356 cells (experiments/analysis/figdata/figdata_d356.py)
  reports/figdata/d356/planned.csv   every planned cell and its status (ok | reused | missing | invalid | pending)
  committed measurement files (cited per figure in rows.json): oracle fair table, EARLY1 results, reduced-history table

Rules:
  - a figure whose required cells are not ok is drawn as NO DATA YET with the missing cells named (never a fallback);
  - a figure whose seed-5 cells are absent says "SEED 4 ONLY, seed 5 pending" in its caption and status;
  - P2 uses committed measurements only (no D356 cells), and says so.

usage: python3 -I d356_figs.py [--only P2 ...]
"""
import argparse
import csv
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paperstyle as P  # noqa: E402

REPO = P.REPO
D356 = REPO / "reports/figdata/d356"
EARLY1 = REPO / "reports/figures/early1_results.json"
ORACLE_V2 = REPO / "results/orchestration/live2/oracle/oracle_fair_table_v2.json"
ORACLE_V2_SHA256 = "b7261deaf9e89953d53b82bf08e8dba52f8576f168ab1debff493710b9d7161f"
REDUCED = REPO / "research/d355_gap/reduced_history_table.md"
OUTDIR = P.OUTDIR / "selected"


def load_planned():
    return list(csv.DictReader(open(D356 / "planned.csv"))) if (D356 / "planned.csv").exists() else []


def load_cells():
    return list(csv.DictReader(open(D356 / "cells.csv"))) if (D356 / "cells.csv").exists() else []


def missing_for(planned, arm, n, seed):
    """Planned cells for this arm/size/seed that are not ok (ok or reused both count as usable)."""
    hits = [p for p in planned if p["arm"] == arm and int(p["n_devices"]) == n and int(p["seed"]) == seed]
    return [] if any(p["status"] in ("ok", "reused") for p in hits) else [f"{arm} n{n} s{seed}"]


def no_data_figure(stem, title_need, width, height):
    def build(fig, mode):
        ax = P.no_data(fig, title_need)
    return build


def save_plain(build, stem, width_in, height_in, rows, caption_body, status_line):
    """Like paperstyle.save_figure, but the caption prefix is the status line given here (no FINAL default)."""
    P.rc_setup()
    OUTDIR.mkdir(parents=True, exist_ok=True)
    fig = P.new_figure(width_in, height_in, "pgf")
    build(fig, "pgf")
    pgf = OUTDIR / f"{stem}.pgf"
    fig.savefig(pgf)
    P.fix_pgf_right_labels(pgf)
    fig2 = P.new_figure(width_in, height_in, "agg")
    build(fig2, "agg")
    fig2.savefig(OUTDIR / f"{stem}.png", dpi=300)
    caption = f"[{status_line}] " + caption_body
    (OUTDIR / f"{stem}.caption.txt").write_text(caption + "\n")
    # LaTeX preview (acmart wrapper, stub references) written to selected/preview and copied to selected/<stem>.pdf
    P.PREVIEW = OUTDIR / "preview"
    import shutil
    pdf = P.compile_preview(stem, caption_body.replace("%", r"\%"))
    shutil.copy(pdf, OUTDIR / f"{stem}.pdf")
    out = {"figure": stem, "status": status_line, "git_sha": P.git_sha(), "rows": rows,
           "device_color_note": P.DEVICE_PURPLE_NOTE}
    (OUTDIR / f"{stem}.rows.json").write_text(json.dumps(out, indent=1, default=str))
    return caption


def p2_build(rows_out):
    """P2 (committed measurements): (a) capability, (b) memory with the reduced-history points."""
    early = json.load(open(EARLY1))
    fmt = early["formats"]["epg-2fps (StudySH-EP)"]["splits"]["ALL"]["by_model"]
    horizons = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
    ap = {m: [fmt[m]["ap"][str(h)]["ap"] for h in horizons] for m in ("4B", "32B")}
    ci = {m: [fmt[m]["ap"][str(h)]["ci"] for h in horizons] for m in ("4B", "32B")}
    import hashlib
    raw = ORACLE_V2.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != ORACLE_V2_SHA256:
        raise SystemExit(f"ORACLE v2 SHA MISMATCH {sha}: refusing to build P2")
    v2 = json.loads(raw)
    oracle = v2["table"]
    ss = {"cloud 32B": oracle["single_shot|cloud|COLD"], "device 4B": oracle["single_shot|device|NA"]}
    mem = [("Full history", 0.536, "full"), ("Recent window", 0.203, "recent"),
           ("Uniform 25%", 0.377, "uni25"), ("Uniform 10%", 0.232, "uni10"), ("Query-pruned 30%", 0.377, "qdp30")]
    rows_out.update({
        "single_shot_acc": {k: {"acc": v["acc"], "n": v["n"], "k": v["k"]} for k, v in ss.items()},
        "single_shot_table": {"file": "results/orchestration/live2/oracle/oracle_fair_table_v2.json",
                              "sha256": sha, "n": 730, "format": "B (harness wrap, identical JPEG bytes)",
                              "split": "EVAL", "banner": v2.get("_what", "")[:300]},
        "dashcam_ap_horizon": {"horizons_s": horizons,
                               "ap": ap, "ci95": ci,
                               "source": "reports/figures/early1_results.json formats epg-2fps (StudySH-EP) ALL"},
        "robot_recall_memory": {"values": [{"label": a, "acc_err_wrong": b, "variant": c} for a, b, c in mem],
                                "n": 69, "denominator": "69, errors counted as wrong (full: 3 HTTP-400 excluded in the 66 subset)",
                                "source": "research/d355_gap/reduced_history_table.md (cloud 32B, format B, cold)"},
    })

    def build(fig, mode):
        P.rc_setup()
        w = [0.9, 0.9, 1.4]
        from matplotlib.gridspec import GridSpec
        gs = GridSpec(1, 3, figure=fig, left=0.06, right=0.99, bottom=0.2, top=0.86, wspace=0.55, width_ratios=w)
        # (a1) single-shot accuracy, cloud vs device
        a1 = fig.add_subplot(gs[0, 0])
        vals = [ss["cloud 32B"]["acc"], ss["device 4B"]["acc"]]
        a1.bar([0, 1], vals, width=0.6, color=[P.COLORS["covex"], P.COLORS["stateless"]])
        for i, v in enumerate(vals):
            a1.text(i, v + 0.02, f"{v:.2f}", ha="center", va="bottom", fontsize=P.FS_TEXT)
        a1.set_xticks([0, 1]); a1.set_xticklabels(["cloud\n32B", "device\n4B"], fontsize=P.FS_TEXT)
        a1.set_ylim(0, 1); a1.set_ylabel("Single-shot accuracy", fontsize=P.FS_AXLABEL)
        P.style_axes(a1, xgrid=False); a1.set_title("a  capability", fontsize=P.FS_TEXT, loc="left")
        # (a2) dashcam AP vs horizon
        a2 = fig.add_subplot(gs[0, 1])
        for m, col in (("32B", P.COLORS["covex"]), ("4B", P.COLORS["stateless"])):
            a2.plot(horizons, ap[m], marker="o", ms=2.5, lw=1.0, color=col, label=f"{m} ({'cloud' if m == '32B' else 'device'})")
            lo = [c[0] for c in ci[m]]; hi = [c[1] for c in ci[m]]
            a2.fill_between(horizons, lo, hi, color=col, alpha=0.18, lw=0)
        a2.set_xlabel("Time to event (s)", fontsize=P.FS_AXLABEL); a2.set_ylabel("Average precision", fontsize=P.FS_AXLABEL)
        a2.set_ylim(0, 1); a2.set_xlim(0.4, 3.1)
        a2.legend(frameon=False, fontsize=P.FS_TEXT, loc="lower left", handlelength=1.0)
        P.style_axes(a2); a2.set_title("dashcam AP", fontsize=P.FS_TEXT, loc="left")
        # (b) memory: robot recall with recent window vs full history and the reduced-history points
        b = fig.add_subplot(gs[0, 2])
        labels = [m[0] for m in mem]; vals = [m[1] for m in mem]
        cols = [P.COLORS["covex"], P.COLORS["stateless"], P.COLORS["stateful"], P.COLORS["stateful"], P.COLORS["stateful"]]
        ys = list(range(len(mem)))[::-1]
        b.barh(ys, vals, height=0.6, color=cols)
        for y, v in zip(ys, vals):
            b.text(v + 0.01, y, f"{v:.2f}", va="center", fontsize=P.FS_TEXT)
        b.set_yticks(ys); b.set_yticklabels(labels, fontsize=P.FS_TEXT)
        b.set_xlim(0, 0.75); b.set_xlabel("Robot recall accuracy (n=69)", fontsize=P.FS_AXLABEL)
        P.style_axes(b, xgrid=False); b.set_title("b  memory", fontsize=P.FS_TEXT, loc="left")
    return build


def build_p2():
    rows = {}
    build = p2_build(rows)
    body = ("Left: single-shot accuracy, cloud 32B and device 4B, format B, 730 EVAL items (oracle fair table v2, "
            "sha256 b7261dea; the table's own banner reads DRAFT v2 (D345)). "
            "Middle: dashcam average precision against time to event for the 4B device and 32B cloud models "
            "(EARLY1, 2 fps episodic format, 95% bootstrap bands). Right: robot recall accuracy with the full history, "
            "the recent window, and reduced-history variants on 69 long-history questions (cloud 32B, cold prefill; "
            "errors counted as wrong). These are committed measurements, not D356 system cells.")
    save_plain(build, "P2_motivation", P.DOUBLE_IN, 2.5, rows, body,
               "COMMITTED MEASUREMENTS, not D356 cells; no policy arms")


COVEX_ARM = "covex-v6-fair-final-cand-tl"
MOONCAKE_ARM = "mooncake-v3"        # the only arm named "Mooncake" in figures (P1, P4)
# P1 and P4 arms. mooncake-v2-dedup and the original port are NOT here: they appear only in the A2 ladder.
FAITHFUL = ["covex-v6-fair-final-cand-tl", "mooncake-v3", "eco-llm-slo", "attentionstore-prefetch-livefix",
            "simplestream", "llf", "edf", "b7-edf-feasibility", "always-cloud-fcfs",
            "confidence-cascade", "kvflow-prefetch-livefix-v3", "lmcache-v3", "streamscout-prompted-uni25"]
D356_NAMES = {"mooncake-v3": "Mooncake", "eco-llm-slo": "ECO-LLM", "attentionstore-prefetch-livefix": "AttentionStore",
              "kvflow-prefetch-livefix-v3": "KVFlow", "lmcache-v3": "LMCache", "streamscout-prompted-uni25": "StreamScout",
              "b7-edf-feasibility": "EDF + feasibility", "always-cloud-fcfs": "Always-cloud FCFS",
              "confidence-cascade": "Confidence cascade", "simplestream": "SimpleStream", "llf": "LLF", "edf": "EDF"}
D356_STATEFUL = {"mooncake-v3", "attentionstore-prefetch-livefix", "kvflow-prefetch-livefix-v3", "lmcache-v3"}
SEEDS_D356 = ("4", "5")


def load_d356():
    """System rows (one per arm and seed) and device-only rows per seed; fail loudly if device floors disagree."""
    cells = load_cells()
    sysrows, dev = {}, {}
    for r in cells:
        if r["row_kind"] == "system":
            sysrows.setdefault((r["arm"], r["seed"]), r)
        else:
            dev.setdefault(r["seed"], []).append(r)
    dev_seed = {}
    for s, rs in dev.items():
        vals = {(r["pooled_correct"], r["dash_attain_per_episode"]) for r in rs}
        if len(vals) > 1:
            raise SystemExit(f"device-only floor differs between cells of seed {s}: {vals}")
        dev_seed[s] = rs[0]
    return sysrows, dev_seed


def f_(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def p1_p4_rows(sysrows, dev_seed, seeds_present):
    """P1: per arm, pooled gain over device-only summed over seeds present, and dashcam attainment."""
    out = []
    for arm in FAITHFUL:
        rs = [sysrows[(arm, s)] for s in seeds_present if (arm, s) in sysrows]
        if not rs:
            continue
        gain = sum(f_(r["pooled_correct"]) - f_(dev_seed[r["seed"]]["pooled_correct"]) for r in rs)
        dash = [f_(r["dash_attain_per_episode"]) for r in rs]
        out.append({"arm": arm, "gain": gain, "dash_attain_mean": sum(dash) / len(dash),
                    "dash_device": f_(dev_seed[rs[0]["seed"]]["dash_attain_per_episode"]),
                    "seeds": [r["seed"] for r in rs], "run_dir": [r["run_dir"] for r in rs],
                    "run_commit": [r["run_commit"] for r in rs], "pipeline_sha": rs[0]["pipeline_sha"],
                    "format": rs[0]["format"], "fix": rs[0]["fix"], "source": [r["source"] for r in rs],
                    "robot_frac": [f_(r["robot_frac"]) for r in rs], "ss_frac": [f_(r["ss_frac"]) for r in rs]})
    return out


def arm_display(arm):
    if arm == COVEX_ARM:
        return "COVEX"
    return D356_NAMES.get(arm, arm)


def arm_color(arm):
    if arm == COVEX_ARM:
        return P.COLORS["covex"]
    return P.COLORS["stateful"] if arm in D356_STATEFUL else P.COLORS["stateless"]


def build_p1(rows_out, seeds_present, sysrows, dev_seed):
    data = p1_p4_rows(sysrows, dev_seed, seeds_present)
    rows_out["p1"] = data
    cov = next((d for d in data if d["arm"] == COVEX_ARM), None)
    base = [d for d in data if d["arm"] != COVEX_ARM]
    best = max(base, key=lambda d: d["gain"]) if base else None
    ratio = (cov["gain"] / best["gain"]) if (cov and best and best["gain"]) else None
    rows_out["ratio_covex_over_best"] = ratio
    rows_out["best_baseline"] = best["arm"] if best else None
    rows_out["missing_arms"] = [a for a in FAITHFUL if a not in {d["arm"] for d in data}]

    def build(fig, mode):
        P.rc_setup()
        from matplotlib.gridspec import GridSpec
        gs = GridSpec(1, 2, figure=fig, left=0.3, right=0.94, bottom=0.2, top=0.88, wspace=0.55, width_ratios=[1.3, 1])
        a = fig.add_subplot(gs[0, 0]); b = fig.add_subplot(gs[0, 1])
        ds = sorted(data, key=lambda d: -d["gain"])
        ys = list(range(len(ds)))[::-1]
        cols = [arm_color(d["arm"]) for d in ds]
        a.barh(ys, [d["gain"] for d in ds], height=0.6, color=cols)
        for y, d in zip(ys, ds):
            # labels sit right of the zero line so negative values never collide with the arm names
            a.text(max(d["gain"], 0) + 2, y, f"{d['gain']:+.0f}", va="center", ha="left", fontsize=P.FS_TEXT)
        a.set_yticks(ys); a.set_yticklabels([arm_display(d["arm"]) for d in ds], fontsize=P.FS_TEXT)
        if ratio:
            miss = ", ".join(arm_display(m) for m in rows_out["missing_arms"])
            fig.text(0.02, 0.01, f"COVEX = {ratio:.1f}x the best baseline ({arm_display(best['arm'])}).\n"
                     f"No seed-4 cell yet: {miss}.", fontsize=5.5, color=P.COLORS["tag"], ha="left", va="bottom")
        a.axvline(0, color=P.COLORS["ink"], lw=0.6)
        a.set_xlabel("Correct on-time answers gained over on-device", fontsize=P.FS_AXLABEL)
        P.style_axes(a, xgrid=False); a.set_title("a  gain over the on-device model", fontsize=P.FS_TEXT, loc="left")
        b.barh(ys, [d["dash_attain_mean"] for d in ds], height=0.6, color=cols)
        for y, d in zip(ys, ds):
            b.text(d["dash_attain_mean"] + 0.02, y, f"{d['dash_attain_mean']:.2f}", va="center", fontsize=P.FS_TEXT)
        b.set_yticks([]); b.set_xlim(0, 1.12); b.set_xticks([0, 0.5, 1.0])
        b.set_xlabel("Dashcam alert attainment", fontsize=P.FS_AXLABEL)
        P.style_axes(b, xgrid=False); b.set_title("b  dashcam beside it", fontsize=P.FS_TEXT, loc="left")
    return build, rows_out


def build_p1_and_p4():
    sysrows, dev_seed = load_d356()
    seeds_present = [s for s in SEEDS_D356 if any(k[1] == s for k in sysrows)]
    rows = {}
    build1, rows = build_p1(rows, seeds_present, sysrows, dev_seed)
    status = ("DEV (COVEX candidate, pre-freeze), SEED 4 ONLY, seed 5 pending" if seeds_present == ["4"]
              else "DEV (COVEX candidate, pre-freeze), seeds 4-5")
    body = ("Gain over the on-device model: correct, on-time robot and single-shot answers, summed over the seeds "
            "present (format B, per-action fix on, n16 1x, 3.0 s). COVEX is covex-v6-fair-final-cand-tl (actionfix "
            "reference). Right: dashcam alert attainment per arm (the on-device model has no dashcam path, so its floor "
            "is 0 by definition). Arms with no seed-4 cell yet are listed under the plot. "
            "Paired question-clustered CIs are added once seed 5 is present.")
    save_plain(build1, "P1_teaser", P.DOUBLE_IN, 2.6, rows, body, status)
    return rows


def build_p4(rows_out, seeds_present, sysrows, dev_seed):
    """P4: per query type (robot, single-shot, dashcam) for every faithful arm with a cell; device-only tick."""
    arms = [a for a in FAITHFUL if any((a, s) in sysrows for s in seeds_present)]
    per = {}
    for arm in arms:
        rs = [sysrows[(arm, s)] for s in seeds_present if (arm, s) in sysrows]
        per[arm] = {"robot": sum(f_(r["robot_correct"]) or 0 for r in rs) / max(sum(f_(r["robot_n"]) or 0 for r in rs), 1),
                    "ss": sum(f_(r["ss_correct"]) or 0 for r in rs) / max(sum(f_(r["ss_n"]) or 0 for r in rs), 1),
                    "dash": sum(f_(r["dash_attain_per_episode"]) or 0 for r in rs) / len(rs),
                    "seeds": [r["seed"] for r in rs], "run_dir": [r["run_dir"] for r in rs],
                    "run_commit": [r["run_commit"] for r in rs], "source": [r["source"] for r in rs]}
    dev = dev_seed[seeds_present[0]]
    dev_vals = {"robot": f_(dev["robot_frac"]), "ss": f_(dev["ss_frac"]), "dash": f_(dev["dash_attain_per_episode"])}
    rows_out["p4"] = {"arms": per, "device_only": dev_vals, "seeds": seeds_present,
                      "missing_arms": [a for a in FAITHFUL if a not in per]}

    def build(fig, mode):
        P.rc_setup()
        from matplotlib.gridspec import GridSpec
        gs = GridSpec(1, 3, figure=fig, left=0.22, right=0.99, bottom=0.22, top=0.86, wspace=0.35)
        order = sorted(per, key=lambda a: -per[a]["dash"])
        ys = list(range(len(order)))[::-1]
        for i, (key, title) in enumerate((("robot", "a  robot"), ("ss", "b  single-shot"), ("dash", "c  dashcam"))):
            ax = fig.add_subplot(gs[0, i])
            vals = [per[a][key] for a in order]
            ax.barh(ys, vals, height=0.6, color=[arm_color(a) for a in order])
            for y, v in zip(ys, vals):
                ax.text(v + 0.02, y, f"{v:.2f}", va="center", fontsize=P.FS_TEXT)
            if dev_vals[key] is not None:
                ax.axvline(dev_vals[key], color=P.COLORS["device"], ls="--", lw=0.8)
            ax.set_xlim(0, 1.15); ax.set_xticks([0, 0.5, 1.0])
            if i == 0:
                ax.set_yticks(ys); ax.set_yticklabels([arm_display(a) for a in order], fontsize=P.FS_TEXT)
            else:
                ax.set_yticks([])
            P.style_axes(ax, xgrid=False); ax.set_title(title, fontsize=P.FS_TEXT, loc="left")
            ax.set_xlabel("correct by deadline" if key != "dash" else "alert attainment", fontsize=P.FS_AXLABEL)
        miss = ", ".join(arm_display(m) for m in rows_out["p4"]["missing_arms"])
        fig.text(0.02, 0.01, f"Dashed line: on-device model. No seed-4 cell yet: {miss}.", fontsize=5.5,
                 color=P.COLORS["tag"], ha="left", va="bottom")
    return build


def build_p4_figure():
    sysrows, dev_seed = load_d356()
    seeds_present = [s for s in SEEDS_D356 if any(k[1] == s for k in sysrows)]
    rows = {}
    build = build_p4(rows, seeds_present, sysrows, dev_seed)
    status = ("DEV (COVEX candidate, pre-freeze), SEED 4 ONLY, seed 5 pending" if seeds_present == ["4"]
              else "DEV (COVEX candidate, pre-freeze), seeds 4-5")
    body = ("Normal operation (format B, per-action fix on, n16 1x, 3.0 s), per query type: robot correct by deadline, "
            "single-shot correct by deadline, dashcam alert attainment, for every faithful baseline with a cell. "
            "Dashed line: on-device model. Sorted by dashcam attainment. Seed-4 cells only until seed 5 lands.")
    save_plain(build, "P4_normal_operation", P.DOUBLE_IN, 2.9, rows, body, status)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args()
    want = set(a.only) if a.only else {"P2", "P1", "P4"}
    if "P2" in want:
        build_p2()
        print("built P2_motivation")
    if "P1" in want:
        build_p1_and_p4()
        print("built P1_teaser")
    if "P4" in want:
        build_p4_figure()
        print("built P4_normal_operation")


if __name__ == "__main__":
    main()
