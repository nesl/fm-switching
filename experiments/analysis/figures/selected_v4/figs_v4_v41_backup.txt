"""selected_v4: paper layout rows with compact panels. Each figure is one .pgf at its final size."""
import csv
import json
import os
import re

import numpy as np

from v4lib import *  # noqa: F401,F403
import v4lib as V
import figs_m as M
import figs_v3a as A
from ffig import Rows, stat

matplotlib.rcParams.update({"xtick.labelsize": 7, "ytick.labelsize": 7, "axes.labelsize": 7, "legend.fontsize": 7, "font.size": 7, "axes.titlesize": 7})
SINGLE, DOUBLE = 3.33, 7.0
FS = 7
ARMS = A.ORDER_A  # cascade, mooncake, llf, covex (line position at 32 devices differs per panel, the shared legend uses paper order)
LEG_ORDER = ["covex", "mooncake-v3", "confidence-cascade", "llf"]
DEV_C, CLOUD_C = F.COLOR["device-only"], "#4D4D4D"
HEIGHT_LOG = {}


class NoFit(Exception):
    pass


def ax_in(fg, W, H, left, bottom, w, h):
    return fg.add_axes([left / W, bottom / H, w / W, h / H])


def sty(ax, ygrid=True):
    ax.set_axisbelow(True)
    if ygrid:
        ax.yaxis.grid(True, color=F.GRID, lw=0.4)
    ax.tick_params(length=2, pad=1.5)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


def plabel(ax, s, dx_pt=30):
    ax.annotate(s, xy=(0, 1), xycoords="axes fraction", xytext=(-dx_pt, 0), textcoords="offset points", fontsize=8, fontweight="bold", ha="left", va="top")


def arm_row(fg, extra=None):
    hs, ls = V.arm_handles(LEG_ORDER)
    if extra:
        hs += [e[0] for e in extra]
        ls += [e[1] for e in extra]
    lg = fg.legend(hs, ls, loc="upper center", ncol=len(ls), bbox_to_anchor=(0.5, 1.0), frameon=False, fontsize=7, columnspacing=1.3, handlelength=1.6, handletextpad=0.4, borderaxespad=0.0)
    V.bold_ours(lg.get_texts())
    return lg


def legend_inside(fg, ax, hs, ls, tag, **kw):
    kw.setdefault("hl", 1.1)
    kw.setdefault("cs", 0.7)
    try:
        return V.legend_in(fg, ax, hs, ls, tag=tag, row_fallback=False, fs=7, **kw)
    except RuntimeError:
        raise NoFit(tag)


