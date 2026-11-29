#!/usr/bin/env python3
"""StudyFIG selected figures, set A: F01_intro_teaser, F1_headline, F8_memory, F9_fleet_load.

OFFLINE, CPU only, reads only committed files: reports/figdata/selected/cells.csv (one row per (arm, cell), scored with
the committed scorer) and, for the teaser pairing only, the cell directories named in that table via
experiments/analysis/canon/canon.py collect_units. COVEX = covex-v6-fair-final-cand-tl (candidate, pre-freeze, DEV).
The old rung 3 arm (covex-v6-fair-final) is not plotted. Seeds 4-7 only; seeds 0-3 and HOLDOUT are never used.
Writes figures/paper/selected/<stem>.{pgf,pdf,png,caption.txt,rows.json}.
usage: python3 -I selected_figs_a.py [stem ...]   (default: all four)
"""
from __future__ import annotations
import json, sys, shutil
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "experiments/analysis/canon"))
sys.path.insert(0, str(REPO / "experiments/analysis/figdata"))
import paperstyle as ps  # noqa: E402
import figcommon as fc   # noqa: E402

ps.OUTDIR = REPO / "figures/paper/selected"
ps.PREVIEW = ps.OUTDIR / "preview"

CELLS = REPO / "reports/figdata/selected/cells.csv"
COVEX = "covex-v6-fair-final-cand-tl"
COVEX_LABEL = "COVEX (candidate, pre-freeze)"
DEVICE = ps.DEVICE
SEEDS = [4, 5, 6, 7]
INK = fc.INK
STD_TAGS = ("_L3_epg_rq30", "_L3_epg_rq30_qp")
HALF_TAGS = ("_kv0.5r_h0.5_L3_epg_rq30", "_kv0.5r_h0.5_L3_epg_rq30_qp")
GPU_ONLY_LEFT_OUT = ["always-cloud-fcfs", "attentionstore-prefetch", "b7-edf-feasibility", "edf", "querystream-proactive"]
NBOOT, BSEED = 2000, 0

TEASER_ARMS = ["streamscout", "simplestream", "llf", "eco-llm", "mooncake", "b7-edf-feasibility", "edf",
               "kvflow-prefetch", "always-cloud-fcfs", "querystream-proactive", "attentionstore-prefetch",
               "lmcache", "warm-all-lru", "confidence-cascade"]


def load():
    d = pd.read_csv(CELLS)
    d = d[d.seed.isin(SEEDS)]
    d["mix"] = d.tag.map(lambda t: "3:11:2" if "c3-11-2" in t else "40:40:20")
    return d


def sysrows(d, arm, n, tags, mix="40:40:20", seeds=SEEDS):
    s = d[(d.row_kind == "system") & (d.arm == arm) & (d.n_devices == n) & d.tag.isin(tags) & (d.mix == mix)
          & d.seed.isin(seeds) & d.pooled_correct.notna()]
    return s.sort_values("seed")


def devrow(d, srow):
    """Device-only row of the same cell (same run_dir basename of the system row's cell)."""
    s = d[(d.row_kind == "device") & (d.arm == DEVICE) & (d.n_devices == srow.n_devices) & (d.tag == srow.tag)
          & (d.seed == srow.seed) & (d.run_dir == srow.run_dir)]
    return s.iloc[0] if len(s) else None


def prov(r, **kw):
    out = {"status": ps.arm_status(r["arm"], "valid"), "arm": r["arm"], "seed": int(r["seed"]),
           "n_devices": int(r["n_devices"]), "tag": r["tag"], "run_dir": r["run_dir"],
           "run_commit": r["run_commit"], "pipeline_sha": r["pipeline_sha"],
           "pooled_correct": r["pooled_correct"], "pooled_n": r["pooled_n"]}
    out.update(kw)
    return out


def lab(arm, mode, seeds=None):
    if arm == COVEX:
        s = "COVEX" if mode == "agg" else r"\textbf{COVEX}"
    elif arm == DEVICE:
        s = "On-device only"
    else:
        s = fc.label(arm, mode)
    if seeds is not None and len(seeds) < 4:
        s += f" ({len(seeds)} seeds)"
    return s


