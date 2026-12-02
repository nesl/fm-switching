"""selected_v4.2: paper layout rows with compact panels and larger text (9 pt labels and legends, 8.5 pt ticks). Each figure is one .pgf at its final size."""
import csv
import json
import os
import re

import numpy as np
import matplotlib.legend
import matplotlib.legend_handler

from v4lib import *  # noqa: F401,F403
import v4lib as V
import figs_m as M
import figs_v3a as A
from ffig import Rows, stat

FT, FL, FP = 8.5, 9.0, 10.0
RC_NEW = {"xtick.labelsize": FT, "ytick.labelsize": FT, "axes.labelsize": FL, "legend.fontsize": FL, "font.size": FL, "axes.titlesize": FL}
RC_OLD = {"xtick.labelsize": 7, "ytick.labelsize": 7, "axes.labelsize": 7, "legend.fontsize": 7, "font.size": 7, "axes.titlesize": 7}
matplotlib.rcParams.update(RC_NEW)


def fonts(big):
    global FT, FL, FP
    FT, FL, FP = (9.5, 10.0, 10.0) if big else (8.5, 9.0, 10.0)
    matplotlib.rcParams.update({"xtick.labelsize": FT, "ytick.labelsize": FT, "axes.labelsize": FL, "legend.fontsize": FL, "font.size": FL, "axes.titlesize": FL})
SINGLE, DOUBLE = 3.33, 7.0
ARMS = A.ORDER_A
LEG_ORDER = ["covex", "mooncake-v3", "confidence-cascade", "llf"]
DEV_C, CLOUD_C = F.COLOR["device-only"], "#4D4D4D"
LATE_GREY = "#9A9A9A"
HEIGHT_LOG = {}


class Stripes:
    def __init__(self, cols):
        self.cols = cols


class StripesHandler(matplotlib.legend_handler.HandlerBase):
    def create_artists(self, legend, orig, xd, yd, w, h, fs, trans):
        n = len(orig.cols)
        return [matplotlib.patches.Rectangle((xd + i * w / n, yd), w / n, h, facecolor=c, lw=0, transform=trans) for i, c in enumerate(orig.cols)]


matplotlib.legend.Legend.update_default_handler_map({Stripes: StripesHandler()})


class NoFit(Exception):
    pass


def ax_in(fg, W, H, left, bottom, w, h):
    return fg.add_axes([left / W, bottom / H, w / W, h / H])


def sty(ax, ygrid=True):
    ax.set_axisbelow(True)
    if ygrid:
        ax.yaxis.grid(True, color=F.GRID, lw=0.4)
    ax.tick_params(length=2, pad=1.5, labelsize=FT)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


def plabel(ax, s, dx_pt=30):
    ax.annotate(s, xy=(0, 1), xycoords="axes fraction", xytext=(0, 3), textcoords="offset points", fontsize=FP, fontweight="bold", ha="left", va="bottom")


def arm_row(fg, extra=None):
    hs, ls = V.arm_handles(LEG_ORDER)
    if extra:
        hs += [e[0] for e in extra]
        ls += [e[1] for e in extra]
    lg = fg.legend(hs, ls, loc="upper center", ncol=len(ls), bbox_to_anchor=(0.5, 1.0), frameon=False, fontsize=FL, columnspacing=1.3, handlelength=1.6, handletextpad=0.4, borderaxespad=0.0)
    V.bold_ours(lg.get_texts())
    return lg


def legend_inside(fg, ax, hs, ls, tag, **kw):
    kw.setdefault("hl", 1.1)
    kw.setdefault("cs", 0.7)
    fs = kw.pop("fs", FL)
    try:
        return V.legend_in(fg, ax, hs, ls, tag=tag, row_fallback=False, fs=fs, **kw)
    except RuntimeError:
        raise NoFit(tag)


def fit_height(build, h0, step=0.01, tries=120):
    h = h0
    for _ in range(tries):
        try:
            res = build(h)
            HEIGHT_LOG[res_key(build)] = (h0, h)
            return res, h
        except NoFit:
            plt.close("all")
            h = round(h + step, 3)
    raise RuntimeError("no height found for " + res_key(build))


def res_key(b):
    return getattr(b, "__name__", str(b))


def logs_ticks(ax):
    ax.set_yticks([1, 3, 10, 100])
    ax.set_yticklabels(["1s", "3s", "10s", "100s"])
    ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())


# ---------------------------------------------------------------- panels
def p_ttft_time(ax, seeds, rows, panel="a"):
    for arm in ARMS:
        per = [dlog.ttft_by_minute(K.cell(s, "n32", arm), width=60) for s in seeds]
        xs = [p[0] / 60 for p in per[0]]
        vals = [[per[k][i][1] for k in range(len(seeds))] for i in range(len(xs))]
        ok = [i for i, v in enumerate(vals) if all(q is not None for q in v)]
        for i in ok:
            for k, s in enumerate(seeds):
                rows.add(panel, arm, xs[i], vals[i][k], cell=K.cell(s, "n32", arm), seed=s, source="request.jsonl.gz t_first_token - t_submit, median per 60 s window of t_submit, requests with a first token", n_requests=per[k][i][2])
        ax.plot([xs[i] for i in ok], [stat(vals[i])[0] for i in ok], color=COLOR[arm], lw=1.1, marker="o", ms=1.8)
        if len(seeds) > 1:
            ax.fill_between([xs[i] for i in ok], [stat(vals[i])[1] for i in ok], [stat(vals[i])[2] for i in ok], color=COLOR[arm], alpha=0.18, lw=0)
    ax.set_yscale("log")
    for L, ls in ((1, "--"), (3, ":")):
        ax.axhline(L, color="#444", lw=0.6, ls=ls)
    logs_ticks(ax)
    ax.set_xlim(0, 20)
    ax.set_xlabel("Time (min)", labelpad=1)
    ax.set_ylabel("First-token time", labelpad=5)
    sty(ax)