def fit_height(build, h0, step=0.01, tries=60):
    """Build at h0 and grow the height until every inside legend finds a zero-overlap position. Returns (result, height)."""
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
        ax.text(20.4, L, f"{L} s", fontsize=7, va="center", ha="left", color="#444", clip_on=False)
    ax.set_xlim(0, 20)
    ax.set_xlabel("Time (min)", labelpad=1)
    ax.set_ylabel("First-token\ntime (s)", labelpad=1)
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
    ax.set_xticks([16, 20, 24, 32])
    ax.set_xlabel("Devices", labelpad=1)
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
        ax.text(14.8, L * 1.05, f"{L} s", fontsize=7, color="#444", va="bottom", ha="left")
    ax.set_xticks([16, 20, 24, 32])
    ax.set_xlabel("Devices", labelpad=1)
    ax.set_ylabel("First-token\ntime (s)", labelpad=1)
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
    ax.text(772, 0.03, "outage", transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=7, color="#555")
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
            for key, kind in (("ontime", "solid"), ("late", "hatch"), ("prep", "tint")):
                m = np.mean([st[(s, c, a)][key] for s in seeds_used]) / 1e6
                col = COLOR[a]
                if kind == "solid":
                    ax.bar(x, m, width=w * 0.92, bottom=bot, color=col, lw=0)
                elif kind == "hatch":
                    ax.bar(x, m, width=w * 0.92, bottom=bot, color=col, lw=0, hatch="////", edgecolor="white")
                else:
                    ax.bar(x, m, width=w * 0.92, bottom=bot, color=tint(col, 0.35), edgecolor=col, linewidth=0.6)
                bot += m
            tots = [st[(s, c, a)]["total"] / 1e6 for s in seeds_used]
            m, lo, hi = stat(tots)
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.5, capsize=1)
    ax.set_xticks([0, 1.15])
    ax.set_xticklabels(["16\ndevices", "32\ndevices"])
    ax.set_ylabel("Prefill tokens (M)", labelpad=1)
    ax.set_xlim(-0.5, 3.1)
    sty(ax)
    key = [Patch(facecolor="#777777"), Patch(facecolor="#777777", hatch="////", edgecolor="white"), Patch(facecolor=tint("#777777", 0.35), edgecolor="#777777", linewidth=0.6)]
    for ym in [7.5 + 0.1 * i for i in range(20)]:
        ax.set_ylim(0, ym)
        ax.set_yticks([0, 2, 4, 6])
        try:
            legend_inside(ax.figure, ax, key, ["On time", "Late", "Prep."], "tokens_key", ncol=1, hl=1.0, cs=0.5, locs=["center right", "upper right"])
            HEIGHT_LOG["Fig08_tokens_ymax"] = (7.5, round(ym, 1))
            return
        except NoFit:
            continue
    raise NoFit("tokens_key")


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
    ax.set_ylabel("Cache hit rate", labelpad=1)
    ax.set_ylim(0, 1)
    sty(ax)


def uw_data(seeds_used=(4, 5, 7)):
    return {(s, c, a): A.uw_stats(s, c, a) for s in seeds_used for c in (16, 32) for a in LEG_ORDER}


# ---------------------------------------------------------------- figures
def row1(seeds, stem="Fig05_row_e2e_scale_deadline", H0=1.6):
    def build(H):
        W = DOUBLE
        rows = Rows(stem, seeds)
        fg = F.fig(W, H)
        bot = 0.40
        top = H - 0.22
        h = top - bot
        a = ax_in(fg, W, H, 0.50, bot, 1.95, h)
        b = ax_in(fg, W, H, 3.20, bot, 0.82, h)
        c = ax_in(fg, W, H, 4.80, bot, 0.82, h)
        d = ax_in(fg, W, H, 6.20, bot, 0.72, h)
        p_ttft_time(a, seeds, rows, "a")
        neg = p_gain_fleet(b, seeds, rows, "b")
        p_ttft_fleet(c, seeds, rows, "c")
        p_deadline(d, seeds, rows, "d")
        for ax, s, dx in ((a, "(a)", 33), (b, "(b)", 40), (c, "(c)", 38), (d, "(d)", 40)):
            plabel(ax, s, dx)
        arm_row(fg, extra=[(Line2D([0], [0], color="#444", ls=":", lw=0.9), "Deployed deadline")])
        who = ", ".join(map(str, neg[:-1])) + (" and " if len(neg) > 1 else "") + str(neg[-1]) if neg else ""
        cap = ("End-to-end behaviour, scaling and deadlines. "
               "Panel (a) shows the median first-token time of cloud requests in each minute on a 32-device fleet on a log axis with the 1 s alert and 3 s recall deadlines marked. "
               "Panel (b) shows the gain over device-only as the fleet grows from 16 to 32 devices, with gains below the device-only configuration drawn at zero (LLF at " + who + " devices). "
               "Panel (c) shows the median first-token time against the fleet size with the same deadline lines. "
               "Panel (d) shows the gain over device-only on 16 devices as the recall deadline is relaxed, with the deployed 3 s deadline dotted. Single seed.")
        return F.save(fg, stem, cap, rows, seeds, notes=[f"fleet sizes with a negative gain: {neg}", "panel (a) log axis; the confidence cascade line ends at minute 12.5 because no request submitted after that minute received a first token before the run ended"])
    build.__name__ = stem
    return fit_height(build, H0)


