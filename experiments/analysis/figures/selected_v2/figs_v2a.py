"""selected_v2 part 1: Fig1 teaser, S6_2, S6_3, S6_4, S6_5, N5, S6_7, A1."""
import csv
import json

import numpy as np

from v2lib import *  # noqa: F401,F403
import v2lib as V
from ffig import Rows, stat

REPORTS = "research/d356_reports"
CITE = {"mooncake-v3": r"Mooncake~\cite{qin2025mooncake}", "confidence-cascade": r"Confidence cascade~\cite{chen2024frugalgpt,aggarwal2024automix}",
        "llf": r"LLF~\cite{mok1983llf}", "edf": r"EDF~\cite{liu1973edf}", "b7-edf-feasibility": r"EDF + feasibility~\cite{liu1973edf}",
        "simplestream": r"SimpleStream~\cite{shen2026simplestream}", "streamscout-prompted-uni25": r"StreamScout~\cite{zhang2026streamscout}",
        "eco-llm-slo": r"ECO-LLM~\cite{patidar2025ecollm}", "lmcache-v3": r"LMCache~\cite{liu2025lmcache}", "kvflow-prefetch-livefix-v3": r"KVFlow~\cite{pan2025kvflow}",
        "attentionstore-prefetch-livefix": r"AttentionStore~\cite{gao2024cachedattention}", "always-cloud-fcfs": "Always-cloud FCFS", "covex": r"\textbf{COVEX (ours)}"}
STATEFUL = {"mooncake-v3", "lmcache-v3", "kvflow-prefetch-livefix-v3", "attentionstore-prefetch-livefix"}
PLAIN = {"mooncake-v3": "Mooncake", "confidence-cascade": "Confidence cascade", "llf": "LLF", "edf": "EDF", "b7-edf-feasibility": "EDF + feasibility",
         "simplestream": "SimpleStream", "streamscout-prompted-uni25": "StreamScout", "eco-llm-slo": "ECO-LLM", "lmcache-v3": "LMCache",
         "kvflow-prefetch-livefix-v3": "KVFlow", "attentionstore-prefetch-livefix": "AttentionStore", "always-cloud-fcfs": "Always-cloud FCFS", "covex": OURS}
TEASER_ALL = list(CITE)
GREY_STATEFUL, GREY_STATELESS = "#4D4D4D", "#BFBFBF"
XLAB1 = "Additional correct responses over the on-device model"


def _fig1_draw(mode, seeds, cond, rows=None):
    fg = F.fig(7.0, 2.0)
    ax = fg.add_axes([0.27, 0.22, 0.52, 0.74])
    present = [a for a in TEASER_ALL if a in K.cond(seeds[0]).get(cond, {})]
    gains = {a: stat([fdata.score(K.cell(s, cond, a))["gain"] for s in seeds])[0] for a in present}
    order = ["covex"] + sorted([a for a in present if a != "covex"], key=lambda a: -gains[a])
    for y, a in enumerate(order):
        col = F.COLOR["covex"] if a == "covex" else (GREY_STATEFUL if a in STATEFUL else GREY_STATELESS)
        vals = [fdata.score(K.cell(s, cond, a))["gain"] for s in seeds]
        if rows is not None:
            for s, v in zip(seeds, vals):
                rows.add("a", PLAIN[a], y, v, cell=K.cell(s, cond, a), seed=s, metric="gain over device-only", citation=CITE[a] if a != "covex" else None)
        m, lo, hi = stat(vals)
        ax.barh(y, m, color=col, height=0.7, lw=0)
        if hi - lo > 0:
            ax.errorbar(m, y, xerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1.5)
        ax.text(m + (1.2 if m >= 0 else -1.2), y, f"{m:+.0f}" if len(seeds) == 1 else f"{m:+.1f}", va="center", ha="left" if m >= 0 else "right", fontsize=F.FS_T)
        lab = CITE[a] if mode == "pgf" else PLAIN[a]
        ax.text(-0.02, y, lab, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=F.FS_T,
                fontweight="bold" if (a == "covex" and mode != "pgf") else "normal")
    ax.set_yticks([])
    ax.invert_yaxis()
    ax.axvline(0, color=F.INK, lw=0.6)
    best = max((a for a in order if a != "covex"), key=lambda a: gains[a])
    ratio = gains["covex"] / gains[best]
    yb = order.index(best)
    ax.annotate("", xy=(gains["covex"] - 0.5, 0.0), xytext=(gains[best], yb), arrowprops=dict(arrowstyle="->", color="#222", lw=1.0, connectionstyle="arc3,rad=-0.35"))
    ax.text((gains["covex"] + gains[best]) / 2 + 3, (yb) / 2 + 0.35, f"{ratio:.1f}x", fontsize=F.FS_A, fontweight="bold", ha="center", va="center")
    ax.set_xlim(-8, gains["covex"] * 1.12)
    ax.set_xlabel(XLAB1)
    F.style(ax, xgrid=True)
    ax.spines["left"].set_visible(False)
    hs = [Patch(color=F.COLOR["covex"]), Patch(color=GREY_STATEFUL), Patch(color=GREY_STATELESS)]
    lg = fg.legend(hs, [r"\textbf{COVEX (ours)}" if mode == "pgf" else OURS, "Stateful baseline", "Stateless baseline"], loc="center left",
                   bbox_to_anchor=(0.81, 0.55), frameon=False, fontsize=F.FS_T - 0.5, labelspacing=0.4)
    V.bold_ours(lg.get_texts())
    return fg, order, gains, ratio, best


