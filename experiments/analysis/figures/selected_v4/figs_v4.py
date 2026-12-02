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
import ffig as G_F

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
PLACEMENT_LOG = {}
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


def letter(ax, s, tag, at=None):
    """Panel letter inside the axes, in the first corner (top-left first) where it touches no data, text or legend."""
    if at is not None:
        t = ax.text(at[0], at[1], s, transform=ax.transAxes, fontsize=FP, fontweight="bold", ha=at[2], va=at[3], zorder=8, bbox=dict(fc="white", ec="none", pad=1.0, alpha=0.95))
        LETTER_LOG[tag] = f"fixed position {at[:2]} with white box"
        ax._letter_text = t
        return LETTER_LOG[tag]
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
            ax._letter_text = t
            return corner
        t.remove()
    t = ax.text(0.04, 0.96, s, transform=ax.transAxes, fontsize=FP, fontweight="bold", ha="left", va="top", zorder=8, bbox=dict(fc="white", ec="none", pad=1.0, alpha=0.9))
    LETTER_LOG[tag] = "top-left with white box"
    ax._letter_text = t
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
ROW_H = 0.95


def row_fit(fg, axes):
    """Keeps every artist at or below the top of the plot box, so that a panel can be cropped tight at the top with equal boxes."""
    fg.canvas.draw()
    rend = fg.canvas.get_renderer()
    for ax in axes:
        box = ax.get_window_extent(rend)
        for _ in range(40):
            lo, hi = ax.get_ylim()
            shown = [t.label1 for t, v in zip(ax.yaxis.get_major_ticks(), ax.get_yticks()) if lo - 1e-9 <= v <= hi * (1 + 1e-9) and t.label1.get_text() and t.label1.get_visible()]
            if not any(t.get_window_extent(rend).y1 > box.y1 + 0.5 for t in shown):
                break
            ticks = ax.get_yticks()
            labs = [t.get_text() for t in ax.get_yticklabels()]
            if ax.get_yscale() == "log":
                ax.set_ylim(lo, hi * (hi / lo) ** 0.02)
                ax.set_yticks(ticks)
                ax.set_yticklabels(labs)
            else:
                ax.set_ylim(lo, hi + 0.02 * (hi - lo))
                ax.set_yticks(ticks)
            fg.canvas.draw()
        lab = ax.yaxis.label
        if lab.get_text() and lab.get_window_extent(rend).height > 0.95 * box.height:
            ax.set_ylabel(lab.get_text(), labelpad=ax.yaxis.labelpad, loc="top")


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


def cell3(arm, cname, seed):
    """Cell name of (arm, condition, seed): seed 4 from the committed cell lists (n16 is the actionfix and reused cells), seeds 5 and 7 from the verified name patterns."""
    if seed == 4:
        return K.cell(4, cname, arm)
    load_extra("appc1_s57.cells.txt")
    n, tag = {"n16": (16, "L3"), "n20": (20, "L3"), "n24": (24, "L3"), "n32": (32, "L3"), "L1.5": (16, "L1.5"), "L2.5": (16, "L2.5"), "L3": (16, "L3"), "L4": (16, "L4"), "L5": (16, "L5")}[cname]
    base = {"covex": "covex-v6-fair-final-cand-tl", "mooncake-v3": "mooncake-v3", "confidence-cascade": "confidence-cascade", "llf": "llf"}[arm]
    return f"{base}_n{n}_s{seed}_1200s_h27_3t_{tag}_epg_rq30" + ("_qp_d356" if arm == "covex" else "_d356")


def three_seed(arm, cname, fn, seeds):
    out = []
    for s in seeds:
        c = cell3(arm, cname, s)
        out.append((s, c, fn(fdata.score(c), c)))
    return out


def draw_whiskers(ax, xs, per_point, arm, clip_zero=False):
    """Mean line, no error bars."""
    ms = []
    for vals in per_point:
        v = [x[2] for x in vals]
        m = sum(v) / len(v)
        if clip_zero:
            m = max(m, 0)
        ms.append(m)
    ax.plot(xs, ms, color=COLOR[arm], lw=1.1, marker="o", ms=2.2)


def p_gain_fleet(ax, seeds, rows, panel="b"):
    cs = [("n16", 16), ("n20", 20), ("n24", 24), ("n32", 32)]
    neg = set()
    for arm in ARMS:
        per = []
        for c, n in cs:
            vals = three_seed(arm, c, K.gain, seeds)
            for s, cell, v in vals:
                rows.add(panel, arm, n, v, cell=cell, seed=s, metric="gain over device-only (true value; the drawn mean is clipped at zero when negative)")
            if sum(x[2] for x in vals) / len(vals) < 0:
                neg.add(n)
            per.append(vals)
        draw_whiskers(ax, [n for _, n in cs], per, arm, clip_zero=True)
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
        per = []
        for c, n in cs:
            vals = three_seed(arm, c, K.median_ttft, seeds)
            for s, cell, v in vals:
                rows.add(panel, arm, n, v, cell=cell, seed=s, metric="median first-token time s")
            per.append(vals)
        draw_whiskers(ax, [n for _, n in cs], per, arm)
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
        per = []
        for L, c in A.DEADLINES:
            vals = three_seed(arm, c, K.gain, seeds)
            for s, cell, v in vals:
                rows.add(panel, arm, L, v, cell=cell, seed=s, metric="gain over device-only")
            per.append(vals)
        draw_whiskers(ax, [L for L, _ in A.DEADLINES], per, arm)
    ax.axvline(3, color="#444", ls=":", lw=0.8)
    ax.set_xlabel("Recall deadline (s)", labelpad=1)
    ax.set_ylabel("Gain (responses)", labelpad=3)
    ax.set_xticks([1.5, 3, 5])
    fit_y(ax, "Fig05_d")
    ax.set_ylim(ax.get_ylim()[0], 58)
    ax.set_yticks([10, 20, 30, 40, 50])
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
    ax.set_xticks([0, 1.15])
    ax.set_xticklabels(["16", "32"])
    ax.set_xlabel("Number of devices", labelpad=1)
    ax.set_ylabel("Prefill tokens (M)", labelpad=3)
    ax.set_xlim(-0.5, 1.65)
    ax.set_ylim(0, 7.5)
    ax.set_yticks([0, 3, 6])
    sty(ax)

    def seg(c, a, key):
        v = {k: np.mean([st[(s, c, a)][k] for s in seeds_used]) / 1e6 for k in ("ontime", "late", "prep")}
        return {"ontime": 0.0, "late": v["ontime"], "prep": v["ontime"] + v["late"]}[key], v[key]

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
def fig05_means(rows):
    """Three-seed means table of panels (b) to (d), computed from the rows that are drawn."""
    out = []
    for panel, what, xname, fmt in (("b", "gain", "devices", "{:.1f}"), ("c", "median first-token time s", "devices", "{:.3f}"), ("d", "gain", "recall deadline s", "{:.1f}")):
        got = {}
        for r in rows.rows:
            if r["panel"] == panel:
                got.setdefault((r["series"], r["x"]), {})[r["seed"]] = r["value"]
        for (series, x), v in got.items():
            if sorted(v) != [4, 5, 7]:
                raise RuntimeError(f"panel {panel} {series} {x}: seeds {sorted(v)}")
            per = ", ".join(fmt.format(v[s]) if panel == "c" else f"{v[s]:g}" for s in (4, 5, 7))
            out.append(f"means table panel ({panel}) {series} {xname} {x:g} {what}, seeds 4, 5, 7 = {per}, mean {fmt.format(sum(v.values()) / 3)}")
    return out