def p_gain_fleet(ax, seeds, rows, panel="b"):
    cs = [("n16", 16), ("n20", 20), ("n24", 24), ("n32", 32)]
    neg = set()
    for arm in ARMS:
        g = [K.metric(seeds, c, arm, K.gain, rows, panel, n, arm, "gain over device-only (true value; drawn at zero when negative)") for c, n in cs]
        for (c, n), vs in zip(cs, g):
            if stat(vs)[0] < 0:
                neg.add(n)
        F.band(ax, [n for _, n in cs], [[max(v, 0) for v in vs] for vs in g], COLOR[arm], ms=2.2, lw=1.1)
    ax.set_ylim(0, None)
    ax.set_xlim(14.5, 33.5)
    ax.set_xticks([16, 24, 32])
    ax.set_xlabel("Number of devices", labelpad=1)
    ax.set_ylabel("Gain over\ndevice-only", labelpad=1)
    sty(ax)
    return sorted(neg)


def p_ttft_fleet(ax, seeds, rows, panel="c"):
    cs = [("n16", 16), ("n20", 20), ("n24", 24), ("n32", 32)]
    for arm in ARMS:
        t = [K.metric(seeds, c, arm, K.median_ttft, rows, panel, n, arm, "median first-token time s") for c, n in cs]
        F.band(ax, [n for _, n in cs], t, COLOR[arm], ms=2.2, lw=1.1)
    ax.set_yscale("log")
    ax.set_xlim(14.5, 33.5)
    for L, ls in ((1, "--"), (3, ":")):
        ax.axhline(L, color="#444", lw=0.6, ls=ls)
    logs_ticks(ax)
    ax.set_xticks([16, 24, 32])
    ax.set_xlabel("Number of devices", labelpad=1)
    ax.set_ylabel("First-token time", labelpad=5)
    sty(ax)


def p_deadline(ax, seeds, rows, panel="d"):
    for arm in ARMS:
        g = [K.metric(seeds, c, arm, K.gain, rows, panel, L, arm, "gain over device-only") for L, c in A.DEADLINES]
        F.band(ax, [L for L, _ in A.DEADLINES], g, COLOR[arm], ms=2.2, lw=1.1)
    ax.axvline(3, color="#444", ls=":", lw=0.8)
    ax.set_xlabel("Recall deadline (s)", labelpad=1)
    ax.set_ylabel("Gain over\ndevice-only", labelpad=1)
    ax.set_xticks([1.5, 3, 5])
    ax.set_ylim(0, None)
    sty(ax)


def p_outage(ax, seeds, rows, panel="a"):
    xs = np.arange(40) * 30 + 15
    ax.axvspan(622, 922, color="#E8E8E8", lw=0, zorder=0)
    ax.text(772, 0.97, "outage", transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=FL, color="#555")
    per = {}
    for arm in ARMS:
        g = [A._win(s, arm, False) - A._win(s, arm, True) for s in seeds]
        per[arm] = g
        for k, s in enumerate(seeds):
            for i in range(40):
                rows.add(panel, arm, int(xs[i]), float(g[k][i]), cell=K.cell(s, "outage", arm), seed=s, source="outcomes.jsonl and cell.json rows binned in 30 s, canon unit correctness minus the device-only twin of the same cell")
        ax.plot(xs, np.mean(g, axis=0), color=COLOR[arm], lw=1.0, marker="o", ms=1.5)
        if len(seeds) > 1:
            ax.fill_between(xs, np.min(g, 0), np.max(g, 0), color=COLOR[arm], alpha=0.18, lw=0)
    ax.axhline(0, color=F.INK, lw=0.4)
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.set_xlim(0, 1200)
    ax.set_xticks([0, 400, 800, 1200])
    ax.set_xlabel("Time (s)", labelpad=1)
    ax.set_ylabel("Gain over\ndevice-only", labelpad=1)
    sty(ax)
    return per


def tint(col, f=0.65):
    r, g, b = matplotlib.colors.to_rgb(col)
    return (r + (1 - r) * f, g + (1 - g) * f, b + (1 - b) * f)


