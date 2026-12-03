"""v4.16 figures: ablation with eager warming, prediction accuracy (appendix), per-device service (appendix).

usage: FIGS_REPO=<checkout> FIGS_WORK=<private mirror dir> python3 -I build_v416.py [--a4-rows <a4_rows.json>]
Read-only on every cell. Cells and scorer code are mirrored from one pinned origin/main sha into FIGS_WORK/root
(through final/fdata); no cell is added to the branch. Definitions: A2 and R3 in
research/d356_reports/a2_prediction_accuracy.md, A4 in research/d356_reports/a4_per_device.md,
E41 in research/d356_reports/r1_planner_vs_warm.md. Any reproduction mismatch raises.
"""
import argparse
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ["FIGS_REPO"]
WORK = os.environ["FIGS_WORK"]
os.environ["FIGS_OUT"] = os.path.join(REPO, "figures/paper/selected_v4")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "../selected_v4"))

import numpy as np  # noqa: E402

import figs_v4 as G  # noqa: E402
import v4lib as V  # noqa: E402
import fdata  # noqa: E402
import matplotlib  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

PIN = "2b9d21e08587c8cbbe0080239b590e51d7cdb13d"
fdata._SHA = PIN
OUT = os.environ["FIGS_OUT"]
PDIR = os.path.join(OUT, "panels")
F, COLOR = V.F, V.COLOR

TAIL = "1200s_h27_3t"
SEEDS = (4, 5, 7)
MEMS = (("full", "L3_epg_rq30"), ("half", "kv0.5r_h0.5_L3_epg_rq30"))
EAGER = "covex-v6-fair-final-r1-simplewarm"
COVEX = "covex-v6-fair-final-cand-tl"
PREDLOG = f"covex-v6-fair-final-cand-tl-predlog_n32_s4_{TAIL}_L3_epg_rq30_qp_d356"
A2_CELLS = [f"{COVEX}_n32_s{s}_{TAIL}_L3_epg_rq30_qp_d356" for s in SEEDS]


def abl_name(arm, s, tag):
    sfx = "_qp_d356" if arm in (COVEX, EAGER) else "_d356"
    return f"{arm}_n32_s{s}_{TAIL}_{tag}{sfx}"


def a4_cell(system, n, s):
    base = f"_n{n}_s{s}_{TAIL}_L3_epg_rq30"
    if system == "covex":
        return COVEX + base + ("_qp_actionfix" if (n, s) == (16, 4) else "_qp_d356")
    if system == "mooncake-v3":
        return "mooncake-v3" + base + ("" if (n, s) == (16, 4) else "_d356")
    return system + base + "_d356"


SYSTEMS = ["covex", "mooncake-v3", "confidence-cascade", "llf"]
FIG1_CELLS = [abl_name(a, s, t) for _, t in MEMS for a in G.ABL_ORDER + [EAGER, "mooncake-v3"] for s in SEEDS]
FIG2_CELLS = A2_CELLS + [PREDLOG]
FIG3_CELLS = [a4_cell(k, n, s) for n in (16, 32) for s in SEEDS for k in SYSTEMS]
for _c in FIG1_CELLS + FIG2_CELLS + FIG3_CELLS:
    fdata.allowed().add(__import__("re").sub(r"_s\d+_", "_sN_", _c))

VALIDITY = {}


def check_valid(name):
    ok, c = fdata.valid(name)
    VALIDITY[name] = dict(err=c.get("err"), run_valid=c.get("run_valid"), digests_equal=c.get("digests_equal"), n_errors=c.get("n_errors"))
    if not ok:
        raise RuntimeError(f"STOP: invalid cell {name}: {VALIDITY[name]}")


def must(label, got, want):
    flag = "ok" if got == want else "MISMATCH"
    print(f"  {label}: {got} (expected {want}) {flag}")
    if got != want:
        raise RuntimeError(f"STOP: reproduction mismatch, {label}: got {got}, expected {want}")