def row1(seeds, stem="Fig05_row_e2e_scale_deadline", H0=0):
    def build(H):
        fonts(True)
        W = DOUBLE
        lefts, ws = geometry(W, [0.62, 0.52, 0.62, 0.52], 0.05)
        w = ws[0]
        h = ROW_H
        bot, topm = 0.50, 0.36
        H = bot + h + topm
        S3 = [4, 5, 7]
        rows = Rows(stem, S3)
        fg = F.fig(W, H)
        axs = [ax_in(fg, W, H, l, bot, w, h) for l in lefts]
        a, b, c, d = axs
        p_ttft_time(a, [4], rows, "a")
        neg = p_gain_fleet(b, S3, rows, "b")
        p_ttft_fleet(c, S3, rows, "c")
        p_deadline(d, S3, rows, "d")
        row_fit(fg, axs)
        means3 = fig05_means(rows)
        arm_handles_row(fg, 0.0, H, W, extra=[(Line2D([0], [0], color="#444", ls="--", lw=0.9), "1 s alert deadline"), (Line2D([0], [0], color="#444", ls=":", lw=0.9), "3 s recall deadline")])
        for ax, s, t in ((a, "(a)", "Fig05_a"), (b, "(b)", "Fig05_b"), (c, "(c)", "Fig05_c"), (d, "(d)", "Fig05_d")):
            letter(ax, s, t)
        who = ", ".join(map(str, neg[:-1])) + (" and " if len(neg) > 1 else "") + str(neg[-1]) if neg else ""
        cap = ("End-to-end behaviour, scaling and deadlines. "
               "Panel (a) shows the median first-token time of cloud requests in each minute on a 32-device fleet on a log axis with the 1 s alert and 3 s recall deadlines marked on the axis. "
               "Panel (b) shows the gain, the additional correct responses over device-only, as the fleet grows from 16 to 32 devices, with gains below the device-only configuration drawn at zero (LLF at " + who + " devices). "
               "Panel (c) shows the median first-token time against the fleet size with the same deadline lines. "
               "Panel (d) shows the gain on 16 devices as the recall deadline is relaxed, with the deployed 3 s deadline dotted. Panel (a) is a single seed and panels (b) to (d) are means over seeds 4, 5 and 7 without error bars.")
        return F.save(fg, stem, cap, rows, S3, notes=means3 + ["panel (a), the first-token time over a run, is seed 4 only; panels (b) to (d) are the mean of seeds 4, 5, 7, means only without error bars (n16 seed 4 is the _qp_actionfix cell and the reused mooncake-v3 cell, seeds 5 and 7 are _qp_d356 and _d356 cells)", f"fleet sizes with a negative gain: {neg}", "panel (a) log axis; the confidence cascade line ends at minute 12.5 because no request submitted after that minute received a first token before the run ended", "y limits are the data range padded by 8 percent, panel (b) keeps 0 as its lower limit because LLF points are drawn at zero", f"data span fraction of the plot height: { {k: v for k, v in SPAN_LOG.items() if k.startswith('Fig05')} }", f"panel letter corners: { {k: v for k, v in LETTER_LOG.items() if k.startswith('Fig05')} }"])
    build.__name__ = stem
    return fit_height(build, 1.7)


def row2(seeds=None, stem="Fig08_row_outage_efficiency_ablation", H0=0, ablation=False, allow_missing=False, abl_seeds=(4, 5, 7), abl_legend="none", box_aspect=1.8, topm_row=0.36, box_h=ROW_H, abl_encoding="variants", outage_bars=False, outage_seeds=(4, 7), abl_leg="auto"):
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
        lefts, ws = geometry(W, [0.52, 0.52, 0.55, 0.55 if ablation else 0.05], 0.05)
        w = ws[0]
        h = box_h
        bot, topm = 0.50, topm_row
        H = bot + h + topm
        rows = Rows(stem, list(sd))
        fg = F.fig(W, H)
        a, b, c, d = [ax_in(fg, W, H, l, bot, w, h) for l in lefts]
        out_notes = p_outage_bars(a, rows, outage_seeds, allow_missing) if outage_bars else []
        if not outage_bars:
            p_outage(a, seeds4, rows, "a")
        p_tokens(b, rows, st, sd)
        p_hit(c, st, sd)
        for (s, c_, a_), v in st.items():
            rows.add("b", a_, f"n{c_}", v["total"] / 1e6, cell=v["cell"], seed=s, ontime_tokens=v["ontime"], late_or_unused_tokens=v["late"], preparation_tokens=v["prep"], cache_hit_rate=v["hit"], budget_spent_gpu_s=v["gpu_spent"], budget_limit_gpu_s=v["gpu_limit"],
                     source="request.jsonl.gz prompt_tokens - cached_tokens (engine reported), split by opportunity link and the late set of outcomes.jsonl and cell.json rows")
        if ablation:
            abl_notes = (p_ablation2 if abl_encoding == "variants" else p_ablation)(d, rows, abl_seeds, allow_missing, abl_leg) if abl_encoding == "variants" else p_ablation(d, rows, abl_seeds, allow_missing)
        else:
            abl_notes = []
            d.set_xlim(0, 1)
            d.set_ylim(0, 1)
            d.add_patch(matplotlib.patches.Rectangle((0.0, 0.0), 1.0, 1.0, fill=False, ec="#777", lw=0.8, ls="--"))
            d.text(0.5, 0.45, "Fig 10\nablation", ha="center", va="center", fontsize=FL, color="#555")
            d.axis("off")
        row_fit(fg, [a, b, c, d])
        arm_handles_row(fg, 0.0, H, W, extra=list(ABL_ROW_EXTRA) or None)
        cat = [Stripes([COLOR[x] for x in LEG_ORDER]), Patch(facecolor=LATE_GREY), Patch(facecolor="#E3E3E3", edgecolor="#4D4D4D", linewidth=0.6)]
        if ablation and abl_legend == "row":
            cat = [Patch(facecolor=ABL_COL[k], edgecolor=ABL_EDGE[k], linewidth=0.6, hatch=ABL_HATCH[k]) for k in ABL_ORDER]
            legend_row(fg, cat, [ABL_LABELS[k] for k in ABL_ORDER], 0.23, H, W)
        if ablation and abl_legend == "inside":
            hs_a = [Patch(facecolor=ABL_COL[k], edgecolor=ABL_EDGE[k], linewidth=0.6, hatch=ABL_HATCH[k]) for k in ABL_ORDER]
            try:
                legend_inside(fg, d, hs_a, [ABL_LABELS[k] for k in ABL_ORDER], "Fig08_d_legend", ncol=1, locs=["upper right"])
            except NoFit:
                abl_notes.append("DRAFT: the three-entry legend does not fit inside panel (d) without overlapping bars, legend omitted")
                d.set_ylim(0, d.get_ylim()[1])
        for ax, s, t in ((a, "(a)", "Fig08_a"), (b, "(b)", "Fig08_b"), (c, "(c)", "Fig08_c")) + ((d, "(d)", "Fig08_d"),) if ablation else ((a, "(a)", "Fig08_a"), (b, "(b)", "Fig08_b"), (c, "(c)", "Fig08_c")):
            letter(ax, s, t)
        if not ablation:
            d.annotate("(d)", xy=(0.04, 0.96), xycoords="axes fraction", fontsize=FP, fontweight="bold", ha="left", va="top")
        cap = ("Outage, prefill efficiency and ablation. "
               "Panel (a) shows the gain, the additional correct responses over device-only, with 20 devices without and with an outage that disconnects 14 recall devices from 622 s to 922 s, as the mean of seeds 4 and 7. "
               "Panel (b) shows the prefill tokens offered to the engine on 16 and 32 devices as the mean over seeds 4, 5 and 7, where the segments are on time, late or unused, and evidence preparation. "
               "Panel (c) shows the share of prompt tokens served from the cache. "
               "Panel (d) shows the gain on 32 devices for the ablation variants with full and half memory, as the mean of seeds 4, 5 and 7. The tokens are engine-reported and the confidence cascade exhausted its 1,200 GPU-second harness budget at 32 devices on every seed.")
        return F.save(fg, stem, cap, rows, list(sd), notes=abl_notes + out_notes + ["panel (a) is the mean of seeds 4 and 7; panels (b), (c) and (d) are the mean of seeds 4, 5, 7, means only without error bars", "the segment categories of panel (b) are labelled directly in the bars (on time, late or unused, prep. with a leader line), group labels are the tick labels 16 and 32 under the x label Number of devices", f"data span fraction of the plot height: { {k: v for k, v in SPAN_LOG.items() if k.startswith('Fig08')} }", f"panel letter corners: { {k: v for k, v in LETTER_LOG.items() if k.startswith('Fig08')} }"])
    build.__name__ = stem
    return fit_height(build, 1.9)


def _alert_early1():
    d = M.gj("reports/figures/early1_results.json")["formats"]["epg-2fps (StudySH-EP)"]["splits"]["ALL"]["by_model"]
    return (d["4B"]["ap"]["0.5"]["ap"],) + tuple(d["4B"]["ap"]["0.5"]["ci"]), (d["32B"]["ap"]["0.5"]["ap"],) + tuple(d["32B"]["ap"]["0.5"]["ci"])


