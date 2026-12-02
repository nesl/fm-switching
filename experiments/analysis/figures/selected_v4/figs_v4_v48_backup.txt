"""selected_v4.8: data-filled plots, equal boxes, compact legends and inside panel letters. Each figure is one .pgf at its final size."""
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
SPAN_LOG = {}
LETTER_LOG = {}
LEG = dict(labelspacing=0.2, handlelength=1.2, handletextpad=0.3, columnspacing=0.8, borderpad=0.2, frameon=False, borderaxespad=0.0)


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


def legend_row(fg, hs, ls, top_in, H, W, ncol=None, fs=None):
    lg = fg.legend(hs, ls, loc="upper center", ncol=ncol or len(ls), bbox_to_anchor=(0.5, (H - top_in) / H), fontsize=fs or FL, **LEG)
    V.bold_ours(lg.get_texts())
    return lg


def arm_handles_row(fg, top_in, H, W, extra=None, fs=None):
    hs, ls = V.arm_handles(LEG_ORDER)
    if extra:
        hs += [e[0] for e in extra]
        ls += [e[1] for e in extra]
    return legend_row(fg, hs, ls, top_in, H, W, fs=fs)


def legend_inside(fg, ax, hs, ls, tag, **kw):
    kw.setdefault("hl", 1.2)
    kw.setdefault("cs", 0.8)
    kw.setdefault("lsp", 0.2)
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


def data_extent(ax):
    from matplotlib.collections import LineCollection, PathCollection, PolyCollection
    from matplotlib.patches import Rectangle
    lo, hi = np.inf, -np.inf

    def add(v):
        nonlocal lo, hi
        v = np.asarray(v, float)
        v = v[np.isfinite(v)]
        if len(v):
            lo, hi = min(lo, v.min()), max(hi, v.max())
    for ln in ax.lines:
        if ln.get_transform() == ax.transData and ln.get_visible():
            add(ln.get_ydata())
    for c in ax.collections:
        if isinstance(c, LineCollection):
            for seg in c.get_segments():
                add(np.asarray(seg)[:, 1])
        elif isinstance(c, PolyCollection):
            for p in c.get_paths():
                add(p.vertices[:, 1])
        elif isinstance(c, PathCollection):
            off = np.asarray(c.get_offsets())
            if len(off):
                add(off[:, 1])
    for p in ax.patches:
        if isinstance(p, Rectangle) and p.get_transform() == ax.transData:
            add([p.get_y(), p.get_y() + p.get_height()])
    return lo, hi


def nice_ticks(a, b, nt=(3, 4)):
    cands = sorted(m * 10.0 ** e for e in range(-4, 6) for m in (1, 2, 2.5, 3, 4, 5))
    best = None
    for st in cands:
        k0, k1 = int(np.ceil(a / st - 1e-9)), int(np.floor(b / st + 1e-9))
        ts = [round(k * st, 10) for k in range(k0, k1 + 1)]
        if nt[0] <= len(ts) <= nt[1]:
            best = ts
            break
    return best or [round(a, 3), round((a + b) / 2, 3), round(b, 3)]


def fit_y(ax, tag, include=(), pad=0.08, zero_floor=False, log=False, log_ticks=(1, 10, 100)):
    """Limits from the plotted data (lines, bands, error bars, markers) padded by 8 percent of the range. Returns the fraction of the plot height spanned by the data."""
    lo, hi = data_extent(ax)
    for v in include:
        lo, hi = min(lo, v), max(hi, v)
    if log:
        L0, L1 = np.log10(lo), np.log10(hi)
        r = L1 - L0
        a, b = L0 - pad * r, L1 + pad * r
        ax.set_ylim(10 ** a, 10 ** b)
        ts = [t for t in log_ticks if 10 ** a <= t <= 10 ** b]
        ax.set_yticks(ts)
        ax.set_yticklabels([f"{t:g}s" for t in ts])
        ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        span = r / (b - a)
    else:
        r = hi - lo
        a = 0.0 if zero_floor else lo - pad * r
        b = hi + pad * r
        ax.set_ylim(a, b)
        ax.set_yticks(nice_ticks(a, b))
        span = (hi - lo) / (b - a)
    SPAN_LOG[tag] = round(float(span), 3)
    return span