# ---------------------------------------------------------------- drawing helpers
def save_panel(fg, name, rows_meta, below=0.005):
    base = os.path.join(PDIR, name)
    fg.canvas.draw()
    rend = fg.canvas.get_renderer()
    bb = fg.get_tightbbox(rend)
    W, H = fg.get_size_inches()
    if bb.x0 < -0.005 or bb.y0 < -below or bb.x1 > W + 0.005 or bb.y1 > H + 0.005:
        raise RuntimeError(f"{name}: ink outside the panel box {bb.bounds} for {W} x {H}")
    fg.savefig(base + ".pgf", transparent=True)
    fg.savefig(base + ".pdf")
    fg.savefig(base + ".png", dpi=300)
    json.dump(dict(panel_file=name, origin_main_sha=PIN, size_in=[round(float(W), 4), round(float(H), 4)], **rows_meta),
              open(base + ".rows.json", "w"), indent=1, default=float)
    print(f"  wrote {name} {W:.3f} x {H:.3f} in")
    plt.close(fg)


# ---------------------------------------------------------------- figure 1
ABL4 = G.ABL_ORDER + [EAGER]
EXPECT1 = {"full": ["43.3", "75.3", "84.3", "69.3"], "half": ["39.7", "42.0", "53.7", "17.7"]}
C_COVEX = G.ABL_COL[COVEX]
NAMES4 = {**G.ABL_LABELS, COVEX: "COVEX", EAGER: "COVEX with eager warming"}


def fig1_data():
    data = {}
    for mem, tag in MEMS:
        for arm in ABL4 + ["mooncake-v3"]:
            for s in SEEDS:
                name = abl_name(arm, s, tag)
                check_valid(name)
                data[(mem, arm, s)] = (fdata.score(name)["gain"], name)
    for (mem, arm), exp in G.ABL_EXPECT.items():
        got = {s: data[(mem, arm, s)][0] for s in SEEDS}
        if got != exp:
            raise RuntimeError(f"STOP: {arm} {mem} per-seed gains differ from the existing panel: {got} vs {exp}")
    prev = json.load(open(os.path.join(PDIR, "Fig08_d.rows.json")))
    old = sorted({r["cell"] for r in prev["rows"] if r.get("series", "").startswith("COVEX") and r.get("cell")})
    comp = sorted(abl_name(COVEX, s, t) for _, t in MEMS for s in SEEDS)
    if old != comp:
        raise RuntimeError(f"STOP: existing COVEX bar cells differ from the E41 comparator cells: {old} vs {comp}")
    print("  existing panel COVEX cells equal the E41 comparator cells (cand-tl _qp_d356): ok")
    return data


def bar_style(arm):
    if arm == EAGER:
        return dict(facecolor="white", edgecolor=C_COVEX, linewidth=0.6, hatch="////")
    return dict(facecolor=G.ABL_COL[arm], edgecolor=G.ABL_EDGE[arm], linewidth=0.6)


def fig1():
    print("Figure 1")
    data = fig1_data()
    G.fonts(True)
    PH, BOT, TOP = 0.95, 0.19, 0.05
    PW = 0.58
    for mem, tag in MEMS:
        means = [float(np.mean([data[(mem, a, s)][0] for s in SEEDS])) for a in ABL4]
        left = 0.48 if mem == "full" else 0.04
        W, H = left + PW + 0.03, BOT + PH + TOP
        fg = F.fig(W, H)
        ax = G.ax_in(fg, W, H, left, BOT, PW, PH)
        xs = [0.0, 1.0, 2.0, 3.35]
        bars = [ax.bar(x, max(m, 0), width=0.92, **bar_style(a)) for x, m, a in zip(xs, means, ABL4)]
        moon = [data[(mem, "mooncake-v3", s)][0] for s in SEEDS]
        mm = float(np.mean(moon))
        ax.hlines(mm, xs[0] - 0.46, xs[-1] + 0.46, color=COLOR["mooncake-v3"], ls="--", lw=1.5, zorder=5)
        ax.set_xlim(-0.55, 3.9)
        ax.set_xticks([(xs[0] + xs[-1]) / 2])
        ax.set_xticklabels(["Full mem." if mem == "full" else "Half mem."])
        ax.set_ylim(0, 100)
        ax.set_yticks([0, 50, 100])
        G.sty(ax)
        ax.tick_params(axis="x", length=0)
        if mem == "full":
            ax.set_ylabel("Gain (responses)", labelpad=3, loc="top")
            ax.text(0.04, 0.97, "(a)", transform=ax.transAxes, fontsize=G.FP, fontweight="bold", ha="left", va="top", zorder=8)
        else:
            ax.set_yticklabels([])
        drawn = [f"{b[0].get_height():.1f}" for b in bars]
        must(f"{mem} memory bar heights Base / + Evidence / COVEX / eager", drawn, EXPECT1[mem])
        print(f"  {mem} memory Mooncake line: {mm:.2f}")
        rows = [dict(series=NAMES4[a], memory=mem, seed=s, value=data[(mem, a, s)][0], cell=data[(mem, a, s)][1]) for a in ABL4 + ["mooncake-v3"] if a in NAMES4 for s in SEEDS]
        rows += [dict(series="Mooncake", memory=mem, seed=s, value=data[(mem, "mooncake-v3", s)][0], cell=data[(mem, "mooncake-v3", s)][1]) for s in SEEDS]
        rows += [dict(series=NAMES4[a], memory=mem, kind="mean", value=m) for a, m in zip(ABL4, means)] + [dict(series="Mooncake", memory=mem, kind="mean", value=mm)]
        save_panel(fg, f"Fig7_ablation_{mem}", dict(figure="Fig7_ablation", seeds=list(SEEDS), metric="gain over the device-only floor (figdata.cell_core), mean of seeds 4, 5, 7",
                                                    source_cells=sorted({r["cell"] for r in rows if r.get("cell")}), rows=rows))
    fig1_main(data)