def color(arm):
    return fc.color(arm)


def finish(stem):
    fc.finish(stem)
    ps.compile_preview  # noqa: B018  (compiled inside fc.finish)


def add_json(stem, **kw):
    j = ps.OUTDIR / f"{stem}.rows.json"
    dd = json.loads(j.read_text())
    dd.update(kw)
    j.write_text(json.dumps(dd, indent=1, default=str))


def legend_handles():
    from matplotlib.patches import Patch
    return [Patch(facecolor=fc.CLASS_COLOR["covex"], edgecolor="none", label=COVEX_LABEL),
            Patch(facecolor=fc.CLASS_COLOR["stateful"], edgecolor="none", label="Stateful"),
            Patch(facecolor=fc.CLASS_COLOR["stateless"], edgecolor="none", label="Stateless"),
            Patch(facecolor=fc.CLASS_COLOR["device"], edgecolor="none", label="On-device only")]


# ------------------------------------------------------------------ F01 teaser
def teaser():
    import canon
    E = canon.E
    d = load()
    cov = sysrows(d, COVEX, 16, STD_TAGS)
    assert list(cov.seed) == SEEDS
    rundir = {}
    for arm in [COVEX] + TEASER_ARMS:
        for _, r in sysrows(d, arm, 16, STD_TAGS).iterrows():
            rundir[(arm, int(r.seed))] = r.run_dir
    orig = E.cell_dir
    E.cell_dir = lambda a, s: (str(REPO / rundir[(a, int(s))]), False) if (a, int(s)) in rundir else (None, False)
    units, dev_units = {}, {}
    for (arm, s) in rundir:
        u = canon.collect_units(arm, s)
        if not u:
            continue
        units.setdefault(arm, {}).update({(s,) + k: v for k, v in u.items()})
    for s in SEEDS:
        dev_units.update({(s,) + k: v for k, v in canon.collect_units(COVEX, s, device_only=True).items()})
    E.cell_dir = orig
    # cross-check units against the committed per-cell pooled_correct
    for arm in units:
        for _, r in sysrows(d, arm, 16, STD_TAGS).iterrows():
            tot = sum(v for k, v in units[arm].items() if k[0] == r.seed)
            assert tot == r.pooled_correct, (arm, r.seed, tot, r.pooled_correct)
    for _, r in cov.iterrows():
        dr = devrow(d, r)
        assert sum(v for k, v in dev_units.items() if k[0] == r.seed) == dr.pooled_correct

    def diff(arm, seeds):
        keys = [k for k in units[arm] if k[0] in seeds and k in dev_units]
        a = np.array([units[arm][k] for k in keys], float)
        b = np.array([dev_units[k] for k in keys], float)
        return keys, a, b

    def clustered(keys, vals):
        qs = sorted({k[1:] for k in keys}); idx = {q: i for i, q in enumerate(qs)}
        cs = np.bincount(np.array([idx[k[1:]] for k in keys]), weights=vals, minlength=len(qs))
        rng = np.random.default_rng(BSEED)
        dr = rng.integers(0, len(qs), size=(NBOOT, len(qs)))
        bs = cs[dr].sum(axis=1)
        return float(vals.sum()), [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]

    rows = []
    for arm in [COVEX] + TEASER_ARMS:
        have = [s for s in SEEDS if (arm, s) in rundir and any(k[0] == s for k in units.get(arm, {}))]
        if not have:
            continue
        keys, a, b = diff(arm, set(have))
        dv, ci = clustered(keys, a - b)
        info = {"arm": arm, "class": "covex" if arm == COVEX else ps.arm_class(arm), "seeds": have,
                "diff": int(round(dv)), "ci95": [round(x, 2) for x in ci], "n_units": len(keys)}
        if arm != COVEX:
            k2 = [k for k in keys if k in units[COVEX]]
            dd = np.array([units[COVEX][k] - units[arm][k] for k in k2], float)
            pv, pci = clustered(k2, dd)
            info["paired_covex_minus_this"] = {"diff": int(pv), "ci95": [round(x, 2) for x in pci], "n_units": len(k2),
                                               "excludes_zero": bool(pci[0] > 0)}
        rows.append(info)
    rows.sort(key=lambda r: -r["diff"])
    assert rows[0]["arm"] == COVEX
    base = [r for r in rows if r["arm"] != COVEX]
    top = max(r["diff"] for r in base)
    ratio = rows[0]["diff"] / top
    topn = [ps.display(r["arm"]) for r in base if r["diff"] == top]
    n = len(rows)
    xmax = max(r["diff"] for r in rows)

    def build(fig, mode):
        from matplotlib.patches import Patch
        ax = fig.add_axes([0.35, 0.31, 0.61, 0.57])
        ys = np.arange(n)[::-1]
        for y, r in zip(ys, rows):
            ax.barh(y, r["diff"], height=0.6, color=fc.color(r["arm"]), edgecolor="none", linewidth=0)
            v = f"+{r['diff']}" if r["diff"] >= 0 else (f"$-${abs(r['diff'])}" if mode == "pgf" else f"-{abs(r['diff'])}")
            if r["arm"] == COVEX and mode == "pgf":
                v = r"\textbf{" + v + "}"
            ax.text(max(r["diff"], 0) + xmax * 0.02, y, v, va="center", ha="left", fontsize=ps.FS_TEXT, color=INK,
                    fontweight="bold" if r["arm"] == COVEX else "normal")
        ax.set_yticks([])
        labs = []
        for r in rows:
            sl = lab(r["arm"], mode)
            if r["arm"] != COVEX and len(r["seeds"]) < 4:
                sl += f" ({len(r['seeds'])} seeds)"
            labs.append(sl)
        fc.right_labels(ax, ys, labs, [r["arm"] == COVEX for r in rows], fs=ps.FS_TEXT, x=-0.012)
        ax.axvline(0, color=INK, lw=0.6, zorder=2)
        ax.set_xlim(-0.1 * xmax, xmax * 1.15)
        ax.set_ylim(-0.6, n - 0.4 + 0.5)
        ps.style_axes(ax)
        ax.tick_params(axis="x", length=2, color=INK)
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_color(INK); ax.spines["bottom"].set_linewidth(0.6)
        ax.set_xlabel("Additional correct answers\nover the on-device model", fontsize=ps.FS_AXLABEL, color=INK, labelpad=3)
        yA = n - 1 + 0.72
        ax.annotate("", xy=(rows[0]["diff"], yA), xytext=(top, yA),
                    arrowprops=dict(arrowstyle="<->", color=INK, lw=0.6, shrinkA=0, shrinkB=0))
        rt = f"{ratio:.1f}$\\times$" if mode == "pgf" else f"{ratio:.1f}x"
        ax.text((rows[0]["diff"] + top) / 2, yA + 0.12, rt, ha="center", va="bottom", fontsize=ps.FS_TEXT, color=INK,
                fontweight="bold")
        fig.legend(handles=legend_handles()[:3], loc="lower center", ncol=2, frameon=False, fontsize=ps.FS_TEXT,
                   handlelength=1.0, handletextpad=0.4, columnspacing=1.0, borderaxespad=0.1, labelcolor=INK)

    prow = []
    for arm in [COVEX] + [r["arm"] for r in base]:
        for _, r in sysrows(d, arm, 16, STD_TAGS).iterrows():
            if int(r.seed) in next(x["seeds"] for x in rows if x["arm"] == arm):
                prow.append(prov(r))
    for _, r in cov.iterrows():
        prow.append(prov(devrow(d, r)))
    statuses = [p["status"] for p in prow]
    body = (f"Correct, on-time answers gained over the on-device model, summed over the evaluated seeds (robot and "
            f"single-shot questions; dashcam is not counted). COVEX extracts {ratio:.1f}$\\times$ the gain of the best "
            f"baseline ({', '.join(topn)}); every paired question-clustered 95\\% interval of COVEX minus a baseline "
            f"{'excludes' if all(r['paired_covex_minus_this']['excludes_zero'] for r in base) else 'does not always exclude'} zero.")
    ps.save_figure(build, "F01_intro_teaser", ps.SINGLE_IN, 3.0, statuses, prow, body,
                   extra="COVEX candidate (pre-freeze), seeds 4-7")
    add_json("F01_intro_teaser", covex_arm=COVEX, seeds=SEEDS, systems=rows, ratio=round(ratio, 2),
             best_baseline_value=top, best_baseline=topn,
             eco_llm_note="eco-llm seed 5 standard cell has no scorable row, so ECO-LLM uses 3 seeds",
             placeholder="regenerate on held-out seeds 1-3 after the freeze")
    finish("F01_intro_teaser")
    return {"rows": [(r["arm"], r["diff"], r["seeds"]) for r in rows], "ratio": round(ratio, 2)}