def letter(ax, s, tag):
    """Panel letter inside the axes, in the first corner (top-left first) where it touches no data, text or legend."""
    fg = ax.figure
    fg.canvas.draw()
    rend = fg.canvas.get_renderer()
    boxes, pts = V._artist_boxes(ax, rend)
    lg = ax.get_legend()
    if lg is not None:
        boxes = boxes + [lg.get_window_extent(rend)]
    for corner, (x, y, ha, va) in (("top-left", (0.04, 0.96, "left", "top")), ("top-right", (0.96, 0.96, "right", "top")), ("bottom-left", (0.04, 0.04, "left", "bottom")), ("bottom-right", (0.96, 0.04, "right", "bottom")), ("middle-left", (0.04, 0.60, "left", "center")), ("middle-right", (0.96, 0.60, "right", "center"))):
        t = ax.text(x, y, s, transform=ax.transAxes, fontsize=FP, fontweight="bold", ha=ha, va=va, zorder=8)
        bb = t.get_window_extent(rend)
        hit = any(bb.overlaps(b) for b in boxes)
        if len(pts) and not hit:
            hit = bool(((pts[:, 0] >= bb.x0) & (pts[:, 0] <= bb.x1) & (pts[:, 1] >= bb.y0) & (pts[:, 1] <= bb.y1)).any())
        if not hit:
            LETTER_LOG[tag] = corner
            return corner
        t.remove()
    t = ax.text(0.04, 0.96, s, transform=ax.transAxes, fontsize=FP, fontweight="bold", ha="left", va="top", zorder=8, bbox=dict(fc="white", ec="none", pad=1.0, alpha=0.9))
    LETTER_LOG[tag] = "top-left with white box"
    return "top-left with white box"


def geometry(W, margins, right, w_each=None, widths=None):
    """Lefts of axes with the given left margins (inches). Equal widths unless widths is given."""
    n = len(margins)
    if widths is None:
        w = (W - sum(margins) - right) / n
        widths = [w] * n
    lefts, x = [], 0.0
    for m, w in zip(margins, widths):
        x += m
        lefts.append(x)
        x += w
    return lefts, widths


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
    fit_y(ax, "Fig05_a", include=(1, 3), log=True)
    ax.set_xlim(0, 20)
    ax.set_xticks([0, 10, 20])
    ax.set_xlabel("Time (min)", labelpad=1)
    ax.set_ylabel("First-token time", labelpad=3)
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
    fit_y(ax, "Fig05_b", zero_floor=True)
    ax.set_xlim(14.5, 33.5)
    ax.set_xticks([16, 24, 32])
    ax.set_xlabel("Number of devices", labelpad=1)
    ax.set_ylabel("Gain (responses)", labelpad=3)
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
    fit_y(ax, "Fig05_c", include=(1, 3), log=True)
    ax.set_xticks([16, 24, 32])
    ax.set_xlabel("Number of devices", labelpad=1)
    ax.set_ylabel("First-token time", labelpad=3)
    sty(ax)


def p_deadline(ax, seeds, rows, panel="d"):
    for arm in ARMS:
        g = [K.metric(seeds, c, arm, K.gain, rows, panel, L, arm, "gain over device-only") for L, c in A.DEADLINES]
        F.band(ax, [L for L, _ in A.DEADLINES], g, COLOR[arm], ms=2.2, lw=1.1)
    ax.axvline(3, color="#444", ls=":", lw=0.8)
    ax.set_xlabel("Recall deadline (s)", labelpad=1)
    ax.set_ylabel("Gain (responses)", labelpad=3)
    ax.set_xticks([1.5, 3, 5])
    fit_y(ax, "Fig05_d")
    sty(ax)


