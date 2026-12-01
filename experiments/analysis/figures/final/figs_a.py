"""Part A: paper-order figures cited in the evaluation text."""
import csv
import os

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import common as K
import dlog
import fdata
import ffig as F
from ffig import COLOR, NAME, Rows, stat

ARMS4 = ["covex", "mooncake-v3", "confidence-cascade", "llf"]
REPORTS = "research/d356_reports"


def _errbar(ax, x, vals, color, w, horizontal=False, y0=0):
    m, lo, hi = stat(vals)
    if hi is not None and hi - lo > 0:
        if horizontal:
            ax.errorbar(m, x, xerr=[[m - lo], [hi - m]], color="black", lw=0.6, capsize=1.5)
        else:
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="black", lw=0.6, capsize=1.5)
    return m


def fig1_teaser(seeds, stem="Fig1_teaser"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 3.6)
    ax = fg.add_axes([0.255, 0.115, 0.72, 0.865])
    order = []
    for fam, arms in F.FAMILY.items():
        order.append(("hdr", fam))
        for a in arms:
            order.append(("arm", a))
    order = [("arm", "covex")] + order
    y, ys, labs = 0, [], []
    xmax = 0
    for kind, v in order:
        if kind == "hdr":
            y += 0.45
            ax.text(-0.012, y, v, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=F.FS_T,
                    fontweight="bold", clip_on=False)
            y += 1
            continue
        if v == "eco-llm-slo":
            ax.barh(y, 0, color="none")
            ax.text(2, y, "no result (coordinator crashed twice)", va="center", fontsize=F.FS_T - 0.5, color="#555",
                    style="italic")
            rows.add("a", v, y, None, cell=None, source="research/d356_reports/n32_main_s4.md: no scored cell",
                     note="eco-llm-slo n32 seed 4 has no result; shown as a label, not a zero")
        else:
            vals = K.metric(seeds, "n32_main", v, K.gain, rows, "a", y, v, "gain over device-only (correct responses)")
            m = _errbar(ax, y, vals, COLOR[v], 0.7, horizontal=True)
            ax.barh(y, m, color=COLOR[v], height=0.72, lw=0)
            xmax = max(xmax, m)
            ax.text(m + (2 if m >= 0 else -2), y, f"{m:+.0f}" if len(seeds) == 1 else f"{m:+.1f}", va="center",
                    ha="left" if m >= 0 else "right", fontsize=F.FS_T)
        ys.append(y)
        labs.append(NAME[v])
        y += 1
        if v == "covex":
            y += 0.0
    ax.set_yticks(ys)
    ax.set_yticklabels(labs, fontsize=F.FS_T, fontweight="normal")
    for t in ax.get_yticklabels():
        if t.get_text() == "COVEX":
            t.set_fontweight("bold")
    ax.invert_yaxis()
    ax.axvline(0, color=F.INK, lw=0.6)
    ax.set_xlim(-6, xmax * 1.12)
    ax.set_xlabel("Gain in correct responses over device-only")
    ax.tick_params(axis="y", length=0)
    F.style(ax, xgrid=True)
    ax.spines["left"].set_visible(False)
    cap = ("Gain in correct responses over device-only on a 32-device fleet, COVEX against 14 baselines grouped by family. "
           "Correct responses are counted over 954 recall and assistance queries that must be answered by their deadline, "
           "and the device-only floor is 441. COVEX gains 91 while the best baseline, Mooncake, gains 7 and every other baseline "
           "sits within a few responses of the floor because its cloud-first queue stands. "
           "ECO-LLM has no result because its coordinator crashed twice at this fleet size. Single seed.")
    if len(seeds) > 1:
        cap = cap.replace("Single seed.", f"Bars show the mean over seeds {','.join(map(str, seeds))} with min-to-max whiskers.")
    return F.save(fg, stem, cap, rows, seeds)


def _ttft_series(seed, arm):
    c = K.cell(seed, "n32", arm)
    return dlog.ttft_by_minute(c, width=60)