def fig02(stem="Fig02_accuracy_ttft", H0=0):
    def build(H):
        fonts(True)
        W = SINGLE
        lefts, ws = geometry(W, [0.46, 0.50], 0.05, widths=[1.20, 1.10])
        h = 1.20
        bot, topm = 0.52, 0.12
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
        host_key = [Line2D([0], [0], color="#0072B2", marker="D", ms=6.5, mec="white", mew=0.8, ls="none")]
        y0 = b.get_ylim()[1]
        for ym in [y0 + 0.2 * i for i in range(0, 40)]:
            b.set_ylim(0, ym)
            b.set_yticks([0, 3, 6])
            try:
                legend_inside(fg, b, host_key, ["Host offload\n(11k tokens)"], "fig02b", hl=0.15, fs=FT, locs=["upper left"])
                break
            except NoFit:
                continue
        else:
            raise NoFit("fig02b")
        SPAN_LOG["Fig02_b"] = round(float((7.84 - 0.15) / ym), 3)
        for ya in [1.0 + 0.05 * i for i in range(0, 20)]:
            a.set_ylim(0, ya)
            a.set_yticks([0, 0.5, 1.0])
            try:
                legend_inside(fg, a, [Patch(color=DEV_C), Patch(color=CLOUD_C)], ["Device VLM (4B)", "Cloud VLM (32B)"], "fig02a", fs=FT, hl=0.3, locs=["upper left", "upper right"])
                SPAN_LOG["Fig02_a_ytop"] = round(ya, 2)
                break
            except NoFit:
                continue
        else:
            raise NoFit("fig02a")
        letter(a, "(a)", "Fig02_a", at=(0.04, 0.58, "left", "center"))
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
        lefts, ws = geometry(W, [0.46, 0.43], 0.005, widths=[1.2025, 1.2025])
        w = ws[0]
        h = ROW_H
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
        row_fit(fg, [a1, a2])
        hs = [Line2D([0], [0], color=COLOR["covex"], lw=1.2, marker="o", ms=2.5), Line2D([0], [0], color=COLOR["mooncake-v3"], lw=1.2, marker="o", ms=2.5), Line2D([0], [0], color="#555", lw=1.0), Line2D([0], [0], color="#555", lw=1.0, ls="--")]
        legend_row(fg, hs, [OURS, "Mooncake", "Live", "Emulated"], 0.0, H, W, fs=FT)
        letter(a1, "(b)", "Fig11_b")
        letter(a2, "(c)", "Fig11_c")
        cap = ("Live testbed against the emulated network at three round-trip times on a 16-device fleet. "
               "For each system the solid line joins the live runs and the dashed line joins the emulated runs of the same cells, with one translucent band between them. "
               "Panel (b) shows the gain, the additional correct responses over device-only, and panel (c) shows alert attainment. Single seed.")
        return F.save(fg, stem, cap, rows, [4], notes=["panels (b) and (c) are not means over seeds 4, 5, 7: each point is one live testbed run or one emulated run of the same cell (seed 4, 16 devices) from the committed live latency sweep", "no error bars; the translucent band joins the live and the emulated value of one system and is not a spread over seeds", "the 44.8 ms tick is labelled 45 for width", "y limits are the data range padded by 8 percent, the legend row is set at 9.5 pt to fit the column", f"data span fraction of the plot height: { {k: v for k, v in SPAN_LOG.items() if k.startswith('Fig11')} }", f"panel letter corners: { {k: v for k, v in LETTER_LOG.items() if k.startswith('Fig11')} }"])
    build.__name__ = stem
    return fit_height(build, 1.7)


def appb(stem="AppB_characterization", H0=0):
    def build(H):
        fonts(True)
        W = DOUBLE
        lefts, ws = geometry(W, [0.55, 0.55, 0.50], 0.0, widths=[1.17, 1.20, 1.27])
        h = 1.30
        bot, topm = 0.58, 0.72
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
        a.set_ylim(0, 0.9)
        a.set_yticks([0, 0.4, 0.8])
        top_kw = dict(loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=1, fontsize=FT, frameon=False, labelspacing=0.15, handlelength=1.0, handletextpad=0.3, borderpad=0.1, borderaxespad=0.1)
        a.legend([Patch(facecolor="white", edgecolor="#555", hatch="///"), Patch(color="#555")], ["Recent window", "Full history"], **top_kw)
        hs = [Patch(color=DEV_C), Patch(color=CLOUD_C), Line2D([0], [0], marker="^", color="w", mfc="white", mec="#555", ms=5), Line2D([0], [0], marker="o", color="w", mfc="white", mec="#555", ms=5), Line2D([0], [0], marker="o", color="w", mfc="#555", mec="#555", ms=5)]
        fg.legend(hs, ["Device", "Cloud", "Full history", "Recent window", "Warm (filled)"], loc="lower center", bbox_to_anchor=(0.5, (bot + h + 0.37) / H), ncol=5, fontsize=FT, frameon=False, handlelength=1.2, handletextpad=0.3, columnspacing=0.8, borderpad=0.1, borderaxespad=0.0)
        hi_c = max(own_[2] for own_ in list(imp.values()) + list(own.values()))
        c.set_ylim(0, hi_c * 1.07)
        c.set_yticks([0, 5, 10, 15])
        c.legend([Patch(color="#D55E00"), Patch(color="#4D4D4D")], ["Delay imposed on others", "Rebuild time"], **top_kw)
        letter(a, "(a)", "AppB_a")
        letter(b, "(b)", "AppB_b")
        letter(c, "(c)", "AppB_c")
        cap = ("Workload characterization from committed measurements. "
               f"Panel (a) shows accuracy on 69 long-history questions with the recent window and with full history, rising from {cells['Device']['recent']['p'] * 100:.0f}% to {cells['Device']['full']['p'] * 100:.0f}% on the device and from {cells['Cloud']['recent']['p'] * 100:.0f}% to {cells['Cloud']['full']['p'] * 100:.0f}% on the cloud. "
               f"Panel (b) shows accuracy against first-token time, where a cold device pays {dd['ttft']:.2f} s with full history against the 3 s recall deadline and a warm recent window responds in {dw['ttft']:.2f} s. "
               f"Panel (c) shows the delay a rebuild imposes on other jobs, a median of {imp['mono'][0]:.1f} s for a monolithic prefill against {imp['piece1024'][0]:.1f} s for 1024-token pieces. These are committed measurements.")
        return F.save(fg, stem, cap, rows, [4], notes=["panel (c) legend reads Delay imposed on others and Rebuild time (series names in rows.json are the v3 names); panel (b) 3 s line is the recall deadline; panel (b) y limits are the data range padded by 8 percent", f"data span fraction of the plot height: { {k: v for k, v in SPAN_LOG.items() if k.startswith('AppB')} }", f"panel letter corners: { {k: v for k, v in LETTER_LOG.items() if k.startswith('AppB')} }"])
    build.__name__ = stem
    return fit_height(build, 1.9)


TEASER_AXW = 1.584


def fig01(seeds, stem="Fig01_teaser", cond="n20", H0=0):
    tc = {s: A.teaser_cells(s) for s in seeds}

    def build(H):
        fonts(True)
        W = SINGLE
        rows = Rows(stem, seeds)
        present = [a for a in A.TEASER_ALL if all(a in tc[s] for s in seeds)]
        per = {a: [fdata.score(tc[s][a])["gain"] for s in seeds] for a in present}
        if sorted(seeds) == [4, 5, 7]:
            rep3 = report_3seed("research/d356_reports/n20_teaser_3seed.md")
            for a in list(present) + [x for x in tc[seeds[0]] if x not in A.TEASER_ALL]:
                got = [fdata.score(tc[s][a])["gain"] for s in sorted(seeds)]
                if got != rep3[a]["seeds"]:
                    raise RuntimeError(f"per-seed gains of {a} differ from n20_teaser_3seed.md: {got} against {rep3[a]['seeds']}")
                if abs(sum(got) / 3 - rep3[a]["mean"]) > 0.051:
                    raise RuntimeError(f"mean of {a} differs from the report")
        means = {a: sum(v) / len(v) for a, v in per.items()}
        order = ["covex"] + sorted([a for a in present if a != "covex"], key=lambda a: -means[a])
        PITCH = 0.13
        TOPROWS = 1.6
        bot, topm = 0.50, 0.06
        h = PITCH * (len(order) + TOPROWS)
        H = bot + h + topm
        AXW = TEASER_AXW
        W = 1.95 + AXW + 0.10
        fg = F.fig(W, H)
        ax = ax_in(fg, W, H, 1.95, bot, AXW, h)
        for y, a in enumerate(order):
            col = F.COLOR["covex"] if a == "covex" else (A.GREY_STATEFUL if a in A.STATEFUL else A.GREY_STATELESS)
            for s, v in zip(seeds, per[a]):
                rows.add("a", A.PLAIN[a], y, v, cell=tc[s][a], seed=s, metric="gain over device-only", citation=A.CITE[a] if a != "covex" else None)
            m = means[a]
            if len(seeds) > 1:
                rows.add("summary", A.PLAIN[a], y, m, kind="mean", range_lo=min(per[a]), range_hi=max(per[a]), n=len(seeds), source="mean over seeds, the exact value, the bar label is rounded for display")
            ax.barh(y, m, color=col, height=0.72, lw=0)
            lab = f"{m:+.0f}"
            ax.text(max(m, 0) + 1.5, y, lab, va="center", ha="left", fontsize=FT, fontweight="bold" if a == "covex" else "normal")
            ax.text(-0.03, y, A.CITE[a], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=FT)
        extras = [a for a in tc[seeds[0]] if a not in A.TEASER_ALL and all(a in tc[s] for s in seeds)]
        for a in extras:
            for s in seeds:
                rows.add("extra", a, -1, fdata.score(tc[s][a])["gain"], cell=tc[s][a], seed=s, metric="gain over device-only", note="extra cell at the floor, not in the label list and not drawn")
        best = max((a for a in order if a != "covex"), key=lambda a: means[a])
        ratio = means["covex"] / means[best]
        ax.set_yticks([])
        ax.set_ylim(len(order) - 0.5, -0.5 - TOPROWS)
        ax.axvline(0, color=F.INK, lw=0.5)
        ya = -0.95
        ax.annotate("", xy=(means["covex"], ya), xytext=(means[best], ya), arrowprops=dict(arrowstyle="<->", color="#222", lw=0.8, shrinkA=0, shrinkB=0))
        ax.text((means["covex"] + means[best]) / 2, ya - 0.22, f"{ratio:.1f}$\\times$", fontsize=FP, fontweight="bold", ha="center", va="bottom")
        top_tick = 25 * int(np.ceil(1.4 * means["covex"] / 25.0))
        ax.set_xlim(-6, top_tick)
        ax.set_xticks(list(range(0, top_tick + 1, 25)))
        ax.set_xlabel("Gain over on-device (responses)", fontsize=FT, labelpad=1, loc="right")
        sty(ax, ygrid=False)
        ax.xaxis.grid(True, color=F.GRID, lw=0.4)
        ax.spines["left"].set_visible(False)
        hs = [Patch(color=F.COLOR["covex"]), Patch(color=A.GREY_STATEFUL), Patch(color=A.GREY_STATELESS)]
        legend_inside(fg, ax, hs, [OURS_PGF, "Stateful", "Stateless"], "Fig01_legend", fs=FT, ncol=1, hl=0.8, locs=["lower right"])
        missing = [A.PLAIN[a] for a in A.TEASER_ALL if a not in order]
        return F.save(fg, stem, "x", rows, seeds, notes=[f"bars drawn: {len(order)} (the label list); missing arms at {cond} (not drawn, not zero): " + (", ".join(missing) or "none"), f"extra cells at the floor, in rows.json, not drawn: {extras}", ("bars are the exact three-seed means, negative means are drawn as real bars left of zero, no error bars, the labels are rounded to whole numbers for display only" if len(seeds) > 1 else f"bars are the seed {seeds[0]} gains, negative gains are drawn as real bars left of zero, no error bars; the arrow and the ratio use COVEX over the best baseline of that seed"), ("the arrow and the ratio use the mean of COVEX over the mean of the best baseline by mean, a ratio of means (at n20 the 95 percent intervals of COVEX and mooncake-v3 overlap, so it is not a separated difference)" if len(seeds) > 1 else f"seed {seeds[0]} only"), f"cells used: { {s: tc[s] for s in seeds} }", "legend inside the axes at the lower right", f"x axis ends at {top_tick}, ticks every 25"])
    build.__name__ = stem
    return build(0), 0


