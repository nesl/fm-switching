#!/usr/bin/env python3
"""Selected-figure set B (StudyFIG): F10_robot_deadline, F12_network (placeholder), F5_ablation_ladder, F17_real_deployment.
Reads reports/figdata/selected/cells.csv only (committed scorer output). Dev seeds 4-7 only; no held-out seeds 0-3, no HOLDOUT.
Outputs to figures/paper/selected/. OFFLINE, CPU only. usage: python3 -I selected_figs_b.py [stem ...]
"""
import csv
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "figdata"))
os.environ["PATH"] = os.path.expanduser("~/texlive/2026/bin/aarch64-linux") + ":" + os.environ.get("PATH", "")
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
import paperstyle as ps  # noqa: E402
import fig5_11_common as fc  # noqa: E402
import figdata  # noqa: E402

ps.OUTDIR = ps.REPO / "figures/paper/selected"
ps.PREVIEW = ps.OUTDIR / "preview"
CELLS = ps.REPO / "reports/figdata/selected/cells.csv"
ALL = list(csv.DictReader(open(CELLS)))
TL = "covex-v6-fair-final-cand-tl"
R3 = "covex-v6-fair-final"
COVEX_LABEL = "COVEX (candidate, pre-freeze)"
SEEDS_OK = {"4", "5", "6", "7"}
assert all(r["seed"] in SEEDS_OK for r in ALL)


def num(x):
    return None if x in ("", None) else float(x)


def pick(arm, tag, n, seed, kind="system"):
    """One cell row; duplicates (reruns, repeated device blocks) must agree on every metric."""
    c = [r for r in ALL if r["arm"] == arm and r["tag"] == tag and r["n_devices"] == str(n) and r["seed"] == str(seed)
         and r["row_kind"] == kind]
    if not c:
        return None
    for k in ("robot_correct", "robot_n", "ss_frac", "dash_attain_per_episode", "ss_on_time_frac", "robot_on_time_frac",
              "dash_on_time_pooled"):
        assert len({r[k] for r in c}) == 1, (arm, tag, seed, k, {r[k] for r in c})
    c.sort(key=lambda r: r["rerun"] == "True")
    return c[0]


def prov(r, **kw):
    d = {"arm": r["arm"], "tag": r["tag"], "n_devices": r["n_devices"], "seed": r["seed"], "run_dir": r["run_dir"],
         "run_commit": r["run_commit"], "pipeline_sha": r["pipeline_sha"], "rerun": r["rerun"],
         "status": ps.arm_status(r["arm"], r["status"])}
    d.update(kw)
    return d


def finish(stem, build, w, h, rows, body, extra, d346=()):
    statuses = [r["status"] for r in rows if "status" in r]
    cap = ps.save_figure(build, stem, w, h, statuses, rows, body, extra=extra, d346_cells=d346)
    ps.compile_preview(stem, cap)
    shutil.copy(ps.PREVIEW / f"{stem}_preview.pdf", ps.OUTDIR / f"{stem}.pdf")
    subprocess.run(["pdftoppm", "-r", "150", "-png", "-singlefile", str(ps.PREVIEW / f"{stem}_preview.pdf"),
                    str(ps.PREVIEW / f"{stem}_preview_page")], check=True)
    assert (ps.OUTDIR / f"{stem}.png").stat().st_size < 1_000_000
    print(cap)


# ------------------------------------------------------------------ F10
DL = ["1.5", "2.5", "3.0", "4.0", "5.0"]
DTAG = {"1.5": "_L1.5_epg_rq30", "2.5": "_L2.5_epg_rq30", "3.0": "_L3_epg_rq30", "4.0": "_L4_epg_rq30", "5.0": "_L5_epg_rq30"}
F10_ARMS = ["confidence-cascade", "eco-llm", "llf", "mooncake", "simplestream", "device-only"]
MARK = {"covex": "o", "confidence-cascade": "v", "eco-llm": "D", "llf": "s", "mooncake": "P", "simplestream": "^",
        "device-only": "X"}