def p_tokens(ax, rows, st, seeds_used, panel="b"):
    w = 0.2
    for gi, c in enumerate((16, 32)):
        for ai, a in enumerate(LEG_ORDER):
            x = gi * 1.15 + (ai - 1.5) * w
            bot = 0.0
            for key, kind in (("ontime", "solid"), ("late", "grey"), ("prep", "tint")):
                m = np.mean([st[(s, c, a)][key] for s in seeds_used]) / 1e6
                col = COLOR[a]
                if kind == "solid":
                    ax.bar(x, m, width=w * 0.92, bottom=bot, color=col, lw=0)
                elif kind == "grey":
                    ax.bar(x, m, width=w * 0.92, bottom=bot, color=LATE_GREY, lw=0)
                else:
                    ax.bar(x, m, width=w * 0.92, bottom=bot, color=tint(col, 0.7), edgecolor=col, linewidth=0.6)
                bot += m
            tots = [st[(s, c, a)]["total"] / 1e6 for s in seeds_used]
            m, lo, hi = stat(tots)
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.5, capsize=1)
    ax.set_xticks([0, 1.15])
    ax.set_xticklabels(["16 devices", "32 devices"])
    ax.set_ylabel("Prefill tokens (M)", labelpad=1)
    ax.set_xlim(-0.5, 1.65)
    ax.set_ylim(0, 7.5)
    ax.set_yticks([0, 2, 4, 6])
    sty(ax)
    HEIGHT_LOG["Fig08_tokens_ymax"] = (7.5, 7.5)

    def seg(c, a, key):
        lo = {"ontime": 0.0, "late": st[(seeds_used[0], c, a)]["ontime"], "prep": 0.0}
        v = {k: np.mean([st[(s, c, a)][k] for s in seeds_used]) / 1e6 for k in ("ontime", "late", "prep")}
        b0 = {"ontime": 0.0, "late": v["ontime"], "prep": v["ontime"] + v["late"]}[key]
        return b0, v[key]

    def xof(gi, a):
        return gi * 1.15 + (LEG_ORDER.index(a) - 1.5) * 0.2

    b0, h0 = seg(16, "covex", "ontime")
    ax.text(xof(0, "covex"), b0 + h0 / 2, "on time", rotation=90, ha="center", va="center", fontsize=FT, color="white")
    b0, h0 = seg(32, "mooncake-v3", "late")
    ax.text(xof(1, "mooncake-v3"), b0 + h0 / 2 + 0.05, "late or unused", rotation=90, ha="center", va="center", fontsize=FT, color="#222222")
    b0, h0 = seg(32, "covex", "prep")
    xp = xof(1, "covex")
    ax.annotate("prep.", xy=(xp - 0.055, b0 + h0 / 2), xytext=(xp - 0.12, 6.7), ha="center", va="center", fontsize=FL, color="#222222", arrowprops=dict(arrowstyle="-", color="#222222", lw=0.6, shrinkA=1, shrinkB=0))


def p_hit(ax, st, seeds_used):
    w = 0.2
    for gi, c in enumerate((16, 32)):
        for ai, a in enumerate(LEG_ORDER):
            x = gi + (ai - 1.5) * w
            m, lo, hi = stat([st[(s, c, a)]["hit"] for s in seeds_used])
            ax.bar(x, m, width=w * 0.92, color=COLOR[a], lw=0)
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.5, capsize=1)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["16 devices", "32 devices"])
    ax.set_xlim(-0.45, 1.45)
    ax.set_ylabel("Cache hit rate", labelpad=2)
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.5, 1.0])
    sty(ax)


def uw_data(seeds_used=(4, 5, 7)):
    return {(s, c, a): A.uw_stats(s, c, a) for s in seeds_used for c in (16, 32) for a in LEG_ORDER}


# ---------------------------------------------------------------- figures
def row1(seeds, stem="Fig05_row_e2e_scale_deadline", H0=2.3):
    def build(H):
        fonts(True)
        W = DOUBLE
        rows = Rows(stem, seeds)
        fg = F.fig(W, H)
        bot = 0.54
        top = H - 0.50
        h = top - bot
        a = ax_in(fg, W, H, 1.04, bot, 1.26, h)
        b = ax_in(fg, W, H, 3.00, bot, 0.85, h)
        c = ax_in(fg, W, H, 4.74, bot, 0.78, h)
        d = ax_in(fg, W, H, 6.05, bot, 0.66, h)
        p_ttft_time(a, seeds, rows, "a")
        neg = p_gain_fleet(b, seeds, rows, "b")
        p_ttft_fleet(c, seeds, rows, "c")
        p_deadline(d, seeds, rows, "d")
        for ax, s, dx in ((a, "(a)", 50), (b, "(b)", 56), (c, "(c)", 64), (d, "(d)", 52)):
            plabel(ax, s, dx)
        arm_row(fg, extra=[(Line2D([0], [0], color="#444", ls=":", lw=0.9), "Deployed deadline")])
        who = ", ".join(map(str, neg[:-1])) + (" and " if len(neg) > 1 else "") + str(neg[-1]) if neg else ""
        cap = ("End-to-end behaviour, scaling and deadlines. "
               "Panel (a) shows the median first-token time of cloud requests in each minute on a 32-device fleet on a log axis with the 1 s alert and 3 s recall deadlines marked on the axis. "
               "Panel (b) shows the gain over device-only as the fleet grows from 16 to 32 devices, with gains below the device-only configuration drawn at zero (LLF at " + who + " devices). "
               "Panel (c) shows the median first-token time against the fleet size with the same deadline lines. "
               "Panel (d) shows the gain over device-only on 16 devices as the recall deadline is relaxed, with the deployed 3 s deadline dotted. Single seed.")
        return F.save(fg, stem, cap, rows, seeds, notes=[f"fleet sizes with a negative gain: {neg}", "panel (a) log axis; the confidence cascade line ends at minute 12.5 because no request submitted after that minute received a first token before the run ended", "panel (d) x label is Recall deadline (s)"])
    build.__name__ = stem
    return fit_height(build, H0)