# ---------------------------------------------------------------- appendix figures (v4.9)
T975 = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776}


def load_extra(fn):
    for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cells_extra", fn)):
        line = line.split("#", 1)[0].strip()
        if line:
            fdata.allowed().add(re.sub(r"_s\d+_", "_sN_", line.split("|")[2].strip()))


def t_interval(vals):
    """Mean and two-sided 95 percent Student-t interval over seeds (the n32_main_3seed.md method)."""
    v = np.asarray(vals, float)
    n = len(v)
    m = float(v.mean())
    s = float(v.std(ddof=1)) if n > 1 else 0.0
    hw = T975[n] * s / np.sqrt(n)
    return m, m - hw, m + hw, hw


def n32_cell(arm, seed):
    if arm == "eco-llm-slo":
        name = "eco-llm-slo_n32_s4_1200s_h27_3t_L3_epg_rq30_d356"
        return fdata.for_seed(name, seed) + ("_rerun" if seed == 5 else "")
    for lab, name, role in fdata.read_cells("n32main_s4.cells.txt"):
        if conds_arm(name) == arm:
            return fdata.for_seed(name, seed)
    raise KeyError(arm)


def conds_arm(name):
    a = name.split("_n")[0]
    return "covex" if a == "covex-v6-fair-final-cand-tl" else a


def report_3seed(path="research/d356_reports/n32_main_3seed.md"):
    txt = fdata.git("show", f"{fdata.sha()}:{path}").stdout
    out = {}
    for line in txt.splitlines():
        m = re.match(r"^\| ([\w\-]+)(?: \(COVEX\))? \| ([+\-]?\d+) \| ([+\-]?\d+) \| ([+\-]?\d+) \| ([+\-]?[\d.]+) \| (.*?) \|", line)
        if m:
            arm = "covex" if m.group(1) == "cand-tl" else m.group(1)
            ci = re.findall(r"[+\-][\d.]+", m.group(6))
            out[arm] = dict(seeds=[int(m.group(2)), int(m.group(3)), int(m.group(4))], mean=float(m.group(5)), ci=[float(x) for x in ci] if len(ci) == 2 else None)
    return out


def appc_all(stem="AppC_all_baselines", seeds=(4, 5, 7)):
    load_extra("n32_eco_s4.cells.txt")
    load_extra("n32_eco_rerun.cells.txt")
    rep = report_3seed()
    arms = [a for a in A.TEASER_ALL]
    extra_arms = ["mooncake", "mooncake-v2-dedup"]
    per = {a: [fdata.score(n32_cell(a, s))["gain"] for s in seeds] for a in arms + extra_arms}
    for a, v in per.items():
        if v != rep[a]["seeds"]:
            raise RuntimeError(f"per-seed gains of {a} differ from n32_main_3seed.md: {v} against {rep[a]['seeds']}")
    stats = {a: t_interval(per[a]) for a in per}
    for a, (m, lo, hi, hw) in stats.items():
        r = rep[a]
        if abs(m - r["mean"]) > 0.051 or (r["ci"] and (abs(lo - r["ci"][0]) > 0.051 or abs(hi - r["ci"][1]) > 0.051)) or (not r["ci"] and hw != 0):
            raise RuntimeError(f"mean or interval of {a} differs from the report: {(m, lo, hi)} against {r}")
    fonts(True)
    W = SINGLE
    order = ["covex"] + sorted([a for a in arms if a != "covex"], key=lambda a: -stats[a][0])
    PITCH = 0.19
    bot, topm = 0.50, 0.06
    h = PITCH * len(order)
    H = bot + h + topm
    rows = Rows(stem, list(seeds))
    fg = F.fig(W, H)
    ax = ax_in(fg, W, H, 1.95, bot, W - 1.95 - 0.10, h)
    zero_drawn = []
    for y, a in enumerate(order):
        col = F.COLOR["covex"] if a == "covex" else (A.GREY_STATEFUL if a in A.STATEFUL else A.GREY_STATELESS)
        m, lo, hi, hw = stats[a]
        for s, v in zip(seeds, per[a]):
            rows.add("a", A.PLAIN[a], y, v, cell=n32_cell(a, s), seed=s, metric="gain over device-only at n32 (true value; the bar is drawn at zero when the mean is negative)", citation=A.CITE[a] if a != "covex" else None)
        rows.add("summary", A.PLAIN[a], y, m, kind="mean", ci_lo=lo, ci_hi=hi, half_width=hw, n=len(seeds), method="two-sided Student-t, t=4.303, half-width t*s/sqrt(3) over the three seed gains", source="n32_main_3seed.md and figdata.cell_core of the n32 main cells")
        md, lod, hid = max(m, 0.0), max(lo, 0.0), max(hi, 0.0)
        if m < 0:
            zero_drawn.append(A.PLAIN[a])
        ax.barh(y, md, color=col, height=0.72, lw=0)
        if hw > 0:
            ax.errorbar(md, y, xerr=[[md - lod], [hid - md]], color="k", lw=0.5, capsize=1.2)
        ax.text(max(md, hid) + 1.5, y, f"{m:+.1f}", va="center", ha="left", fontsize=FL)
        ax.text(-0.03, y, A.CITE[a], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=FL)
    for a in extra_arms:
        m, lo, hi, hw = stats[a]
        for s, v in zip(seeds, per[a]):
            rows.add("extra", a, -1, v, cell=n32_cell(a, s), seed=s, metric="gain over device-only at n32", note="older Mooncake port, not drawn (as in Fig 1)")
    ax.set_yticks([])
    ax.set_ylim(len(order) - 0.5, -0.5)
    ax.axvline(0, color=F.INK, lw=0.5)
    ax.set_xlim(-8, max(stats[a][2] for a in order) * 1.5)
    ax.set_xticks([0, 50, 100])
    ax.set_xlabel("Gain (responses)", fontsize=FL, labelpad=1)
    sty(ax, ygrid=False)
    ax.xaxis.grid(True, color=F.GRID, lw=0.4)
    ax.spines["left"].set_visible(False)
    fg.canvas.draw()
    low = min(t.get_window_extent(fg.canvas.get_renderer()).y0 for t in [ax.xaxis.label])
    hs = [Patch(color=F.COLOR["covex"]), Patch(color=A.GREY_STATEFUL), Patch(color=A.GREY_STATELESS)]
    fg.legend(hs, [OURS_PGF, "Stateful", "Stateless"], loc="upper center", ncol=3, bbox_to_anchor=(0.5, low / (H * 72) - 0.05 / H), **LEG, fontsize=FL)
    return F.save(fg, stem, "x", rows, list(seeds), notes=["gain at 32 devices over the device-only floor of each seed, mean of seeds 4, 5 and 7 with the two-sided 95 percent Student-t interval of research/d356_reports/n32_main_3seed.md (t = 4.303, half-width t*s/sqrt(3))", "the per-seed gains and the mean and interval were recomputed from the committed cells with figdata.cell_core and equal the report to the unit", "baselines at exactly the same gain on all three seeds have zero-width intervals because they sit at the device-only floor on every seed, which is not an exact measurement of their effect", f"negative means drawn at zero, true values in rows.json: {zero_drawn}", "the two older Mooncake ports (mooncake, mooncake-v2-dedup, -1 on every seed) are in rows.json as panel extra and are not drawn, as in Fig 1", "eco-llm-slo cells: seed 4 is the re-run on the fixed harness tree, seed 5 is the _rerun cell (the first seed-5 cell crashed), seed 7 is the single cell", "bar pitch 0.19 in for 13 bars at 10 pt"]), H