def row2(seeds=None, stem="Fig08_row_outage_efficiency_ablation", H0=1.6):
    seeds4 = [4]
    sd = (4, 5, 7)
    st = uw_data(sd)
    for s in sd:
        cs = st[(s, 32, "confidence-cascade")]
        if cs["gpu_spent"] < cs["gpu_limit"] - 0.5:
            raise RuntimeError(f"confidence cascade did not exhaust its GPU budget on seed {s}")

    def build(H):
        W = DOUBLE
        rows = Rows(stem, list(sd))
        fg = F.fig(W, H)
        bot = 0.40
        top = H - 0.22
        h = top - bot
        a = ax_in(fg, W, H, 0.50, bot, 1.95, h)
        b = ax_in(fg, W, H, 3.00, bot, 1.35, h)
        c = ax_in(fg, W, H, 4.90, bot, 1.0, h)
        d = ax_in(fg, W, H, 6.12, bot, 0.83, h)
        p_outage(a, seeds4, rows, "a")
        p_tokens(b, rows, st, sd)
        p_hit(c, st, sd)
        for (s, c_, a_), v in st.items():
            rows.add("b", a_, f"n{c_}", v["total"] / 1e6, cell=v["cell"], seed=s, ontime_tokens=v["ontime"], late_or_unused_tokens=v["late"], preparation_tokens=v["prep"], cache_hit_rate=v["hit"], budget_spent_gpu_s=v["gpu_spent"], budget_limit_gpu_s=v["gpu_limit"],
                     source="request.jsonl.gz prompt_tokens - cached_tokens (engine reported), split by opportunity link and the late set of outcomes.jsonl and cell.json rows")
        d.set_xlim(0, 1)
        d.set_ylim(0, 1)
        d.add_patch(matplotlib.patches.Rectangle((0.02, 0.0), 0.96, 1.0, fill=False, ec="#777", lw=0.8, ls="--"))
        d.text(0.5, 0.5, "Fig 10\nablation\n(being\ndesigned)", ha="center", va="center", fontsize=7, color="#555")
        d.axis("off")
        for ax, s, dx in ((a, "(a)", 33), (b, "(b)", 38), (c, "(c)", 30)):
            plabel(ax, s, dx)
        d.annotate("(d)", xy=(0.02, 1), xycoords="axes fraction", xytext=(0, 0), textcoords="offset points", fontsize=8, fontweight="bold", ha="left", va="top")
        arm_row(fg)
        cap = ("Outage, prefill efficiency and ablation. "
               "Panel (a) shows the gain over device-only in each 30 s window of the 20-device outage run, where 14 recall devices lose their link from 622 s to 922 s. "
               "Panel (b) shows the prefill tokens offered to the engine on 16 and 32 devices as the mean over seeds 4, 5 and 7, with the per-seed range on the total, where solid is work for on-time responses, hatched is work that arrived late or was not used, and the light tint is evidence preparation. "
               "Panel (c) shows the share of prompt tokens served from the cache. "
               "Panel (d) is reserved for the ablation. The tokens are engine-reported and the confidence cascade exhausted its 1,200 GPU-second harness budget at 32 devices on every seed.")
        return F.save(fg, stem, cap, rows, list(sd), notes=["panel (a) is seed 4 only; panels (b) and (c) use seeds 4, 5 and 7"])
    build.__name__ = stem
    return fit_height(build, H0)