# ------------------------------------------------------------------ F1 headline
def headline():
    d = load()
    arms = [COVEX] + [a for a in ps.BASELINE_ARMS]
    recs = []
    prow = []
    for arm in arms:
        s = sysrows(d, arm, 16, STD_TAGS)
        if arm == DEVICE or not len(s):
            continue
        recs.append({"arm": arm, "seeds": [int(x) for x in s.seed],
                     "robot": s.robot_correct.sum() / s.robot_n.sum(),
                     "ss": s.ss_correct.sum() / s.ss_n.sum(),
                     "dash": s.dash_attain_per_episode.mean(),
                     "pooled": s.pooled_correct.sum() / s.pooled_n.sum(),
                     "pooled_seed": [float(x) for x in s.pooled_correct / s.pooled_n]})
        prow += [prov(r) for _, r in s.iterrows()]
    cs = sysrows(d, COVEX, 16, STD_TAGS)
    dv = [devrow(d, r) for _, r in cs.iterrows()]
    dvd = pd.DataFrame(dv)
    recs.append({"arm": DEVICE, "seeds": SEEDS, "robot": dvd.robot_correct.sum() / dvd.robot_n.sum(),
                 "ss": dvd.ss_correct.sum() / dvd.ss_n.sum(), "dash": dvd.dash_attain_per_episode.mean(),
                 "pooled": dvd.pooled_correct.sum() / dvd.pooled_n.sum(),
                 "pooled_seed": [float(x) for x in dvd.pooled_correct / dvd.pooled_n]})
    prow += [prov(r) for r in dv]
    recs.sort(key=lambda r: -r["pooled"])
    n = len(recs)
    panels = [("robot", "Robot correct\nby deadline"), ("ss", "Single-shot correct\nby deadline"),
              ("dash", "Dashcam alert\nattainment"), ("pooled", "Pooled correct\n(robot + single-shot)")]

    def build(fig, mode):
        ys = np.arange(n)[::-1]
        w, gap, left = 0.175, 0.03, 0.20
        for i, (key, title) in enumerate(panels):
            ax = fig.add_axes([left + i * (w + gap), 0.20, w, 0.70])
            for y, r in zip(ys, recs):
                ax.barh(y, r[key], height=0.62, color=color(r["arm"]), edgecolor="none")
                ax.text(r[key] + 0.015, y, f"{r[key]:.2f}", va="center", ha="left", fontsize=6.0, color=INK,
                        fontweight="bold" if r["arm"] == COVEX else "normal")
            ax.set_xlim(0, 1.18); ax.set_ylim(-0.6, n - 0.4)
            ax.set_xticks([0, 0.5, 1.0]); ax.set_xticklabels(["0", "0.5", "1"])
            ax.set_yticks([])
            ps.style_axes(ax)
            ax.spines["left"].set_color(INK); ax.spines["bottom"].set_color(INK)
            ax.set_xlabel(title, fontsize=ps.FS_AXLABEL, color=INK, labelpad=2)
            if i == 0:
                fc.right_labels(ax, ys, [lab(r["arm"], mode, r["seeds"] if r["arm"] != DEVICE else None) for r in recs],
                                [r["arm"] == COVEX for r in recs], fs=ps.FS_TEXT, x=-0.03)
        fig.legend(handles=legend_handles(), loc="lower center", ncol=4, frameon=False, fontsize=ps.FS_TEXT,
                   handlelength=1.0, handletextpad=0.4, columnspacing=1.2, borderaxespad=0.1, labelcolor=INK)

    statuses = [p["status"] for p in prow]
    cv = next(r for r in recs if r["arm"] == COVEX)
    body = ("Normal operation, 16 devices, 1$\\times$ memory, 3.0 s deadline, 30 s re-ask. Fraction of questions answered "
            "correctly by the deadline for robot and single-shot questions, per-episode dashcam alert attainment, and the "
            "pooled robot plus single-shot fraction, summed over seeds 4 to 7 (dashcam: mean over seeds). "
            f"COVEX pools {cv['pooled']:.2f}; the on-device model alone has no dashcam delivery path and scores 0 there.")
    ps.save_figure(build, "F1_headline", ps.DOUBLE_IN, 3.1, statuses, prow, body,
                   extra="COVEX candidate (pre-freeze), seeds 4-7")
    add_json("F1_headline", summary=recs,
             placeholder="regenerate on held-out seeds 1-3 after the freeze")
    finish("F1_headline")
    return [(r["arm"], round(r["pooled"], 3), r["seeds"]) for r in recs]


