"""v4.16b regroup: the panels of the new layout as standalone files with LaTeX legends.

usage: FIGS_REPO=<checkout> FIGS_WORK=<private mirror dir> python3 -I build_v416b.py [--a4-rows <a4_rows.json>]
Layout and styling only. Data come from the same pinned origin/main sha as build_v416.py; every rebuilt panel is compared with the
rows of the committed panel it replaces and any difference raises.
"""
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_v416 as B  # noqa: E402

import numpy as np  # noqa: E402

G, V, F, COLOR, fdata, plt, matplotlib = B.G, B.V, B.F, B.COLOR, B.fdata, B.plt, B.matplotlib
PDIR, OUT = B.PDIR, B.OUT

# the v4.15 Fig05_b pgf box and its plot box
RW, RH, BOT, PH = 1.576250, 1.277479, 0.307479, 0.95
LEFT = 0.378750
# panel letter: offset from the left axis and below the top of the plot box, inches
LDX, LDY = 0.4254500 - 0.378750, 1.257479 - 1.219479
CBLACK, CMID = (0.10, 0.10, 0.10), (0.45, 0.45, 0.45)
SIZES, CLEAR = {}, {}
# height of lining digits and of "s" above the baseline at 9.5 pt (the digit is the taller), measured on a 2400 dpi pdflatex render, inches
DIGIT_H = 0.0817


def row_axes(left=LEFT, w=1.1675):
    G.fonts(True)
    fg = F.fig(RW, RH)
    return fg, G.ax_in(fg, RW, RH, left, BOT, w, PH)


def clearance(fg, ax, text, own=None, ink_h=None):
    """Smallest distance in pt from a text box to any data line, bar, band or other text of the axes.

    With ink_h (inches) the box runs from the baseline to ink_h above it, for a baseline-aligned label without descenders."""
    fg.canvas.draw()
    rend = fg.canvas.get_renderer()
    bb = text.get_window_extent(rend)
    if ink_h:
        base = text.get_transform().transform(text.get_position())[1]
        bb = matplotlib.transforms.Bbox.from_extents(bb.x0, base, bb.x1, base + ink_h * fg.dpi)
    best = 1e9

    def pts(q, half):
        nonlocal best
        dx = np.maximum(np.maximum(bb.x0 - q[:, 0], 0), q[:, 0] - bb.x1)
        dy = np.maximum(np.maximum(bb.y0 - q[:, 1], 0), q[:, 1] - bb.y1)
        best = min(best, float(np.hypot(dx, dy).min()) * 72 / fg.dpi - half)

    def dense(p):
        u = np.linspace(0, 1, 500)[:, None]
        return np.vstack([p[i] + u * (p[i + 1] - p[i]) for i in range(len(p) - 1)]) if len(p) > 1 else p
    for ln in ax.lines:
        if ln is own:
            continue
        p = ln.get_transform().transform(np.asarray(ln.get_xydata(), float))
        p = p[np.isfinite(p).all(1)]
        if len(p):
            pts(dense(p), max(ln.get_linewidth(), ln.get_markersize() if ln.get_marker() not in (None, "None", "") else 0) / 2)
    for c in ax.collections:
        for path in c.get_paths():
            p = c.get_transform().transform(path.vertices)
            if len(p) > 1:
                pts(dense(p), 0)
    for p in ax.patches:
        e = p.get_window_extent(rend)
        if e.width * e.height > 0 and e.width < 0.9 * ax.get_window_extent(rend).width:
            dx = max(bb.x0 - e.x1, e.x0 - bb.x1, 0)
            dy = max(bb.y0 - e.y1, e.y0 - bb.y1, 0)
            best = min(best, float(np.hypot(dx, dy)) * 72 / fg.dpi)
    for t in ax.texts:
        if t is not text and t.get_text():
            e = t.get_window_extent(rend)
            dx = max(bb.x0 - e.x1, e.x0 - bb.x1, 0)
            dy = max(bb.y0 - e.y1, e.y0 - bb.y1, 0)
            best = min(best, float(np.hypot(dx, dy)) * 72 / fg.dpi)
    return best


def letter(ax, s, axw):
    return ax.text(LDX / axw, 1 - LDY / PH, s, transform=ax.transAxes, fontsize=G.FP, fontweight="bold", ha="left", va="top", zorder=8)