# Size and plot box of the v4.15 Fig08_d panel.
MW, MH, MLEFT, MBOT, MPH = 1.744352, 1.138529, 0.440104, 0.168529, 0.95
# height in the file of the 100 gridline, and the panel letter position, as in the v4.15 Fig08_d pgf
M100, MLETTER = 1.063735, (0.488204, 1.080529)
# group centres in inches from the left file edge (Base, +Evid., COVEX, eager) and bar slot width
GX, SLOT = (0.540, 0.890, 1.290, 1.660), 0.075
TICKX = (0.540, 0.870, 1.310)


def fig1_main(data, name="Fig7_ablation"):
    """Main-text panel: the v4.15 Fig08_d grouping at its exact size, with eager warming as a fourth group.

    Four horizontal tick labels at 9.5 pt do not fit this width, so the eager label sits inside the axes above its group."""
    G.fonts(True)
    PW = MW - MLEFT - 0.004
    fg = F.fig(MW, MH)
    ax = G.ax_in(fg, MW, MH, MLEFT, MBOT, PW, MPH)
    gx = [x - MLEFT for x in GX]
    rows, heights, moon = [], {"full": [], "half": []}, {}
    for mi, (mem, _) in enumerate(MEMS):
        for x, arm in zip(gx, ABL4):
            vals = [data[(mem, arm, s)][0] for s in SEEDS]
            m = float(np.mean(vals))
            kw = dict(color="#2a6fdb", lw=0) if mem == "full" else dict(color="#C9D9F5", edgecolor="#2a6fdb", linewidth=0.6, hatch="////")
            bar = ax.bar(x + (mi - 0.5) * SLOT, m, width=SLOT * 0.94, **kw)
            heights[mem].append(f"{bar[0].get_height():.1f}")
            rows += [dict(series=NAMES4[arm], memory=mem, seed=s, value=data[(mem, arm, s)][0], cell=data[(mem, arm, s)][1]) for s in SEEDS]
            rows.append(dict(series=NAMES4[arm], memory=mem, kind="mean", value=m))
        mm = float(np.mean([data[(mem, "mooncake-v3", s)][0] for s in SEEDS]))
        moon[mem] = f"{mm:.2f}"
        off = (mi - 0.5) * SLOT
        for x0, x1 in ((gx[0], gx[2]), (gx[3], gx[3])):
            ax.hlines(mm, x0 + off - SLOT * 0.47, x1 + off + SLOT * 0.47, color=COLOR["mooncake-v3"], ls="--", lw=1.5, zorder=5)
        rows += [dict(series="Mooncake", memory=mem, seed=s, value=data[(mem, "mooncake-v3", s)][0], cell=data[(mem, "mooncake-v3", s)][1]) for s in SEEDS]
        rows.append(dict(series="Mooncake", memory=mem, kind="mean", value=mm))
    for mem, _ in MEMS:
        must(f"main panel {mem} memory bar heights Base / + Evidence / COVEX / eager", heights[mem], EXPECT1[mem])
    must("main panel Mooncake lines full / half", (moon["full"], moon["half"]), ("5.67", "6.00"))
    ax.set_xlim(0, PW)
    ax.set_xticks([x - MLEFT for x in TICKX])
    ax.set_xticklabels(["Base", "+Evid.", "COVEX"])
    ax.get_xticklabels()[2].set_fontweight("bold")
    ax.set_ylim(0, 100 * MPH / (M100 - MBOT))
    ax.set_yticks([0, 50, 100])
    ax.set_ylabel("Gain (responses)", labelpad=3, loc="top")
    G.sty(ax)
    ax.text((MLETTER[0] - MLEFT) / PW, (MLETTER[1] - MBOT) / MPH, "(a)", transform=ax.transAxes, fontsize=G.FP, fontweight="bold", ha="left", va="top", zorder=8)
    eager = ax.text(PW - 0.008, 76.0, "Eager", fontsize=G.FT, ha="right", va="bottom", zorder=8)
    fg.canvas.draw()
    rend = fg.canvas.get_renderer()
    eb = eager.get_window_extent(rend)
    hit = [p for p in ax.patches if p.get_window_extent(rend).overlaps(eb)]
    if hit or eb.x1 > ax.get_window_extent(rend).x1 + 0.5:
        raise RuntimeError("STOP: the eager label overlaps a bar or leaves the axes")
    tb = [t.get_window_extent(rend) for t in ax.get_xticklabels()] + [ax.get_yticklabels()[0].get_window_extent(rend)]
    order = [tb[3], tb[0], tb[1], tb[2]]
    gaps = [round((order[i + 1].x0 - order[i].x1) * 72 / fg.dpi, 2) for i in (1, 2)]
    zero = order[0]
    print(f"  tick label gaps pt (Base to +Evid., +Evid. to COVEX): {gaps}; y tick 0 overlaps Base: {zero.overlaps(order[1])}")
    if min(gaps) < 2.0 or zero.overlaps(order[1]):
        raise RuntimeError("STOP: tick labels collide at the v4.15 panel size")
    must("main panel size in", tuple(round(float(v), 6) for v in fg.get_size_inches()), (MW, MH))
    save_panel(fg, name, dict(figure=name, seeds=list(SEEDS), metric="gain over the device-only floor (figdata.cell_core), mean of seeds 4, 5, 7",
                                         source_cells=sorted({r["cell"] for r in rows if r.get("cell")}), rows=rows,
                                         notes=["main-text ablation panel at the v4.15 Fig08_d size", "solid bars full memory, hatched bars half memory, dashed lines Mooncake at each memory",
                                                "Eager is COVEX with eager warming; its label is inside the axes because four tick labels do not fit the width"]),
               below=0.0055)  # the top-aligned y label runs 0.005 in below the box, at the same position as in v4.15