def fig1(seeds, stem="Fig1_teaser", cond="n20"):
    rows = Rows(stem, seeds)
    fg, order, gains, ratio, best = _fig1_draw("pdf", seeds, cond, rows)
    missing = [PLAIN[a] for a in TEASER_ALL if a not in order]
    cap = (f"Additional correct responses over the on-device model on a 20-device fleet with the standard mix of recall, alert and assistance devices. "
           f"COVEX gains {gains['covex']:.0f} responses against {gains[best]:.0f} for the best baseline, {PLAIN[best]}, which is {ratio:.1f} times more. "
           "Darker grey bars are stateful baselines and lighter grey bars are stateless baselines. "
           f"Only COVEX, Mooncake, Confidence cascade and LLF have been run at this fleet size, so the baselines {', '.join(missing[:-1])} and {missing[-1]} are not yet shown. Single seed.")
    V.pgf_save(_fig1_draw("pgf", seeds, cond)[0], stem)
    notes = [f"missing arms at {cond} (not drawn, not zero): " + ", ".join(missing)]
    return F.save(fg, stem, cap, rows, seeds, notes=notes)


def _ttft_ser(seed, arm):
    return dlog.ttft_by_minute(K.cell(seed, "n32", arm), width=60)


def s62(seeds, stem="S6_2_e2e"):
    rows = Rows(stem, seeds)
    fg = F.fig(7.0, 2.6)
    a1 = fg.add_axes([0.07, 0.2, 0.30, 0.72])
    a2 = fg.add_axes([0.645, 0.2, 0.17, 0.72])
    order_a = ["confidence-cascade", "mooncake-v3", "llf", "covex"]
    for arm in order_a:
        per = [_ttft_ser(s, arm) for s in seeds]
        xs = [p[0] / 60 for p in per[0]]
        vals = [[per[k][i][1] for k in range(len(seeds))] for i in range(len(xs))]
        ok = [i for i, v in enumerate(vals) if all(q is not None for q in v)]
        for i in ok:
            for k, s in enumerate(seeds):
                rows.add("a", arm, xs[i], vals[i][k], cell=K.cell(s, "n32", arm), seed=s, source="request.jsonl.gz t_first_token - t_submit, median per 60 s window of t_submit, requests with a first token", n_requests=per[k][i][2])
        a1.plot([xs[i] for i in ok], [stat(vals[i])[0] for i in ok], color=COLOR[arm], lw=1.3, marker="o", ms=2.2)
        if len(seeds) > 1:
            a1.fill_between([xs[i] for i in ok], [stat(vals[i])[1] for i in ok], [stat(vals[i])[2] for i in ok], color=COLOR[arm], alpha=0.18, lw=0)
    a1.set_yscale("log")
    for L, ls in ((1, "--"), (3, ":")):
        a1.axhline(L, color="#444", lw=0.7, ls=ls)
        a1.text(20.3, L, f"{L} s", fontsize=F.FS_T - 1, va="center", ha="left", color="#444", clip_on=False)
    a1.set_xlim(0, 20)
    a1.set_xlabel("Time into run (min)")
    a1.set_ylabel("Median first-token time (s)")
    F.style(a1, ygrid=True)
    F.panel_label(a1, "(a)", dx=-0.2)
    hs, ls_ = V.arm_handles(order_a)
    V.out_legend(fg, hs, ls_, 0.405, 0.55, fs=F.FS_T - 1)
    groups = [("Recall\ncorrect", K.recall_frac, K.dev_recall_frac), ("Assistance\ncorrect", K.assist_frac, K.dev_assist_frac), ("Alert\nattainment", K.alert_att, None)]
    w = 0.2
    for gi, (gl, fn, dfn) in enumerate(groups):
        for ai, arm in enumerate(order_a):
            vals = K.metric(seeds, "n32", arm, fn, rows, "b", gl.replace("\n", " "), arm, gl.replace("\n", " "))
            m, lo, hi = stat(vals)
            x = gi + (ai - 1.5) * w
            a2.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0)
            if hi - lo > 0:
                a2.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1)
        if dfn:
            dv = K.metric(seeds, "n32", "covex", lambda s, c, f=dfn: f(s, c), rows, "b", gl.replace("\n", " "), "device-only", gl.replace("\n", " ") + " device-only")
            a2.plot([gi - 2.2 * w, gi + 2.2 * w], [stat(dv)[0]] * 2, color=COLOR["device-only"], lw=1.2, ls="--")
    a2.set_xticks(range(3))
    a2.set_xticklabels([g[0] for g in groups], fontsize=F.FS_T - 1)
    a2.set_ylim(0, 1)
    a2.set_ylabel("Fraction")
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.26)
    hs2 = hs + [Line2D([0], [0], color=COLOR["device-only"], ls="--", lw=1.3)]
    V.out_legend(fg, [Patch(color=COLOR[a]) for a in order_a] + [hs2[-1]], ls_ + ["Device only"], 0.845, 0.55, fs=F.FS_T - 1)
    cap = ("End-to-end behaviour on a 32-device fleet. Panel (a) shows the median first-token time of cloud requests submitted in each minute on a log axis with the 1 s alert and 3 s recall deadlines marked. "
           "The confidence cascade line ends at minute 12.5 because no request submitted after that minute received a first token before the run ended. "
           "Mooncake settles at about 4 s from the second minute, LLF near 2 s, and COVEX stays under 0.7 s. "
           "Panel (b) shows correct recall responses, correct assistance responses and alert attainment with the device-only level dashed for recall and assistance. "
           "Device-only alert attainment is 0 by definition because the metric counts cloud responses, so no dashed line is drawn for alerts. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def s63(seeds, stem="S6_3_fleet"):
    rows = Rows(stem, seeds)
    fg = F.fig(7.0, 2.4)
    a1 = fg.add_axes([0.075, 0.2, 0.27, 0.72])
    a2 = fg.add_axes([0.61, 0.2, 0.18, 0.72])
    cs = [("n16", 16), ("n20", 20), ("n24", 24), ("n32", 32)]
    last = {}
    data = {}
    for arm in ARMS4:
        g = [K.metric(seeds, c, arm, K.gain, rows, "a", n, arm, "gain over device-only (true value; drawn at zero when negative)") for c, n in cs]
        t = [K.metric(seeds, c, arm, K.median_ttft, rows, "b", n, arm, "median first-token time s") for c, n in cs]
        data[arm] = (g, t)
        last[arm] = (stat(g[-1])[0], stat(t[-1])[0])
    for arm in ARMS4:
        g, t = data[arm]
        xs = [n for _, n in cs]
        F.band(a1, xs, [[max(v, 0) for v in vs] for vs in g], COLOR[arm])
        F.band(a2, xs, t, COLOR[arm])
    a1.set_ylim(0, None)
    a1.set_xlim(14.5, 33.5)
    a2.set_yscale("log")
    a2.set_xlim(14.5, 33.5)
    for L, ls in ((1, "--"), (3, ":")):
        a2.axhline(L, color="#444", lw=0.7, ls=ls)
        a2.text(33.7, L, f"{L} s", fontsize=F.FS_T - 1, color="#444", va="center", clip_on=False)
    for ax, yl, lab in ((a1, "Gain in correct responses\nover device-only", "(a)"), (a2, "Median first-token time (s)", "(b)")):
        ax.set_xticks([16, 20, 24, 32])
        ax.set_xlabel("Number of devices")
        ax.set_ylabel(yl)
        F.style(ax, ygrid=True)
        F.panel_label(ax, lab, dx=-0.2)
    oa = V.order_by({a: last[a][0] for a in ARMS4})
    ob = V.order_by({a: last[a][1] for a in ARMS4})
    V.out_legend(fg, *V.arm_handles(oa), 0.355, 0.55, fs=F.FS_T - 1)
    V.out_legend(fg, *V.arm_handles(ob), 0.835, 0.55, fs=F.FS_T - 1.5)
    cap = ("Effect of fleet size from 16 to 32 devices. Panel (a) shows gain in correct responses over device-only and panel (b) shows the median first-token time of all answered cloud requests on a log axis with the 1 s alert and 3 s recall deadlines marked. "
           "Gains below the device-only configuration are drawn at zero (LLF at 20 and 24 devices). "
           "COVEX keeps a gain of 54 to 91 responses with a median first-token time under 0.6 s at every size while the three baselines fall to within 7 responses of the device-only floor by 32 devices. "
           "The 16-device point of COVEX uses the committed fix-on cell of the teaser block. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


DEADLINES = [(1.5, "L1.5"), (2.5, "L2.5"), (3, "L3"), (4, "L4"), (5, "L5")]


def s64(seeds, stem="S6_4_deadline"):
    rows = Rows(stem, seeds)
    fg = F.fig(7.0, 2.4)
    ax = fg.add_axes([0.08, 0.2, 0.55, 0.72])
    last = {}
    for arm in ARMS4:
        g = [K.metric(seeds, c, arm, K.gain, rows, "a", L, arm, "gain over device-only") for L, c in DEADLINES]
        F.band(ax, [L for L, _ in DEADLINES], g, COLOR[arm])
        last[arm] = stat(g[-1])[0]
    ax.axvline(3, color="#444", ls=":", lw=0.9)
    ax.text(3.05, 0.97, "Deployed deadline", transform=ax.get_xaxis_transform(), fontsize=F.FS_T - 1, va="top", ha="left", color="#444")
    ax.set_xlabel("Recall deadline (s)")
    ax.set_ylabel("Gain in correct responses\nover device-only")
    ax.set_xticks([L for L, _ in DEADLINES])
    F.style(ax, ygrid=True)
    V.out_legend(fg, *V.arm_handles(V.order_by(last)), 0.65, 0.55)
    cap = ("Gain in correct responses over device-only on a 16-device fleet as the recall deadline is relaxed from 1.5 s to 5 s, with the assistance deadline fixed at 2 s and the alert deadline at 1 s. "
           "The dotted line marks the deployed 3 s recall deadline. COVEX leads at every deadline and the lead is largest at the tightest deadline, where it is 45 responses against 18 for Mooncake. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def _win(seed, arm, dev):
    c = K.cell(seed, "outage", arm)
    u = dlog.units_timed(c, dev)
    return np.array(dlog.windows([(t, ok) for _, _, t, ok, _ in u if t is not None], 30))


def s65(seeds, stem="S6_5_outage"):
    rows = Rows(stem, seeds)
    fg = F.fig(7.0, 2.5)
    a1 = fg.add_axes([0.07, 0.2, 0.52, 0.72])
    a2 = fg.add_axes([0.70, 0.2, 0.12, 0.72])
    xs = np.arange(40) * 30 + 15
    a1.axvspan(622, 922, color="#E8E8E8", lw=0, zorder=0)
    a1.text(772, 0.97, "outage", transform=a1.get_xaxis_transform(), ha="center", va="top", fontsize=F.FS_T - 0.5, color="#555")
    per, stats = {}, {}
    for arm in ARMS4:
        g = [_win(s, arm, False) - _win(s, arm, True) for s in seeds]
        per[arm] = g
        for k, s in enumerate(seeds):
            for i in range(40):
                rows.add("a", arm, int(xs[i]), float(g[k][i]), cell=K.cell(s, "outage", arm), seed=s, source="outcomes.jsonl and cell.json rows binned in 30 s, canon unit correctness minus the device-only twin of the same cell")
        m = np.mean(g, axis=0)
        a1.plot(xs, m, color=COLOR[arm], lw=1.2, marker="o", ms=1.8)
        if len(seeds) > 1:
            a1.fill_between(xs, np.min(g, 0), np.max(g, 0), color=COLOR[arm], alpha=0.18, lw=0)
        stats[arm] = {k: float(np.mean(m[sel])) for k, sel in (("before", (xs > 120) & (xs < 600)), ("during", (xs > 640) & (xs < 910)), ("after", (xs > 940) & (xs < 1180)))}
    a1.axhline(0, color=F.INK, lw=0.5)
    a1.set_xlim(0, 1200)
    a1.set_xlabel("Time into run (s)")
    a1.set_ylabel("Gain over device-only\nper 30 s window")
    F.style(a1, ygrid=True)
    F.panel_label(a1, "(a)", dx=-0.1)
    order = V.order_by({a: float(np.mean(per[a], axis=0)[-1]) + 1e-3 * float(np.mean(per[a])) for a in ARMS4})
    for i, arm in enumerate(order):
        vals = K.metric(seeds, "outage", arm, K.gain, rows, "b", NAME[arm], arm, "gain over device-only")
        m = stat(vals)[0]
        a2.bar(i, m, color=COLOR[arm], width=0.75, lw=0)
        a2.text(i, m + 1, f"{m:+.0f}" if len(seeds) == 1 else f"{m:+.1f}", ha="center", fontsize=F.FS_T - 1)
    a2.set_xticks([])
    a2.set_ylabel("Whole-run gain over device-only")
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.65)
    V.out_legend(fg, *V.arm_handles(order, kind="bar"), 0.835, 0.55)
    f = lambda a, k: stats[a][k]
    cap = ("Link outage on a 20-device fleet of 14 recall, 4 alert and 2 assistance devices, in which the 14 recall devices lose their link from 622 s to 922 s. "
           "Panel (a) shows the gain over device-only in each 30 s window, which is the correct responses delivered by the deadline minus the device-only count in the same window, with the outage shaded. "
           "Panel (b) shows the whole-run gain. "
           f"Averaged over the windows, COVEX gains {f('covex', 'before'):.1f} responses per window before the outage, {f('covex', 'during'):.1f} during it and {f('covex', 'after'):.1f} after it, "
           f"while Mooncake gains {f('mooncake-v3', 'before'):.1f}, {f('mooncake-v3', 'during'):.1f} and {f('mooncake-v3', 'after'):.1f}. "
           "During the outage the four systems differ by at most one response in most windows because the offline recall devices use their own models. Single seed.")
    return F.save(fg, stem, cap, rows, seeds, notes=[json.dumps(stats)]), stats


def n5(seeds, stem="N5_wasted_accelerator"):
    rows = Rows(stem, seeds)
    fg = F.fig(7.0, 2.4)
    ax = fg.add_axes([0.09, 0.2, 0.54, 0.72])
    w = 0.2
    val = {}
    res = {}
    for arm in ARMS4:
        for c in ("n16", "n32"):
            vals = []
            for s in seeds:
                cell = K.cell(s, c, arm)
                fdata.fetch(cell, ("coordinator_result.json",))
                gs = json.load(open(fdata.cell_dir(cell) + "/coordinator_result.json"))["budget_spent_gpu_s"]
                late = {o["opp"] for o in dlog.outcomes(cell) if (o["kind"] == "monitor" and o["has_cloud"] and not o["within"])}
                late |= {r["opp"] for r in dlog.opp_table(cell) if r["sent"] and r["source"] != "cloud"}
                rs = dlog.requests(cell)
                unc = lambda r: max(0, (r["prompt"] or 0) - (r["cached"] or 0))
                tot = sum(unc(r) for r in rs)
                wasted = sum(unc(r) for r in rs if r["opp"] in late)
                v = gs * wasted / tot if tot else 0.0
                vals.append(v)
                rows.add("a", arm, c, v, cell=cell, seed=s, wasted_uncached_tokens=wasted, total_uncached_tokens=tot, gpu_s_charged=gs, source="request.jsonl.gz and outcomes.jsonl; GPU-seconds apportioned from coordinator_result budget_spent_gpu_s by uncached prefill tokens")
            res[(arm, c)] = vals
        val[arm] = stat(res[(arm, "n32")])[0]
    order = V.order_by(val)
    for gi, c in enumerate(("n16", "n32")):
        for ai, arm in enumerate(order):
            m, lo, hi = stat(res[(arm, c)])
            x = gi + (ai - 1.5) * w
            ax.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0)
            if hi - lo > 0:
                ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["16 devices", "32 devices"])
    ax.set_ylabel("GPU-seconds on late\ncloud responses")
    F.style(ax, ygrid=True)
    V.out_legend(fg, *V.arm_handles(order, kind="bar"), 0.65, 0.55)
    cap = ("Accelerator time spent on cloud responses that arrived too late to count, for 16 and 32 devices. The GPU-seconds charged to each run are apportioned to late cloud responses by their share of uncached prefill tokens, so they are estimated from budget spend. "
           "At 32 devices the three baselines spend about 1,080 to 1,170 GPU-seconds on late responses against about 155 for COVEX. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def s67(stem="S6_7_live"):
    path = f"{REPORTS}/live_latency_sweep.csv"
    data = list(csv.DictReader(fdata.git("show", f"{fdata.sha()}:{path}").stdout.splitlines()))
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(7.0, 2.4)
    a1 = fg.add_axes([0.36, 0.2, 0.12, 0.72])
    a2 = fg.add_axes([0.68, 0.2, 0.11, 0.72])
    pos = {20.0: 0, 44.8: 1, 250.0: 2}
    xs = [20.0, 44.8, 250.0]
    for ax, field, yl, lab in ((a1, "pooled_gain", "Gain in correct responses\nover device-only", "(b)"), (a2, "alert_attain", "Alert attainment", "(c)")):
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
            ax.plot(xp, [live[x] for x in xs], color=col, marker="o", ms=3, ls="-")
            ax.plot(xp, [twin[x] for x in xs], color=col, marker="o", ms=3, ls="--")
        ax.set_xticks(range(3))
        ax.set_xticklabels(["20", "44.8", "250"])
        ax.set_xlim(-0.3, 2.3)
        ax.set_xlabel("Round-trip time (ms)")
        ax.set_ylabel(yl)
        F.style(ax, ygrid=True)
        F.panel_label(ax, lab, dx=-0.3)
    a1.set_ylim(0, 70)
    a2.set_ylim(0, 1)
    hs = [Line2D([0], [0], color=COLOR["covex"], lw=1.3, marker="o", ms=3), Line2D([0], [0], color=COLOR["mooncake-v3"], lw=1.3, marker="o", ms=3),
          Line2D([0], [0], color="#555", lw=1.2), Line2D([0], [0], color="#555", lw=1.2, ls="--")]
    labs = [OURS, "Mooncake", "Live", "Emulated"]
    V.out_legend(fg, hs, labs, 0.49, 0.55, fs=F.FS_T - 1)
    V.out_legend(fg, hs, labs, 0.805, 0.55, fs=F.FS_T - 1)
    cap = ("Live testbed against the emulated network at three round-trip times on a 16-device fleet. Panel (a) shows the testbed. "
           "For each system the solid line joins the live runs and the dashed line joins the emulated runs of the same cells, with one translucent band between them. "
           "Panel (b) shows gain in correct responses over device-only and panel (c) shows alert attainment. "
           "COVEX gains 55 to 60 responses at every round-trip time in both live and emulated runs against 22 to 30 for Mooncake. "
           "COVEX alert attainment stays between 0.67 and 0.74 while that of Mooncake varies between 0.48 and 0.69 with no consistent difference between live and emulated runs. Single seed.")
    return F.save(fg, stem, cap, rows, [4])


def a1(seeds, stem="A1_half_memory"):
    rows = Rows(stem, seeds)
    fg = F.fig(7.0, 2.4)
    ax = fg.add_axes([0.08, 0.2, 0.55, 0.72])
    w = 0.19
    half = {a: stat(K.metric(seeds, "half", a, K.gain))[0] for a in ARMS4}
    order = V.order_by(half)
    for ai, arm in enumerate(order):
        for k, (c, lab) in enumerate((("n16", "1x"), ("half", "0.5x"))):
            vals = K.metric(seeds, c, arm, K.gain, rows, "a", lab, arm, "gain over device-only")
            x = k + (ai - 1.5) * w
            m, lo, hi = stat(vals)
            ax.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0, hatch=None if k == 0 else "///", edgecolor="white" if k else None)
            if hi - lo > 0:
                ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1)
            ax.text(x, m + 1, f"{m:.0f}", ha="center", fontsize=F.FS_T - 1.5)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Full memory", "Half memory"])
    ax.set_ylabel("Gain in correct responses\nover device-only")
    ax.set_ylim(0, 65)
    F.style(ax, ygrid=True)
    V.out_legend(fg, *V.arm_handles(order, kind="bar"), 0.65, 0.55)
    cap = ("Gain in correct responses over device-only on a 16-device fleet with the full accelerator memory and with half of it, where half means a 31,488 token KV pool and a 13.5 GiB host tier. "
           "Halving memory costs COVEX 18 responses and costs the baselines between minus 3 and plus 2, so COVEX keeps a lead of 36 against 22 for the best baseline. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)