def fig02(stem="Fig02_accuracy_ttft", H0=1.6):
    def build(H):
        W = SINGLE
        rows = Rows(stem, [4], sources=[])
        fg = F.fig(W, H)
        bot, top = 0.40, H - 0.08
        h = top - bot
        a = ax_in(fg, W, H, 0.40, bot, 0.95, h)
        b = ax_in(fg, W, H, 1.82, bot, 1.43, h)
        ids = set(x.lower() for x in M.gj(M.LH_DEF)["lh_req_question_ids"])
        d_rec = M._acc(M.gl(M.DEV), "RECENT", ids)
        c_full = M._acc(M.gl(M.CLOUD), "D2", ids)
        ora = M.gj("results/orchestration/live2/oracle/oracle_fair_table_v2.json")["_v2_source"]["per_part"]["eval"]
        groups = [("Recall", (d_rec["p"], d_rec["lo"], d_rec["hi"]), (c_full["p"], c_full["lo"], c_full["hi"]), f"{M.DEV} RECENT (k={d_rec['k']}, n={d_rec['n']}) and {M.CLOUD} D2 full history, EVAL long-history questions"),
                  ("Assistance", (ora["acc_device"],) + tuple(ora["ci_device"]), (ora["acc_cloud"],) + tuple(ora["ci_cloud"]), "oracle_fair_table_v2.json _v2_source.per_part.eval, 730 EVAL items of the ss2 workload")]
        w = 0.36
        for gi, (g, dv, cv, src) in enumerate(groups):
            for k, (v, lo, hi) in enumerate((dv, cv)):
                x = gi + (k - 0.5) * w
                a.bar(x, v, width=w * 0.95, color=DEV_C if k == 0 else CLOUD_C)
                a.errorbar(x, v, yerr=[[v - lo], [hi - v]], color="k", lw=0.5, capsize=1)
                rows.add("a", f"{g} {'device' if k == 0 else 'cloud'}", gi, v, source=src, ci_lo=lo, ci_hi=hi)
        a.set_xticks(range(2))
        a.set_xticklabels(["Recall", "Assistance"])
        a.set_ylabel("Accuracy", labelpad=1)
        a.set_ylim(0, 1.15)
        a.set_yticks([0, 0.5, 1.0])
        a.set_xlim(-0.6, 1.6)
        sty(a)
        legend_inside(fg, a, [Patch(color=DEV_C), Patch(color=CLOUD_C)], ["Device (4B)", "Cloud (32B)"], "fig02a", locs=["upper left", "upper right", "center left"])
        cold, warm, conf = M._m2_data()
        edges = np.arange(0, 31000, 1500)
        hs, ls_ = [], []
        for pts, col, lab, st_ in ((cold, "#D55E00", "Cold (rebuilt)", "-"), (warm, "#009E73", "Warm in GPU", "--")):
            bb = M._binned(pts, edges)
            b.fill_between(bb[:, 0] / 1000, bb[:, 2], bb[:, 3], color=col, alpha=0.15, lw=0)
            b.plot(bb[:, 0] / 1000, bb[:, 1], color=col, ls=st_, marker="o", ms=1.8, lw=1.0)
            hs.append(Line2D([0], [0], color=col, ls=st_, marker="o", ms=2.5))
            ls_.append(lab)
            for r in bb:
                rows.add("b", lab, float(r[0]), float(r[1]), source=f"{' '.join(M.ENG1)} binned median, 25th to 75th percentile {r[2]:.3f} to {r[3]:.3f}")
        drows = [r for r in M.gl(M.ENG1[3]) if r.get("kind") == "query" and r.get("conc") == 1 and r.get("role") is None and r.get("ttft_s")]
        v = [r for r in drows if r.get("state") == "host"]
        x = float(np.median([r["prompt_tokens"] for r in v])) / 1000
        m_, lo, hi = float(np.median([r["ttft_s"] for r in v])), float(np.percentile([r["ttft_s"] for r in v], 10)), float(np.percentile([r["ttft_s"] for r in v], 90))
        b.errorbar(x, m_, yerr=[[m_ - lo], [hi - m_]], color="#0072B2", marker="D", ms=3.5, mfc="white", lw=0.7, capsize=1.5, ls="none")
        hs.append(Line2D([0], [0], color="#0072B2", marker="D", ms=3.5, mfc="white", ls="none"))
        ls_.append("Host offload\n(11k tokens)")
        rows.add("b", "Host offload (11k tokens)", x, m_, source=f"{M.ENG1[3]} kind=query conc=1 state=host, n={len(v)}, 10th to 90th percentile {lo:.3f} to {hi:.3f}")
        b.axhline(3.0, color="#444", ls="--", lw=0.7)
        b.text(30.5, 3.15, "3 s", ha="right", fontsize=7, color="#444")
        b.set_xlabel("History length (k tokens)", labelpad=1)
        b.set_ylabel("First-token time (s)", labelpad=1)
        b.set_xlim(0, 31)
        sty(b)
        for ym, ticks in ((7.5, [0, 4]), (7.8, [0, 4]), (8.0, [0, 4, 8]), (8.5, [0, 4, 8]), (9.0, [0, 4, 8]), (10.0, [0, 4, 8]), (12.0, [0, 4, 8]), (14.0, [0, 4, 8])):
            b.set_ylim(0, ym)
            b.set_yticks(ticks)
            try:
                legend_inside(fg, b, hs, ls_, "fig02b", lsp=0.0, locs=["upper left", "lower right", "center right"])
                HEIGHT_LOG["Fig02_b_ymax_" + str(H)] = (8.0, ym)
                break
            except NoFit:
                continue
        else:
            raise NoFit("fig02b")
        plabel(a, "(a)", 26)
        plabel(b, "(b)", 34)
        cap = ("Why history and warm state matter. "
               f"Panel (a) shows accuracy for recall with the device's recent window against the cloud's full history on 69 long-history questions, and for assistance on the 730 evaluation questions of the workload. "
               "Panel (b) shows the first-token time against the history length for a cold prefix that must be rebuilt, a prefix held warm in GPU memory, and one restore from host memory at 11k tokens, with the 3 s recall deadline marked. "
               "These are committed measurements and not system runs.")
        return F.save(fg, stem, cap, rows, [4])
    build.__name__ = stem
    return fit_height(build, H0)