def p_outage(ax, seeds, rows, panel="a"):
    xs = np.arange(40) * 30 + 15
    ax.axvspan(622, 922, color="#E8E8E8", lw=0, zorder=0)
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
    fit_y(ax, "Fig08_a")
    ax.set_xlim(0, 1200)
    ax.set_xticks([0, 600, 1200])
    ax.set_xlabel("Time (s)", labelpad=1)
    ax.set_ylabel("Gain (responses)", labelpad=3)
    sty(ax)
    ax.text(772, 0.97, "outage", transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=FL, color="#555")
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
    ax.set_xticklabels(["16", "32"])
    ax.set_xlabel("Number of devices", labelpad=1)
    ax.set_ylabel("Prefill tokens (M)", labelpad=3)
    ax.set_xlim(-0.5, 1.65)
    ax.set_ylim(0, 7.5)
    ax.set_yticks([0, 3, 6])
    sty(ax)


def p_hit(ax, st, seeds_used):
    w = 0.2
    for gi, c in enumerate((16, 32)):
        for ai, a in enumerate(LEG_ORDER):
            x = gi + (ai - 1.5) * w
            m, lo, hi = stat([st[(s, c, a)]["hit"] for s in seeds_used])
            ax.bar(x, m, width=w * 0.92, color=COLOR[a], lw=0)
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.5, capsize=1)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["16", "32"])
    ax.set_xlabel("Number of devices", labelpad=1)
    ax.set_xlim(-0.45, 1.45)
    ax.set_ylabel("Cache hit rate", labelpad=3)
    ax.set_ylim(0, 1.25)
    ax.set_yticks([0, 0.5, 1.0])
    sty(ax)


def uw_data(seeds_used=(4, 5, 7)):
    return {(s, c, a): A.uw_stats(s, c, a) for s in seeds_used for c in (16, 32) for a in LEG_ORDER}


# ---------------------------------------------------------------- figures
def row1(seeds, stem="Fig05_row_e2e_scale_deadline", H0=0):
    def build(H):
        fonts(True)
        W = DOUBLE
        lefts, ws = geometry(W, [0.62, 0.52, 0.62, 0.52], 0.05)
        w = ws[0]
        h = round(w / 1.65, 3)
        bot, topm = 0.50, 0.44
        H = bot + h + topm
        rows = Rows(stem, seeds)
        fg = F.fig(W, H)
        axs = [ax_in(fg, W, H, l, bot, w, h) for l in lefts]
        a, b, c, d = axs
        p_ttft_time(a, seeds, rows, "a")
        neg = p_gain_fleet(b, seeds, rows, "b")
        p_ttft_fleet(c, seeds, rows, "c")
        p_deadline(d, seeds, rows, "d")
        arm_handles_row(fg, 0.0, H, W, extra=[(Line2D([0], [0], color="#444", ls="--", lw=0.9), "1 s alert deadline"), (Line2D([0], [0], color="#444", ls=":", lw=0.9), "3 s recall deadline")])
        for ax, s, t in ((a, "(a)", "Fig05_a"), (b, "(b)", "Fig05_b"), (c, "(c)", "Fig05_c"), (d, "(d)", "Fig05_d")):
            letter(ax, s, t)
        who = ", ".join(map(str, neg[:-1])) + (" and " if len(neg) > 1 else "") + str(neg[-1]) if neg else ""
        cap = ("End-to-end behaviour, scaling and deadlines. "
               "Panel (a) shows the median first-token time of cloud requests in each minute on a 32-device fleet on a log axis with the 1 s alert and 3 s recall deadlines marked on the axis. "
               "Panel (b) shows the gain, the additional correct responses over device-only, as the fleet grows from 16 to 32 devices, with gains below the device-only configuration drawn at zero (LLF at " + who + " devices). "
               "Panel (c) shows the median first-token time against the fleet size with the same deadline lines. "
               "Panel (d) shows the gain on 16 devices as the recall deadline is relaxed, with the deployed 3 s deadline dotted. Single seed.")
        return F.save(fg, stem, cap, rows, seeds, notes=[f"fleet sizes with a negative gain: {neg}", "panel (a) log axis; the confidence cascade line ends at minute 12.5 because no request submitted after that minute received a first token before the run ended", "y limits are the data range padded by 8 percent, panel (b) keeps 0 as its lower limit because LLF points are drawn at zero", f"data span fraction of the plot height: { {k: v for k, v in SPAN_LOG.items() if k.startswith('Fig05')} }", f"panel letter corners: { {k: v for k, v in LETTER_LOG.items() if k.startswith('Fig05')} }"])
    build.__name__ = stem
    return fit_height(build, 1.7)