def fit_xlabel(fg, ax):
    """Shifts a centred x label left when it would leave the panel on the right."""
    fg.canvas.draw()
    rend = fg.canvas.get_renderer()
    lab = ax.xaxis.label
    e = lab.get_window_extent(rend)
    W = fg.get_size_inches()[0] * fg.dpi
    over = e.x1 - (W - 0.012 * fg.dpi)
    if over > 0:
        a = ax.get_window_extent(rend)
        y = (e.y1 - a.y0) / a.height
        ax.xaxis.set_label_coords(0.5 - over / a.width, y)
        lab.set_verticalalignment("top")


def finish(fg, ax, name, texts, meta, own=None, ink=None):
    must_clear = {}
    for t in texts:
        c = clearance(fg, ax, t, (own or {}).get(t), (ink or {}).get(t))
        must_clear[t.get_text()] = round(c, 2)
        if c < 0.8:
            raise RuntimeError(f"STOP: label {t.get_text()} of {name} is not clear ({c:.2f} pt)")
    CLEAR[name] = must_clear
    if ax.get_legend() is not None or fg.legends:
        raise RuntimeError(f"STOP: {name} holds a legend")
    SIZES[name] = [round(float(v), 6) for v in fg.get_size_inches()]
    print(f"  {name}: label clearances pt {must_clear}")
    B.save_panel(fg, name, dict(meta, label_clearance_pt=must_clear), below=0.009)


def key(r):
    return (str(r.get("panel")).strip("()"), str(r.get("series")), str(r.get("x")), str(r.get("seed")), str(r.get("kind")), str(r.get("cell")),
            None if not isinstance(r.get("value"), (int, float)) else round(float(r["value"]), 6))


def same_rows(name, old, rows):
    prev = json.load(open(os.path.join(PDIR, old + ".rows.json")))["rows"]
    new = json.loads(json.dumps(rows, default=str))
    a = sorted(map(key, prev), key=str)
    b = sorted(map(key, new), key=str)
    if old == "Fig11_b":
        a = sorted([k[:5] + k[6:] for k in map(key, prev)], key=str)
        b = sorted([k[:5] + k[6:] for k in map(key, new) if k[0] == "b"], key=str)
    B.must(f"{name}: rows differing from {old} (of {len(a)})", len(set(a) ^ set(b)) + abs(len(a) - len(b)), 0)


def meta(name, rows, **kw):
    src = sorted({r["cell"] for r in rows if r.get("cell")})
    return dict(figure=name, source_cells=src, rows=json.loads(json.dumps(rows, default=str)), **kw)


def check_cells(rows):
    for c in sorted({r["cell"] for r in rows if r.get("cell") and str(r["cell"]).count("_s")}):
        if "_realnet" in c or "live" in c.split("_")[-1]:
            continue
        B.check_valid(c)


def line_panel(name, old, letter_s, fn, seeds, panel, left, w, xlim=None, ref=False, ylim_top=None, note="", one_above=False):
    fg, ax = row_axes(left, w)
    rows = G.Rows(name, list(seeds))
    fn(ax, list(seeds), rows, panel)
    if xlim:
        ax.set_xlim(*xlim)
    ax.set_xlabel(ax.get_xlabel(), labelpad=1)
    G.row_fit(fg, [ax])
    if ylim_top:
        ax.set_ylim(ax.get_ylim()[0], ylim_top)
    texts = [letter(ax, letter_s, w)]
    own, ink = {}, {}
    if ref:
        refs = {float(ln.get_ydata()[0]): ln for ln in ax.lines if list(ln.get_xdata()) == [0, 1] and ln.get_ydata()[0] == ln.get_ydata()[1]}
        for L in (1, 3):
            # the 3 s label sits over its line; the 1 s label sits under its line unless one_above
            if L == 1 and one_above:
                # centred between the two reference lines on its ink, since the font box is as tall as the space between them
                fg.canvas.draw()
                y1, y3 = (ax.transData.transform((0, v))[1] for v in (1, 3))
                base = (y1 + y3 - DIGIT_H * fg.dpi) / 2
                t = ax.text(0.998, ax.transData.inverted().transform((0, base))[1], "1 s", transform=ax.get_yaxis_transform(), ha="right", va="baseline", fontsize=G.FT, color="#333", zorder=8)
                texts.append(t)
                ink[t] = DIGIT_H
                continue
            t = ax.text(0.998, L * (1.05 if L == 3 else 0.95), f"{L} s", transform=ax.get_yaxis_transform(), ha="right", va="bottom" if L == 3 else "top", fontsize=G.FT, color="#333", zorder=8)
            texts.append(t)
            own[t] = refs[float(L)]
    fit_xlabel(fg, ax)
    same_rows(name, old, rows.rows)
    check_cells(rows.rows)
    finish(fg, ax, name, texts, meta(name, rows.rows, replaces=old, seeds=list(seeds), xlim=list(ax.get_xlim()), ylim=list(ax.get_ylim()), notes=[note]), own=own, ink=ink)