def row2(seeds=None, stem="Fig08_row_outage_efficiency_ablation", H0=2.3):
    seeds4 = [4]
    sd = (4, 5, 7)
    st = uw_data(sd)
    for s in sd:
        cs = st[(s, 32, "confidence-cascade")]
        if cs["gpu_spent"] < cs["gpu_limit"] - 0.5:
            raise RuntimeError(f"confidence cascade did not exhaust its GPU budget on seed {s}")

    def build(H):
        fonts(True)
        W = DOUBLE
        rows = Rows(stem, list(sd))
        fg = F.fig(W, H)
        bot = 0.54
        top = H - 0.50
        h = top - bot
        a = ax_in(fg, W, H, 0.78, bot, 1.15, h)
        b = ax_in(fg, W, H, 2.62, bot, 1.50, h)
        c = ax_in(fg, W, H, 4.85, bot, 1.50, h)
        d = ax_in(fg, W, H, 6.46, bot, 0.52, h)
        p_outage(a, seeds4, rows, "a")
        p_tokens(b, rows, st, sd)
        p_hit(c, st, sd)
        for (s, c_, a_), v in st.items():
            rows.add("b", a_, f"n{c_}", v["total"] / 1e6, cell=v["cell"], seed=s, ontime_tokens=v["ontime"], late_or_unused_tokens=v["late"], preparation_tokens=v["prep"], cache_hit_rate=v["hit"], budget_spent_gpu_s=v["gpu_spent"], budget_limit_gpu_s=v["gpu_limit"],
                     source="request.jsonl.gz prompt_tokens - cached_tokens (engine reported), split by opportunity link and the late set of outcomes.jsonl and cell.json rows")
        d.set_xlim(0, 1)
        d.set_ylim(0, 1)
        d.add_patch(matplotlib.patches.Rectangle((0.02, 0.0), 0.96, 1.0, fill=False, ec="#777", lw=0.8, ls="--"))
        d.text(0.5, 0.5, "Fig 10\nablation", ha="center", va="center", fontsize=FL, color="#555")
        d.axis("off")
        for ax, s, dx in ((a, "(a)", 56), (b, "(b)", 52), (c, "(c)", 56)):
            plabel(ax, s, dx)
        d.annotate("(d)", xy=(0.02, 1), xycoords="axes fraction", xytext=(0, 3), textcoords="offset points", fontsize=FP, fontweight="bold", ha="left", va="bottom")
        arm_row(fg)
        cap = ("Outage, prefill efficiency and ablation. "
               "Panel (a) shows the gain over device-only in each 30 s window of the 20-device outage run, where 14 recall devices lose their link from 622 s to 922 s. "
               "Panel (b) shows the prefill tokens offered to the engine on 16 and 32 devices as the mean over seeds 4, 5 and 7, with the per-seed range on the total, where the segments are labelled in the panel as on time, late or unused, and evidence preparation. "
               "Panel (c) shows the share of prompt tokens served from the cache. "
               "Panel (d) is reserved for the ablation. The tokens are engine-reported and the confidence cascade exhausted its 1,200 GPU-second harness budget at 32 devices on every seed.")
        return F.save(fg, stem, cap, rows, list(sd), notes=["panel (a) is seed 4 only; panels (b) and (c) use seeds 4, 5 and 7"])
    build.__name__ = stem
    return fit_height(build, H0)


def _alert_early1():
    d = M.gj("reports/figures/early1_results.json")["formats"]["epg-2fps (StudySH-EP)"]["splits"]["ALL"]["by_model"]
    return (d["4B"]["ap"]["0.5"]["ap"],) + tuple(d["4B"]["ap"]["0.5"]["ci"]), (d["32B"]["ap"]["0.5"]["ap"],) + tuple(d["32B"]["ap"]["0.5"]["ci"])