def half_cells(arm, seed, kind):
    """Cell names of the n16 half-memory (B4) and full-memory (B1) cells of the three seeds, chosen by matching the s4, s5 and s7 B4 and B1 report gains."""
    load_extra("appc1_s57.cells.txt")
    full_s4 = {conds_arm(n): n for lab, n, r in fdata.read_cells("b1_seed4_full.cells.txt")}
    half_s4 = {conds_arm(n): n for lab, n, r in fdata.read_cells("b4_s4.cells.txt")}
    if seed == 4:
        return (full_s4 if kind == "full" else half_s4)[arm]
    tag = "kv0.5r_h0.5_L3" if kind == "half" else "L3"
    base = {"covex": "covex-v6-fair-final-cand-tl", "mooncake-v3": "mooncake-v3", "llf": "llf", "confidence-cascade": "confidence-cascade"}[arm]
    name = f"{base}_n16_s{seed}_1200s_h27_3t_{tag}_epg_rq30"
    if arm == "covex":
        return name + ("_qp" if (kind == "half" and seed == 7) else "_qp_d356")
    return name + "_d356"


APPC1_REPORT = {"half": {4: {"covex": 36, "mooncake-v3": 22, "llf": 11, "confidence-cascade": 10}, 5: {"covex": 35, "mooncake-v3": 24, "llf": 18, "confidence-cascade": 1}, 7: {"covex": 35, "mooncake-v3": 25, "llf": 11, "confidence-cascade": 11}},
                "full": {4: {"covex": 54, "mooncake-v3": 25, "llf": 9, "confidence-cascade": 17}, 5: {"covex": 33, "mooncake-v3": 21, "llf": 13, "confidence-cascade": -1}, 7: {"covex": 43, "mooncake-v3": 25, "llf": 18, "confidence-cascade": 15}}}


def appc1(seeds=(4, 5, 7), stem="AppC1_half_memory"):
    seeds = [4, 5, 7]
    arms4 = ["covex", "mooncake-v3", "confidence-cascade", "llf"]
    g = {}
    for kind in ("full", "half"):
        for a in arms4:
            for s in seeds:
                c = half_cells(a, s, kind)
                v = fdata.score(c)["gain"]
                if v != APPC1_REPORT[kind][s][a]:
                    raise RuntimeError(f"{kind} {a} seed {s}: cell_core gain {v} differs from the block report {APPC1_REPORT[kind][s][a]} ({c})")
                g[(kind, a, s)] = (v, c)
    fonts(True)
    W = SINGLE
    ml, wax, h = 0.55, 2.65, 1.45
    bot, topm = 0.50, 0.48
    H = bot + h + topm
    rows = Rows(stem, seeds)
    fg = F.fig(W, H)
    ax = ax_in(fg, W, H, ml, bot, wax, h)
    w = 0.21
    half_mean = {a: np.mean([g[("half", a, s)][0] for s in seeds]) for a in arms4}
    order = sorted(arms4, key=lambda a: -half_mean[a])
    for ai, arm in enumerate(order):
        for k, kind in enumerate(("full", "half")):
            vals = [g[(kind, arm, s)][0] for s in seeds]
            for s in seeds:
                rows.add("a", NAME[arm] if arm in NAME else arm, kind, g[(kind, arm, s)][0], cell=g[(kind, arm, s)][1], seed=s, metric="gain over device-only at n16")
            m, lo, hi = float(np.mean(vals)), min(vals), max(vals)
            rows.add("summary", NAME[arm] if arm in NAME else arm, kind, m, kind="mean", range_lo=lo, range_hi=hi, source="mean of seeds 4, 5 and 7, whiskers are the per-seed minimum and maximum")
            x = k + (ai - 1.5) * w
            ax.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0, hatch=None if k == 0 else "///", edgecolor="white" if k else None)
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1)
            ax.text(x, hi + 1.5, f"{m:.0f}", ha="center", va="bottom", fontsize=FT)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Full memory", "Half memory"])
    ax.set_ylabel("Gain (responses)", labelpad=3)
    ax.set_xlim(-0.55, 1.55)
    top = max(max(g[(k, a, s)][0] for s in seeds) for k in ("full", "half") for a in arms4)
    ax.set_ylim(0, top * 1.25)
    ax.set_yticks([0, 20, 40])
    sty(ax)
    hs, ls = V.arm_handles(order, kind="bar")
    legend_row(fg, hs, ls, 0.0, H, W, ncol=2)
    letter(ax, "(a)", "AppC1_a")
    return F.save(fg, stem, "x", rows, seeds, notes=["mean of seeds 4, 5 and 7 with the per-seed minimum to maximum range as whiskers", "per-seed gains recomputed with figdata.cell_core from the n16 half-memory (B4) and full-memory (B1) cells and equal the s4, s5 and s7 B4 and B1 reports to the unit", "half memory means a 31,488 token KV pool and a 13.5 GiB host tier; the full-memory bars are the n16 1x cells of the same three seeds from B1", "cell choice: seed-7 half-memory cand-tl cell has no _d356 suffix; the full-memory COVEX cell of seed 4 is the _qp_actionfix cell, of seeds 5 and 7 the _qp_d356 cells; mooncake-v3 of seed 4 is the reused cell"]), H