# ---------------------------------------------------------------- figure 2
def pct(v, p):
    return float(np.percentile(v, p))


def a2_collect():
    lat = {"recall": [], "assistance": []}
    bel, strict_diff, per_cell, n_adm = [], 0, [], collections.Counter()
    for name in A2_CELLS:
        check_valid(name)
        req = fdata.jl(name, "request.jsonl.gz")
        book = {r["request_id"]: r for r in fdata.jl(name, "booking.jsonl.gz")}
        la = collections.defaultdict(list)
        for r in fdata.jl(name, "la_decisions.jsonl.gz"):
            la[r["query_id"]].append(r)
        n0 = {k: len(v) for k, v in lat.items()}
        for x in req:
            b = book[x["request_id"]]
            if b["kind"] != "recall":
                continue
            t = {"robo": "recall", "asst": "assistance"}[x["device_id"][:4]]
            c = [r for r in la[x["opportunity_id"]] if r["t"] <= x["t_submit"] + 1e-3]
            if not c:
                raise RuntimeError(f"STOP: no admission row for request {x['request_id']} of {name}")
            r = max(c, key=lambda r: r["eval_seq"])
            s = [q for q in la[x["opportunity_id"]] if q["t"] <= x["t_submit"]]
            strict_diff += (not s) or max(s, key=lambda q: q["eval_seq"])["eval_seq"] != r["eval_seq"]
            if r["decision"] != "CLOUD":
                continue
            n_adm[t] += 1
            if x["t_first_token"] is not None:
                lat[t].append(abs(x["t_first_token"] - x["t_submit"] - r["est_loadaware_s"]))
            if t == "recall" and x["cached_tokens"] is not None and x["prompt_tokens"]:
                bel.append(abs((b["est_tokens"] - b["booked_uncached"]) / b["est_tokens"] - x["cached_tokens"] / x["prompt_tokens"]))
        per_cell.append((name, {k: len(v) - n0[k] for k, v in lat.items()}))
    return lat, bel, strict_diff, per_cell, n_adm