def fig02(stem="Fig02_accuracy_ttft", H0=2.4):
    def build(H):
        fonts(True)
        W = SINGLE
        rows = Rows(stem, [4], sources=[])
        fg = F.fig(W, H)
        bot, top = 0.54, H - 0.30
        h = top - bot
        a = ax_in(fg, W, H, 0.46, bot, 1.28, h)
        b = ax_in(fg, W, H, 2.16, bot, 1.16, h)
        ids = set(x.lower() for x in M.gj(M.LH_DEF)["lh_req_question_ids"])
        d_rec = M._acc(M.gl(M.DEV), "RECENT", ids)
        c_full = M._acc(M.gl(M.CLOUD), "D2", ids)
        ora = M.gj("results/orchestration/live2/oracle/oracle_fair_table_v2.json")["_v2_source"]["per_part"]["eval"]
        a_dev, a_cl = _alert_early1()
        groups = [("Recall", (d_rec["p"], d_rec["lo"], d_rec["hi"]), (c_full["p"], c_full["lo"], c_full["hi"]), f"{M.DEV} RECENT (k={d_rec['k']}, n={d_rec['n']}) and {M.CLOUD} D2 full history, EVAL long-history questions"),
                  ("Alert (AP)", a_dev, a_cl, "reports/figures/early1_results.json epg-2fps ALL, AP at 0.5 s before the event, 95 percent bootstrap interval; a different study (StudyEARLY1) from the other two groups"),
                  ("Assistance", (ora["acc_device"],) + tuple(ora["ci_device"]), (ora["acc_cloud"],) + tuple(ora["ci_cloud"]), "oracle_fair_table_v2.json _v2_source.per_part.eval, 730 EVAL items of the ss2 workload")]
        w = 0.36
        ymax = 1.0
        # label stacking in inches
        lab_w = 0.21
        lab_h = FT * 1.25 / 72
        ppu_x = 1.28 / 3.1
        ppu_y = h / ymax
        placed = []
        for gi, (g, dv, cv, src) in enumerate(groups):
            for k, (v, lo, hi) in enumerate((dv, cv)):
                x = gi + (k - 0.5) * w
                a.bar(x, v, width=w * 0.95, color=DEV_C if k == 0 else CLOUD_C)
                a.errorbar(x, v, yerr=[[v - lo], [hi - v]], color="k", lw=0.5, capsize=1)
                y = hi + 0.02
                for (px, py) in placed:
                    if abs((x - px) * ppu_x) < lab_w and abs((y - py) * ppu_y) < lab_h * 1.05:
                        y = py + lab_h * 1.05 / ppu_y
                placed.append((x, y))
                a.text(x, y, f"{v:.2f}"[1:], ha="center", va="bottom", fontsize=FT)
                rows.add("a", f"{g} {'device' if k == 0 else 'cloud'}", gi, v, source=src, ci_lo=lo, ci_hi=hi)
        top_lab = max(py for _, py in placed) + lab_h / ppu_y
        a.set_xticks(range(3))
        a.set_xticklabels(["Recall", "Alert", "Assist."])
        a.set_ylabel("Accuracy", labelpad=1)
        a.set_xlim(-0.55, 2.55)
        sty(a)
        for ym in [max(1.0, top_lab) + 0.1 * i for i in range(14)]:
            a.set_ylim(0, ym)
            a.set_yticks([0, 0.5, 1.0])
            try:
                legend_inside(fg, a, [Patch(color=DEV_C), Patch(color=CLOUD_C)], ["Device VLM (4B)", "Cloud VLM (32B)"], "fig02a", hl=0.4, locs=["upper left", "upper right"])
                HEIGHT_LOG["Fig02_a_ymax"] = (1.0, round(ym, 2))
                break
            except NoFit:
                continue
        else:
            raise NoFit("fig02a")
        cold, warm, conf = M._m2_data()
        edges = np.arange(0, 31000, 1500)
        hs, ls_ = [], []
        for pts, col, lab, st_ in ((cold, "#D55E00", "Cold (rebuilt)", "-"), (warm, "#009E73", "Warm in GPU", "--")):
            bb = M._binned(pts, edges)
            b.fill_between(bb[:, 0] / 1000, bb[:, 2], bb[:, 3], color=col, alpha=0.15, lw=0)
            b.plot(bb[:, 0] / 1000, bb[:, 1], color=col, ls=st_, marker="o", ms=1.8, lw=1.0)
            if lab.startswith("Cold"):
                cold_end = float(bb[-1, 1])
            for r in bb:
                rows.add("b", lab, float(r[0]), float(r[1]), source=f"{' '.join(M.ENG1)} binned median, 25th to 75th percentile {r[2]:.3f} to {r[3]:.3f}")
        drows = [r for r in M.gl(M.ENG1[3]) if r.get("kind") == "query" and r.get("conc") == 1 and r.get("role") is None and r.get("ttft_s")]
        v = [r for r in drows if r.get("state") == "host"]
        x = float(np.median([r["prompt_tokens"] for r in v])) / 1000
        m_, lo, hi = float(np.median([r["ttft_s"] for r in v])), float(np.percentile([r["ttft_s"] for r in v], 10)), float(np.percentile([r["ttft_s"] for r in v], 90))
        b.errorbar(x, m_, yerr=[[m_ - lo], [hi - m_]], color="#0072B2", lw=0.7, capsize=1.5, ls="none", zorder=4)
        b.plot([x], [m_], marker="D", ms=6.5, color="#0072B2", mec="white", mew=0.8, ls="none", zorder=5)
        rows.add("b", "Host offload (11k tokens)", x, m_, source=f"{M.ENG1[3]} kind=query conc=1 state=host, n={len(v)}, 10th to 90th percentile {lo:.3f} to {hi:.3f}")
        b.axhline(3.0, color="#444", ls="--", lw=0.7)
        b.text(30.8, 3.1, "3s", fontsize=FL, va="bottom", ha="right", color="#444")
        b.text(15.3, 3.75, "Cold\n(rebuilt)", fontsize=FL, ha="right", va="bottom", color="#D55E00", linespacing=0.95)
        b.text(30.5, 0.8, "Warm in GPU", fontsize=FL, ha="right", va="bottom", color="#009E73")
        b.set_xlabel("History (k tokens)", labelpad=1, loc="right")
        b.set_ylabel("First-token time (s)", labelpad=1)
        b.set_xlim(0, 31)
        b.set_xticks([0, 10, 20, 30])
        sty(b)
        hostleg = [Line2D([0], [0], color="#0072B2", marker="D", ms=6.5, mec="white", mew=0.8, ls="none")]
        for ym in (8.0, 8.15, 8.3, 8.45, 8.6, 8.8, 9.0, 9.5, 10.0):
            b.set_ylim(0, ym)
            b.set_yticks([0, 3, 6])
            try:
                legend_inside(fg, b, hostleg, ["Host offload\n(11k tokens)"], "fig02b", fs=FT, hl=0.15, locs=["upper left"])
                HEIGHT_LOG["Fig02_b_ymax"] = (8.0, ym)
                break
            except NoFit:
                continue
        else:
            raise NoFit("fig02b")
        plabel(a, "(a)", 33)
        plabel(b, "(b)", 36)
        cap = ("Why history and warm state matter. "
               "Panel (a) shows accuracy for recall with the device's recent window against the cloud's full history on 69 long-history questions, for alert as average precision at 0.5 s before the event, and for assistance on the 730 evaluation questions of the workload. "
               "Panel (b) shows the first-token time against the history length for a cold prefix that must be rebuilt, a prefix held warm in GPU memory, and one restore from host memory at 11k tokens, with the 3 s recall deadline marked. "
               "These are committed measurements and not system runs.")
        return F.save(fg, stem, cap, rows, [4], notes=["the three groups of panel (a) come from three different studies (recall from the long-history device and cloud runs, alert from StudyEARLY1, assistance from the oracle table); the alert bars have 95 percent bootstrap intervals in early1_results.json"])
    build.__name__ = stem
    return fit_height(build, H0, step=0.05, tries=20)