def captured(build):
    """Runs a v4.15 builder and returns its figure and rows without writing anything."""
    got = {}
    orig = F.save

    def keep(fg, stem, caption, rows, seeds, **kw):
        got.update(fg=fg, rows=rows)
        return stem
    F.save = keep
    try:
        build()
    finally:
        F.save = orig
    return got["fg"], got["rows"]


def fig5d():
    fg, rows = captured(lambda: G.fig11())
    ax = fg.axes[0]
    fg.delaxes(fg.axes[1])
    for lg in list(fg.legends):
        lg.remove()
    ax._letter_text.remove()
    w = 1.1675
    fg.set_size_inches(RW, RH)
    ax.set_position([LEFT / RW, BOT / RH, w / RW, PH / RH])
    ax.set_xlabel("RTT (ms)", labelpad=1)
    # headroom for the letter at the top left; limits below and ticks as in v4.15
    ax.set_ylim(ax.get_ylim()[0], 71)
    ax.set_yticks([20, 40, 60])
    t = letter(ax, "(d)", w)
    sel = [r for r in rows.rows if r["panel"] == "(b)"]
    same_rows("Fig5_d", "Fig11_b", rows.rows)
    finish(fg, ax, "Fig5_d", [t], meta("Fig5_d", sel, replaces="Fig11_b", seeds=[4], ylim=list(ax.get_ylim()),
                                       notes=["live solid, emulated dashed, one run per point, seed 4, n16; y limit raised to 71 so the letter clears the data"]))


def fig8d():
    fg, ax = row_axes()
    rows = G.Rows("Fig8_d", [4, 7])
    G.p_outage_bars(ax, rows, (4, 7), False)
    if ax.get_legend() is not None:
        ax.get_legend().remove()
    for lg in list(fg.legends):
        lg.remove()
    # y range of the v4.15 Fig08_a pgf (20 responses are 0.270655 in)
    ax.set_ylim(0, 0.95 * 20 / 0.270655)
    ax.set_yticks([0, 20, 40, 60])
    G.row_fit(fg, [ax])
    t = letter(ax, "(d)", 1.1675)
    same_rows("Fig8_d", "Fig08_a", rows.rows)
    check_cells(rows.rows)
    heights = [f"{p.get_height():.1f}" for p in ax.patches]
    print(f"  Fig8_d bar heights, no outage / outage for COVEX, Mooncake, cascade, LLF: {heights}")
    finish(fg, ax, "Fig8_d", [t], meta("Fig8_d", rows.rows, replaces="Fig08_a", seeds=[4, 7], bar_heights=heights,
                                       notes=["no outage solid, outage hatched, in the policy colour; the in-panel legend of Fig08_a is removed"]))


def appz():
    fg, rows = captured(lambda: G.fig06_d())
    ax = fg.axes[0]
    ax._letter_text.remove()
    W, H, left, bot, w, h = 3.33, 1.65, 0.46, 0.42, 2.84, 1.19
    fg.set_size_inches(W, H)
    ax.set_position([left / W, bot / H, w / W, h / H])
    ax.set_ylabel("Gain (responses)", labelpad=3, loc="center")
    ax.set_xlabel("Cloud memory", labelpad=1)
    same_rows("AppZ_memory", "Fig06_d_memory", rows.rows)
    check_cells(rows.rows)
    finish(fg, ax, "AppZ_memory", [], meta("AppZ_memory", rows.rows, replaces="Fig06_d_memory", seeds=[4, 5, 7], notes=["full memory solid, half memory hatched"]))