def appc2(seeds=(4,), stem="AppC2_policy_timeline", win=(700.0, 880.0)):
    seed = seeds[0]
    cell = K.cell(seed, "n32", "covex")
    rows = Rows(stem, [seed])
    t0, t1 = win
    tb = [r for r in dlog.opp_table(cell) if r["type"] == "recall" and r["t"] is not None and t0 <= r["t"] < t1]
    units = {u[1]: u[3] for u in dlog.units_timed(cell, False) if u[0] == "R"}
    cnt, notok = {}, {}
    for r in tb:
        cnt[r["dev"]] = cnt.get(r["dev"], 0) + 1
        notok[r["dev"]] = notok.get(r["dev"], 0) + (0 if r["source"] == "cloud" else 1)
    dev = sorted(cnt, key=lambda d: (-notok[d], -cnt[d], d))[0]
    dec = fdata.jl(cell, "decision.jsonl.gz")
    Wb = 5.0
    nb = int((t1 - t0) / Wb)
    xs = t0 + np.arange(nb) * Wb + Wb / 2
    fonts(True)
    W = 7.0
    ml, wax, lane_h, gap, nl = 1.85, 7.0 - 1.85 - 0.08, 0.50, 0.13, 5
    bot, topm = 0.55, 0.62
    H = bot + nl * lane_h + (nl - 1) * gap + topm
    fg = F.fig(W, H)
    axs = [ax_in(fg, W, H, ml, bot + (nl - 1 - i) * (lane_h + gap), wax, lane_h) for i in range(nl)]

    def lane_label(ax, text):
        ax.set_ylabel(text, rotation=0, ha="right", va="center", labelpad=5)

    OUTC = {"ok": "#009E73", "wrong": "#F0E442", "late": "#E69F00", "rej": "#999999"}
    a = axs[0]
    for r in dlog.opp_table(cell):
        if r["type"] == "recall" and r["dev"] == dev and r["t"] is not None and t0 <= r["t"] < t1:
            if r["source"] == "cloud":
                o = "ok" if units.get(r["opp"]) else "wrong"
            else:
                o = "late" if r["sent"] else "rej"
            a.scatter(r["t"], 0.5, s=30, color=OUTC[o], edgecolor="k", lw=0.3, zorder=3)
            rows.add("queries", dev, r["t"], o, cell=cell, seed=seed, opp=r["opp"], source="cell.json robot_rows and request.jsonl link")
    a.set_ylim(0, 1.9)
    a.set_yticks([])
    lane_label(a, "Recall queries")
    a = axs[1]
    res = sorted([r for r in fdata.jl(cell, "residency.jsonl") if r["device_id"] == dev], key=lambda r: r["t"])
    cols = {"gpu": "#2a6fdb", "host": "#9DB4CE", "cold": "#D9D9D9"}
    for i, r in enumerate(res):
        e = res[i + 1]["t"] if i + 1 < len(res) else 1200
        if e >= t0 and r["t"] <= t1:
            a.axvspan(max(r["t"], t0), min(e, t1), ymax=0.4, color=cols[r["believed_tier"]], lw=0)
            rows.add("tier", r["believed_tier"], r["t"], e, cell=cell, seed=seed, source="residency.jsonl")
    a.set_ylim(0, 1)
    a.set_yticks([])
    lane_label(a, "Evidence tier")
    a = axs[2]
    bt = np.zeros(nb)
    for k, nm, c in (("release_recall", "Admit", "#009E73"), ("defer", "Defer", "#E8A200"), ("decline", "Reject", "#CC3311")):
        v = np.array(dlog.windows([(r["t"] - t0, 1) for r in dec if r["kind"] == k and t0 <= r["t"] < t1], Wb, run_s=t1 - t0))
        a.bar(xs, v, width=Wb, bottom=bt, color=c, lw=0, label=nm)
        bt += v
        for x, y in zip(xs, v):
            rows.add("admission", nm, float(x), float(y), cell=cell, seed=seed, source="decision.jsonl.gz kinds release_recall, defer, decline, fleet wide per 5 s")
    adm_top = float(bt.max())
    lane_label(a, "Admissions per 5 s")
    a = axs[3]
    wv = np.array(dlog.windows([(r["t"] - t0, 1) for r in dec if r["kind"] == "touch" and t0 <= r["t"] < t1], Wb, run_s=t1 - t0))
    a.bar(xs, wv, width=Wb, color="#2a6fdb", lw=0)
    for x, y in zip(xs, wv):
        rows.add("planner", "warm", float(x), float(y), cell=cell, seed=seed, source="decision.jsonl.gz kind touch (keep-warm), fleet wide per 5 s")
    a.set_ylim(0, float(wv.max()) * 1.08)
    a.set_yticks(nice_ticks(0, float(wv.max()) * 1.08)[:4])
    lane_label(a, "Planner warms per 5 s")
    a = axs[4]
    ts = dlog.ttft_by_minute(cell, width=10)
    pts = [(t[0], t[1]) for t in ts if t[1] is not None and t0 <= t[0] < t1]
    a.plot([p[0] for p in pts], [p[1] for p in pts], color=F.COLOR["covex"], lw=1.3, marker="o", ms=2.5)
    for p in pts:
        rows.add("first token", "median per 10 s", p[0], p[1], cell=cell, seed=seed, source="request.jsonl.gz t_first_token - t_submit by submit window of 10 s")
    a.axhline(3.0, color="#444", ls="--", lw=0.8)
    span = fit_y(a, "AppC2_e", include=(3.0,))
    a.set_yticks([1, 2, 3])
    a.set_yticklabels(["1s", "2s", "3s"])
    lane_label(a, "First-token time")
    a.set_xlabel("Time into run (s)", labelpad=1)
    for ax in axs:
        ax.set_xlim(t0, t1)
        ax.set_xticks([700, 760, 820, 880])
        sty(ax, ygrid=False)
    for ax in axs[:-1]:
        ax.set_xticklabels([])
    for ax in (axs[2], axs[3]):
        ax.yaxis.grid(True, color=F.GRID, lw=0.4)
    first_warm = min(r["t"] for r in dec if r["kind"] == "touch" and r["t"] >= t0)
    rejs = [r["t"] for r in dec if r["kind"] == "decline" and t0 <= r["t"] < t1]
    ttp = max(pts, key=lambda p: p[1])
    ev = [(first_warm, "planner warms"), (min(rejs), "admission rejects"), (ttp[0], "burst peaks")]
    for x, lab in ev:
        rows.add("events", lab, float(x), float(x), kind="event", cell=cell, seed=seed, source="decision.jsonl.gz and request.jsonl.gz")
        for li, ax in enumerate(axs):
            ax.axvline(x, color="#777", ls=":", lw=0.8, ymax=0.42 if li < 3 else 1.0)
    for k, (x, lab) in enumerate(sorted(ev)):
        axs[0].text(x, 1.05 + 0.40 * (k % 2), lab, transform=axs[0].get_xaxis_transform(), fontsize=FL, ha="center", va="bottom", clip_on=False)
    h1 = [Line2D([0], [0], marker="o", color="w", mfc=OUTC[k], mec="k", ms=5) for k in ("ok", "wrong", "late", "rej")]
    legend_inside(fg, axs[0], h1, ["On time, correct", "On time, wrong", "Late", "Rejected"], "AppC2a", ncol=4, locs=["upper right", "upper left"])
    legend_inside(fg, axs[1], [Patch(color=cols["gpu"]), Patch(color=cols["host"]), Patch(color=cols["cold"])], ["GPU-resident", "Host", "Cold"], "AppC2b", ncol=3, locs=["upper right", "upper left"])
    for top in [adm_top * (1.08 + 0.1 * i) for i in range(25)]:
        axs[2].set_ylim(0, top)
        axs[2].set_yticks(nice_ticks(0, top)[:4])
        try:
            legend_inside(fg, axs[2], [Patch(color=c) for c in ("#009E73", "#E8A200", "#CC3311")], ["Admit", "Defer", "Reject"], "AppC2c", ncol=3, locs=["upper right", "upper left"])
            break
        except NoFit:
            continue
    else:
        raise NoFit("AppC2c")
    for ax, s, t in zip(axs, "abcde", ["AppC2_" + x for x in "abcde"]):
        letter(ax, f"({s})", t)
    return F.save(fg, stem, "x", rows, [seed], notes=[f"device {dev} has the most recall queries ({cnt[dev]}) in the window", "window 700 s to 880 s of the seed-4 n32 COVEX cell, chosen because it holds the largest first-token peak of the run and contains the first keep-warm actions and a cluster of admission rejects (unchanged from the held version)", "lanes are separate axes of equal height, labels are single line", "the late and rejected queries are answered by the device; hold actions are not logged individually so they are not shown; the dashed line is the 3 s recall deadline", f"data span fraction of the plot height, lane (e): {span:.3f}", f"first-token peak {ttp[1]:.2f} s at {ttp[0]:.0f} s", f"events: planner warms at {first_warm:.0f} s, admission rejects at {min(rejs):.0f} s"]), H


# ---------------------------------------------------------------- ablation panel (Fig 8 (d), draft)
ABL_LABELS = {"covex-v6-base": "Base", "covex-v6-fair-final": "+ Evidence", "covex-v6-fair-final-cand-tl": "COVEX (ours)"}
ABL_HATCH = {"covex-v6-base": "////", "covex-v6-fair-final": None, "covex-v6-fair-final-cand-tl": None}
ABL_ORDER = ["covex-v6-base", "covex-v6-fair-final", "covex-v6-fair-final-cand-tl"]
ABL_COL = {"covex-v6-base": "#DCE7F8", "covex-v6-fair-final": "#8FB0EA", "covex-v6-fair-final-cand-tl": "#2a6fdb"}
ABL_EDGE = {"covex-v6-base": "#2a6fdb", "covex-v6-fair-final": "#2a6fdb", "covex-v6-fair-final-cand-tl": "#2a6fdb"}
ABL_MEM = [("full", "Full", "L3"), ("half", "Half", "kv0.5r_h0.5_L3")]
# caption sentence for the ablation, the default is the user's wording and is not to be edited here; the alternative follows the component diffs (the residency belief enters at p0b, so only in the COVEX bar)
ABL_CAPTION_DEFAULT = "Evidence management comprises warm-ahead materialization, the residency belief, deficit-weighted valuation and the counterfactual evidence planner."
ABL_CAPTION_ALT = "The middle bar adds warm-ahead materialization with its pricing, deficit-weighted ordering and the counterfactual evidence planner, and the COVEX bar adds the residency belief with booking, load-aware admission and the touch latch."
ABL_CAPTION = ABL_CAPTION_DEFAULT
ABL_ROW_EXTRA = []


def abl_cell(arm, seed, mem_tag):
    sfx = "_qp_d356" if arm == "covex-v6-fair-final-cand-tl" else "_d356"
    return f"{arm}_n32_s{seed}_1200s_h27_3t_{mem_tag}_epg_rq30{sfx}"


def abl_data(seeds, allow_missing):
    """gain over the device-only floor of the same seed (figdata.cell_core through fdata.score, which refuses a cell with err, run_valid false or digests_equal false)."""
    load_extra("ablation_n32.cells.txt")
    out, missing = {}, []
    for mem, _, tag in ABL_MEM:
        for arm in ABL_ORDER + ["mooncake-v3"]:
            for s in seeds:
                name = f"mooncake-v3_n32_s{s}_1200s_h27_3t_{tag}_epg_rq30_d356" if arm == "mooncake-v3" else abl_cell(arm, s, tag)
                try:
                    out[(mem, arm, s)] = (fdata.score(name)["gain"], name)
                except FileNotFoundError:
                    missing.append(name)
    if missing and not allow_missing:
        raise RuntimeError("ablation cells missing on origin/main: " + ", ".join(missing))
    return out, missing