def e43_collect():
    check_valid(PREDLOG)
    req = {r["request_id"]: r for r in fdata.jl(PREDLOG, "request.jsonl.gz")}
    lat, bel, n_adm = [], [], 0
    for p in fdata.jl(PREDLOG, "pred_log.jsonl.gz"):
        if p["kind"] != "monitor":
            continue
        n_adm += 1
        r = req[p["request_id"]]
        if r["t_first_token"] is not None:
            lat.append(abs(r["t_first_token"] - r["t_submit"] - p["est_first_token_s"]))
        if r["cached_tokens"] is not None and r["prompt_tokens"]:
            bel.append(abs(p["p_cached_frac"] - r["cached_tokens"] / r["prompt_tokens"]))
    return lat, bel, n_adm


PRED_STYLE = {"Alert": dict(color="#2a6fdb", ls="-", lw=1.3),
              "Assistance": dict(color="#6E6E6E", ls=(0, (4, 1.6)), lw=1.2),
              "Recall": dict(color="#1A1A1A", ls=(0, (1.1, 1.1)), lw=1.4)}


def cdf_xy(v, xmin, xmax):
    v = np.sort(np.asarray(v, float))
    n = len(v)
    k = int(np.searchsorted(v, xmin, side="right"))
    xs, ys = [xmin], [k / n]
    for i in range(k, n):
        if v[i] > xmax:
            break
        xs += [v[i], v[i]]
        ys += [ys[-1], (i + 1) / n]
    xs.append(xmax)
    ys.append(ys[-1])
    return np.array(xs), np.array(ys), k / n, float((v > xmax).sum() / n)


LEFT_L, LEFT_R, PW2, PH2, BOT2, TOP2 = 0.62, 0.07, 1.22, 1.25, 0.52, 0.06
RPAD = 0.08


def cdf_panel(name, letter, series, xlim, ticks, ticklabels, xlabel, left_panel, letter_at, meta):
    G.fonts(True)
    left = LEFT_L if left_panel else LEFT_R
    W, H = left + PW2 + RPAD, BOT2 + PH2 + TOP2
    fg = F.fig(W, H)
    ax = G.ax_in(fg, W, H, left, BOT2, PW2, PH2)
    clip = {}
    ax.set_xscale("log")
    for lab, v in series:
        xs, ys, below, above = cdf_xy(v, *xlim)
        ax.plot(xs, ys, **PRED_STYLE[lab])
        clip[lab] = dict(n=len(v), fraction_at_or_below_left_edge=round(below, 4), fraction_above_right_edge=round(above, 4), min=float(np.min(v)), max=float(np.max(v)),
                         zeros=int(np.sum(np.asarray(v) == 0)), values_sorted=[round(float(q), 7) for q in np.sort(v)])
    ax.set_xlim(*xlim)
    ax.set_ylim(0, 1.02)
    ax.set_xticks(ticks)
    ax.set_xticklabels(ticklabels)
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_yticks([0, 0.5, 1])
    ax.set_yticklabels(["0", "0.5", "1"] if left_panel else [])
    ax.set_xlabel(xlabel, labelpad=1, linespacing=1.0)
    if left_panel:
        ax.set_ylabel("Fraction of queries\nat or below", labelpad=2, linespacing=1.0)
    G.sty(ax)
    ax.text(letter_at[0], letter_at[1], letter, transform=ax.transAxes, fontsize=G.FP, fontweight="bold", ha=letter_at[2], va=letter_at[3], zorder=8)
    for lab, c in clip.items():
        print(f"  {name} {lab}: n {c['n']}, min {c['min']:.2g}, max {c['max']:.3g}, zeros {c['zeros']}, at or below left edge {c['fraction_at_or_below_left_edge']}, above right edge {c['fraction_above_right_edge']}")
    save_panel(fg, name, dict(meta, series=clip))