def per_device(a4_ref):
    units = []
    for n in (16, 32):
        for s in B.SEEDS:
            for k in B.SYSTEMS:
                units += B.a4_units(B.a4_cell(k, n, s), k, n, s)
    if a4_ref:
        ref = json.load(open(a4_ref))["rows"]
        kk = lambda r: (r["system"], r["n_dev_fleet"], r["seed"], r["device"], r["type"])
        R = {kk(r): (r["n"], r["ontime"], bool(r["meets"])) for r in ref}
        M = {kk(r): (r["n"], r["ontime"], bool(r["meets"])) for r in units}
        B.must(f"positive control, units differing from a4_rows.json (of {len(R)})", len([x for x in set(R) | set(M) if R.get(x) != M.get(x)]), 0)
    want_meet = {16: (43, 24, 1, 18), 32: (37, 0, 0, 0)}
    want_zero = {16: (0, 2, 8, 13), 32: (3, 46, 48, 66)}
    left, w = 0.520, 0.990
    for n, name, old, s_letter in ((16, "Fig5_b", "AppDev_a", "(b)"), (32, "Fig5_c", "AppDev_b", "(c)")):
        fg, ax = row_axes(left, w)
        prev = json.load(open(os.path.join(PDIR, old + ".rows.json")))["series"]
        meet, zero, ser = [], [], {}
        for z, k in enumerate(B.SYSTEMS):
            u = [x for x in units if x["n_dev_fleet"] == n and x["system"] == B.SYSLAB[k]]
            if len(u) != 3 * n:
                raise RuntimeError(f"STOP: {len(u)} units for {k} at n{n}")
            xs, ys = B.surv([x["score"] for x in u])
            ax.plot(xs, ys, color=COLOR[k], lw=1.8 if k == "covex" else 1.1, zorder=3 + (k == "covex"), solid_joinstyle="miter")
            meet.append(int(round(ys[-1] * len(u))))
            zero.append(len(u) - int(round(float(ys[np.searchsorted(xs, 0.0, side="right")]) * len(u))))
            p = prev[B.SYSLAB[k]]
            if not (np.allclose(xs, p["x"]) and np.allclose(ys, p["y"])):
                raise RuntimeError(f"STOP: curve of {k} differs from {old}")
            ser[B.SYSLAB[k]] = dict(units=len(u), meeting_target=meet[-1], zero_on_time=zero[-1], x=[float(v) for v in xs], y=[float(v) for v in ys])
        B.must(f"{name} (n{n}) units meeting target COVEX / Mooncake / cascade / LLF", tuple(meet), want_meet[n])
        B.must(f"{name} (n{n}) units with zero on-time cloud responses COVEX / Mooncake / cascade / LLF", tuple(zero), want_zero[n])
        ax.set_xlim(-0.025, 1.025)
        # headroom above 1 for the letter and the fleet label
        ax.set_ylim(-0.025, 1.30)
        ax.set_xticks([0, 0.5, 1])
        ax.set_xticklabels(["0", "0.5", "1"])
        ax.set_yticks([0, 0.5, 1])
        ax.set_yticklabels(["0", "0.5", "1"])
        if n == 16:
            ax.set_ylabel("Fraction of devices\nat or above", labelpad=2, linespacing=1.0)
        G.sty(ax)
        ax.set_xlabel("Attainment relative to target", labelpad=1)
        fg.canvas.draw()
        long_w = ax.xaxis.label.get_window_extent(fg.canvas.get_renderer()).width / fg.dpi
        if long_w > RW - 0.02:
            ax.set_xlabel("Attainment / target", labelpad=1)
        print(f"  {name}: long x label is {long_w:.3f} in wide, used '{ax.get_xlabel()}'")
        G.row_fit(fg, [ax])
        fit_xlabel(fg, ax)
        texts = [letter(ax, s_letter, w), ax.text(0.99, 1 - LDY / PH, f"{n} devices", transform=ax.transAxes, fontsize=G.FT, ha="right", va="top", zorder=8)]
        cells = [B.a4_cell(k, n, s) for s in B.SEEDS for k in B.SYSTEMS]
        finish(fg, ax, name, texts, dict(figure=name, replaces=old, seeds=list(B.SEEDS), n_devices=n, source_cells=cells, rho=B.RHO, series=ser,
                                         units=[x for x in units if x["n_dev_fleet"] == n]))