def p_ablation(ax, rows, seeds, allow_missing=False):
    data, missing = abl_data(seeds, allow_missing)
    w = 0.27
    tops = []
    nodata = []
    for gi, (mem, lab, tag) in enumerate(ABL_MEM):
        for k, arm in enumerate(ABL_ORDER):
            vals = [data[(mem, arm, s)][0] for s in seeds if (mem, arm, s) in data]
            for s in seeds:
                if (mem, arm, s) in data:
                    rows.add("d", ABL_LABELS[arm], mem, data[(mem, arm, s)][0], cell=data[(mem, arm, s)][1], seed=s, metric="gain over device-only at n32 (true value; drawn at zero when negative)")
            if not vals:
                nodata.append(f"{ABL_LABELS[arm]} {mem}")
                continue
            m, lo, hi = float(np.mean(vals)), min(vals), max(vals)
            rows.add("summary_d", ABL_LABELS[arm], mem, m, kind="mean", range_lo=lo, range_hi=hi, n=len(vals), source="mean over the available seeds, whiskers are the per-seed minimum and maximum")
            md, lod, hid = max(m, 0), max(lo, 0), max(hi, 0)
            x = gi + (k - 1) * w
            ax.bar(x, md, width=w * 0.92, color=ABL_COL[arm], edgecolor=ABL_EDGE[arm], linewidth=0.6, hatch=ABL_HATCH[arm])
            if hid > lod:
                ax.errorbar(x, md, yerr=[[md - lod], [hid - md]], color="k", lw=0.5, capsize=1)
            tops.append(hid)
        mv = [data[(mem, "mooncake-v3", s)][0] for s in seeds if (mem, "mooncake-v3", s) in data]
        for s in seeds:
            if (mem, "mooncake-v3", s) in data:
                rows.add("d", "Mooncake", mem, data[(mem, "mooncake-v3", s)][0], cell=data[(mem, "mooncake-v3", s)][1], seed=s, metric="gain over device-only at n32, reference line")
        if mv:
            mm = float(np.mean(mv))
            ax.hlines(mm, gi - 1.5 * w, gi + 1.5 * w, color=COLOR["mooncake-v3"], ls="--", lw=1.2, zorder=5)
            rows.add("summary_d", "Mooncake", mem, mm, kind="mean", n=len(mv), source="three-seed mean of the mooncake-v3 n32 cells")
            tops.append(mm)
        else:
            nodata.append(f"Mooncake {mem}")
            ax.text(0.98, 0.97, "no Mooncake\ncell (half)", transform=ax.transAxes, fontsize=FT, color=COLOR["mooncake-v3"], ha="right", va="top", zorder=6, linespacing=0.9)
    ax.set_xlim(-0.6, 1.6)
    ax.set_xticks([0, 1])
    ax.set_xticklabels([m[1] for m in ABL_MEM])
    ax.set_xlabel("Memory", labelpad=1)
    ax.set_ylabel("Gain (responses)", labelpad=3)
    top = max(tops) * (1.15 if not any(n.startswith("Mooncake") for n in nodata) else 1.4) if tops else 1.0
    ax.set_ylim(0, top)
    ax.set_yticks(nice_ticks(0, top)[:4])
    sty(ax)
    return [f"ablation panel (d): cells missing on origin/main (draft, bars not drawn): {missing}" if missing else "ablation panel (d): all cells present",
            "ablation bars are means over the available seeds with the per-seed minimum to maximum as whiskers (not a confidence interval); negative means are drawn at zero", f"ablation bars without data: {nodata}", f"Full and Half legend (neutral grey): {PLACEMENT_LOG.get('Fig08_d_legend')}"]


ABL_EXPECT = {("full", "covex-v6-base"): {4: 39, 5: 54, 7: 37}, ("full", "covex-v6-fair-final"): {4: 89, 5: 73, 7: 64}, ("full", "covex-v6-fair-final-cand-tl"): {4: 91, 5: 93, 7: 69}, ("full", "mooncake-v3"): {4: 7, 5: 1, 7: 9},
              ("half", "covex-v6-base"): {4: 34, 5: 40, 7: 45}, ("half", "covex-v6-fair-final"): {4: 49, 5: 42, 7: 35}, ("half", "covex-v6-fair-final-cand-tl"): {4: 62, 5: 52, 7: 47}, ("half", "mooncake-v3"): {4: -1, 5: 6, 7: 13}}


def p_ablation2(ax, rows, seeds, allow_missing=False, abl_leg="auto"):
    """Fig 8 (d), variants on the x axis (Base, + Evidence, COVEX), two bars per variant (Full solid, Half light with hatch), Mooncake as two dashed lines (full and half memory value)."""
    data, missing = abl_data(seeds, allow_missing)
    if not allow_missing:
        for (mem, arm), exp in ABL_EXPECT.items():
            got = {s: data[(mem, arm, s)][0] for s in seeds}
            if got != {s: exp[s] for s in seeds}:
                raise RuntimeError(f"per-seed gains of {arm} at {mem} memory differ from the confirmation values: {got} against {exp}")
    w = 0.30
    FULL_C, HALF_C = "#2a6fdb", "#C9D9F5"
    tops, nodata = [], []
    bar_x = {"full": [], "half": []}
    for k, arm in enumerate(ABL_ORDER):
        for mi, (mem, lab, tag) in enumerate(ABL_MEM):
            vals = [data[(mem, arm, s)][0] for s in seeds if (mem, arm, s) in data]
            for s in seeds:
                if (mem, arm, s) in data:
                    rows.add("d", ABL_LABELS[arm], mem, data[(mem, arm, s)][0], cell=data[(mem, arm, s)][1], seed=s, metric="gain over device-only at n32 (true value; drawn at zero when negative)")
            x = k + (mi - 0.5) * w
            bar_x[mem].append(x)
            if not vals:
                nodata.append(f"{ABL_LABELS[arm]} {mem}")
                continue
            m, lo, hi = float(np.mean(vals)), min(vals), max(vals)
            rows.add("summary_d", ABL_LABELS[arm], mem, m, kind="mean", range_lo=lo, range_hi=hi, n=len(vals), source="mean over the available seeds, range_lo and range_hi are the per-seed minimum and maximum and are not drawn")
            md = max(m, 0)
            if mem == "full":
                ax.bar(x, md, width=w * 0.94, color=FULL_C, lw=0)
            else:
                ax.bar(x, md, width=w * 0.94, color=HALF_C, edgecolor=FULL_C, linewidth=0.6, hatch="////")
            tops.append(md)
    for mem, lab, tag in ABL_MEM:
        mv = [data[(mem, "mooncake-v3", s)][0] for s in seeds if (mem, "mooncake-v3", s) in data]
        for s in seeds:
            if (mem, "mooncake-v3", s) in data:
                rows.add("d", "Mooncake", mem, data[(mem, "mooncake-v3", s)][0], cell=data[(mem, "mooncake-v3", s)][1], seed=s, metric="gain over device-only at n32, reference line")
        if mv:
            mm = float(np.mean(mv))
            rows.add("summary_d", "Mooncake", mem, mm, kind="mean", n=len(mv), source="mean of the mooncake-v3 n32 cells of this memory setting")
            ax.hlines(mm, min(bar_x[mem]) - w * 0.47, max(bar_x[mem]) + w * 0.47, color=COLOR["mooncake-v3"], ls="--", lw=1.5, zorder=5)
            tops.append(mm)
        else:
            nodata.append(f"Mooncake {mem}")
    ax.set_xlim(-0.36, 2.36)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(["Base", "+Evid.", "COVEX"])
    ax.get_xticklabels()[2].set_fontweight("bold")
    ax.set_ylabel("Gain (responses)", labelpad=3)
    sty(ax)
    GREY, GREY_L = "#6E6E6E", "#D6D6D6"
    hs = [Patch(facecolor=GREY, linewidth=0), Patch(facecolor=GREY_L, edgecolor=GREY, linewidth=0.6, hatch="////")]
    labs = ["Full memory", "Half memory"]
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 50, 100])
    placed = "none"
    if abl_leg in ("auto", "inside"):
        try:
            legend_inside(ax.figure, ax, hs, labs, "Fig08_d_legend", ncol=1, hl=1.0, locs=["upper left"])
            placed = "inside the panel, top left, y top 100"
        except NoFit:
            placed = "row"
    else:
        placed = "row"
    if placed == "row":
        ABL_ROW_EXTRA.clear()
        ABL_ROW_EXTRA.extend(zip(hs, labs))
        placed = "appended to the shared legend row (the in-panel legend overlaps the bars at y top 100)"
    PLACEMENT_LOG["Fig08_d_legend"] = placed
    return [f"ablation panel (d): cells missing on origin/main (draft, bars not drawn): {missing}" if missing else "ablation panel (d): all cells present",
            "ablation bars are means over the available seeds, no error bars; negative means are drawn at zero; x ticks are the variants Base, + Evidence (lowered one line) and COVEX (ours), two bars per variant (Full solid, Half light with hatch), Mooncake dashed lines at its full and half memory value", f"ablation bars without data: {nodata}"]