def fig11(seeds=None, stem="Fig11_live", H0=1.7):
    path = f"{A.REPORTS}/live_latency_sweep.csv"
    data = list(csv.DictReader(fdata.git("show", f"{fdata.sha()}:{path}").stdout.splitlines()))

    def build(H):
        fonts(True)
        W = SINGLE
        rows = Rows(stem, [4], sources=[])
        fg = F.fig(W, H)
        bot, top = 0.52, H - 0.28
        h = top - bot
        a1 = ax_in(fg, W, H, 0.66, bot, 0.82, h)
        a2 = ax_in(fg, W, H, 2.05, bot, 1.22, h)
        pos = {20.0: 0, 44.8: 1, 250.0: 2}
        xs = [20.0, 44.8, 250.0]
        for ax, field, yl, lab in ((a1, "pooled_gain", "Gain over\ndevice-only", "(b)"), (a2, "alert_attain", "Alert\nattainment", "(c)")):
            for arm, nm in (("covex", "COVEX"), ("mooncake-v3", "mooncake-v3")):
                col = COLOR[arm]
                live, twin = {}, {}
                for r in data:
                    if r["arm"] != nm:
                        continue
                    x = float(r["level_ms"])
                    v = float(r[field])
                    (live if r["kind"] == "live" else twin)[x] = v
                    rows.add(lab, f"{NAME[arm]} {r['kind']}", x, v, cell=r["cell"], source=f"{path} column {field} at {fdata.sha()[:8]}")
                xp = [pos[x] for x in xs]
                ax.fill_between(xp, [min(live[x], twin[x]) for x in xs], [max(live[x], twin[x]) for x in xs], color=col, alpha=0.15, lw=0)
                ax.plot(xp, [live[x] for x in xs], color=col, marker="o", ms=2.5, ls="-", lw=1.0)
                ax.plot(xp, [twin[x] for x in xs], color=col, marker="o", ms=2.5, ls="--", lw=1.0)
            ax.set_xticks(range(3))
            ax.set_xticklabels(["20", "45", "250"])
            ax.set_xlim(-0.3, 2.3)
            ax.set_xlabel("RTT (ms)", labelpad=1)
            ax.set_ylabel(yl, labelpad=1)
            sty(ax)
        a1.set_ylim(0, 63)
        a1.set_yticks([0, 20, 40, 60])
        a2.set_ylim(0, 0.8)
        a2.set_yticks([0, 0.4, 0.8])
        hs = [Line2D([0], [0], color=COLOR["covex"], lw=1.2, marker="o", ms=2.5), Line2D([0], [0], color=COLOR["mooncake-v3"], lw=1.2, marker="o", ms=2.5), Line2D([0], [0], color="#555", lw=1.0), Line2D([0], [0], color="#555", lw=1.0, ls="--")]
        legend_inside(fg, a2, hs, [OURS, "Mooncake", "Live", "Emulated"], "fig11", ncol=1, hl=1.0, locs=["lower right", "lower left"])
        plabel(a1, "(b)", 46)
        plabel(a2, "(c)", 54)
        cap = ("Live testbed against the emulated network at three round-trip times on a 16-device fleet. "
               "For each system the solid line joins the live runs and the dashed line joins the emulated runs of the same cells, with one translucent band between them. "
               "Panel (b) shows gain over device-only and panel (c) shows alert attainment. Single seed.")
        return F.save(fg, stem, cap, rows, [4], notes=["the 44.8 ms tick is labelled 45 for width"])
    build.__name__ = stem
    return fit_height(build, H0)


