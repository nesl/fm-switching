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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args()
    want = set(a.only) if a.only else {"P2"}
    if "P2" in want:
        build_p2()
        print("built P2_motivation")


if __name__ == "__main__":
    main()
