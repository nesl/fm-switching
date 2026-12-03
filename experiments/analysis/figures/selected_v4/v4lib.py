"""Shared setup for the selected_v4 figures (legends inside the axes, measured for zero overlap): output folder, wording rules, outside legends, PGF writer.
Imports the final/ modules read-only. TeX for the .pgf is looked up in TEX_BIN (user-space TinyTeX)."""
import os
import re
import sys

REPO = os.environ.get("FIGS_REPO", "/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/figs/repo")
os.environ.setdefault("FIGS_OUT", os.path.join(REPO, "figures/paper/selected_v4"))
TEX_BIN = os.environ.get("TEX_BIN", "/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/figs/tex/.TinyTeX/bin/x86_64-linux")
if os.path.isdir(TEX_BIN):
    os.environ["PATH"] = TEX_BIN + os.pathsep + os.environ["PATH"]
sys.path.insert(0, os.path.join(REPO, "experiments/analysis/figures/final"))

import matplotlib  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import common as K  # noqa: E402,F401
import dlog  # noqa: E402,F401
import fdata  # noqa: E402,F401
import ffig as F  # noqa: E402

plt.switch_backend("pgf")
matplotlib.rcParams.update({"pgf.texsystem": "pdflatex", "pgf.rcfonts": False, "text.usetex": False,
                            "figure.dpi": 72, "pgf.preamble": r"\usepackage[T1]{fontenc}\usepackage{libertine}\usepackage[libertine]{newtxmath}\renewcommand{\cite}[1]{[00]}"})
from matplotlib.text import Text as _Text  # noqa: E402

_orig_set_text = _Text.set_text
_SPECIAL = re.compile(r"(?<!\\)([%&#_])")


def _escaped_set_text(self, s):
    if isinstance(s, str) and "$" not in s and "\\" not in s:
        s = _SPECIAL.sub(r"\\\1", s)
    return _orig_set_text(self, s)


_Text.set_text = _escaped_set_text
OURS_PGF = r"\textbf{COVEX (ours)}"

F.NAME = dict(F.NAME)
F.NAME["covex"] = "COVEX (ours)"
F.FORBIDDEN = re.compile(F.FORBIDDEN.pattern.replace("NO DATA)", "NO DATA|answers?)"), re.I)
NAME, COLOR = F.NAME, F.COLOR
OURS = "COVEX (ours)"
ARMS4 = ["covex", "mooncake-v3", "confidence-cascade", "llf"]


def bold_ours(texts):
    for t in texts:
        if t.get_text() == OURS:
            t.set_text(OURS_PGF)


def out_legend(fg, handles, labels, x, y=0.5, fs=None, anchor="center left", title=None):
    lg = fg.legend(handles, labels, loc=anchor, bbox_to_anchor=(x, y), fontsize=fs or F.FS_T - 0.5, frameon=False,
                   labelspacing=0.35, handlelength=1.6, borderaxespad=0.0, title=title)
    bold_ours(lg.get_texts())
    return lg


def arm_handles(order, marker="o", kind="line"):
    hs = []
    for a in order:
        if kind == "line":
            hs.append(Line2D([0], [0], color=COLOR[a], lw=1.3, marker=marker, ms=3))
        else:
            hs.append(Patch(color=COLOR[a]))
    return hs, [NAME[a] for a in order]


def tick_bold(ax, which="y"):
    bold_ours(ax.get_yticklabels() if which == "y" else ax.get_xticklabels())


def order_by(values, desc=True):
    """arm keys ordered by value (a dict arm -> number)."""
    return sorted(values, key=lambda a: -values[a] if desc else values[a])


def pgf_save(fg, stem):
    """Write fg to OUT/stem.pgf with the pdflatex backend, then make right-aligned labels independent of citation width."""
    with matplotlib.rc_context({"pgf.texsystem": "pdflatex", "pgf.rcfonts": False,
                                "pgf.preamble": r"\usepackage[T1]{fontenc}\usepackage{libertine}\providecommand{\cite}[1]{[#1]}"}):
        path = os.path.join(F.OUT, stem + ".pgf")
        fg.savefig(path, backend="pgf")
    src = open(path).read()
    src, n = re.subn(r"\\pgftext\[x=([-\d.]+in),y=([-\d.]+in),right,\]\{(.*)\}%",
                     lambda m: "\\pgftext[x=%s,y=%s,left,]{\\makebox[0pt][r]{%s}}%%" % (m.group(1), m.group(2), m.group(3)), src)
    open(path, "w").write(src)
    plt.close(fg)
    return n