def f10():
    stem = "F10_robot_deadline"
    rows, series, missing = [], {}, []
    # COVEX: cand-tl where it exists (3.0 s, tag _qp), else the old rung 3 (preD249 cells at 1.5 and 5 s), tagged OLD
    for d in DL:
        r = None
        if d == "3.0":
            r = pick(TL, "_L3_epg_rq30_qp", 16, 4)
        else:
            r = pick(R3, DTAG[d] + "_preD249", 16, 4)
        series.setdefault("covex", {})[d] = r
    for arm in F10_ARMS:
        for d in DL:
            if arm == "device-only":
                r = pick(arm, DTAG[d], 16, 4, "device")
            else:
                r = pick(arm, DTAG[d], 16, 4)
            series.setdefault(arm, {})[d] = r
    pts = {}
    for arm, dd in series.items():
        for d, r in dd.items():
            if r is None or num(r["robot_n"]) is None:
                missing.append((arm, d))
                continue
            v = num(r["robot_correct"]) / num(r["robot_n"])
            pts[(arm, d)] = v
            rows.append(prov(r, deadline_s=d, robot_frac=round(v, 4),
                             slot="covex_cand_tl" if (arm == "covex" and d == "3.0") else ("covex_old_rung3" if arm == "covex" else arm)))
    # positive control: 3.0 s simplestream seed 4 equals committed value 0.174 (cells.csv robot_correct/robot_n)
    order = ["covex"] + F10_ARMS
    X = {d: i for i, d in enumerate(DL)}

    def col(a):
        return ps.COLORS["covex"] if a == "covex" else fc.color(a)

    def lab(a, mode):
        return COVEX_LABEL if a == "covex" else fc.name(a, mode)

    def build(fig, mode):
        ax = fig.add_axes([0.52, 0.50, 0.46, 0.47])
        for a in order:
            xs = [X[d] for d in DL if (a, d) in pts]
            ys = [pts[(a, d)] for d in DL if (a, d) in pts]
            c = col(a)
            ax.plot(xs, ys, color=c, lw=0.9, zorder=3)
            for d in DL:
                if (a, d) not in pts:
                    continue
                old = a == "covex" and d != "3.0"
                ax.plot([X[d]], [pts[(a, d)]], marker=MARK[a], ms=3.6, mfc="white" if old else c, mec=c, mew=0.8,
                        ls="none", zorder=4)
        ax.set_xlim(-0.4, 4.4)
        ax.set_ylim(0.1, 0.82)
        ax.set_xticks(range(5))
        ax.set_xticklabels(["1.5", "2.5", "3", "4", "5"])
        ps.style_axes(ax)
        ax.yaxis.grid(True, color=ps.COLORS["grid"], lw=0.4)
        ax.set_xlabel("Robot deadline (s)", fontsize=ps.FS_AXLABEL, labelpad=2)
        ax.set_ylabel("Robot correct by deadline", fontsize=ps.FS_AXLABEL)
        g = fig.add_axes([0.52, 0.02, 0.46, 0.34])
        n = len(order)
        g.set_xlim(-0.4, 4.4)
        g.set_ylim(n - 0.5, -0.5)
        for s in g.spines.values():
            s.set_visible(False)
        g.set_xticks([])
        g.set_yticks([])
        for i, a in enumerate(order):
            for d in DL:
                if (a, d) not in pts:
                    g.add_patch(__import__("matplotlib.patches", fromlist=["Rectangle"]).Rectangle(
                        (X[d] - 0.46, i - 0.48), 0.92, 0.96, fc="#ECECEC", ec="none"))
                    g.text(X[d], i, "no\ncells", ha="center", va="center", linespacing=0.9, fontsize=ps.FS_TEXT, color=ps.COLORS["tag"])
            g.plot([-0.55], [i], marker=MARK[a], ms=3.6, mfc=col(a), mec=col(a), ls="none", clip_on=False)
            g.text(-0.7, i, lab(a, mode), ha="right", va="center", fontsize=ps.FS_TEXT, color=ps.COLORS["ink"])
        ax.text(1, 1.0, "", transform=ax.transAxes)

    body = ("Robot correct-by-deadline fraction against the robot deadline on the standard grid (16 devices, 1x memory, "
            "re-ask 30 s), seed 4 only (the only seed with cells at every deadline). COVEX is the candidate arm "
            "(filled marker, 3 s); open markers at 1.5 s and 5 s are the old rung 3 arm (pre-D249 cells), used because no "
            "candidate cell exists there. The grey cells below the plot mark arm and deadline slots with no cells "
            "(no COVEX cell at 2.5 s and 4 s; Mooncake at 4 s; ECO-LLM at 1.5, 4 and 5 s). One seed per point, no error bars; "
            "the on-device point is flat because device-only does not depend on the deadline in these cells.")
    finish(stem, build, ps.SINGLE_IN, 4.1, rows, body, "DEV candidate at 3 s; OLD rung 3 at 1.5 and 5 s; seed 4 only; no cells for slots shaded")
    j = ps.OUTDIR / f"{stem}.rows.json"
    d = json.loads(j.read_text())
    d["missing_slots_no_cells"] = [f"{a} @ {dd} s" for a, dd in missing]
    j.write_text(json.dumps(d, indent=1))
    print("F10 missing", missing)
    print({k: round(v, 3) for k, v in pts.items()})