def appb(stem="AppB_characterization", H0=2.4):
    def build(H):
        fonts(False)
        W = DOUBLE
        rows = Rows(stem, [4], sources=[])
        fg = F.fig(W, H)
        bot, top = 0.62, H - 0.28
        h = top - bot
        a = ax_in(fg, W, H, 0.66, bot, 1.35, h)
        b = ax_in(fg, W, H, 2.50, bot, 2.15, h)
        c = ax_in(fg, W, H, 5.30, bot, 1.65, h)
        cells = M._m1_cells()
        bw = 0.4
        for gi, t in enumerate(("Device", "Cloud")):
            col = DEV_C if t == "Device" else CLOUD_C
            for k, rk in enumerate(("recent", "full")):
                cc = cells[t][rk]
                x = gi * 1.3 + (k - 0.5) * bw
                a.bar(x, cc["p"], width=bw * 0.95, color=col if rk == "full" else "white", edgecolor=col, hatch="///" if rk == "recent" else None, lw=0.6)
                a.errorbar(x, cc["p"], yerr=[[cc["p"] - cc["lo"]], [cc["hi"] - cc["p"]]], color="k", lw=0.5, capsize=1)
                rows.add("a", f"{t} {rk}", gi, cc["p"], source=f"{M.DEV if t == 'Device' else M.CLOUD} EVAL LH-REQ, k={cc['k']} n={cc['n']}")
        a.set_xticks([0, 1.3])
        a.set_xticklabels(["Device", "Cloud"])
        a.set_ylabel("Accuracy", labelpad=1)
        a.set_ylim(0, 0.95)
        sty(a)
        legend_inside(fg, a, [Patch(facecolor="white", edgecolor="#555", hatch="///"), Patch(color="#555")], ["Recent window", "Full history"], "appb_a", locs=["upper left", "upper right"])
        dev, cloud, warm = M.gl(M.DEV), M.gl(M.CLOUD), M.gj(M.WARM)["warm_summary"]

        def cell(rs, rep):
            sub = [r for r in rs if r.get("rep") == rep and r.get("split") == "EVAL" and not r.get("over_context")]
            k = sum(1 for r in sub if r.get("correct"))
            p, lo, hi = M.wilson(k, len(sub))
            return dict(acc=p, lo=lo, hi=hi, ttft=float(np.median([r["ttft_s"] for r in sub if r.get("ttft_s") is not None])))
        dr, dd, cr, cd = cell(dev, "RECENT"), cell(dev, "D2"), cell(cloud, "RECENT"), cell(cloud, "D2")
        dw = dict(dr, ttft=warm["ttft_p50"])
        for pt, col, mk, filled, lab in ((cd, CLOUD_C, "^", False, "Cloud, full history, cold"), (dr, DEV_C, "o", False, "Device, recent window, cold"), (cr, CLOUD_C, "o", False, "Cloud, recent window, cold"),
                                        (dd, DEV_C, "^", False, "Device, full history, cold"), (dw, DEV_C, "o", True, "Device, recent window, warm")):
            b.errorbar(pt["ttft"], pt["acc"], yerr=[[pt["acc"] - pt["lo"]], [pt["hi"] - pt["acc"]]], color=col, lw=0.6, capsize=1.5)
            b.scatter([pt["ttft"]], [pt["acc"]], marker=mk, s=18, facecolors=col if filled else "white", edgecolors=col, linewidths=0.9, zorder=3)
            rows.add("b", lab, pt["ttft"], pt["acc"], source=f"{M.DEV if 'Device' in lab else M.CLOUD} EVAL accuracy with Wilson interval, median first-token time" + (f"; warm from {M.WARM}" if "warm" in lab else ""))
        b.plot([3.0, 3.0], [0.0, 0.46], color="#444", ls="--", lw=0.7)
        b.set_xlabel("First-token time (s)", labelpad=1)
        b.set_ylabel("Accuracy", labelpad=1)
        b.set_xlim(-0.2, 7.4)
        b.set_xticks([0, 3, 6])
        sty(b)
        hs = [Patch(color=DEV_C), Patch(color=CLOUD_C), Line2D([0], [0], marker="^", color="w", mfc="white", mec="#555", ms=5), Line2D([0], [0], marker="o", color="w", mfc="white", mec="#555", ms=5), Line2D([0], [0], marker="o", color="w", mfc="#555", mec="#555", ms=5)]
        for yt in [0.50 + 0.04 * i for i in range(16)]:
            b.set_ylim(0.22, yt)
            b.set_yticks([0.25, 0.30, 0.35, 0.40] if yt < 0.62 else [0.25, 0.35, 0.45])
            try:
                legend_inside(fg, b, hs, ["Device", "Cloud", "Full history", "Recent window", "Warm (filled)"], "appb_b", ncol=2, locs=["upper right", "upper left"])
                HEIGHT_LOG["AppB_b_ymax"] = (0.5, round(yt, 2))
                break
            except NoFit:
                continue
        else:
            raise NoFit("appb_b")
        cells_ = M.gj(M.ENG1C)["D"]["cells"]
        shapes = [("mono", "Mono-\nlithic"), ("piece2048", "2048-\ntoken"), ("piece1024", "1024-\ntoken")]

        def agg(caps, shape, field):
            v = [cells_[f"{cp}|{l}|{shape}"]["all"][field] for cp in caps for l in ("P25", "S2") if f"{cp}|{l}|{shape}" in cells_]
            return float(np.median(v)), min(v), max(v)
        imp = {s: agg(["27", "38", "60"], s, "imposed_median") for s, _ in shapes}
        own = {s: agg(["27", "38", "60"], s, "job_ttft_median") for s, _ in shapes}
        bw2 = 0.38
        for off, d_, col, lab in ((-bw2 / 2, imp, "#D55E00", "Delay imposed on other jobs"), (bw2 / 2, own, "#4D4D4D", "Rebuilding job's own first token")):
            for i, (s, _) in enumerate(shapes):
                m_, lo, hi = d_[s]
                c.bar(i + off, m_, width=bw2 * 0.95, color=col)
                c.errorbar(i + off, m_, yerr=[[m_ - lo], [hi - m_]], color="k", lw=0.5, capsize=1)
                rows.add("c", lab, s, m_, source=f"{M.ENG1C} D.cells median over KV pools 27 38 60 and loads P25 S2, min {lo:.2f} max {hi:.2f}")
        c.set_xticks(range(3))
        c.set_xticklabels([l for _, l in shapes])
        c.set_ylabel("Time (s)", labelpad=1)
        sty(c)
        for yc in (22, 26, 30, 34, 38, 44):
            c.set_ylim(0, yc)
            c.set_yticks([0, 5, 10, 15])
            try:
                legend_inside(fg, c, [Patch(color="#D55E00"), Patch(color="#4D4D4D")], ["Delay imposed on others", "Rebuild time"], "appb_c", locs=["upper right", "upper left"])
                HEIGHT_LOG["AppB_c_ymax"] = (22, yc)
                break
            except NoFit:
                continue
        else:
            raise NoFit("appb_c")
        plabel(a, "(a)", 40)
        plabel(b, "(b)", 48)
        plabel(c, "(c)", 36)
        cap = ("Workload characterization from committed measurements. "
               f"Panel (a) shows accuracy on 69 long-history questions with the recent window and with full history, rising from {cells['Device']['recent']['p'] * 100:.0f}% to {cells['Device']['full']['p'] * 100:.0f}% on the device and from {cells['Cloud']['recent']['p'] * 100:.0f}% to {cells['Cloud']['full']['p'] * 100:.0f}% on the cloud. "
               f"Panel (b) shows accuracy against first-token time, where a cold device pays {dd['ttft']:.2f} s with full history against the 3 s recall deadline and a warm recent window responds in {dw['ttft']:.2f} s. "
               f"Panel (c) shows the delay a rebuild imposes on other jobs, a median of {imp['mono'][0]:.1f} s for a monolithic prefill against {imp['piece1024'][0]:.1f} s for 1024-token pieces. These are committed measurements.")
        return F.save(fg, stem, cap, rows, [4], notes=["panel (c) legend reads Delay imposed on others and Rebuild time (series names in rows.json are the v3 names); panel (b) 3 s line is the recall deadline"])
    build.__name__ = stem
    return fit_height(build, H0)