def row2(seeds=None, stem="Fig08_row_outage_efficiency_ablation", H0=0):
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
        lefts, ws = geometry(W, [0.52, 0.52, 0.55, 0.05], 0.05)
        w = ws[0]
        h = round(w / 1.8, 3)
        bot, topm = 0.50, 0.78
        H = bot + h + topm
        rows = Rows(stem, list(sd))
        fg = F.fig(W, H)
        a, b, c, d = [ax_in(fg, W, H, l, bot, w, h) for l in lefts]
        p_outage(a, seeds4, rows, "a")
        p_tokens(b, rows, st, sd)
        p_hit(c, st, sd)
        for (s, c_, a_), v in st.items():
            rows.add("b", a_, f"n{c_}", v["total"] / 1e6, cell=v["cell"], seed=s, ontime_tokens=v["ontime"], late_or_unused_tokens=v["late"], preparation_tokens=v["prep"], cache_hit_rate=v["hit"], budget_spent_gpu_s=v["gpu_spent"], budget_limit_gpu_s=v["gpu_limit"],
                     source="request.jsonl.gz prompt_tokens - cached_tokens (engine reported), split by opportunity link and the late set of outcomes.jsonl and cell.json rows")
        d.set_xlim(0, 1)
        d.set_ylim(0, 1)
        d.add_patch(matplotlib.patches.Rectangle((0.0, 0.0), 1.0, 1.0, fill=False, ec="#777", lw=0.8, ls="--"))
        d.text(0.5, 0.45, "Fig 10\nablation", ha="center", va="center", fontsize=FL, color="#555")
        d.axis("off")
        arm_handles_row(fg, 0.0, H, W)
        cat = [Stripes([COLOR[x] for x in LEG_ORDER]), Patch(facecolor=LATE_GREY), Patch(facecolor="#E3E3E3", edgecolor="#4D4D4D", linewidth=0.6)]
        legend_row(fg, cat, ["On time (system colour)", "Late or unused", "Preparation"], 0.23, H, W)
        for ax, s, t in ((a, "(a)", "Fig08_a"), (b, "(b)", "Fig08_b"), (c, "(c)", "Fig08_c")):
            letter(ax, s, t)
        d.annotate("(d)", xy=(0.04, 0.96), xycoords="axes fraction", fontsize=FP, fontweight="bold", ha="left", va="top")
        cap = ("Outage, prefill efficiency and ablation. "
               "Panel (a) shows the gain, the additional correct responses over device-only, in each 30 s window of the 20-device outage run, where 14 recall devices lose their link from 622 s to 922 s. "
               "Panel (b) shows the prefill tokens offered to the engine on 16 and 32 devices as the mean over seeds 4, 5 and 7, with the per-seed range on the total, where the segments are on time, late or unused, and evidence preparation. "
               "Panel (c) shows the share of prompt tokens served from the cache. "
               "Panel (d) is reserved for the ablation. The tokens are engine-reported and the confidence cascade exhausted its 1,200 GPU-second harness budget at 32 devices on every seed.")
        return F.save(fg, stem, cap, rows, list(sd), notes=["panel (a) is seed 4 only; panels (b) and (c) use seeds 4, 5 and 7", "the segment categories of panel (b) are a second line of the shared legend row, group labels are the tick labels 16 and 32 under the x label Number of devices", f"data span fraction of the plot height: { {k: v for k, v in SPAN_LOG.items() if k.startswith('Fig08')} }", f"panel letter corners: { {k: v for k, v in LETTER_LOG.items() if k.startswith('Fig08')} }"])
    build.__name__ = stem
    return fit_height(build, 1.9)