def cdf(ax, series, styles, xlim, name, old):
    prev = json.load(open(os.path.join(PDIR, old + ".rows.json")))["series"]
    clip = {}
    ax.set_xscale("log")
    for lab, v in series:
        xs, ys, below, above = B.cdf_xy(v, *xlim)
        ax.plot(xs, ys, **styles[lab])
        sv = [round(float(q), 7) for q in np.sort(v)]
        if sv != prev[lab]["values_sorted"]:
            raise RuntimeError(f"STOP: {name} {lab} values differ from {old}")
        clip[lab] = dict(n=len(v), fraction_at_or_below_left_edge=round(below, 4), fraction_above_right_edge=round(above, 4), zeros=int(np.sum(np.asarray(v) == 0)), values_sorted=sv)
    print(f"  {name}: sorted values identical to {old}; at or below the left edge " + ", ".join(f"{k} {c['fraction_at_or_below_left_edge']} (zeros {c['zeros']} of {c['n']})" for k, c in clip.items()))
    ax.set_xlim(*xlim)
    ax.set_ylim(0, 1.02)
    ax.set_yticks([0, 0.5, 1])
    ax.set_yticklabels(["0", "0.5", "1"])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    return clip


def prediction():
    lat, bel_r, strict, per_cell, n_a = B.a2_collect()
    alat, abel, n_adm = B.e43_collect()
    pct = B.pct
    for lab, v, want in (("alert", alat, ("0.071", "0.247")), ("assistance", lat["assistance"], ("0.115", "0.441")), ("recall", lat["recall"], ("0.266", "0.945"))):
        B.must(f"Fig7_d {lab} median / p90 s (n {len(v)})", (f"{pct(v, 50):.3f}", f"{pct(v, 90):.3f}"), want)
    B.must("AppX_belief recall median", f"{pct(bel_r, 50):.3f}", "0.006")
    B.must("AppX_belief alert median", f"{pct(abel, 50):.4f}", "0.0067")
    print(f"  AppX_belief alert zeros: {int(np.sum(np.asarray(abel) == 0))} of {len(abel)} = {100 * np.mean(np.asarray(abel) == 0):.2f} percent; recall n {len(bel_r)}")
    solid = dict(color=CBLACK, ls="-", lw=1.3)
    dash = dict(color=CMID, ls=(0, (4, 1.6)), lw=1.2)
    dot = dict(color=CBLACK, ls=(0, (1.1, 1.1)), lw=1.4)

    left, w = 0.520, 0.986
    fg, ax = row_axes(left, w)
    clip = cdf(ax, [("Alert", alat), ("Assistance", lat["assistance"]), ("Recall", lat["recall"])], dict(Alert=solid, Assistance=dash, Recall=dot), (0.003, 10.0), "Fig7_d", "AppPred_a")
    ax.set_xticks([0.01, 0.1, 1, 10])
    ax.set_xticklabels(["0.01", "0.1", "1", "10"])
    ax.set_ylabel("Fraction of queries\nat or below", labelpad=2, linespacing=1.0)
    ax.set_xlabel("Prediction error (s)", labelpad=1)
    G.sty(ax)
    G.row_fit(fg, [ax])
    fit_xlabel(fg, ax)
    finish(fg, ax, "Fig7_d", [letter(ax, "(d)", w)], dict(figure="Fig7_d", replaces="AppPred_a", seeds=[4, 5, 7], source_cells=B.A2_CELLS + [B.PREDLOG], series=clip))

    G.fonts(True)
    # 0.11 in above the plot box, so the legend row (pulled up 4 pt by the figure key) stays off the curves at 1
    W, H, left, bot, w, h = 3.33, 1.72, 0.52, 0.42, 2.72, 1.19
    fg = F.fig(W, H)
    ax = G.ax_in(fg, W, H, left, bot, w, h)
    clip = cdf(ax, [("Alert", abel), ("Recall", bel_r)], dict(Alert=solid, Recall=dot), (0.0001, 1.0), "AppX_belief", "AppPred_b")
    ax.set_xticks([0.0001, 0.001, 0.01, 0.1, 1])
    ax.set_xticklabels(["0.0001", "0.001", "0.01", "0.1", "1"])
    ax.set_ylabel("Fraction of queries\nat or below", labelpad=2, linespacing=1.0)
    ax.set_xlabel("Residency belief error (fraction of history)", labelpad=0)
    G.sty(ax)
    fit_xlabel(fg, ax)
    finish(fg, ax, "AppX_belief", [], dict(figure="AppX_belief", replaces="AppPred_b", seeds=[4, 5, 7], source_cells=B.A2_CELLS + [B.PREDLOG], series=clip))