# ------------------------------------------------------------------ F12
def f12():
    stem = "F12_network"
    OUT = "_c3-11-2_L3_epg_rq30_out-k14-d188_evid-%s_link_qp"
    EV = {"4": "t4075", "5": "t8805", "6": "t2615"}
    ARMS = [(TL, "no sync"), ("covex-v6-fair-final-cand-tl-sync", "+ sync"),
            ("covex-v6-fair-final-cand-tl-sync-eager", "+ sync,\neager")]
    TYPES = [("ss_on_time_frac", "Single-shot"), ("robot_on_time_frac", "Robot follow-up"), ("dash_on_time_pooled", "Dashcam")]
    SM = {"4": "o", "5": "s", "6": "^"}
    rows, vals = [], {}
    for arm, _ in ARMS:
        for s in "456":
            r = pick(arm, OUT % EV[s], 20, s)
            if r is None:
                continue
            rows.append(prov(r, evidence=EV[s], **{k: round(num(r[k]), 4) for k, _ in TYPES}))
            for k, _ in TYPES:
                vals[(arm, s, k)] = num(r[k])

    def build(fig, mode):
        for i, (k, tl) in enumerate(TYPES):
            ax = fig.add_axes([0.075 + i * 0.325, 0.30, 0.25, 0.64])
            for j, (arm, _) in enumerate(ARMS):
                for s in "456":
                    if (arm, s, k) in vals:
                        ax.plot([j + (int(s) - 5) * 0.12], [vals[(arm, s, k)]], marker=SM[s], ms=4, mfc=ps.COLORS["covex"],
                                mec=ps.COLORS["covex"], ls="none")
            ax.set_xlim(-0.5, 2.5)
            ax.set_ylim(0.3, 1.0)
            ax.set_xticks(range(3))
            ax.set_xticklabels([a for _, a in ARMS], fontsize=ps.FS_TEXT)
            ps.style_axes(ax, xgrid=False)
            ax.yaxis.grid(True, color=ps.COLORS["grid"], lw=0.4)
            ax.set_xlabel(tl, fontsize=ps.FS_AXLABEL, labelpad=3)
            if i == 0:
                ax.set_ylabel("On-time rate (whole run)", fontsize=ps.FS_AXLABEL)
        h = [Line2D([], [], marker=SM[s], ms=4, ls="none", mfc=ps.COLORS["covex"], mec=ps.COLORS["covex"],
                    label="seed %s (evidence %s)" % (s, EV[s])) for s in "456"]
        fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, fontsize=ps.FS_TEXT, bbox_to_anchor=(0.5, -0.01),
                   handletextpad=0.2, columnspacing=1.2)
        fig.text(0.5, 0.5, "", ha="center")

    tagtxt = "outage scenario being redesigned (d300, D347)"
    body = ("Placeholder for the d188 outage block (20 devices, 3:11:2 mix, 14 robots in a 188 s outage, 1200 s runs). "
            "Whole-run on-time rate per type for the candidate arm and its sync and eager-sync variants, one marker per seed "
            "(seeds 4, 5, 6; each seed carries a different evidence placement, so seeds differ in scenario as well as in noise). "
            "Per-request time series were not used; this plots the per-run on-time rate from the figure-data table "
            "(on-time = delivered within the deadline, not correctness). " + tagtxt + ". Single-shot, robot and dashcam on-time rates are not comparable in level across types.")
    finish(stem, build, ps.DOUBLE_IN, 2.5, rows, body, tagtxt)
    print("F12", {k: round(v, 3) for k, v in vals.items()})