def _alert_early1():
    d = M.gj("reports/figures/early1_results.json")["formats"]["epg-2fps (StudySH-EP)"]["splits"]["ALL"]["by_model"]
    return (d["4B"]["ap"]["0.5"]["ap"],) + tuple(d["4B"]["ap"]["0.5"]["ci"]), (d["32B"]["ap"]["0.5"]["ap"],) + tuple(d["32B"]["ap"]["0.5"]["ci"])


def fig02(stem="Fig02_accuracy_ttft", H0=0):
    def build(H):
        fonts(True)
        W = SINGLE
        lefts, ws = geometry(W, [0.50, 0.55], 0.05, widths=[1.13, 1.10])
        h = 0.70
        bot, topm = 0.52, 0.58
        H = bot + h + topm
        rows = Rows(stem, [4], sources=[])
        fg = F.fig(W, H)
        a = ax_in(fg, W, H, lefts[0], bot, ws[0], h)
        b = ax_in(fg, W, H, lefts[1], bot, ws[1], h)
        ids = set(x.lower() for x in M.gj(M.LH_DEF)["lh_req_question_ids"])
        d_rec = M._acc(M.gl(M.DEV), "RECENT", ids)
        c_full = M._acc(M.gl(M.CLOUD), "D2", ids)
        ora = M.gj("results/orchestration/live2/oracle/oracle_fair_table_v2.json")["_v2_source"]["per_part"]["eval"]
        a_dev, a_cl = _alert_early1()
        groups = [("Recall", (d_rec["p"], d_rec["lo"], d_rec["hi"]), (c_full["p"], c_full["lo"], c_full["hi"]), f"{M.DEV} RECENT (k={d_rec['k']}, n={d_rec['n']}) and {M.CLOUD} D2 full history, EVAL long-history questions"),
                  ("Alert (AP)", a_dev, a_cl, "reports/figures/early1_results.json epg-2fps ALL, AP at 0.5 s before the event, 95 percent bootstrap interval; a different study (StudyEARLY1) from the other two groups"),
                  ("Assistance", (ora["acc_device"],) + tuple(ora["ci_device"]), (ora["acc_cloud"],) + tuple(ora["ci_cloud"]), "oracle_fair_table_v2.json _v2_source.per_part.eval, 730 EVAL items of the ss2 workload")]
        w = 0.36
        lab_w = 0.21
        lab_h = FT * 1.25 / 72
        ppu_x = ws[0] / 3.1
        ppu_y = h / 1.0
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
        a.set_xticks(range(3))
        a.set_xticklabels(["Recall", "Alert", "Assist."])
        a.set_ylabel("Accuracy", labelpad=3)
        a.set_xlim(-0.55, 2.55)
        a.set_ylim(0, 1.0)
        a.set_yticks([0, 0.5, 1.0])
        sty(a)
        cold, warm, conf = M._m2_data()
        edges = np.arange(0, 31000, 1500)
        for pts, col, lab, st_ in ((cold, "#D55E00", "Cold (rebuilt)", "-"), (warm, "#009E73", "Warm in GPU", "--")):
            bb = M._binned(pts, edges)
            b.fill_between(bb[:, 0] / 1000, bb[:, 2], bb[:, 3], color=col, alpha=0.15, lw=0)
            b.plot(bb[:, 0] / 1000, bb[:, 1], color=col, ls=st_, marker="o", ms=1.8, lw=1.0)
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
        b.set_xlabel("History (k tokens)", labelpad=1)
        b.set_ylabel("First-token time", labelpad=3)
        b.set_xlim(0, 31)
        b.set_xticks([0, 10, 20, 30])
        fit_y(b, "Fig02_b", include=(3.0,), zero_floor=True)
        yl = b.get_ylim()
        b.set_yticks([0, 3, 6])
        b.set_yticklabels(["0s", "3s", "6s"])
        sty(b)
        b.text(14.3, 3.6, "Cold\n(rebuilt)", fontsize=FL, ha="right", va="bottom", color="#D55E00", linespacing=0.95)
        b.text(30.5, 0.95, "Warm\nin GPU", fontsize=FL, ha="right", va="bottom", color="#009E73", linespacing=0.95)
        legend_row(fg, [Patch(color=DEV_C), Patch(color=CLOUD_C)], ["Device VLM (4B)", "Cloud VLM (32B)"], 0.0, H, W)
        legend_row(fg, [Line2D([0], [0], color="#0072B2", marker="D", ms=6.5, mec="white", mew=0.8, ls="none")], ["Host offload (11k tokens)"], 0.23, H, W)
        letter(a, "(a)", "Fig02_a")
        letter(b, "(b)", "Fig02_b")
        cap = ("Why history and warm state matter. "
               "Panel (a) shows accuracy for recall with the device's recent window against the cloud's full history on 69 long-history questions, for alert as average precision at 0.5 s before the event, and for assistance on the 730 evaluation questions of the workload. "
               "Panel (b) shows the first-token time against the history length for a cold prefix that must be rebuilt, a prefix held warm in GPU memory, and one restore from host memory at 11k tokens, with the 3 s recall deadline marked. "
               "These are committed measurements and not system runs.")
        return F.save(fg, stem, cap, rows, [4], notes=["the three groups of panel (a) come from three different studies (recall from the long-history device and cloud runs, alert from StudyEARLY1, assistance from the oracle table); the alert bars have 95 percent bootstrap intervals in early1_results.json", "panel (b) is a line plot with y limits from the data padded by 8 percent and the 3 s deadline line included, lower limit kept at 0 (data minimum 0.15 s), the tick label 3s marks the deadline", f"data span fraction of the plot height: { {k: v for k, v in SPAN_LOG.items() if k.startswith('Fig02')} }", f"panel letter corners: { {k: v for k, v in LETTER_LOG.items() if k.startswith('Fig02')} }"])
    build.__name__ = stem
    return fit_height(build, 1.9)