def fig2():
    print("Figure 2")
    lat, bel_r, strict, per_cell, n_a = a2_collect()
    alat, abel, n_adm = e43_collect()
    print(f"  admission join: requests whose row differs under strict t <= t_submit (A2 code allows 1 ms): {strict}")
    print(f"  per cell with a first token: {per_cell}")
    print(f"  counts: alerts admitted {n_adm}, with first token {len(alat)}, belief {len(abel)}; recall {len(lat['recall'])}, assistance {len(lat['assistance'])}, recall belief {len(bel_r)}")
    must("alerts admitted / with a first token", (n_adm, len(alat)), (6070, 6065))
    must("recall / assistance admitted pooled n32", (n_a["recall"], n_a["assistance"]), (486, 2007))
    must("recall / assistance with a first token pooled n32", (len(lat["recall"]), len(lat["assistance"])), (486, 2006))
    must("alert latency error median / p90 s", (f"{pct(alat, 50):.3f}", f"{pct(alat, 90):.3f}"), ("0.071", "0.247"))
    must("assistance latency error median / p90 s", (f"{pct(lat['assistance'], 50):.3f}", f"{pct(lat['assistance'], 90):.3f}"), ("0.115", "0.441"))
    must("recall latency error median / p90 s", (f"{pct(lat['recall'], 50):.3f}", f"{pct(lat['recall'], 90):.3f}"), ("0.266", "0.945"))
    print(f"  recall belief error median {pct(bel_r, 50):.4f} p90 {pct(bel_r, 90):.4f} p99 {pct(bel_r, 99):.4f}")
    must("recall belief error median", f"{pct(bel_r, 50):.3f}", "0.006")
    print(f"  alert belief error median {pct(abel, 50):.4f} p90 {pct(abel, 90):.4f} p99 {pct(abel, 99):.4f}")
    must("alert belief error median", f"{pct(abel, 50):.4f}", "0.0067")
    cdf_panel("AppPred_a", "(a)", [("Alert", alat), ("Assistance", lat["assistance"]), ("Recall", lat["recall"])],
              (0.003, 10.0), [0.01, 0.1, 1, 10], ["0.01", "0.1", "1", "10"], "First-token\nprediction error (s)", True, (0.04, 0.97, "left", "top"),
              dict(figure="AppPred", seeds=[4, 5, 7], source_cells=A2_CELLS + [PREDLOG], metric="absolute first-token prediction error, admitted queries with a first token"))
    cdf_panel("AppPred_b", "(b)", [("Alert", abel), ("Recall", bel_r)],
              (0.0001, 1.0), [0.0001, 0.001, 0.01, 0.1, 1], ["", "0.001", "", "0.1", "1"], "Residency belief error\n(fraction of history)", False, (0.04, 0.97, "left", "top"),
              dict(figure="AppPred", seeds=[4, 5, 7], source_cells=A2_CELLS + [PREDLOG], metric="absolute difference of residency belief and engine cached fraction"))


# ---------------------------------------------------------------- figure 3
RHO = {"recall": 0.90, "assistance": 0.90, "alert": 0.25}
SYSLAB = {"covex": "COVEX", "mooncake-v3": "Mooncake", "confidence-cascade": "Confidence cascade", "llf": "LLF"}


def a4_units(name, system, n, seed):
    check_valid(name)
    d = fdata.fetch(name)
    E = fdata.FD().C.E
    C = fdata.FD().C
    sys.path.insert(0, os.path.join(fdata.ROOT, "experiments/orchestration/live2"))
    import d179_rung2_verdict as VD
    score = E.load_cell(d)["score"]["score"]
    outs = VD._read_jsonl(os.path.join(d, "outcomes.jsonl"))
    reqs = VD._read_jsonl(os.path.join(d, "request.jsonl")) or VD._read_jsonl(os.path.join(d, "requests.jsonl"))
    deliv = VD._committed_delivery(outs, reqs)
    per = {}

    def get(dev, t):
        return per.setdefault(dev, dict(system=SYSLAB[system], n_dev_fleet=n, seed=seed, cell=name, device=dev, type=t, n=0, ontime=0))
    for r in score["robot_rows"]:
        x = get(r["device_id"], "recall")
        x["n"] += 1
        x["ontime"] += r["source_by_deadline"] == "cloud"
    corr = E.ss2_correctness()
    refused, present = C.refused_and_present(d)
    for o in E.read_jsonl_gz(os.path.join(d, "outcomes.jsonl")):
        if not str(o.get("device_id", "")).startswith("asst") or corr.get(o.get("question_id")) is None:
            continue
        x = get(o["device_id"], "assistance")
        x["n"] += 1
        x["ontime"] += (bool((o.get("cloud_payload") or {}).get("on_time")) or bool(o.get("within_L"))) and E.delivery_status(o, refused, present) == "delivered"
    for o in deliv.values():
        if VD._type_of(o.get("device_id")) != "alert":
            continue
        x = get(o["device_id"], "alert")
        x["n"] += 1
        x["ontime"] += VD._within(o, 1.0)
    for x in per.values():
        x["A"] = x["ontime"] / x["n"]
        x["meets"] = x["A"] >= RHO[x["type"]] - 1e-12
        x["score"] = 1.0 if x["meets"] else x["A"] / RHO[x["type"]]
        x["ontime"] = int(x["ontime"])
    return list(per.values())