def fig11(seeds=None, stem="Fig11_live", H0=1.6):
    path = f"{A.REPORTS}/live_latency_sweep.csv"
    data = list(csv.DictReader(fdata.git("show", f"{fdata.sha()}:{path}").stdout.splitlines()))

    def build(H):
        W = SINGLE
        rows = Rows(stem, [4], sources=[])
        fg = F.fig(W, H)
        bot, top = 0.40, H - 0.08
        h = top - bot
        a1 = ax_in(fg, W, H, 0.48, bot, 0.82, h)
        a2 = ax_in(fg, W, H, 1.85, bot, 1.42, h)
        pos = {20.0: 0, 44.8: 1, 250.0: 2}
        xs = [20.0, 44.8, 250.0]
        for ax, field, yl, lab in ((a1, "pooled_gain", "Gain over\ndevice-only", "(b)"), (a2, "alert_attain", "Alert attainment", "(c)")):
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
            ax.set_xticklabels(["20", "44.8", "250"])
            ax.set_xlim(-0.3, 2.3)
            ax.set_xlabel("RTT (ms)", labelpad=1)
            ax.set_ylabel(yl, labelpad=1)
            sty(ax)
        a1.set_ylim(0, 70)
        a2.set_ylim(0, 1.0)
        a2.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        hs = [Line2D([0], [0], color=COLOR["covex"], lw=1.2, marker="o", ms=2.5), Line2D([0], [0], color=COLOR["mooncake-v3"], lw=1.2, marker="o", ms=2.5), Line2D([0], [0], color="#555", lw=1.0), Line2D([0], [0], color="#555", lw=1.0, ls="--")]
        legend_inside(fg, a2, hs, [OURS, "Mooncake", "Live", "Emulated"], "fig11", ncol=2, hl=0.9, cs=0.4, locs=["lower right", "lower left"])
        plabel(a1, "(b)", 31)
        plabel(a2, "(c)", 34)
        cap = ("Live testbed against the emulated network at three round-trip times on a 16-device fleet. "
               "For each system the solid line joins the live runs and the dashed line joins the emulated runs of the same cells, with one translucent band between them. "
               "Panel (b) shows gain over device-only and panel (c) shows alert attainment. Single seed.")
        return F.save(fg, stem, cap, rows, [4])
    build.__name__ = stem
    return fit_height(build, H0)