def fig01(seeds, stem="Fig01_teaser", cond="n20", H0=1.9):
    tc = {s: A.teaser_cells(s) for s in seeds}

    def build(H):
        fonts(True)
        W = SINGLE
        rows = Rows(stem, seeds)
        fg = F.fig(W, H)
        bot, top = 0.50, H - 0.06
        ax = ax_in(fg, W, H, 1.95, bot, W - 1.95 - 0.10, top - bot)
        present = [a for a in A.TEASER_ALL if all(a in tc[s] for s in seeds)]
        gains = {a: stat([fdata.score(tc[s][a])["gain"] for s in seeds])[0] for a in present}
        order = ["covex"] + sorted([a for a in present if a != "covex"], key=lambda a: -gains[a])
        for y, a in enumerate(order):
            col = F.COLOR["covex"] if a == "covex" else (A.GREY_STATEFUL if a in A.STATEFUL else A.GREY_STATELESS)
            vals = [fdata.score(tc[s][a])["gain"] for s in seeds]
            for s, v in zip(seeds, vals):
                rows.add("a", A.PLAIN[a], y, v, cell=tc[s][a], seed=s, metric="gain over device-only", citation=A.CITE[a] if a != "covex" else None)
            m, lo, hi = stat(vals)
            ax.barh(y, m, color=col, height=0.72, lw=0)
            if hi - lo > 0:
                ax.errorbar(m, y, xerr=[[m - lo], [hi - m]], color="k", lw=0.5, capsize=1.2)
            ax.text(max(m, 0) + 1.5, y, f"{m:+.0f}" if len(seeds) == 1 else f"{m:+.1f}", va="center", ha="left", fontsize=FL)
            ax.text(-0.03, y, A.CITE[a], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=FL)
        ax.set_yticks([])
        ax.invert_yaxis()
        ax.axvline(0, color=F.INK, lw=0.5)
        best = max((a for a in order if a != "covex"), key=lambda a: gains[a])
        ratio = gains["covex"] / gains[best]
        yb = order.index(best)
        ax.annotate("", xy=(gains["covex"] - 0.5, 0.0), xytext=(gains[best], yb), arrowprops=dict(arrowstyle="->", color="#222", lw=0.8, connectionstyle="arc3,rad=-0.35"))
        ax.text(gains["covex"] + 6, yb / 2 + 0.55, f"{ratio:.1f}$\\times$", fontsize=FP, fontweight="bold", ha="center", va="center")
        ax.set_xlim(-8, gains["covex"] * 1.45)
        ax.set_xticks([0, 25, 50])
        ax.set_xlabel("Additional correct responses\nover the on-device model", fontsize=FL, labelpad=1)
        sty(ax, ygrid=False)
        ax.xaxis.grid(True, color=F.GRID, lw=0.4)
        ax.spines["left"].set_visible(False)
        fg.canvas.draw()
        low = min(t.get_window_extent(fg.canvas.get_renderer()).y0 for t in [ax.xaxis.label])
        hs = [Patch(color=F.COLOR["covex"]), Patch(color=A.GREY_STATEFUL), Patch(color=A.GREY_STATELESS)]
        lg = fg.legend(hs, [OURS_PGF, "Stateful", "Stateless"], loc="upper center", ncol=3, bbox_to_anchor=(0.5, low / (H * 72) - 0.05 / H), frameon=False, fontsize=FL, columnspacing=1.2, handlelength=1.0, handletextpad=0.4, borderaxespad=0.0)
        missing = [A.PLAIN[a] for a in A.TEASER_ALL if a not in order]
        return F.save(fg, stem, "x", rows, seeds, notes=[f"missing arms at {cond} (not drawn, not zero): " + ", ".join(missing), "five arms exist at n20: " + ", ".join(A.PLAIN[a] for a in order), "legend is a single row under the x axis (Stateful and Stateless baseline), so it cannot meet any value label for any number of arms"])
    build.__name__ = stem
    return build(H0), H0