def surv(scores):
    s = np.asarray(scores, float)
    n = len(s)
    pts = sorted(set([0.0, 1.0] + [float(v) for v in s]))
    ys = [float((s >= p).sum()) / n for p in pts]
    xs, yy = [pts[0]], [ys[0]]
    for i in range(1, len(pts)):
        xs += [pts[i - 1], pts[i]]
        yy += [ys[i], ys[i]]
    return np.array(xs), np.array(yy)


# top-left label position shared by both per-device panels: left edge and top of the label, inches from the axes lower left
DEV_LABEL = (0.245, 1.16)


def label_clearance(fg, ax, text):
    fg.canvas.draw()
    bb = text.get_window_extent(fg.canvas.get_renderer())
    best = 1e9
    for ln in ax.lines:
        p = ln.get_xydata()
        p = ax.transData.transform(p)
        u = np.linspace(0, 1, 600)[:, None]
        q = np.vstack([p[i] + u * (p[i + 1] - p[i]) for i in range(len(p) - 1)])
        dx = np.maximum(np.maximum(bb.x0 - q[:, 0], 0), q[:, 0] - bb.x1)
        dy = np.maximum(np.maximum(bb.y0 - q[:, 1], 0), q[:, 1] - bb.y1)
        best = min(best, float(np.hypot(dx, dy).min()) * 72 / fg.dpi - ln.get_linewidth() / 2)
    return best


def fig3(a4_ref):
    print("Figure 3")
    units = []
    for n in (16, 32):
        for s in SEEDS:
            for k in SYSTEMS:
                units += a4_units(a4_cell(k, n, s), k, n, s)
    if a4_ref:
        ref = json.load(open(a4_ref))["rows"]
        key = lambda r: (r["system"], r["n_dev_fleet"], r["seed"], r["device"], r["type"])
        R = {key(r): (r["n"], r["ontime"], bool(r["meets"])) for r in ref}
        M = {key(r): (r["n"], r["ontime"], bool(r["meets"])) for r in units}
        bad = [k for k in set(R) | set(M) if R.get(k) != M.get(k)]
        must(f"positive control, units differing from a4_rows.json (of {len(R)})", len(bad), 0)
    PW, PH, BOT, TOP = PW2, PH2, 0.20, 0.07
    want_meet = {16: (43, 24, 1, 18), 32: (37, 0, 0, 0)}
    want_zero = {16: (0, 2, 8, 13), 32: (3, 46, 48, 66)}
    for n, letter, name in ((16, "(a)", "AppDev_a"), (32, "(b)", "AppDev_b")):
        G.fonts(True)
        left_panel = n == 16
        left = LEFT_L if left_panel else LEFT_R
        W, H = left + PW + RPAD, BOT + PH + TOP
        fg = F.fig(W, H)
        ax = G.ax_in(fg, W, H, left, BOT, PW, PH)
        meet, zero, ser = [], [], {}
        for z, k in enumerate(SYSTEMS):
            u = [x for x in units if x["n_dev_fleet"] == n and x["system"] == SYSLAB[k]]
            if len(u) != 3 * n:
                raise RuntimeError(f"STOP: {len(u)} units for {k} at n{n}")
            sc = [x["score"] for x in u]
            xs, ys = surv(sc)
            ax.plot(xs, ys, color=COLOR[k], lw=1.8 if k == "covex" else 1.1, zorder=3 + (k == "covex"), solid_joinstyle="miter")
            meet.append(int(round(ys[-1] * len(u))))
            zero.append(len(u) - int(round(float(ys[np.searchsorted(xs, 0.0, side="right")]) * len(u))))
            if zero[-1] != sum(x["ontime"] == 0 for x in u):
                raise RuntimeError("STOP: zero units read from the curve differ from the unit table")
            ser[SYSLAB[k]] = dict(units=len(u), meeting_target=meet[-1], zero_on_time=zero[-1], x=[float(v) for v in xs], y=[float(v) for v in ys])
        must(f"n{n} units meeting target COVEX / Mooncake / cascade / LLF", tuple(meet), want_meet[n])
        must(f"n{n} units with zero on-time cloud responses COVEX / Mooncake / cascade / LLF", tuple(zero), want_zero[n])
        ax.set_xlim(-0.025, 1.025)
        ax.set_ylim(-0.025, 1.03)
        ax.set_xticks([0, 0.5, 1])
        ax.set_xticklabels(["0", "0.5", "1"])
        ax.set_yticks([0, 0.5, 1])
        ax.set_yticklabels(["0", "0.5", "1"] if left_panel else [])
        if left_panel:
            ax.set_ylabel("Fraction of devices\nat or above", labelpad=2, linespacing=1.0)
        G.sty(ax)
        t = ax.text(DEV_LABEL[0] / PW, DEV_LABEL[1] / PH, letter, transform=ax.transAxes, fontsize=G.FP, fontweight="bold", ha="left", va="top", zorder=8)
        clear = label_clearance(fg, ax, t)
        print(f"  {name} label {letter} at {DEV_LABEL} in from the axes lower left, smallest distance to a curve edge {clear:.2f} pt")
        if clear < 1.0:
            raise RuntimeError(f"STOP: label {letter} is not clear of the curves ({clear:.2f} pt)")
        cells = [a4_cell(k, n, s) for s in SEEDS for k in SYSTEMS]
        save_panel(fg, name, dict(figure="AppDev", seeds=list(SEEDS), n_devices=n, source_cells=cells, rho=RHO, series=ser,
                                  units=[x for x in units if x["n_dev_fleet"] == n]))