def copy_panel(old_base, new):
    for ext in ("pgf", "pdf", "png"):
        shutil.copyfile(old_base + "." + ext, os.path.join(PDIR, new + "." + ext))
    d = json.load(open(old_base + ".rows.json"))
    d.update(panel_file=new, copied_unchanged_from=os.path.relpath(old_base, OUT))
    json.dump(d, open(os.path.join(PDIR, new + ".rows.json"), "w"), indent=1)
    import re
    m = re.search(r"pgfpointorigin\}\{\\pgfqpoint\{([\d.]+)in\}\{([\d.]+)in\}", open(old_base + ".pgf").read())
    SIZES[new] = [float(m.group(1)), float(m.group(2))]
    print(f"  {new}: copied unchanged from {os.path.relpath(old_base, OUT)}, {SIZES[new][0]} x {SIZES[new][1]} in")


def claims():
    """Numbers behind the caption statements of the figure key."""
    from collections import Counter
    for n, name in ((20, None),):
        for s in (4, 7):
            for out in (False, True):
                c = G.outage_cell("covex-v6-fair-final-cand-tl", s, out)
                d = fdata.fetch(c)
                ids = {o["device_id"] for o in fdata.FD().C.E.read_jsonl_gz(os.path.join(d, "outcomes.jsonl"))}
                print(f"  outage cell {c}: {len(ids)} devices with outcomes {dict(Counter(i[:4] for i in ids))}")
    g = {}
    for arm in ("covex-v6-fair-final-cand-tl", "mooncake-v3"):
        v = [fdata.score(B.abl_name(arm, s, "L3_epg_rq30"))["gain"] for s in B.SEEDS]
        g[arm] = float(np.mean(v))
    print(f"  n32 mean gain COVEX / Mooncake: {g}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--a4-rows", default="")
    a = ap.parse_args()
    G.load_extra("outage_n20.cells.txt")
    failed = {}
    steps = [
        ("Fig5_a", lambda: line_panel("Fig5_a", "Fig05_a", "(a)", G.p_ttft_time, [4], "a", 0.458993, 1.097, xlim=(0, 24.2), ref=True, one_above=True, note="x limit extended to 24.2 min so the deadline labels clear the curves; seed 4")),
        ("Fig5_bc", lambda: per_device(a.a4_rows)),
        ("Fig5_d", fig5d),
        ("Fig7_a", lambda: (B.fig1_main(B.fig1_data(), "Fig7_a"), SIZES.update(Fig7_a=[B.MW, B.MH]))),
        ("Fig7_bc", lambda: (copy_panel(os.path.join(PDIR, "Fig08_b"), "Fig7_b"), copy_panel(os.path.join(PDIR, "Fig08_c"), "Fig7_c"))),
        ("Fig7_d_AppX", prediction),
        ("Fig8_a", lambda: line_panel("Fig8_a", "Fig05_b", "(a)", G.p_gain_fleet, [4, 5, 7], "b", LEFT, 1.1675)),
        ("Fig8_b", lambda: line_panel("Fig8_b", "Fig05_c", "(b)", G.p_ttft_fleet, [4, 5, 7], "c", 0.458993, 1.087, xlim=(14.5, 36.8), ref=True, note="x limit extended to 36.8 so the deadline labels clear the markers")),
        ("Fig8_c", lambda: line_panel("Fig8_c", "Fig05_d", "(c)", G.p_deadline, [4, 5, 7], "d", LEFT, 1.1495)),
        ("Fig8_d", fig8d),
        ("AppZ", appz),
        ("teaser", lambda: (B.teaser_check(), copy_panel(os.path.join(OUT, "Fig01_teaser"), "Fig01_teaser"))),
        ("claims", claims),
    ]
    for k, fn in steps:
        print(k)
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            failed[k] = str(e)
    print("panel sizes in:")
    for k in sorted(SIZES):
        print(f"  {k}: {SIZES[k][0]:.6f} x {SIZES[k][1]:.6f}")
    json.dump(B.VALIDITY, open(os.path.join(B.WORK, "validity.json"), "w"), indent=1)
    bad = [k for k, v in B.VALIDITY.items() if not (v["err"] in (None, "") and v["run_valid"] is True and v["digests_equal"] is True)]
    print("validity checked:", len(B.VALIDITY), "cells,", "all err null, run_valid true, digests_equal true" if not bad else f"FAILURES {bad}")
    print("failed:", failed)