def appb(stem="AppB_characterization", H0=1.8):
    def build(H):
        W = DOUBLE
        rows = Rows(stem, [4], sources=[])
        fg = F.fig(W, H)
        bot, top = 0.40, H - 0.08
        h = top - bot
        a = ax_in(fg, W, H, 0.50, bot, 1.55, h)
        b = ax_in(fg, W, H, 2.75, bot, 1.9, h)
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
                a.text(x, cc["hi"] + 0.02, f"{cc['p'] * 100:.0f}%", ha="center", fontsize=7)
                rows.add("a", f"{t} {rk}", gi, cc["p"], source=f"{M.DEV if t == 'Device' else M.CLOUD} EVAL LH-REQ, k={cc['k']} n={cc['n']}")
        a.set_xticks([0, 1.3])
        a.set_xticklabels(["Device (4B)", "Cloud (32B)"])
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
            b.scatter([pt["ttft"]], [pt["acc"]], marker=mk, s=16, facecolors=col if filled else "white", edgecolors=col, linewidths=0.9, zorder=3)
            rows.add("b", lab, pt["ttft"], pt["acc"], source=f"{M.DEV if 'Device' in lab else M.CLOUD} EVAL accuracy with Wilson interval, median first-token time" + (f"; warm from {M.WARM}" if "warm" in lab else ""))
        b.axvline(3.0, color="#444", ls="--", lw=0.7)
        b.text(3.1, 0.222, "3 s", fontsize=7, va="bottom", color="#444")
        b.set_xlabel("First-token time (s)", labelpad=1)
        b.set_ylabel("Accuracy", labelpad=1)
        b.set_xlim(-0.2, 7.4)
        b.set_ylim(0.22, 0.50)
        sty(b)
        hs = [Patch(color=DEV_C), Patch(color=CLOUD_C), Line2D([0], [0], marker="^", color="w", mfc="white", mec="#555", ms=4.5), Line2D([0], [0], marker="o", color="w", mfc="white", mec="#555", ms=4.5), Line2D([0], [0], marker="o", color="w", mfc="#555", mec="#555", ms=4.5)]
        legend_inside(fg, b, hs, ["Device", "Cloud", "Full history", "Recent window", "Warm (filled)"], "appb_b", locs=["upper right", "upper left", "lower right"])
        cells_ = M.gj(M.ENG1C)["D"]["cells"]
        shapes = [("mono", "Monolithic"), ("piece2048", "2048 tok."), ("piece1024", "1024 tok.")]

        def agg(caps, shape, field):
            v = [cells_[f"{cp}|{l}|{shape}"]["all"][field] for cp in caps for l in ("P25", "S2") if f"{cp}|{l}|{shape}" in cells_]
            return float(np.median(v)), min(v), max(v)
        imp = {s: agg(["27", "38", "60"], s, "imposed_median") for s, _ in shapes}
        own = {s: agg(["27", "38", "60"], s, "job_ttft_median") for s, _ in shapes}
        bw2 = 0.38
        for off, d_, col, lab in ((-bw2 / 2, imp, "#D55E00", "Delay imposed on others"), (bw2 / 2, own, "#4D4D4D", "Rebuilding job's first token")):
            for i, (s, _) in enumerate(shapes):
                m_, lo, hi = d_[s]
                c.bar(i + off, m_, width=bw2 * 0.95, color=col)
                c.errorbar(i + off, m_, yerr=[[m_ - lo], [hi - m_]], color="k", lw=0.5, capsize=1)
                c.text(i + off, hi + 0.3, f"{m_:.1f}", ha="center", fontsize=7)
                rows.add("c", lab, s, m_, source=f"{M.ENG1C} D.cells median over KV pools 27 38 60 and loads P25 S2, min {lo:.2f} max {hi:.2f}")
        c.set_xticks(range(3))
        c.set_xticklabels([l for _, l in shapes])
        c.set_ylabel("Time (s)", labelpad=1)
        c.set_ylim(0, 24)
        sty(c)
        legend_inside(fg, c, [Patch(color="#D55E00"), Patch(color="#4D4D4D")], ["Delay imposed on others", "Rebuilding job's first token"], "appb_c", locs=["upper right", "upper left"])
        plabel(a, "(a)", 33)
        plabel(b, "(b)", 36)
        plabel(c, "(c)", 30)
        cap = ("Workload characterization from committed measurements. "
               f"Panel (a) shows accuracy on 69 long-history questions with the recent window and with full history, rising from {cells['Device']['recent']['p'] * 100:.0f}% to {cells['Device']['full']['p'] * 100:.0f}% on the device and from {cells['Cloud']['recent']['p'] * 100:.0f}% to {cells['Cloud']['full']['p'] * 100:.0f}% on the cloud. "
               f"Panel (b) shows accuracy against first-token time, where a cold device pays {dd['ttft']:.2f} s with full history against the 3 s recall deadline and a warm recent window responds in {dw['ttft']:.2f} s. "
               f"Panel (c) shows the delay a rebuild imposes on other jobs, a median of {imp['mono'][0]:.1f} s for a monolithic prefill against {imp['piece1024'][0]:.1f} s for 1024-token pieces. These are committed measurements.")
        return F.save(fg, stem, cap, rows, [4])
    build.__name__ = stem
    return fit_height(build, H0)