# ---------------------------------------------------------------- teaser, check only
PORTS = ("mooncake", "mooncake-v2-dedup")


def teaser_check():
    """Read-only check of the committed v4.15 teaser: bars drawn, per-cell gains and the ratio. Writes no teaser file."""
    print("Teaser check")
    prev = json.load(open(os.path.join(OUT, "Fig01_teaser.rows.json")))
    drawn, extra = [], []
    for r in prev["rows"]:
        if r.get("panel") not in ("a", "extra"):
            continue
        fdata.allowed().add(__import__("re").sub(r"_s\d+_", "_sN_", r["cell"]))
        check_valid(r["cell"])
        got = fdata.score(r["cell"])["gain"]
        if got != r["value"]:
            raise RuntimeError(f"STOP: teaser gain of {r['cell']} is {got}, panel rows say {r['value']}")
        (drawn if r["panel"] == "a" else extra).append((r["series"], got))
    print("  bars drawn:", ", ".join(f"{a} {v:+d}" for a, v in drawn))
    print("  in rows.json, not drawn:", ", ".join(f"{a} {v:+d}" for a, v in extra))
    must("teaser baselines drawn", len(drawn) - 1, 12)
    must("teaser Mooncake bars / superseded ports drawn", (sum("Mooncake" in a for a, _ in drawn), sum(a in PORTS for a, _ in drawn)), (1, 0))
    best = max((x for x in drawn if x[0] != "COVEX (ours)"), key=lambda x: x[1])
    cov = dict(drawn)["COVEX (ours)"]
    must("teaser COVEX / best baseline / ratio", (cov, best[0], best[1], f"{cov / best[1]:.1f}"), (67, "Mooncake", 25, "2.7"))
    pgf = open(os.path.join(OUT, "Fig01_teaser.pgf")).read()
    must("teaser pgf Mooncake labels / 2.7 annotation", (pgf.count("Mooncake~"), "2.7" in pgf), (1, True))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--a4-rows", default="")
    ap.add_argument("--only", default="1,2,3,teaser")
    a = ap.parse_args()
    failed = {}
    for k, fn in (("1", fig1), ("2", fig2), ("3", lambda: fig3(a.a4_rows)), ("teaser", teaser_check)):
        if k in a.only.split(","):
            try:
                fn()
            except Exception as e:
                import traceback
                traceback.print_exc()
                failed[k] = str(e)
    json.dump(VALIDITY, open(os.path.join(WORK, "validity.json"), "w"), indent=1)
    print("validity checked:", len(VALIDITY), "cells, all err null, run_valid true, digests_equal true" if all(v["err"] in (None, "") and v["run_valid"] is True and v["digests_equal"] is True for v in VALIDITY.values()) else "FAILURES")
    print("n_errors above zero:", {k: v["n_errors"] for k, v in VALIDITY.items() if v["n_errors"]})
    print("failed:", failed)