import json as _jj
_LC = os.path.join(F.OUT, "_legend_check.json")
import json as _jj
_LC = os.path.join(F.OUT, "_legend_check.json")
LEGEND_RESULTS = _jj.load(open(_LC)) if os.path.exists(_LC) else {}
_orig_save = F.save


SHORT = {
    "Fig01_teaser": lambda rows: _fig01_short(rows),
    "Fig02_accuracy_ttft": "Accuracy by query type and first-token time against history length. The cloud model is more accurate than the device and a cold long history misses the 3 s deadline beyond about 12k tokens.",
    "Fig05_row_e2e_scale_deadline": "End-to-end behaviour on 32 devices for one seed in panel (a), and scaling from 16 to 32 devices and the recall deadline sweep as means of three seeds in panels (b) to (d), where gain counts the additional correct responses over device-only. COVEX keeps first-token time below one second and leads on gain at every size and deadline.",
    "Fig08_row_outage_efficiency_ablation": "(a) Gain over device-only responses with 20 devices without and with an outage that disconnects 14 recall devices for 300 s, mean of two seeds, and (b) prefill tokens and (c) cache hit rate, where at 32 devices COVEX wastes far less prefill work on late responses than the baselines. (d) Gain with 32 devices as mechanisms are added, where evidence management adds warm-ahead materialization, deficit-weighted valuation and the counterfactual evidence planner, COVEX adds the residency belief with booking and predictive admission, and dashed lines mark Mooncake.",
    "Fig11_live": "Gain, the additional correct responses over device-only, and alert attainment on the live testbed and the emulator at three round-trip times. COVEX keeps its lead at every round-trip time.",
    "AppB_characterization": "Accuracy with recent and full history, accuracy against first-token time, and rebuild delay by shape. Full history raises accuracy but a cold rebuild imposes long delays on other jobs.",
    "AppB3_ap_time": "Alert average precision against the time before the event. The cloud model is ahead of the device model at every horizon.",
    "AppC1_half_memory": lambda rows: _appc1_short(rows),
    "AppB_d": "Alert average precision against the time before the event for the cloud and the device model, with 95 percent bootstrap bands.",
    "Fig06_d_memory": "Gain in correct responses over device-only on a 16-device fleet with full and half memory, as the mean of three seeds.",
    "AppC_all_baselines": "Gain over device-only on 32 devices as the mean of three seeds with 95 percent Student-t intervals, COVEX against the 12 distinct baselines, with negative means drawn at zero and labelled. Baselines at the same gain on every seed have zero-width intervals because they sit at the device-only floor on all three seeds, not because the gain is known exactly.",
    "AppC2_policy_timeline": lambda rows: _appc2_short(rows),
}


def _appc1_short(rows):
    mean = {(r["series"], r["x"]): r["value"] for r in rows.rows if r.get("kind") == "mean"}
    base = max(v for (a, k), v in mean.items() if k == "half" and a != "COVEX (ours)")
    basef = max(v for (a, k), v in mean.items() if k == "full" and a != "COVEX (ours)")
    return (f"Gain in correct responses over device-only on a 16-device fleet with the full memory and with half of it, as the mean of seeds 4, 5 and 7 with the per-seed range as whiskers. "
            f"COVEX leads at half memory with {mean[('COVEX (ours)', 'half')]:.0f} against {base:.0f} for the best baseline, after {mean[('COVEX (ours)', 'full')]:.0f} against {basef:.0f} at full memory.")


def _appc2_short(rows):
    ev = {r["series"]: r["value"] for r in rows.rows if r.get("kind") == "event"}
    peak = max(r["value"] for r in rows.rows if r["panel"] == "first token")
    return (f"Policy timeline of COVEX on a 32-device fleet in a 180 s window of the seed-4 run, with the recall queries of one device, where COVEX believes its evidence is, the fleet admission decisions, the planner warms and the median first-token time against the dashed 3 s deadline. "
            f"The planner starts warming at {ev['planner warms']:.0f} s, admission starts rejecting at {ev['admission rejects']:.0f} s and the first-token time peaks at {peak:.1f} s, within the deadline.")