# ------------------------------------------------------------------ F8 memory
def memory():
    d = load()
    arms = [COVEX, "confidence-cascade", "eco-llm", "llf", "mooncake", "simplestream"]
    recs, prow = [], []
    for arm in arms:
        a = sysrows(d, arm, 16, STD_TAGS)
        b = sysrows(d, arm, 16, HALF_TAGS)
        seeds = sorted(set(a.seed) & set(b.seed))
        a, b = a[a.seed.isin(seeds)], b[b.seed.isin(seeds)]
        recs.append({"arm": arm, "seeds": [int(x) for x in seeds],
                     "full": a.pooled_correct.sum() / a.pooled_n.sum(), "half": b.pooled_correct.sum() / b.pooled_n.sum(),
                     "full_seed": [float(x) for x in a.pooled_correct / a.pooled_n],
                     "half_seed": [float(x) for x in b.pooled_correct / b.pooled_n]})
        prow += [prov(r, condition="1x") for _, r in a.iterrows()] + [prov(r, condition="kv0.5r_h0.5") for _, r in b.iterrows()]
    cs = sysrows(d, COVEX, 16, STD_TAGS)
    dvd = pd.DataFrame([devrow(d, r) for _, r in cs.iterrows()])
    devf = dvd.pooled_correct.sum() / dvd.pooled_n.sum()
    prow += [prov(r, condition="1x") for _, r in dvd.iterrows()]
    n = len(recs)
    statuses = [p["status"] for p in prow]

    def build(fig, mode):
        from matplotlib.patches import Patch
        ax = fig.add_axes([0.40, 0.36, 0.57, 0.52])
        ys = np.arange(n)[::-1] * 1.0
        h = 0.34
        for y, r in zip(ys, recs):
            c = color(r["arm"])
            ax.barh(y + h / 2, r["full"], height=h, color=c, edgecolor="none")
            ax.barh(y - h / 2, r["half"], height=h, color=c, edgecolor="white", hatch="////", linewidth=0)
            for v, yy, ss in ((r["full"], y + h / 2, r["full_seed"]), (r["half"], y - h / 2, r["half_seed"])):
                ax.text(v + 0.012, yy, f"{v:.2f}", va="center", ha="left", fontsize=6.0, color=INK)
        ax.axvline(devf, color=fc.CLASS_COLOR["device"], lw=0.9, ls="--", zorder=3)
        ax.set_xlim(0, 0.85)
        ax.set_ylim(-0.7, n - 0.3)
        ax.set_yticks([])
        ps.style_axes(ax)
        ax.spines["left"].set_color(INK); ax.spines["bottom"].set_color(INK)
        ax.set_xlabel("Pooled correct-by-deadline fraction", fontsize=ps.FS_AXLABEL, color=INK, labelpad=2)
        fc.right_labels(ax, ys, [lab(r["arm"], mode, r["seeds"]) for r in recs], [r["arm"] == COVEX for r in recs], fs=ps.FS_TEXT, x=-0.03)
        hs = [Patch(facecolor="#9A9A9A", edgecolor="none", label="1$\\times$ memory" if mode == "pgf" else "1x memory"),
              Patch(facecolor="#9A9A9A", edgecolor="white", hatch="////", linewidth=0, label="GPU and host memory halved"),
              plt_line(fc.CLASS_COLOR["device"], "On-device only"),
              Patch(facecolor=fc.CLASS_COLOR["covex"], edgecolor="none", label=COVEX_LABEL)]
        fig.legend(handles=hs, loc="lower left", bbox_to_anchor=(0.12, 0.0), ncol=1, frameon=False, fontsize=ps.FS_TEXT,
                   handlelength=1.4, labelspacing=0.25, handletextpad=0.4, borderaxespad=0.1, labelcolor=INK)

    left_out = ", ".join(ps.display(a) for a in GPU_ONLY_LEFT_OUT)
    body = ("Halving GPU and host memory (kv0.5r\\_h0.5) against the standard 1$\\times$ condition, 16 devices, 3.0 s "
            "deadline. Bars: pooled robot plus single-shot correct-by-deadline fraction over seeds 4 to 7; ticks mark the "
            "four per-seed values; the dashed line is the on-device model. Bar fill shows class (blue COVEX candidate, "
            "dark grey stateful, light grey stateless).")
    extra = (f"COVEX candidate (pre-freeze), seeds 4-7. Left out: {left_out}, because their memory cells are the "
             "GPU-only kv0.5 condition (host not halved), an older and different condition")
    ps.save_figure(build, "F8_memory", ps.SINGLE_IN, 3.3, statuses, prow, body, extra=extra)
    add_json("F8_memory", summary=recs, device_only_pooled_1x=devf, left_out_gpu_only_kv0_5=GPU_ONLY_LEFT_OUT,
             placeholder="regenerate on held-out seeds 1-3 after the freeze")
    finish("F8_memory")
    return [(r["arm"], round(r["full"], 3), round(r["half"], 3), r["seeds"]) for r in recs]