def fig11(seeds=None, stem="Fig11_live", H0=0):
    path = f"{A.REPORTS}/live_latency_sweep.csv"
    data = list(csv.DictReader(fdata.git("show", f"{fdata.sha()}:{path}").stdout.splitlines()))

    def build(H):
        fonts(True)
        W = SINGLE
        lefts, ws = geometry(W, [0.50, 0.55], 0.05)
        w = ws[0]
        h = round(w / 1.6, 3)
        bot, topm = 0.50, 0.46
        H = bot + h + topm
        rows = Rows(stem, [4], sources=[])
        fg = F.fig(W, H)
        a1 = ax_in(fg, W, H, lefts[0], bot, w, h)
        a2 = ax_in(fg, W, H, lefts[1], bot, w, h)
        pos = {20.0: 0, 44.8: 1, 250.0: 2}
        xs = [20.0, 44.8, 250.0]
        for ax, field, yl, lab, tag in ((a1, "pooled_gain", "Gain (responses)", "(b)", "Fig11_b"), (a2, "alert_attain", "Alert attainment", "(c)", "Fig11_c")):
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
            ax.set_ylabel(yl, labelpad=3)
            fit_y(ax, tag)
            sty(ax)
        hs = [Line2D([0], [0], color=COLOR["covex"], lw=1.2, marker="o", ms=2.5), Line2D([0], [0], color=COLOR["mooncake-v3"], lw=1.2, marker="o", ms=2.5), Line2D([0], [0], color="#555", lw=1.0), Line2D([0], [0], color="#555", lw=1.0, ls="--")]
        legend_row(fg, hs, [OURS, "Mooncake", "Live", "Emulated"], 0.0, H, W, fs=FT)
        letter(a1, "(b)", "Fig11_b")
        letter(a2, "(c)", "Fig11_c")
        cap = ("Live testbed against the emulated network at three round-trip times on a 16-device fleet. "
               "For each system the solid line joins the live runs and the dashed line joins the emulated runs of the same cells, with one translucent band between them. "
               "Panel (b) shows the gain, the additional correct responses over device-only, and panel (c) shows alert attainment. Single seed.")
        return F.save(fg, stem, cap, rows, [4], notes=["the 44.8 ms tick is labelled 45 for width", "y limits are the data range padded by 8 percent, the legend row is set at 9.5 pt to fit the column", f"data span fraction of the plot height: { {k: v for k, v in SPAN_LOG.items() if k.startswith('Fig11')} }", f"panel letter corners: { {k: v for k, v in LETTER_LOG.items() if k.startswith('Fig11')} }"])
    build.__name__ = stem
    return fit_height(build, 1.7)