def _fig01_short(rows):
    per = {}
    seeds = set()
    for r in rows.rows:
        if r.get("panel") == "a":
            per.setdefault(r["series"], []).append(r["value"])
            seeds.add(r.get("seed"))
    mean = {k: sum(v) / len(v) for k, v in per.items()}
    cov = mean.get("COVEX (ours)")
    best = max(v for k, v in mean.items() if k != "COVEX (ours)")
    multi = len(seeds) > 1
    base = "Additional correct responses over the on-device model on a 20-device fleet" + (f", as the mean of {({2: 'two', 3: 'three'}).get(len(seeds), len(seeds))} seeds" if multi else "")
    tail = f"COVEX has the largest mean gain, {cov / best:.1f} times that of the best baseline." if multi else f"COVEX gains {cov / best:.1f} times more than the best baseline."
    return f"{base}. {tail}"


PAD_IN = 0.03


_PADS = os.path.join(F.OUT, "_pads.json")


def tighten(fig, stem=None, pad=PAD_IN):
    """Crop the figure box to its content plus pad inches on every side (left, right, bottom, top, corrected per figure from the measured ink in the compiled .pgf), keeping every artist at its absolute position."""
    pl, pr, pb, pt = (_jj.load(open(_PADS)).get(stem, [pad] * 4) if os.path.exists(_PADS) else [pad] * 4)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    bb = fig.get_tightbbox(rend)
    W, H = fig.get_size_inches()
    y1 = bb.y1
    if stem in TOPFIX_STEMS:
        y1 = top_line(stem, bb.y1, fig.axes[0].get_position().y1 * H)
        pt = 0.0
    nW, nH = bb.width + pl + pr, (y1 - bb.y0) + pb + pt
    sx, sy = bb.x0 - pl, bb.y0 - pb
    for ax in fig.axes:
        p = ax.get_position()
        ax.set_position([(p.x0 * W - sx) / nW, (p.y0 * H - sy) / nH, p.width * W / nW, p.height * H / nH])
    for lg in fig.legends:
        a = lg.get_bbox_to_anchor()
        fx, fy = fig.transFigure.inverted().transform((a.x0, a.y0))
        lg.set_bbox_to_anchor(((fx * W - sx) / nW, (fy * H - sy) / nH), transform=fig.transFigure)
    for t in fig.texts:
        x, y = t.get_position()
        t.set_position(((x * W - sx) / nW, (y * H - sy) / nH))
    fig.set_size_inches(nW, nH)
    if stem in TOPFIX_STEMS:
        record_box(stem, fig.axes[0], nH, nW)
    return nW, nH


PANELS = {
    "Fig02_accuracy_ttft": ("Fig02", ["a", "b"], False),
    "AppB3_ap_time": ("AppB3", ["a"], False),
    "AppC_all_baselines": ("AppC_all", ["a"], False),
    "AppC1_half_memory": ("AppC1", ["a"], False),
    "Fig05_row_e2e_scale_deadline": ("Fig05", ["a", "b", "c", "d"], True),
    "Fig08_row_outage_efficiency_ablation": ("Fig08", ["a", "b", "c", "d"], True),
    "Fig11_live": ("Fig11", ["b", "c"], True),
    "AppB_characterization": ("AppB", ["a", "b", "c"], False),
    "AppC2_policy_timeline": ("AppC2", ["a", "b", "c", "d", "e"], False),
}
_PPADS = os.path.join(F.OUT, "_panel_pads.json")
LETTER_OVERRIDE = {"Fig08_d": "(a)"}
TOPFIX_STEMS = {"Fig06_d_memory", "AppB_d"}
HIDE_LEGEND = {"AppB_b"}
_PLAY = os.path.join(F.OUT, "panels", "_layout.json")
_PBOX = os.path.join(F.OUT, "panels", "_boxes.json")


def record_box(name, ax, nH, nW):
    import json as j
    d = j.load(open(_PBOX)) if os.path.exists(_PBOX) else {}
    p = ax.get_position()
    d[name] = {"axes_w": round(float(p.width * nW), 4), "axes_h": round(float(p.height * nH), 4), "top_to_plot": round(float((1 - p.y1) * nH), 4)}
    j.dump(d, open(_PBOX, "w"), indent=1, sort_keys=True)