def plt_line(color_, label):
    from matplotlib.lines import Line2D
    return Line2D([0], [0], color=color_, lw=0.9, ls="--", label=label)


# ------------------------------------------------------------------ F9 fleet load
def fleet():
    d = load()
    arms = [COVEX, "confidence-cascade", "eco-llm", "llf", "mooncake", "simplestream", "streamscout"]
    ns = [8, 12, 16, 20, 24, 32]
    series = {}   # (arm, mix) -> [(n, frac, seed_list, rows)]
    prow = []
    for arm in arms:
        for mix in ("40:40:20", "3:11:2"):
            pts = []
            for n in ns:
                tags = STD_TAGS if mix == "40:40:20" else tuple(t.replace("_L3", "_c3-11-2_L3", 1) for t in STD_TAGS)
                # seed 4 only: the only seed present at every n (single-seed points, stated in the caption)
                s = sysrows(d, arm, n, tags, mix=mix, seeds=[4])
                if len(s):
                    r = s.iloc[0]
                    pts.append((n, r.pooled_correct / r.pooled_n))
                    prow.append(prov(r, mix=mix))
            if pts:
                series[(arm, mix)] = pts
    statuses = [p["status"] for p in prow]

    MK = {COVEX: "o", "confidence-cascade": "^", "eco-llm": "v", "llf": "D", "mooncake": "P", "simplestream": "X",
          "streamscout": "s"}

    def build(fig, mode):
        from matplotlib.lines import Line2D
        ax = fig.add_axes([0.19, 0.40, 0.78, 0.50])
        for (arm, mix), pts in series.items():
            xs, ys = zip(*pts)
            c = color(arm)
            c = "#9A9A9A" if c == fc.CLASS_COLOR["stateless"] else c
            lw = 1.4 if arm == COVEX else 0.8
            ms = 4.0 if arm == COVEX else 3.2
            if mix == "40:40:20":
                ax.plot(xs, ys, "-", color=c, lw=lw, marker=MK[arm], ms=ms, zorder=3 if arm != COVEX else 5)
            else:
                ax.plot(xs, ys, "--", color=c, lw=lw, marker=MK[arm], ms=ms, mfc="white", mew=0.8,
                        zorder=3 if arm != COVEX else 5)
        ax.set_xticks(ns)
        ax.set_xlim(7, 33)
        ax.set_ylabel("Pooled correct\nby deadline", fontsize=ps.FS_AXLABEL, color=INK, labelpad=2)
        ax.set_xlabel("Devices", fontsize=ps.FS_AXLABEL, color=INK, labelpad=2)
        ps.style_axes(ax)
        ax.spines["left"].set_color(INK); ax.spines["bottom"].set_color(INK)
        ax.yaxis.grid(True, color=ps.COLORS["grid"], lw=0.4)
        hs = [Line2D([0], [0], color=fc.CLASS_COLOR["covex"], lw=1.4, marker="o", ms=4, label=COVEX_LABEL)]
        for arm in arms[1:]:
            nm = fc.label(arm, "agg") if mode == "agg" else ps.display(arm)
            c = fc.color(arm)
            c = "#9A9A9A" if c == fc.CLASS_COLOR["stateless"] else c
            hs.append(Line2D([0], [0], color=c, lw=0.8, marker=MK[arm], ms=3.2, label=nm))
        hs += [Line2D([0], [0], color="#555555", lw=0.8, ls="-", label="40:40:20 mix"),
               Line2D([0], [0], color="#555555", lw=0.8, ls="--", label="3:11:2 mix, own series")]
        fig.legend(handles=hs, loc="lower center", ncol=2, frameon=False, fontsize=ps.FS_TEXT, handlelength=2.0,
                   columnspacing=1.0, labelspacing=0.25, borderaxespad=0.1, labelcolor=INK)

    body = ("Pooled robot plus single-shot correct-by-deadline fraction against fleet size, seed 4 only (the only seed run "
            "at every size), 1$\\times$ memory, 3.0 s deadline. Solid lines: the 40:40:20 device mix. Dashed lines: the "
            "3:11:2 mix, a different workload, plotted as its own series and never joined to the 40:40:20 series. "
            "COVEX has a 40:40:20 cell at 16 devices only and a 3:11:2 cell at 20 devices only, so it appears as isolated "
            "points. Marker shape identifies the arm; open markers mark the 3:11:2 series.")
    ps.save_figure(build, "F9_fleet_load", ps.SINGLE_IN, 3.4, statuses, prow, body,
                   extra="COVEX candidate (pre-freeze), seed 4 only (single seed)")
    add_json("F9_fleet_load", series={f"{a}|{m}": pts for (a, m), pts in series.items()},
             placeholder="regenerate on held-out seeds 1-3 after the freeze")
    finish("F9_fleet_load")
    return {f"{a}|{m}": [(n, round(v, 3)) for n, v in pts] for (a, m), pts in series.items()}


if __name__ == "__main__":
    want = sys.argv[1:] or ["F01_intro_teaser", "F1_headline", "F8_memory", "F9_fleet_load"]
    fn = {"F01_intro_teaser": teaser, "F1_headline": headline, "F8_memory": memory, "F9_fleet_load": fleet}
    for w in want:
        print(w, json.dumps(fn[w](), default=str)[:1500])