def fig01(seeds, stem="Fig01_teaser", cond="n20", H0=2.0):
    tc = {s: A.teaser_cells(s) for s in seeds}

    def build(H):
        W = SINGLE
        rows = Rows(stem, seeds)
        fg = F.fig(W, H)
        bot, top = 0.46, H - 0.06
        ax = ax_in(fg, W, H, 1.30, bot, 1.95, top - bot)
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
            ax.text(m + (1.5 if m >= 0 else -1.5), y, f"{m:+.0f}" if len(seeds) == 1 else f"{m:+.1f}", va="center", ha="left" if m >= 0 else "right", fontsize=7)
            ax.text(-0.03, y, A.CITE[a], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7)
        ax.set_yticks([])
        ax.invert_yaxis()
        ax.axvline(0, color=F.INK, lw=0.5)
        best = max((a for a in order if a != "covex"), key=lambda a: gains[a])
        ratio = gains["covex"] / gains[best]
        yb = order.index(best)
        ax.annotate("", xy=(gains["covex"] - 0.5, 0.0), xytext=(gains[best], yb), arrowprops=dict(arrowstyle="->", color="#222", lw=0.8, connectionstyle="arc3,rad=-0.35"))
        ax.text((gains["covex"] + gains[best]) / 2 + 4, yb / 2 + 0.3, f"{ratio:.1f}$\\times$", fontsize=8, fontweight="bold", ha="center", va="center")
        ax.set_xlim(-8, gains["covex"] * 1.12)
        ax.set_xlabel("Additional correct responses\nover the on-device model", fontsize=7, labelpad=1)
        sty(ax, ygrid=False)
        ax.xaxis.grid(True, color=F.GRID, lw=0.4)
        ax.spines["left"].set_visible(False)
        hs = [Patch(color=F.COLOR["covex"]), Patch(color=A.GREY_STATEFUL), Patch(color=A.GREY_STATELESS)]
        legend_inside(fg, ax, hs, [r"\textbf{COVEX (ours)}", "Stateful baseline", "Stateless baseline"], "fig01", locs=["lower right"])
        missing = [A.PLAIN[a] for a in A.TEASER_ALL if a not in order]
        return F.save(fg, stem, "x", rows, seeds, notes=[f"missing arms at {cond} (not drawn, not zero): " + ", ".join(missing), "five arms exist at n20: " + ", ".join(A.PLAIN[a] for a in order)])
    build.__name__ = stem
    return fit_height(build, H0)