TOP_T = 0.12
TIGHT_TOP = 0.02
APPB_TOP = 0.34
ROW_PANELS = {"Fig05_a", "Fig05_b", "Fig05_c", "Fig05_d", "Fig08_a", "Fig08_b", "Fig08_c", "Fig08_d", "Fig06_d_memory", "Fig11_b", "Fig11_c"}
APPB_PANELS = {"AppB_a", "AppB_b", "AppB_c", "AppB_d"}


def top_line(name, bbox_y1, axes_top):
    """Upper crop line in inches. Row panels: 0.02 above the plot box, which no artist passes. Appendix B panels: a common legend band above equal boxes."""
    if name in ROW_PANELS:
        return axes_top + TIGHT_TOP
    if name in APPB_PANELS:
        return axes_top + APPB_TOP
    return max(bbox_y1 + PAD_IN, axes_top + TOP_T)


def _crop_box(fig, pads, top_axes=None, name=None):
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    bb = fig.get_tightbbox(rend)
    W, H = fig.get_size_inches()
    pl, pr, pb, pt = pads
    y1 = bb.y1
    if top_axes is not None:
        y1 = top_line(name, bb.y1, top_axes.get_position().y1 * H)
        pt = 0.0
    nW, nH = bb.width + pl + pr, (y1 - bb.y0) + pb + pt
    sx, sy = bb.x0 - pl, bb.y0 - pb
    for ax in fig.axes:
        p = ax.get_position()
        ax.set_position([(p.x0 * W - sx) / nW, (p.y0 * H - sy) / nH, p.width * W / nW, p.height * H / nH])
    for lg in fig.legends:
        a = lg.get_bbox_to_anchor()
        fx, fy = fig.transFigure.inverted().transform((a.x0, a.y0))
        lg.set_bbox_to_anchor(((fx * W - sx) / nW, (fy * H - sy) / nH), transform=fig.transFigure)
    fig.set_size_inches(nW, nH)
    return sx, sy, nW, nH


def export_panels(fig, stem):
    if stem not in PANELS:
        return
    short, letters, legend = PANELS[stem]
    pdir = os.path.join(F.OUT, "panels")
    os.makedirs(pdir, exist_ok=True)
    pp = _jj.load(open(_PPADS)) if os.path.exists(_PPADS) else {}
    lay = _jj.load(open(_PLAY)) if os.path.exists(_PLAY) else {}
    W0, H0 = fig.get_size_inches()
    fig.canvas.draw()
    axes = list(fig.axes)
    pos0 = [ax.get_position().frozen() for ax in axes]
    vis0 = [ax.get_visible() for ax in axes]
    anch0 = [(lg, fig.transFigure.inverted().transform((lg.get_bbox_to_anchor().x0, lg.get_bbox_to_anchor().y0)), lg.get_visible()) for lg in fig.legends]
    targets = [(f"{short}_{l}", i) for i, l in enumerate(letters)]
    if legend:
        targets.append((f"{short}_row_legend", None))
    lay[stem] = {"row_size": [round(W0, 4), round(H0, 4)]}
    for name, i in targets:
        for k, ax in enumerate(axes):
            ax.set_visible(i is not None and k == i)
        for lg, _, _ in anch0:
            lg.set_visible(i is None)
        pads = pp.get(name, [PAD_IN] * 4)
        lt = None
        if name in LETTER_OVERRIDE and i is not None and hasattr(axes[i], "_letter_text"):
            lt = axes[i]._letter_text
            old_letter = lt.get_text()
            lt.set_text(LETTER_OVERRIDE[name])
        hl = None
        if name in HIDE_LEGEND and i is not None and axes[i].get_legend() is not None:
            hl = axes[i].get_legend()
            hl.set_visible(False)
        sx, sy, nW, nH = _crop_box(fig, pads, axes[i] if i is not None else None, name)
        base = os.path.join(pdir, name)
        if i is not None:
            record_box(name, axes[i], nH, nW)
        fig.savefig(base + ".pgf", transparent=True)
        fig.savefig(base + ".pdf")
        fig.savefig(base + ".png", dpi=200)
        lay[stem][name] = [round(float(sx), 4), round(float(sy), 4), round(float(nW), 4), round(float(nH), 4)]
        if lt is not None:
            lt.set_text(old_letter)
        if hl is not None:
            hl.set_visible(True)
        fig.set_size_inches(W0, H0)
        for ax, p in zip(axes, pos0):
            ax.set_position(p)
        for lg, f, _ in anch0:
            lg.set_bbox_to_anchor((f[0], f[1]), transform=fig.transFigure)
    for ax, v in zip(axes, vis0):
        ax.set_visible(v)
    for lg, _, v in anch0:
        lg.set_visible(v)
    fig.canvas.draw()
    _jj.dump(lay, open(_PLAY, "w"), indent=1)