def s62_e2e(seeds, stem="S6_2_e2e", panel_a_only=False):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 2.5)
    a1 = fg.add_axes([0.075, 0.2, 0.40, 0.7])
    for arm in ARMS4:
        per = [_ttft_series(s, arm) for s in seeds]
        xs = [p[0] / 60 for p in per[0]]
        vals = [[per[k][i][1] for k in range(len(seeds))] for i in range(len(xs))]
        ok = [i for i, v in enumerate(vals) if all(q is not None for q in v)]
        for i in ok:
            for k, s in enumerate(seeds):
                rows.add("a", arm, xs[i], vals[i][k], cell=K.cell(s, "n32", arm), seed=s,
                         source="request.jsonl.gz t_first_token - t_submit, median per 60 s window of t_submit",
                         n_requests=per[k][i][2])
        mm = np.array([stat(vals[i])[0] for i in ok])
        a1.plot([xs[i] for i in ok], mm, color=COLOR[arm], lw=1.3, marker="o", ms=2.2, label=NAME[arm])
        if len(seeds) > 1:
            a1.fill_between([xs[i] for i in ok], [stat(vals[i])[1] for i in ok], [stat(vals[i])[2] for i in ok],
                            color=COLOR[arm], alpha=0.18, lw=0)
    a1.set_yscale("log")
    for L, ls in ((1, "--"), (3, ":")):
        a1.axhline(L, color="#444", lw=0.7, ls=ls)
        a1.text(0.25, L * 1.1, f"{L} s", fontsize=F.FS_T - 1, va="bottom", ha="left", color="#444")
    a1.set_xlim(0, 20)
    a1.set_xlabel("Time into run (min)")
    a1.set_ylabel("Median first-token time (s)")
    a1.legend(loc="upper right", ncol=1, fontsize=F.FS_T - 0.5, labelspacing=0.2)
    F.style(a1, ygrid=True)
    F.panel_label(a1, "(a)", dx=-0.17)
    if panel_a_only:
        a1.set_position([0.08, 0.2, 0.9, 0.7])
        a1.set_xlim(0, 20)
        cap = ("Median first-token time of cloud requests in each minute of a 32-device run on a log axis, with the 1 s and 3 s deadlines marked, where each point is the median over requests submitted in that minute that received a first token. "
               "Mooncake settles at about 4 s from the second minute, LLF stays near 2 s, the confidence cascade climbs to hundreds of seconds and then "
               "delivers nothing because requests submitted after minute 12 never receive a first token, and COVEX stays under 0.7 s. Single seed.")
        return F.save(fg, stem, cap, rows, seeds)
    a2 = fg.add_axes([0.60, 0.2, 0.395, 0.7])
    groups = [("Recall\ncorrect", K.recall_frac, K.dev_recall_frac), ("Assistance\ncorrect", K.assist_frac, K.dev_assist_frac),
              ("Alert\nattainment", K.alert_att, None)]
    w = 0.19
    for gi, (gl, fn, dfn) in enumerate(groups):
        for ai, arm in enumerate(ARMS4):
            vals = K.metric(seeds, "n32", arm, fn, rows, "b", gl.replace("\n", " "), arm, gl.replace("\n", " "))
            x = gi + (ai - 1.5) * w
            m = _errbar(a2, x, vals, COLOR[arm], w)
            a2.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0)
        if dfn:
            dv = K.metric(seeds, "n32", "covex", lambda s, c, f=dfn: f(s, c), rows, "b", gl.replace("\n", " "), "device-only",
                          gl.replace("\n", " ") + " device-only")
            a2.plot([gi - 2.2 * w, gi + 2.2 * w], [stat(dv)[0]] * 2, color=COLOR["device-only"], lw=1.2, ls="--")
        else:
            rows.add("b", "device-only", "Alert attainment", 0.0, cell=K.cell(seeds[0], "n32", "covex"),
                     note="device-only never delivers a cloud alert; attainment is on-time cloud alerts")
    a2.set_xticks(range(3))
    a2.set_xticklabels([g[0] for g in groups])
    a2.set_ylim(0, 1)
    a2.set_ylabel("Fraction")
    a2.legend(handles=[Line2D([0], [0], color=COLOR["device-only"], ls="--", lw=1.2)], labels=["Device only"], loc="upper right",
              fontsize=F.FS_T - 0.5)
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.2)
    cap = ("End-to-end behaviour on a 32-device fleet. Panel (a) shows the median first-token time of cloud requests in each minute "
           "on a log axis with the 1 s alert and 3 s recall deadlines marked, where each point is the median first-token time of the requests submitted in that minute that received a first token. Mooncake settles at about 4 s from the second minute, "
           "LLF near 2 s and the confidence cascade climbs to hundreds of seconds, while COVEX stays under one second. Panel (b) shows correct recall responses, correct "
           "assistance responses and alert attainment for each system, with the device-only level dashed. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def s63_fleet(seeds):
    rows = Rows("S6_3_fleet", seeds)
    fg = F.fig(F.DOUBLE, 2.3)
    a1 = fg.add_axes([0.075, 0.2, 0.40, 0.72])
    a2 = fg.add_axes([0.60, 0.2, 0.395, 0.72])
    conds_ = [("n16", 16), ("n20", 20), ("n24", 24), ("n32", 32)]
    for arm in ARMS4:
        g = [K.metric(seeds, c, arm, K.gain, rows, "a", n, arm, "gain over device-only") for c, n in conds_]
        t = [K.metric(seeds, c, arm, K.median_ttft, rows, "b", n, arm, "median first-token time s (all answered requests)")
             for c, n in conds_]
        xs = [n for _, n in conds_]
        F.band(a1, xs, g, COLOR[arm], NAME[arm])
        F.band(a2, xs, t, COLOR[arm], NAME[arm])
    a1.axhline(0, color=F.INK, lw=0.5)
    a2.set_yscale("log")
    for ax, yl, lab in ((a1, "Gain in correct responses\nover device-only", "(a)"), (a2, "Median first-token time (s)", "(b)")):
        ax.set_xticks([16, 20, 24, 32])
        ax.set_xlabel("Devices")
        ax.set_ylabel(yl)
        F.style(ax, ygrid=True)
        F.panel_label(ax, lab, dx=-0.17)
    a1.legend(loc="upper right", fontsize=F.FS_T - 0.5, labelspacing=0.2)
    a2.axhline(3, color="#444", lw=0.7, ls=":")
    a2.text(16.1, 3.3, "3 s", fontsize=F.FS_T - 1, color="#444")
    cap = ("Effect of fleet size from 16 to 32 devices. Panel (a) shows gain in correct responses over device-only and panel (b) shows "
           "the median first-token time of all answered cloud requests on a log axis. COVEX keeps a gain of 54 to 91 responses "
           "with a median first-token time under 0.6 s at every size while the three baselines fall to within 7 responses of the "
           "device-only floor by 32 devices. Mooncake and LLF settle at 2 to 4 s and the confidence cascade reaches about 100 s. The 16-device point of COVEX uses the committed fix-on cell of the teaser block. Single seed.")
    return F.save(fg, "S6_3_fleet", cap, rows, seeds)


DEADLINES = [(1.5, "L1.5"), (2.5, "L2.5"), (3, "L3"), (4, "L4"), (5, "L5")]


def s64_deadline(seeds, stem="S6_4_deadline"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.SINGLE, 2.3)
    ax = fg.add_axes([0.2, 0.2, 0.77, 0.74])
    for arm in ARMS4:
        g = [K.metric(seeds, c, arm, K.gain, rows, "a", L, arm, "gain over device-only") for L, c in DEADLINES]
        F.band(ax, [L for L, _ in DEADLINES], g, COLOR[arm], NAME[arm])
    ax.set_xlabel("Recall deadline (s)")
    ax.set_ylabel("Gain in correct responses\nover device-only")
    ax.set_xticks([L for L, _ in DEADLINES])
    ax.legend(loc="center left", bbox_to_anchor=(0.0, 0.5), fontsize=F.FS_T - 1, labelspacing=0.2)
    F.style(ax, ygrid=True)
    cap = ("Gain in correct responses over device-only on a 16-device fleet as the recall deadline is relaxed from 1.5 s to 5 s, with the assistance deadline fixed at 2 s and the alert deadline at 1 s. COVEX leads at every deadline and the lead is largest at the tightest deadline, "
           "where it is 45 responses against 18 for Mooncake. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def _outage_windows(seed, arm):
    c = K.cell(seed, "outage", arm)
    u = dlog.units_timed(c, False)
    return dlog.windows([(t, ok) for _, _, t, ok, _ in u if t is not None], 30)


def s65_outage(seeds, stem="S6_5_outage"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 2.4)
    a1 = fg.add_axes([0.075, 0.21, 0.58, 0.7])
    a2 = fg.add_axes([0.77, 0.21, 0.22, 0.7])
    xs = np.arange(40) * 30 + 15
    a1.axvspan(622, 922, color="#E8E8E8", lw=0, zorder=0)
    a1.text(772, 0.97, "outage", transform=a1.get_xaxis_transform(), ha="center", va="top", fontsize=F.FS_T - 0.5, color="#555")
    stats = {}
    for arm in ARMS4:
        per = [_outage_windows(s, arm) for s in seeds]
        for k, s in enumerate(seeds):
            for i in range(40):
                rows.add("a", arm, int(xs[i]), per[k][i], cell=K.cell(s, "outage", arm), seed=s,
                         source="outcomes.jsonl t_opportunity binned in 30 s; correct-by-deadline unit definition of canon.collect_units")
        m = np.mean(per, axis=0)
        a1.plot(xs, m, color=COLOR[arm], lw=1.2, marker="o", ms=1.8, label=NAME[arm])
        if len(seeds) > 1:
            a1.fill_between(xs, np.min(per, 0), np.max(per, 0), color=COLOR[arm], alpha=0.18, lw=0)
        stats[arm] = dict(before=float(np.mean(m[(xs > 120) & (xs < 600)])), during=float(np.mean(m[(xs > 640) & (xs < 910)])),
                          after=float(np.mean(m[(xs > 940) & (xs < 1180)])))
    a1.set_xlim(0, 1200)
    a1.set_ylim(bottom=0)
    a1.set_xlabel("Time into run (s)")
    a1.set_ylabel("Correct responses on time\nper 30 s window")
    a1.legend(loc="upper left", ncol=2, fontsize=F.FS_T - 0.5, columnspacing=0.8, labelspacing=0.2)
    F.style(a1, ygrid=True)
    F.panel_label(a1, "(a)", dx=-0.1)
    for i, arm in enumerate(ARMS4):
        vals = K.metric(seeds, "outage", arm, K.gain, rows, "b", NAME[arm], arm, "gain over device-only")
        m = _errbar(a2, i, vals, COLOR[arm], 0.7)
        a2.bar(i, m, color=COLOR[arm], width=0.75, lw=0)
        a2.text(i, m + 1, f"{m:+.0f}" if len(seeds) == 1 else f"{m:+.1f}", ha="center", fontsize=F.FS_T - 0.5)
    a2.set_xticks(range(4))
    a2.set_xticklabels(["COVEX", "Moon-\ncake", "Conf.\ncasc.", "LLF"], fontsize=F.FS_T - 1)
    a2.set_ylabel("Gain over device-only")
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.45)
    f = lambda a, k: stats[a][k]
    lines = [f"During the outage (640 to 910 s) the four systems average {min(f(a,'during') for a in ARMS4):.1f} to {max(f(a,'during') for a in ARMS4):.1f} correct responses per 30 s window, so the windows do not separate them.",
             f"Before the outage COVEX averages {f('covex','before'):.1f} per window against {min(f(a,'before') for a in ARMS4 if a!='covex'):.1f} to {max(f(a,'before') for a in ARMS4 if a!='covex'):.1f} for the baselines, and after it COVEX averages {f('covex','after'):.1f} against {min(f(a,'after') for a in ARMS4 if a!='covex'):.1f} to {max(f(a,'after') for a in ARMS4 if a!='covex'):.1f}.",
             "Window counts range from 2 to 13 in a single run, so the per-window lines overlap and the whole-run gain in panel (b) carries the comparison."]
    note = lines
    cap = ("Link outage on a 20-device fleet of 14 recall, 4 alert and 2 assistance devices, in which the 14 recall devices lose their "
           "link from 622 s to 922 s. Panel (a) shows correct responses delivered by the deadline in each 30 s window with the "
           "outage shaded. Panel (b) shows gain in correct responses over device-only for the whole run. "
           + " ".join(lines) + " Single seed.")
    return F.save(fg, stem, cap, rows, seeds, notes=note), stats


def s66_ablation(seeds, stem="S6_6_ablation"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.SINGLE, 2.45)
    ax = fg.add_axes([0.42, 0.27, 0.55, 0.7])
    items = [("cand-tl full (B3 cell)", "COVEX"), ("-admission", "Without predictive\nadmission"),
             ("-planner and tl", "Without the\nevidence planner"), ("-qp (no question-first uplink)", "Without the\nquery-first uplink")]
    aa = None
    for k, (lab, nm) in enumerate(items):
        vals = []
        for s in seeds:
            c = K.cond(s)["loo"][lab]
            sc = fdata.score(c)
            vals.append(sc["gain"])
            rows.add("a", nm.replace("\n", " "), k, sc["gain"], cell=c, seed=s, metric="gain over device-only")
        m = _errbar(ax, k, vals, COLOR["covex"], 0.6, horizontal=True)
        ax.barh(k, m, color=COLOR["covex"] if k == 0 else "#7FA7E8", height=0.65, lw=0)
        ax.text(m + 4, k, f"{m:+.0f}" if len(seeds) == 1 else f"{m:+.1f}", va="center", fontsize=F.FS_T)
    aav = []
    for s in seeds:
        c = K.cond(s)["loo"]["cand-tl A/A repeat"]
        aav.append(fdata.score(c)["gain"])
        rows.add("a", "COVEX repeat (A/A)", "aa", aav[-1], cell=c, seed=s, metric="gain over device-only")
    ax.axvline(stat(aav)[0], color="#444", lw=0.8, ls="--")
    ax.set_ylim(3.6, -1.0)
    ax.text(stat(aav)[0], -0.62, "repeat run", fontsize=F.FS_T - 1, ha="center", va="bottom", color="#444")
    ax.set_yticks(range(4))
    ax.set_yticklabels([n for _, n in items], fontsize=F.FS_T - 0.5)
    ax.set_xlim(0, 125)
    ax.set_xlabel("Gain in correct responses\nover device-only")
    ax.tick_params(axis="y", length=0)
    F.style(ax, xgrid=True)
    cap = ("Leave-one-out ablation on a 32-device fleet. Each bar is the gain in correct responses over device-only after removing one "
           "component of COVEX, and the dashed line marks a repeat run of full COVEX, which differs from the first run by two "
           "responses. Removing the query-first uplink gives 95, within a few responses of the two runs of full COVEX. Removing predictive admission "
           "or the evidence planner raises the gain on this seed, "
           "so at this load neither component is needed to avoid collapse. The refresh guard and its latch fix go with the evidence planner. Single seed.")
    return F.save(fg, stem, cap, rows, seeds, notes=["The refresh guard and its latch fix go with the evidence planner, because the guard is reached only through the planner."])


def s67_live(seeds=None, stem="S6_7_live"):
    path = f"{REPORTS}/live_latency_sweep.csv"
    txt = fdata.git("show", f"{fdata.sha()}:{path}").stdout
    data = list(csv.DictReader(txt.splitlines()))
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(F.DOUBLE, 2.3)
    a1 = fg.add_axes([0.46, 0.2, 0.235, 0.72])
    a2 = fg.add_axes([0.765, 0.2, 0.225, 0.72])
    xs = [20.0, 44.8, 250.0]
    pos = {20.0: 0, 44.8: 1, 250.0: 2}
    for ax, field, yl, lab in ((a1, "pooled_gain", "Gain in correct responses\nover device-only", "(b)"),
                               (a2, "alert_attain", "Alert attainment", "(c)")):
        for arm, key in (("covex", "COVEX"), ("mooncake-v3", "mooncake-v3")):
            col = COLOR[arm]
            live, twin = {}, {}
            for r in data:
                if r["arm"] != ("COVEX" if arm == "covex" else "mooncake-v3"):
                    continue
                x = float(r["level_ms"])
                v = float(r[field])
                (live if r["kind"] == "live" else twin)[x] = v
                rows.add(lab, f"{NAME[arm]} {r['kind']}", x, v, cell=r["cell"], source=f"{path} column {field} at {fdata.sha()[:8]}")
            xp = [pos[x] for x in xs]
            lo = [min(live[x], twin[x]) for x in xs]
            hi = [max(live[x], twin[x]) for x in xs]
            ax.fill_between(xp, lo, hi, color=col, alpha=0.15, lw=0)
            for x in xs:
                ax.plot([pos[x]] * 2, [live[x], twin[x]], color=col, lw=0.8)
            ax.plot(xp, [live[x] for x in xs], color=col, marker="o", ms=4, lw=0, label=f"{NAME[arm]} live")
            ax.plot(xp, [twin[x] for x in xs], color=col, marker="o", ms=4, lw=0, mfc="white", label=f"{NAME[arm]} emulated")
        ax.set_xticks(range(3))
        ax.set_xticklabels(["20", "44.8", "250"])
        ax.set_xlim(-0.4, 2.4)
        ax.set_xlabel("Round-trip time (ms)")
        ax.set_ylabel(yl)
        F.style(ax, ygrid=True)
        F.panel_label(ax, lab, dx=-0.3)
    a2.set_ylim(0, 1)
    a1.set_ylim(0, 70)
    hs = [Line2D([0], [0], marker="o", color=COLOR["covex"], lw=0, ms=4), Line2D([0], [0], marker="o", color=COLOR["mooncake-v3"], lw=0, ms=4),
          Line2D([0], [0], marker="o", color="#555", lw=0, ms=4), Line2D([0], [0], marker="o", color="#555", mfc="white", lw=0, ms=4)]
    a1.legend(hs, ["COVEX", "Mooncake", "Live", "Emulated"], loc="lower left", fontsize=F.FS_T - 1, ncol=2,
              columnspacing=0.6, labelspacing=0.2, bbox_to_anchor=(0.0, 0.12))
    cap = ("Live testbed against the emulated network at three round-trip times on a 16-device fleet. Panel (a) shows the testbed. "
           "Filled markers are live runs and hollow markers are emulated runs of the same cell, joined by a line with a shaded band "
           "for each system. Panel (b) shows gain in correct responses over device-only and panel (c) shows alert attainment. "
           "COVEX gains 55 to 60 responses at every round-trip time in both live and emulated runs against 22 to 30 for Mooncake. "
           "COVEX alert attainment stays between 0.67 and 0.74 while that of Mooncake varies between 0.48 and 0.69 with no consistent difference between live and emulated runs. Single seed.")
    if stem == "F17_real_deployment":
        cap += " This figure shows the live sweep only and does not include the live latency breakdown."
    return F.save(fg, stem, cap, rows, [4])


def a1_half_memory(seeds, stem="A1_half_memory"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.SINGLE, 2.3)
    ax = fg.add_axes([0.2, 0.2, 0.77, 0.74])
    w = 0.19
    for ai, arm in enumerate(ARMS4):
        for k, (c, lab) in enumerate((("n16", "1x"), ("half", "0.5x"))):
            vals = K.metric(seeds, c, arm, K.gain, rows, "a", lab, arm, "gain over device-only")
            x = k + (ai - 1.5) * w
            m = _errbar(ax, x, vals, COLOR[arm], w)
            ax.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0, hatch=None if k == 0 else "///", edgecolor="white" if k else None)
            ax.text(x, m + 1, f"{m:.0f}", ha="center", fontsize=F.FS_T - 1.5)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Full memory", "Half memory"])
    ax.set_ylabel("Gain in correct responses\nover device-only")
    ax.set_ylim(0, 65)
    ax.legend(handles=[Patch(color=COLOR[a], label=NAME[a]) for a in ARMS4], loc="upper right", fontsize=F.FS_T - 0.5,
              labelspacing=0.2, ncol=2, columnspacing=0.8)
    F.style(ax, ygrid=True)
    cap = ("Gain in correct responses over device-only on a 16-device fleet with the full accelerator memory and with half of it, "
           "where half means a 31,488 token KV pool and a 13.5 GiB host tier. Halving memory costs COVEX 18 responses and costs "
           "the baselines between minus 3 and plus 2, so COVEX keeps a lead of 36 against 22 for the best baseline. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)