def appb(stem="AppB_characterization", H0=0):
    def build(H):
        fonts(False)
        W = DOUBLE
        lefts, ws = geometry(W, [0.60, 0.58, 0.58], 0.0, widths=[1.40, 1.95, 1.85])
        h = 1.12
        bot, topm = 0.58, 0.40
        H = bot + h + topm
        rows = Rows(stem, [4], sources=[])
        fg = F.fig(W, H)
        a, b, c = [ax_in(fg, W, H, l, bot, w_, h) for l, w_ in zip(lefts, ws)]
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
        a.set_ylabel("Accuracy", labelpad=3)
        sty(a)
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
        b.set_xlabel("First-token time (s)", labelpad=1)
        b.set_ylabel("Accuracy", labelpad=3)
        b.set_xlim(-0.2, 7.4)
        b.set_xticks([0, 3, 6])
        fit_y(b, "AppB_b", include=())
        b.axvline(3.0, color="#444", ls="--", lw=0.7)
        sty(b)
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
        c.set_ylabel("Time (s)", labelpad=3)
        sty(c)
        letter(a, "(a)", "AppB_a")
        letter(b, "(b)", "AppB_b")
        letter(c, "(c)", "AppB_c")
        for ym in [0.95 + 0.05 * i for i in range(12)]:
            a.set_ylim(0, ym)
            a.set_yticks([0, 0.4, 0.8])
            try:
                legend_inside(fg, a, [Patch(facecolor="white", edgecolor="#555", hatch="///"), Patch(color="#555")], ["Recent window", "Full history"], "appb_a", locs=["upper right", "upper left"])
                break
            except NoFit:
                continue
        else:
            raise NoFit("appb_a")
        hs = [Patch(color=DEV_C), Patch(color=CLOUD_C), Line2D([0], [0], marker="^", color="w", mfc="white", mec="#555", ms=5), Line2D([0], [0], marker="o", color="w", mfc="white", mec="#555", ms=5), Line2D([0], [0], marker="o", color="w", mfc="#555", mec="#555", ms=5)]
        lb = V.legend_in(fg, b, hs, ["Device", "Cloud", "Full history", "Recent window", "Warm (filled)"], tag="appb_b", ncol=3, hl=1.2, cs=0.8, lsp=0.2, fs=FL, locs=["upper right", "upper left", "lower right"], row_fallback=True)
        for yc in (16, 18, 20, 23, 26, 30, 34, 38, 44):
            c.set_ylim(0, yc)
            c.set_yticks([0, 5, 10, 15])
            try:
                legend_inside(fg, c, [Patch(color="#D55E00"), Patch(color="#4D4D4D")], ["Delay imposed on others", "Rebuild time"], "appb_c", locs=["upper right", "upper left"])
                break
            except NoFit:
                continue
        else:
            raise NoFit("appb_c")
        cap = ("Workload characterization from committed measurements. "
               f"Panel (a) shows accuracy on 69 long-history questions with the recent window and with full history, rising from {cells['Device']['recent']['p'] * 100:.0f}% to {cells['Device']['full']['p'] * 100:.0f}% on the device and from {cells['Cloud']['recent']['p'] * 100:.0f}% to {cells['Cloud']['full']['p'] * 100:.0f}% on the cloud. "
               f"Panel (b) shows accuracy against first-token time, where a cold device pays {dd['ttft']:.2f} s with full history against the 3 s recall deadline and a warm recent window responds in {dw['ttft']:.2f} s. "
               f"Panel (c) shows the delay a rebuild imposes on other jobs, a median of {imp['mono'][0]:.1f} s for a monolithic prefill against {imp['piece1024'][0]:.1f} s for 1024-token pieces. These are committed measurements.")
        return F.save(fg, stem, cap, rows, [4], notes=["panel (c) legend reads Delay imposed on others and Rebuild time (series names in rows.json are the v3 names); panel (b) 3 s line is the recall deadline; panel (b) y limits are the data range padded by 8 percent", f"data span fraction of the plot height: { {k: v for k, v in SPAN_LOG.items() if k.startswith('AppB')} }", f"panel letter corners: { {k: v for k, v in LETTER_LOG.items() if k.startswith('AppB')} }"])
    build.__name__ = stem
    return fit_height(build, 1.9)