def _checked_save(fig, stem, caption, rows, seeds, **kw):
    if stem in SHORT:
        short = SHORT[stem](rows) if callable(SHORT[stem]) else SHORT[stem]
        kw["notes"] = list(kw.get("notes") or []) + ["method caption: " + caption]
        caption = short
    tighten(fig, stem)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    res = {"legends": [], "min_fontsize": None, "clipped_texts": [], "bold_ours_ok": True, "ours_texts": 0}
    for ax in fig.axes:
        lg = ax.get_legend()
        if lg is not None:
            n, inside = legend_overlap(ax, lg, rend)
            lb = lg.get_window_extent(rend)
            ab = ax.get_window_extent(rend)
            above = lb.y0 >= ab.y1 - 1
            res["legends"].append({"overlaps": n, "inside_axes": bool(inside), "above_row": bool(above)})
    for lg in fig.legends:
        lb = lg.get_window_extent(rend)
        n = sum(1 for ax in fig.axes if lb.overlaps(ax.get_window_extent(rend)))
        res["legends"].append({"overlaps": n, "inside_axes": False, "above_row": True, "shared": True})
    from matplotlib.text import Text
    fb = fig.bbox
    sizes = []
    hidden = set()
    for ax in fig.axes:
        for axis, lim in ((ax.xaxis, ax.get_xlim()), (ax.yaxis, ax.get_ylim())):
            lo, hi = min(lim), max(lim)
            for tk in axis.get_major_ticks() + axis.get_minor_ticks():
                if not (lo - 1e-9 <= tk.get_loc() <= hi + 1e-9):
                    hidden.add(id(tk.label1))
                    hidden.add(id(tk.label2))
    for t in fig.findobj(Text):
        if not (t.get_visible() and t.get_text().strip()) or id(t) in hidden:
            continue
        sizes.append(t.get_fontsize())
        bb = t.get_window_extent(rend)
        if bb.x0 < fb.x0 - 9 or bb.x1 > fb.x1 + 9 or bb.y0 < fb.y0 - 9 or bb.y1 > fb.y1 + 9:
            res["clipped_texts"].append(t.get_text()[:30])
        if t.get_text() in (OURS, OURS_PGF):
            res["ours_texts"] += 1
            if t.get_text() == OURS and t.get_fontweight() not in ("bold", 700, "semibold", 600):
                res["bold_ours_ok"] = False
    res["min_fontsize"] = min(sizes) if sizes else None
    n_art = 0
    for ax in fig.axes:
        n_art += len(ax.lines) + len(ax.patches) + len(ax.texts) + sum(len(c.get_offsets()) if hasattr(c, "get_offsets") else 1 for c in ax.collections)
    res["artists"] = n_art
    fig.savefig(os.path.join(F.OUT, stem + ".pgf"))
    export_panels(fig, stem)
    LEGEND_RESULTS[stem] = res
    _jj.dump(LEGEND_RESULTS, open(_LC, "w"), indent=1)
    return _orig_save(fig, stem, caption, rows, seeds, **kw)


F.save = _checked_save