OUT_ARMS = [("covex", "covex-v6-fair-final-cand-tl"), ("mooncake-v3", "mooncake-v3"), ("confidence-cascade", "confidence-cascade"), ("llf", "llf")]
OUT_EVID = {4: "t6220", 7: "t7410"}


def outage_cell(arm, seed, outage):
    base = f"{arm}_n20_s{seed}_1200s_h27_3t_c3-11-2_L3_epg_rq30"
    sfx = "_qp_d356" if arm == "covex-v6-fair-final-cand-tl" else "_d356"
    if outage:
        return base + f"_out-k14-d300_evid-{OUT_EVID[seed]}_link" + sfx
    return base + sfx


def p_outage_bars(ax, rows, seeds, allow_missing=False):
    """Fig 8 (a): paired bars per system, No outage (light tint) and Outage (full colour), bar = mean over the available seeds, per-seed values as dots."""
    load_extra("outage_n20.cells.txt")
    w = 0.38
    missing, tops = [], []
    for si, (key, arm) in enumerate(OUT_ARMS):
        for oi, outage in enumerate((False, True)):
            vals = []
            for s in seeds:
                name = outage_cell(arm, s, outage)
                try:
                    v = fdata.score(name)["gain"]
                except FileNotFoundError:
                    missing.append(name)
                    continue
                vals.append((s, v))
                rows.add("a", NAME[key], "outage" if outage else "no outage", v, cell=name, seed=s, metric="gain over device-only at n20 (pooled correct by deadline minus the device-only floor of the same seed)")
            x = si + (oi - 0.5) * w
            if not vals:
                continue
            m = float(np.mean([v for _, v in vals]))
            rows.add("summary_a", NAME[key], "outage" if outage else "no outage", m, kind="mean", n=len(vals), source="mean of the available seeds")
            md = max(m, 0)
            col = COLOR[key]
            if outage:
                ax.bar(x, md, width=w * 0.94, facecolor="white", edgecolor=col, hatch="////", linewidth=0.6)
            else:
                ax.bar(x, md, width=w * 0.94, color=col, lw=0)
            tops.append(max(max(v for _, v in vals), md))
    if missing and not allow_missing:
        raise RuntimeError("outage cells missing on origin/main: " + ", ".join(missing))
    ax.set_xlim(-0.6, 3.6)
    ax.set_xticks([])
    ax.set_ylabel("Gain (responses)", labelpad=3)
    sty(ax)
    top = max(tops) * 1.3 if tops else 1.0
    GREY = "#6E6E6E"
    hs = [Patch(facecolor=GREY, linewidth=0), Patch(facecolor="white", edgecolor=GREY, linewidth=0.6, hatch="////")]
    for k in range(0, 40):
        ax.set_ylim(0, top * (1 + 0.05 * k))
        ax.set_yticks(nice_ticks(0, top * (1 + 0.05 * k))[:4])
        try:
            legend_inside(ax.figure, ax, hs, ["No outage", "Outage"], "Fig08_a_legend", ncol=1, hl=1.0, locs=["upper right", "upper left"])
            break
        except NoFit:
            continue
    else:
        raise NoFit("Fig08_a_legend")
    return [f"outage panel (a): cells missing on origin/main (draft): {missing}" if missing else "outage panel (a): all cells present", "bars are the mean over seeds 4 and 7 (per-seed values are in the rows), solid is the no-outage cell and hatched the outage cell of the same seed and trace, both in the system colour"]


def fig06_d(stem="Fig06_d_memory"):
    """Row panel (d) of the Fig 6 row: the AppC1 data (n16, seeds 4, 5 and 7, mean with per-seed range) at the plot-box size and margins of the Fig 8 panels."""
    arms4 = ["covex", "mooncake-v3", "confidence-cascade", "llf"]
    g = {}
    for kind in ("full", "half"):
        for a in arms4:
            for s in (4, 5, 7):
                c = half_cells(a, s, kind)
                v = fdata.score(c)["gain"]
                if v != APPC1_REPORT[kind][s][a]:
                    raise RuntimeError(f"{kind} {a} seed {s}: cell_core gain {v} differs from the block report {APPC1_REPORT[kind][s][a]} ({c})")
                g[(kind, a, s)] = (v, c)
    fonts(True)
    W = 0.55 + 1.2025 + 0.05
    bot = 0.55
    h = ROW_H
    H = bot + h + 0.2
    rows = Rows(stem, [4, 5, 7])
    fg = F.fig(W, H)
    ax = ax_in(fg, W, H, 0.55, bot, 1.2025, h)
    w = 0.2
    for ai, arm in enumerate(arms4):
        for k, kind in enumerate(("full", "half")):
            vals = [g[(kind, arm, s)][0] for s in (4, 5, 7)]
            for s in (4, 5, 7):
                rows.add("a", NAME[arm], kind, g[(kind, arm, s)][0], cell=g[(kind, arm, s)][1], seed=s, metric="gain over device-only at n16")
            m, lo, hi = float(np.mean(vals)), min(vals), max(vals)
            rows.add("summary", NAME[arm], kind, m, kind="mean", range_lo=lo, range_hi=hi, source="mean of seeds 4, 5 and 7, range_lo and range_hi are the per-seed minimum and maximum and are not drawn")
            x = k + (ai - 1.5) * w
            ax.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0, hatch=None if k == 0 else "////", edgecolor="white" if k else None)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Full", "Half"])
    ax.set_xlabel("Cloud memory", labelpad=1)
    ax.set_ylabel("Gain (responses)", labelpad=3)
    ax.set_xlim(-0.55, 1.55)
    top = 75
    ax.set_ylim(0, top)
    ax.set_yticks([0, 25, 50])
    sty(ax)
    row_fit(fg, [ax])
    t = ax.text(0.04, 0.96, "(d)", transform=ax.transAxes, fontsize=FP, fontweight="bold", ha="left", va="top", zorder=8, bbox=dict(fc="white", ec="none", pad=1.0, alpha=0.95))
    ax._letter_text = t
    return F.save(fg, stem, "x", rows, [4, 5, 7], notes=["mean of seeds 4, 5, 7; means only, no error bars; same data and cells as AppC1_half_memory (n16)", "full memory solid, half memory hatched, plot box 1.20 x 0.95 in as in the Fig 8 panels, x ticks Full and Half under the label Cloud memory, letter (d) in a white box"])


def fig06_d_job():
    """Builds Fig06_d_memory into panels/ (a panel file, not a figure of the main folder)."""
    old = G_F.OUT
    G_F.OUT = os.path.join(old, "panels")
    os.makedirs(G_F.OUT, exist_ok=True)
    try:
        return fig06_d()
    finally:
        G_F.OUT = old


def appb_d(stem="AppB_d"):
    """AppB row panel (d): the AppB3 data (alert average precision against the time before the event) at the plot box and margins of the AppB panels."""
    path = "reports/figures/early1_results.json"
    d = M.gj(path)
    hs_ = d["horizons"]
    fonts(True)
    W = 0.55 + 1.15 + 0.05
    bot, h = 0.58, 1.30
    H = bot + h + V.APPB_TOP
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(W, H)
    ax = ax_in(fg, W, H, 0.55, bot, 1.15, h)
    by = d["formats"]["epg-2fps (StudySH-EP)"]["splits"]["ALL"]["by_model"]
    for m, col, lab in (("32B", CLOUD_C, "Cloud model"), ("4B", DEV_C, "Device model")):
        ap = [by[m]["ap"][str(x)]["ap"] for x in hs_]
        ci = [by[m]["ap"][str(x)]["ci"] for x in hs_]
        ax.plot(hs_, ap, color=col, marker="o", ms=3)
        ax.fill_between(hs_, [c[0] for c in ci], [c[1] for c in ci], color=col, alpha=0.15, lw=0)
        for x, vv, c in zip(hs_, ap, ci):
            rows.add("a", lab, x, vv, source=f"{path} formats epg-2fps ALL by_model {m}, 95 percent bootstrap interval {c}")
    ax.set_xlabel("Time before the event (s)", labelpad=1, loc="right")
    ax.set_ylabel("Average precision", labelpad=3)
    ax.set_xticks([0.5, 1.5, 2.5])
    fit_y(ax, "AppB_d")
    sty(ax)
    t = ax.text(0.04, 0.96, "(d)", transform=ax.transAxes, fontsize=FP, fontweight="bold", ha="left", va="top", zorder=8, bbox=dict(fc="white", ec="none", pad=1.0, alpha=0.95))
    ax._letter_text = t
    return F.save(fg, stem, "x", rows, [4], notes=["same data as AppB3_ap_time (early1_results.json, epg-2fps ALL, 95 percent bootstrap bands), redrawn as a row panel with the plot box and margins of the AppB panels, no legend (the row legend is in LaTeX)", f"data span fraction of the plot height: {SPAN_LOG.get('AppB_d')}"])


def appb_d_job():
    old = G_F.OUT
    G_F.OUT = os.path.join(old, "panels")
    os.makedirs(G_F.OUT, exist_ok=True)
    try:
        return appb_d()
    finally:
        G_F.OUT = old