def fig01(seeds, stem="Fig01_teaser", cond="n20", H0=0):
    tc = {s: A.teaser_cells(s) for s in seeds}

    def build(H):
        fonts(True)
        W = SINGLE
        rows = Rows(stem, seeds)
        present = [a for a in A.TEASER_ALL if all(a in tc[s] for s in seeds)]
        PITCH = 0.19
        bot, topm = 0.50, 0.06
        h = PITCH * len(present)
        H = bot + h + topm
        fg = F.fig(W, H)
        ax = ax_in(fg, W, H, 1.95, bot, W - 1.95 - 0.10, h)
        gains = {a: stat([fdata.score(tc[s][a])["gain"] for s in seeds])[0] for a in present}
        order = ["covex"] + sorted([a for a in present if a != "covex"], key=lambda a: -gains[a])
        zero_drawn = []
        for y, a in enumerate(order):
            col = F.COLOR["covex"] if a == "covex" else (A.GREY_STATEFUL if a in A.STATEFUL else A.GREY_STATELESS)
            vals = [fdata.score(tc[s][a])["gain"] for s in seeds]
            for s, v in zip(seeds, vals):
                rows.add("a", A.PLAIN[a], y, v, cell=tc[s][a], seed=s, metric="gain over device-only (true value; drawn at zero when negative)", citation=A.CITE[a] if a != "covex" else None)
            m, lo, hi = stat(vals)
            md, lod, hid = max(m, 0), max(lo, 0), max(hi, 0)
            if m < 0:
                zero_drawn.append(A.PLAIN[a])
            ax.barh(y, md, color=col, height=0.72, lw=0)
            if hi - lo > 0:
                ax.errorbar(md, y, xerr=[[md - lod], [hid - md]], color="k", lw=0.5, capsize=1.2)
            ax.text(md + 1.5, y, f"{m:+.0f}" if len(seeds) == 1 else f"{m:+.1f}", va="center", ha="left", fontsize=FL)
            ax.text(-0.03, y, A.CITE[a], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=FL)
        extras = [a for a in tc[seeds[0]] if a not in A.TEASER_ALL and all(a in tc[s] for s in seeds)]
        for a in extras:
            for s in seeds:
                rows.add("extra", a, -1, fdata.score(tc[s][a])["gain"], cell=tc[s][a], seed=s, metric="gain over device-only", note="extra cell at the floor, not in the label list and not drawn")
        ax.set_yticks([])
        ax.set_ylim(len(order) - 0.5, -0.5)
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
        lg = fg.legend(hs, [OURS_PGF, "Stateful", "Stateless"], loc="upper center", ncol=3, bbox_to_anchor=(0.5, low / (H * 72) - 0.05 / H), **LEG, fontsize=FL)
        missing = [A.PLAIN[a] for a in A.TEASER_ALL if a not in order]
        return F.save(fg, stem, "x", rows, seeds, notes=[f"bars drawn: {len(order)} (the label list); missing arms at {cond} (not drawn, not zero): " + (", ".join(missing) or "none"), f"extra cells at the floor, in rows.json, not drawn: {extras}", f"negative gains drawn at zero, true values in rows.json: {zero_drawn}", "bar pitch 0.19 in so that 13 bars of 10 pt text fit", "legend is a single row under the x axis (Stateful and Stateless baseline), so it cannot meet any value label for any number of arms"])
    build.__name__ = stem
    return build(0), 0