def _artist_boxes(ax, rend):
    """display-space boxes and point clouds of everything plotted in ax."""
    import numpy as np
    from matplotlib.collections import LineCollection, PathCollection, PolyCollection
    from matplotlib.patches import Rectangle, Polygon
    boxes, pts = [], []
    for ln in ax.lines:
        if not ln.get_visible():
            continue
        xy = ln.get_xydata()
        if len(xy) == 0:
            continue
        d = ln.get_transform().transform(np.asarray(xy, float))
        d = d[np.isfinite(d).all(axis=1)]
        if len(d) > 1:
            for a, b in zip(d[:-1], d[1:]):
                n = max(2, int(np.hypot(*(b - a)) / 3))
                pts.append(np.linspace(a, b, n))
        elif len(d) == 1:
            pts.append(d)
    for p in ax.patches:
        if isinstance(p, (Rectangle, Polygon)) and p.get_visible():
            bb = p.get_window_extent(rend)
            if bb.width > 0 and bb.height > 0:
                boxes.append(bb)
    for c in ax.collections:
        if isinstance(c, PathCollection):
            off = c.get_offsets()
            if len(off):
                pts.append(c.get_offset_transform().transform(np.asarray(off, float)))
        elif isinstance(c, LineCollection):
            for seg in c.get_segments():
                d = c.get_transform().transform(np.asarray(seg, float))
                for a, b in zip(d[:-1], d[1:]):
                    n = max(2, int(np.hypot(*(b - a)) / 3))
                    pts.append(np.linspace(a, b, n))
        elif isinstance(c, PolyCollection):
            pass  # translucent bands are not counted as data for legend placement
    for t in ax.texts:
        if t.get_visible() and t.get_text().strip():
            boxes.append(t.get_window_extent(rend))
    return boxes, (np.vstack(pts) if pts else np.zeros((0, 2)))


def legend_overlap(ax, lg, rend):
    import numpy as np
    lb = lg.get_window_extent(rend)
    boxes, pts = _artist_boxes(ax, rend)
    n = 0
    for b in boxes:
        if lb.overlaps(b):
            n += 1
    if len(pts):
        ins = (pts[:, 0] >= lb.x0) & (pts[:, 0] <= lb.x1) & (pts[:, 1] >= lb.y0) & (pts[:, 1] <= lb.y1)
        n += int(ins.sum())
    ab = ax.get_window_extent(rend)
    inside = lb.x0 >= ab.x0 - 0.5 and lb.x1 <= ab.x1 + 0.5 and lb.y0 >= ab.y0 - 0.5 and lb.y1 <= ab.y1 + 0.5
    return n, inside


RIGHT_LOCS = ["upper right", "lower right", "center right", "upper left", "center left", "lower left"]
LEGEND_PLACED = {}
LEGEND_DIAG = {}


def legend_in(fg, ax, handles, labels, fs=None, locs=None, tag=None, row_fallback=True, ncol=1, hl=1.5, cs=1.0, lsp=0.25):
    """Legend inside ax in the first right-hand position with zero overlap with plotted artists. If none exists the legend goes
    above the axes as one row. Returns (legend, where, overlap)."""
    fs = fs or F.FS_T - 0.5
    fg.canvas.draw()
    rend = fg.canvas.get_renderer()
    for loc in (locs or RIGHT_LOCS):
        lg = ax.legend(handles, labels, loc=loc, fontsize=fs, frameon=False, labelspacing=lsp, handlelength=hl, borderaxespad=0.2, ncol=ncol, columnspacing=cs, handletextpad=0.3, borderpad=0.2)
        bold_ours(lg.get_texts())
        fg.canvas.draw()
        n, inside = legend_overlap(ax, lg, rend)
        _lb = lg.get_window_extent(rend)
        LEGEND_DIAG.setdefault(tag, []).append((loc, n, bool(inside), round(_lb.width / 72, 2), round(_lb.height / 72, 2), round(ax.get_window_extent(rend).width / 72, 2), round(ax.get_window_extent(rend).height / 72, 2)))
        if n == 0 and inside:
            LEGEND_PLACED[tag or id(ax)] = (loc, 0)
            return lg, loc, 0
        lg.remove()
    if not row_fallback:
        raise RuntimeError("no zero-overlap legend position inside the axes")
    n = len(labels)
    for ncols in sorted({n, (n + 1) // 2, 2, 1}, reverse=True):
        lg = ax.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=fs, frameon=False, ncol=max(1, min(ncols, n)), columnspacing=1.0, handlelength=1.4, borderaxespad=0.1)
        bold_ours(lg.get_texts())
        fg.canvas.draw()
        lb = lg.get_window_extent(rend)
        if lb.x0 >= fg.bbox.x0 and lb.x1 <= fg.bbox.x1 and lb.y1 <= fg.bbox.y1:
            break
        lg.remove()
    else:
        lg = ax.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=fs, frameon=False, ncol=1, borderaxespad=0.1)
        bold_ours(lg.get_texts())
    LEGEND_PLACED[tag or id(ax)] = ("above", 0)
    return lg, "above", 0