# ------------------------------------------------------------------ F5
def f5():
    stem = "F05_ablation_ladder"
    S = "covex-v6-fair-final-cand-tl-sync"
    n16 = "_L3_epg_rq30"
    n20 = "_c3-11-2_L3_epg_rq30"
    out = "_c3-11-2_L3_epg_rq30_out-k14-d188_evid-t4075_link"
    # (block, label, arm, tag, n, kind marker 'f' filled n16 / 'o' open n20 / 't' triangle outage, failed)
    SPEC = [
        ("A", "rung 0 base", "covex-v6-base", n16, 20, "o", False),
        ("A", "rung 1 rules", "covex-v6-rules", n16, 20, "o", False),
        ("A", "rung 2 state", "covex-v6-state-uo-c5attr", n16, 16, "f", False),
        ("A", "rung 3 (stand-in, old)", R3, n16, 16, "f", False),
        ("A", "+0b", None, None, 16, "f", False),
        ("A", "+la", "covex-v6-fair-final-la", n16, 16, "f", False),
        ("A", "+B", "covex-v6-fair-final-la-er", n16, 16, "f", False),
        ("A", "+P", "covex-v6-fair-final-la-er-pwire", n16, 16, "f", False),
        ("A", "+qp (cand)", "covex-v6-fair-final-cand", n16 + "_qp", 16, "f", False),
        ("A", "+tl (cand-tl)", TL, n16 + "_qp", 16, "f", False),
        ("A", "counterfactual admission", S + "-cf", n16 + "_qp", 16, "f", True),
        ("B", "rung 3 (stand-in, old)", R3, n20, 20, "o", False),
        ("B", "+tl (cand-tl)", TL, n20 + "_qp", 20, "o", False),
        ("B", "counterfactual admission", S + "-cf", n20 + "_qp", 20, "o", True),
        ("B", "counterfactual admission", S + "-cf-a", n20 + "_qp", 20, "o", True),
        ("C", "rung 3 (stand-in, old)", R3, out.replace("_link", "_link"), 20, "t", False),
        ("C", "+tl (cand-tl)", TL, out + "_qp", 20, "t", False),
        ("C", "sync", S, out + "_qp", 20, "t", True),
        ("C", "counterfactual admission", S + "-cf", out + "_qp", 20, "t", True),
    ]
    M = [("robot_frac", "Robot correct by deadline"), ("ss_frac", "Single-shot correct in time"),
         ("dash_attain_per_episode", "Dashcam attainment")]
    rows, data, missing = [], [], []
    for blk, lab, arm, tag, n, mk, failed in SPEC:
        r = pick(arm, tag, n, 4) if arm else None
        if r is None:
            data.append(None)
            missing.append(lab + " (" + (arm or "no arm in cells.csv") + ", " + str(tag) + ")")
            continue
        data.append({k: num(r[k]) for k, _ in M})
        rows.append(prov(r, block=blk, label=lab, **{k: round(num(r[k]), 4) for k, _ in M}))
    ys, y = [], 0.0
    prev = None
    hdr = {}
    for s in SPEC:
        if s[0] != prev:
            hdr[s[0]] = y
            y += 0.9
        ys.append(y)
        y += 1.0
        prev = s[0]
    BL = {"A": "n16 standard grid (rungs 0-1: n20)", "B": "n20, 3:11:2 mix, no outage", "C": "n20, 14-robot outage (d188)"}

    def build(fig, mode):
        for i, (k, tl) in enumerate(M):
            ax = fig.add_axes([0.285 + i * 0.235, 0.115, 0.205, 0.875]) if i == 0 else fig.add_axes([0.285 + i * 0.235, 0.115, 0.205, 0.875])
            ax.set_ylim(y, -0.6)
            ax.set_yticks([])
            ps.style_axes(ax)
            ax.spines["left"].set_visible(False)
            lo = 0.0
            ax.set_xlim(-0.04 if k == "dash_attain_per_episode" else 0.0, 1.0 if k == "dash_attain_per_episode" else 0.8)
            for (blk, lab, arm, tag, n, mk, failed), yy, d in zip(SPEC, ys, data):
                if d is None:
                    ax.add_patch(__import__("matplotlib.patches", fromlist=["Rectangle"]).Rectangle(
                        (ax.get_xlim()[0], yy - 0.42), ax.get_xlim()[1]-ax.get_xlim()[0], 0.84, fc="#ECECEC", ec="none"))
                    ax.text(sum(ax.get_xlim()) / 2, yy, "no cell", ha="center", va="center", fontsize=ps.FS_TEXT,
                            color=ps.COLORS["tag"])
                    continue
                c = ps.COLORS["covex"] if arm in (TL, S) else "#6F8FB5"
                shape = "X" if failed else {"f": "o", "o": "o", "t": "^"}[mk]
                ax.plot([d[k]], [yy], marker=shape, ms=4.2, mfc="white" if mk == "o" and not failed else c, mec=c,
                        mew=0.9, ls="none")
            ax.set_xlabel(tl, fontsize=ps.FS_AXLABEL, labelpad=2)
            if i == 0:
                for s, yy in zip(SPEC, ys):
                    ax.text(-0.04, yy, s[1], transform=ax.get_yaxis_transform(), ha="right", va="center",
                            fontsize=ps.FS_TEXT, color=ps.COLORS["ink"])
                for b in "ABC":
                    ax.text(-0.04, hdr[b], BL[b], transform=ax.get_yaxis_transform(), ha="right", va="center",
                            fontsize=ps.FS_TEXT, color=ps.COLORS["tag"], style="italic")
        h = [Line2D([], [], marker="o", ms=4, ls="none", mfc=ps.COLORS["covex"], mec=ps.COLORS["covex"], label="n16 standard grid"),
             Line2D([], [], marker="o", ms=4, ls="none", mfc="white", mec=ps.COLORS["covex"], label="n20 (no outage)"),
             Line2D([], [], marker="^", ms=4, ls="none", mfc=ps.COLORS["covex"], mec=ps.COLORS["covex"], label="n20 outage"),
             Line2D([], [], marker="X", ms=4, ls="none", mfc=ps.COLORS["covex"], mec=ps.COLORS["covex"], label="tested alternative")]
        fig.legend(handles=h, loc="lower center", ncol=4, frameon=False, fontsize=ps.FS_TEXT, bbox_to_anchor=(0.6, -0.005),
                   handletextpad=0.2, columnspacing=1.0)

    body = ("Ablation ladder per request type, seed 4 only (one seed per marker, no error bars; seed 4 is the only seed with cells for "
            "every rung). Rungs 0 and 1 have no n16 cell and are drawn from n20 cells of the standard-mix tag (open markers); rung 3 is the old "
            "covex-v6-fair-final stand-in. Block A is the n16 standard grid; block B the n20 3:11:2 mix without outage; block C "
            "the n20 14-robot outage (d188, evidence t4075). The two tested alternatives are marked X: counterfactual admission "
            "(sync-cf, and in block B also its admission-only variant sync-cf-a) and sync (cand-tl-sync, exists only in the "
            "outage block). The +0b rung has no cell in the figure-data table (its arm, 0b-er, is absent) and is shown as an empty "
            "row; +la is the committed arm covex-v6-fair-final-la, whose rung name is not in the committed ladder. "
            "Counterfactual admission is stacked on sync. Levels differ across blocks (different mixes), so compare within a block.")
    finish(stem, build, ps.DOUBLE_IN, 4.6, rows, body, "OLD rungs plus DEV candidate; seed 4 only; +0b missing")
    print("F5 missing", missing)
    for s, d in zip(SPEC, data):
        print(s[0], s[1], None if d is None else {k: round(v, 3) for k, v in d.items()})


# ------------------------------------------------------------------ F17
def f17():
    stem = "F17_real_deployment"

    def build(fig, mode):
        ax = fig.add_axes([0.14, 0.17, 0.83, 0.7])
        ps.style_axes(ax, xgrid=False)
        ax.yaxis.grid(True, color=ps.COLORS["grid"], lw=0.4)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([0, 0.5, 1])
        ax.set_xticklabels(["", "", ""])
        ax.set_xlabel("deployment time (provisional axis)", fontsize=ps.FS_AXLABEL)
        ax.set_ylabel("on-time rate (provisional axis)", fontsize=ps.FS_AXLABEL)
        h = [Line2D([0], [0], color=ps.COLORS["covex"], lw=1.2), Line2D([0], [0], color=ps.COLORS["stateful"], lw=1.2),
             Line2D([0], [0], color=ps.COLORS["stateless"], lw=1.2)]
        ax.legend(h, ["COVEX", "stateful baseline", "stateless baseline"], loc="upper left", fontsize=ps.FS_TEXT,
                  frameon=False, handlelength=1.4, borderaxespad=0.1)
        fig.text(0.555, 0.5, "planned: live deployment", ha="center", va="center", fontsize=ps.FS_TEXT, color=ps.COLORS["tag"])

    cap = "Live deployment (planned). No data: empty axes and legend only; the axis meaning is provisional until the deployment protocol is fixed."
    ps.save_figure(build, stem, ps.SINGLE_IN, 2.4, [], [], cap, extra="planned, no data")
    (ps.OUTDIR / f"{stem}.caption.txt").write_text("[PLACEHOLDER: planned, no data] " + cap + "\n")
    j = json.loads((ps.OUTDIR / f"{stem}.rows.json").read_text())
    j["status_tag"] = "none (no data)"
    (ps.OUTDIR / f"{stem}.rows.json").write_text(json.dumps(j, indent=1))
    ps.compile_preview(stem, cap)
    shutil.copy(ps.PREVIEW / f"{stem}_preview.pdf", ps.OUTDIR / f"{stem}.pdf")
    subprocess.run(["pdftoppm", "-r", "150", "-png", "-singlefile", str(ps.PREVIEW / f"{stem}_preview.pdf"),
                    str(ps.PREVIEW / f"{stem}_preview_page")], check=True)


if __name__ == "__main__":
    want = sys.argv[1:] or ["f10", "f12", "f5", "f17"]
    for w in want:
        {"f10": f10, "f12": f12, "f5": f5, "f17": f17}[w]()
