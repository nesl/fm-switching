"""Part B: every existing figure stem regenerated on the D356 seed data."""
import csv
import json

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import common as K
import dlog
import fdata
import ffig as F
import figs_a as A
from ffig import COLOR, NAME, Rows, stat

ARMS4 = A.ARMS4
RUN_S = 1200.0
LABELS15 = ["covex"] + [a for fam in F.FAMILY.values() for a in fam]


def offered_tokens_per_s(cell):
    rs = dlog.requests(cell)
    return sum(max(0, (r["prompt"] or 0) - (r["cached"] or 0)) for r in rs if r["prompt"] is not None) / RUN_S


def gpu_s(cell):
    co = json.load(open(fdata.cell_dir(cell) + "/coordinator_result.json")) if fdata.fetch(cell, ("coordinator_result.json",)) else {}
    return co.get("budget_spent_gpu_s")


def _hbars(ax, arms, valfn, seeds, rows, panel, cname="n32_main", xlabel=None, fmt="{:.0f}"):
    ys = list(range(len(arms)))
    for y, a in zip(ys, arms):
        if a == "eco-llm-slo":
            ax.text(0.02, y, "no result", transform=ax.get_yaxis_transform(), va="center", fontsize=F.FS_T - 1, style="italic", color="#555")
            rows.add(panel, a, y, None, note="no scored cell (coordinator crashed twice)")
            continue
        vals = K.metric(seeds, cname, a, valfn, rows, panel, y, a)
        m, lo, hi = stat(vals)
        ax.barh(y, m, color=COLOR[a], height=0.7, lw=0)
        if hi - lo > 0:
            ax.errorbar(m, y, xerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1.2)
    ax.set_yticks(ys)
    ax.set_yticklabels([NAME[a] for a in arms], fontsize=F.FS_T - 1)
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0)
    if xlabel:
        ax.set_xlabel(xlabel)
    F.style(ax, xgrid=True)


def e1_headline(seeds, stem="E1_headline_by_workload"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 3.3)
    spec = [("Pooled gain\nover device-only", K.gain), ("Recall\ncorrect", K.recall_frac),
            ("Assistance\ncorrect", K.assist_frac), ("Alert\nattainment", K.alert_att)]
    w = [0.22, 0.15, 0.15, 0.15]
    x0 = 0.245
    for i, (t, fn) in enumerate(spec):
        ax = fg.add_axes([x0, 0.17, w[i] * 0.84, 0.8])
        _hbars(ax, LABELS15, fn, seeds, rows, t.replace("\n", " "), xlabel=t)
        if i > 0:
            ax.set_yticklabels([])
        if i == 0:
            ax.axvline(0, color=F.INK, lw=0.5)
        else:
            ax.set_xlim(0, 1)
        x0 += w[i] + 0.012
    cap = ("Headline results on a 32-device fleet for COVEX and 14 baselines. The panels show the pooled gain in correct responses over "
           "device-only, the fraction of recall queries answered correctly by their deadline, the fraction of assistance queries "
           "answered correctly by their deadline, and alert attainment. COVEX is the only system that gains on recall, assistance and "
           "alerts together, and all baselines sit at the device-only level because their cloud queues stand. "
           "ECO-LLM has no result because its coordinator crashed twice. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def e2_ladder(seeds, stem="E2_ablation_ladder"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 2.5)
    a1 = fg.add_axes([0.075, 0.2, 0.60, 0.7])
    a2 = fg.add_axes([0.80, 0.2, 0.19, 0.7])
    labs = [("noplan", "No planner"), ("rung3", "Rung 3"), ("p0b", "Rung 3 with\nbelief and booking"), ("cand-tl (COVEX)", "COVEX")]
    cols = ["#BBBBBB", "#999999", "#7FA7E8", COLOR["covex"]]
    groups = [("abl16", "16 devices"), ("abl20", "20 devices\n14 recall, 4 alert,\n2 assistance"), ("ablhalf", "16 devices,\nhalf memory")]
    w = 0.2
    for gi, (c, gl) in enumerate(groups):
        for li, (lab, nm) in enumerate(labs):
            vals = []
            for s in seeds:
                cn = K.cond(s)[c][lab]
                sc = fdata.score(cn)
                vals.append(sc["gain"])
                rows.add("a", nm.replace("\n", " "), gl.replace("\n", " "), sc["gain"], cell=cn, seed=s)
            x = gi + (li - 1.5) * w
            m, lo, hi = stat(vals)
            a1.bar(x, m, width=w * 0.9, color=cols[li], lw=0)
            if hi - lo > 0:
                a1.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1.2)
            a1.text(x, m + 1, f"{m:.0f}", ha="center", fontsize=F.FS_T - 2)
    a1.set_xticks(range(3))
    a1.set_xticklabels([g[1] for g in groups], fontsize=F.FS_T - 1)
    a1.set_ylabel("Gain in correct responses\nover device-only")
    a1.legend(handles=[Patch(color=cols[i], label=labs[i][1].replace("\n", " ")) for i in range(4)], loc="upper right", ncol=2,
              fontsize=F.FS_T - 1.5, columnspacing=0.8, labelspacing=0.2)
    a1.set_ylim(0, 80)
    F.style(a1, ygrid=True)
    F.panel_label(a1, "(a)", dx=-0.1)
    items = [("cand-tl full (B3 cell)", "COVEX"), ("-admission", "No admission"), ("-planner and tl", "No evidence planner"), ("-qp (no question-first uplink)", "No query-first")]
    for k, (lab, nm) in enumerate(items):
        vals = []
        for s in seeds:
            cn = K.cond(s)["loo"][lab]
            sc = fdata.score(cn)
            vals.append(sc["gain"])
            rows.add("b", nm, "32 devices", sc["gain"], cell=cn, seed=s)
        m = stat(vals)[0]
        a2.bar(k, m, color=COLOR["covex"] if k == 0 else "#7FA7E8", width=0.7, lw=0)
        a2.text(k, m + 1, f"{m:.0f}", ha="center", fontsize=F.FS_T - 2)
    a2.set_xticks(range(4))
    a2.set_xticklabels(["COVEX", "No\nadm.", "No evid.\nplanner", "No\nuplink"], fontsize=F.FS_T - 2)
    a2.set_title("32 devices", fontsize=F.FS_T)
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.3)
    cap = ("Ablation ladder. Panel (a) adds one COVEX component at a time to the rung 3 policy on a 16-device fleet, on a 20-device fleet and "
           "on a 16-device fleet with half the memory. The ladder is cumulative and the full COVEX bar also carries the query-first uplink "
           "that the lower rungs lack. Differences between rungs are small against the spread between repeat runs of the same configuration. "
           "Panel (b) removes one component from full COVEX on a 32-device fleet, where removing the evidence planner also removes the refresh guard and its latch fix. Single seed.")
    return F.save(fg, stem, cap, rows, seeds, notes=["The refresh guard and its latch fix go with the evidence planner, because the guard is reached only through the planner."])


def e3_timeline(seeds, stem="E3_mechanism_over_time"):
    seed = seeds[0]
    cell = K.cell(seed, "n32", "covex")
    rows = Rows(stem, [seed])
    fg = F.fig(F.DOUBLE, 4.3)
    W = 30
    xs = np.arange(40) * W + W / 2
    dec = fdata.jl(cell, "decision.jsonl.gz")
    res = fdata.jl(cell, "residency.jsonl", ) if False else fdata.jl(cell, "residency.jsonl")
    axs = [fg.add_axes([0.105, 0.77 - i * 0.235, 0.8, 0.18]) for i in range(4)]
    tiers = {"gpu": np.zeros(40), "host": np.zeros(40), "cold": np.zeros(40)}
    cnt = np.zeros(40)
    for r in res:
        i = min(int(r["t"] // W), 39)
        cnt[i] += 1
        for k in tiers:
            tiers[k][i] += r["believed_dist"].get(k, 0)
    for k in tiers:
        tiers[k] = np.divide(tiers[k], np.maximum(cnt, 1))
    a = axs[0]
    bot = np.zeros(40)
    for k, c in (("gpu", "#2a6fdb"), ("host", "#9DB4CE"), ("cold", "#D9D9D9")):
        a.bar(xs, tiers[k], width=W, bottom=bot, color=c, lw=0, label={"gpu": "GPU-resident", "host": "Host", "cold": "Cold"}[k])
        bot += tiers[k]
        for i in range(40):
            rows.add("a", k, float(xs[i]), float(tiers[k][i]), cell=cell, source="residency.jsonl believed_dist averaged over beliefs in the window", seed=seed)
    a.set_ylabel("Residency belief")
    a.legend(ncol=3, loc="upper right", fontsize=F.FS_T - 1, bbox_to_anchor=(1.0, 1.28))
    kinds = {"release_recall": ("Admit", "#009E73"), "defer": ("Defer", "#E8A200"), "decline": ("Reject", "#CC3311")}
    a = axs[1]
    bot = np.zeros(40)
    for k, (nm, c) in kinds.items():
        v = dlog.windows([(r["t"], 1) for r in dec if r["kind"] == k], W)
        a.bar(xs, v, width=W, bottom=bot, color=c, lw=0, label=nm)
        bot += np.array(v)
        for i in range(40):
            rows.add("b", nm, float(xs[i]), v[i], cell=cell, source="decision.jsonl.gz kind in release_recall, defer, decline", seed=seed)
    a.set_ylabel("Recall decisions\nper 30 s")
    a.legend(ncol=3, loc="upper right", fontsize=F.FS_T - 1)
    a = axs[2]
    warm = dlog.windows([(r["t"], 1) for r in dec if r["kind"] == "touch"], W)
    mat = dlog.windows([(r["t"], 1) for r in dec if r["kind"] == "release_piece"], W)
    a.plot(xs, warm, color="#2a6fdb", lw=1.1, label="Keep-warm touches")
    a2 = a.twinx()
    a2.plot(xs, mat, color="#E8A200", lw=1.1, label="Rebuilds (pieces)")
    a2.spines["right"].set_visible(True)
    a.set_ylabel("Touches per 30 s")
    a2.set_ylabel("Rebuilds per 30 s")
    a.legend(handles=[Line2D([0], [0], color="#2a6fdb"), Line2D([0], [0], color="#E8A200")], labels=["Keep-warm touches", "Rebuilds"],
             loc="upper right", fontsize=F.FS_T - 1, ncol=2)
    for i in range(40):
        rows.add("c", "touches", float(xs[i]), warm[i], cell=cell, source="decision.jsonl.gz kind touch", seed=seed)
        rows.add("c", "rebuild pieces", float(xs[i]), mat[i], cell=cell, source="decision.jsonl.gz kind release_piece", seed=seed)
    a = axs[3]
    ts = dlog.ttft_by_minute(cell, width=W)
    a.plot([t[0] for t in ts], [t[1] if t[1] is not None else np.nan for t in ts], color=COLOR["covex"], lw=1.2)
    for L in (1, 3):
        a.axhline(L, color="#444", lw=0.6, ls="--" if L == 1 else ":")
    a.set_yscale("log")
    from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
    a.yaxis.set_major_locator(FixedLocator([0.3, 1, 3]))
    a.yaxis.set_major_formatter(FixedFormatter(["0.3", "1", "3"]))
    a.yaxis.set_minor_locator(NullLocator())
    a.set_ylabel("Median first-token\ntime (s)")
    a.set_xlabel("Time into run (s)")
    for t in ts:
        rows.add("d", "first-token median", t[0], t[1], cell=cell, source="request.jsonl.gz", seed=seed, n=t[2])
    if stem == "F6_timeline":
        _, late = _alert_late(cell, W)
        b = a.twinx()
        b.plot(xs, late, color="#CC3311", lw=0.9, ls="--")
        b.spines["right"].set_visible(True)
        b.set_ylabel("Late alerts per 30 s", color="#CC3311")
        for i in range(40):
            rows.add("d", "late alerts", float(xs[i]), late[i], cell=cell, seed=seed, source="outcomes.jsonl monitor opportunities with within_L false")
    for a in axs:
        a.set_xlim(0, 1200)
        F.style(a, ygrid=True)
    for a in axs[:3]:
        a.set_xticklabels([])
    cap = ("Mechanism over one 32-device COVEX run in 30 s windows. From top to bottom the panels show where COVEX believes session state "
           "lives, how many recall queries it admits, defers or rejects, how many keep-warm touches and rebuilds it issues, and the median "
           "first-token time with the 1 s and 3 s deadlines marked. Admission rejects and defers a small share of recalls while "
           "the median first-token time stays near or below one second. Single seed.")
    if stem == "F6_timeline":
        cap += " The dashed line in the last panel counts alerts delivered late."
    return F.save(fg, stem, cap, rows, [seed])


def _alert_late(cell, W=30):
    o = dlog.outcomes(cell)
    mon = [x for x in o if x["kind"] == "monitor"]
    late = dlog.windows([(x["t"], 1) for x in mon if not x["within"]], W)
    ontime = dlog.windows([(x["t"], 1) for x in mon if x["within"]], W)
    return ontime, late


def f6_timeline(seeds):
    p = e3_timeline(seeds, stem="F6_timeline")
    return p


def e4_capacity(seeds, stem="E4_capacity_knee"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.SINGLE, 2.5)
    ax = fg.add_axes([0.2, 0.2, 0.77, 0.74])
    pts = []
    for s in seeds:
        for cn in ("n16", "n20", "n24", "n32_main"):
            for a, c in K.cond(s)[cn].items():
                try:
                    sc = fdata.score(c)
                except Exception:
                    continue
                x = offered_tokens_per_s(c)
                y = dlog.median([r["ttft"] for r in dlog.requests(c) if r["ttft"] is not None])
                pts.append((a, x, y, c))
                rows.add("a", a, x, y, cell=c, seed=s, source="request.jsonl.gz: x = sum(prompt - cached tokens)/1200 s, y = median t_first_token - t_submit")
    for a in sorted({p[0] for p in pts}):
        P = [p for p in pts if p[0] == a]
        ax.scatter([p[1] for p in P], [p[2] for p in P], s=14, color=COLOR.get(a, "#888"), label=NAME.get(a, a), lw=0)
    ax.set_xscale("log")
    ax.set_yscale("log")
    for L in (1, 3):
        ax.axhline(L, color="#444", lw=0.6, ls="--" if L == 1 else ":")
    ax.set_xlabel("Offered uncached prefill tokens per second")
    ax.set_ylabel("Median first-token time (s)")
    ax.legend(fontsize=F.FS_T - 2.5, ncol=2, loc="upper left", labelspacing=0.15, columnspacing=0.6, handletextpad=0.1)
    F.style(ax, ygrid=True)
    cap = ("Median first-token time against the uncached prefill work each system offers to the server, over every fleet-size cell of "
           "the evaluation (16, 20, 24 and 32 devices). The 1 s and 3 s deadlines are dashed. Systems that offer more uncached work "
           "than the server can prefill enter a standing queue and their first-token time rises by orders of magnitude, while COVEX "
           "offers less uncached work because it reuses cached state and filters what it sends. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def e7_per_device(seeds, stem="E7_per_device_attainment"):
    seed = seeds[0]
    rows = Rows(stem, [seed])
    fg = F.fig(F.DOUBLE, 2.5)
    ax = fg.add_axes([0.09, 0.3, 0.9, 0.6])
    devs = None
    w = 0.2
    series = {}
    for arm in ARMS4:
        c = K.cell(seed, "n32", arm)
        o = dlog.outcomes(c)
        opp = {r["opp"]: r for r in dlog.opp_table(c)}
        per = {}
        for x in o:
            if x["kind"] == "monitor":
                d = per.setdefault(x["dev"], [0, 0])
                d[1] += 1
                d[0] += 1 if x["within"] else 0
            else:
                r = opp.get(x["opp"])
                if r is None:
                    continue
                d = per.setdefault(x["dev"], [0, 0])
                d[1] += 1
                d[0] += 1 if r["source"] == "cloud" else 0
        series[arm] = {k: v[0] / v[1] for k, v in per.items() if v[1]}
        for k, v in per.items():
            rows.add("a", arm, k, v[0] / v[1], cell=c, seed=seed, source="outcomes.jsonl + cell.json score rows: share of the device's queries answered on time by the cloud", n=v[1])
    devs = sorted(series["covex"], key=lambda d: ({"robo": 0, "asst": 1, "dash": 2}[d[:4]], d))
    for ai, arm in enumerate(ARMS4):
        ax.bar(np.arange(len(devs)) + (ai - 1.5) * w, [series[arm].get(d, 0) for d in devs], width=w * 0.92, color=COLOR[arm], lw=0, label=NAME[arm])
    ax.set_xticks(range(len(devs)))
    ax.set_xticklabels([d[4:] for d in devs], fontsize=F.FS_T - 3, rotation=90)
    ax.set_xlabel("Device index within type (recall, then assistance, then alert)")
    ax.set_ylabel("Share on time\nfrom the cloud")
    ax.legend(ncol=4, loc="upper right", fontsize=F.FS_T - 1, bbox_to_anchor=(1, 1.15))
    ax.set_ylim(0, 1)
    nr = sum(d.startswith("robo") for d in devs)
    na = sum(d.startswith("asst") for d in devs)
    for lab, x in (("Recall", nr / 2), ("Assistance", nr + na / 2), ("Alert", nr + na + (len(devs) - nr - na) / 2)):
        ax.text(x - 0.5, -0.33, lab, ha="center", fontsize=F.FS_T, transform=ax.get_xaxis_transform())
    F.style(ax, ygrid=True)
    def rng(arm, pre):
        v = [series[arm][d] for d in devs if d.startswith(pre)]
        return min(v), max(v)
    rc, ac, dc = rng("covex", "robo"), rng("covex", "asst"), rng("covex", "dash")
    bb = {p: max(max(series[a][d] for d in devs if d.startswith(p)) for a in ARMS4[1:]) for p in ("robo", "asst", "dash")}
    cap = ("Share of each device's queries that received an on-time cloud response on a 32-device fleet, grouped by query type. "
           f"COVEX serves {rc[0]:.2f} to {rc[1]:.2f} of the queries of each recall device, {ac[0]:.2f} to {ac[1]:.2f} for assistance devices and {dc[0]:.2f} to {dc[1]:.2f} for alert devices. "
           f"No baseline device exceeds {bb['robo']:.2f} for recall, {bb['asst']:.2f} for assistance or {bb['dash']:.2f} for alerts. Single seed.")
    return F.save(fg, stem, cap, rows, [seed])


def e8_decision(seeds, stem="E8_decision_latency", fleet=False):
    txt = fdata.git("show", f"{fdata.sha()}:{A.REPORTS}/a3_overhead.csv").stdout
    data = list(csv.DictReader(txt.splitlines()))
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(F.SINGLE if not fleet else F.DOUBLE, 2.3)
    ax = fg.add_axes([0.2, 0.2, 0.77, 0.74]) if not fleet else fg.add_axes([0.1, 0.2, 0.3, 0.74])
    axes = [ax]
    if fleet:
        axes.append(fg.add_axes([0.55, 0.2, 0.43, 0.74]))
    for arm, pre in (("covex", "cov"), ("mooncake-v3", "mc")):
        d = sorted([r for r in data if r["cell"].startswith(pre)], key=lambda r: int(r["n"]))
        n = [int(r["n"]) for r in d]
        p50 = [float(r["dec_wall_p50"]) for r in d]
        p99 = [float(r["dec_wall_p99"]) for r in d]
        for r in d:
            rows.add("a", NAME[arm] + " p50", int(r["n"]), float(r["dec_wall_p50"]), cell=r["cell"], source=f"{A.REPORTS}/a3_overhead.csv dec_wall_p50")
            rows.add("a", NAME[arm] + " p99", int(r["n"]), float(r["dec_wall_p99"]), cell=r["cell"], source=f"{A.REPORTS}/a3_overhead.csv dec_wall_p99")
            rows.add("b", NAME[arm], int(r["n"]), float(r["cpu_pct_wall"]), cell=r["cell"], source=f"{A.REPORTS}/a3_overhead.csv cpu_pct_wall")
        ax.plot(n, p50, color=COLOR[arm], marker="o", ms=3, label=f"{NAME[arm]} median")
        ax.plot(n, p99, color=COLOR[arm], marker="o", ms=3, mfc="white", ls="--", label=f"{NAME[arm]} p99")
        if fleet:
            axes[1].plot(n, [float(r["cpu_pct_wall"]) for r in d], color=COLOR[arm], marker="o", ms=3, label=NAME[arm])
    ax.set_xticks([16, 20, 24, 32])
    ax.set_xlabel("Devices")
    ax.set_ylabel("Decision time per 0.1 s epoch (ms)")
    ax.set_ylim(0, 9)
    ax.legend(fontsize=F.FS_T - 1, loc="upper left", labelspacing=0.2)
    F.style(ax, ygrid=True)
    if fleet:
        axes[1].set_xticks([16, 20, 24, 32])
        axes[1].set_xlabel("Devices")
        axes[1].set_ylabel("Coordinator CPU\n(percent of wall time)")
        axes[1].set_ylim(0, 50)
        F.style(axes[1], ygrid=True)
        F.panel_label(ax, "(a)", dx=-0.3)
        F.panel_label(axes[1], "(b)", dx=-0.2)
    cap = ("Cost of the scheduling decision as the fleet grows from 16 to 32 devices. Solid lines show the median and dashed lines the 99th "
           "percentile of the wall time of one decision epoch. COVEX decides in 3 to 5 ms at the median and under 8 ms at the 99th "
           "percentile at every size, about 1.5 times the cost of Mooncake, and the cost grows slowly with fleet size. Single seed.")
    if fleet:
        cap += " The right panel shows the whole coordinator process as a share of wall time."
    return F.save(fg, stem, cap, rows, [4])


def f2_ontime_correct(seeds, stem="F2_ontime_vs_correct"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.SINGLE, 2.6)
    ax = fg.add_axes([0.2, 0.2, 0.77, 0.74])
    for a in LABELS15:
        if a == "eco-llm-slo":
            continue
        xs, ys = [], []
        for s in seeds:
            c = K.cell(s, "n32_main", a)
            sc = fdata.score(c)
            ot = [r for r in dlog.opp_table(c)]
            on = sum(1 for r in ot if r["source"] == "cloud") / len(ot)
            cor = sc["pooled"] / sc["core"]["pooled_n"]
            xs.append(on)
            ys.append(cor)
            rows.add("a", a, on, cor, cell=c, seed=s, source="cell.json score rows: x share of recall and assistance queries with an on-time cloud response, y pooled correct share")
        ax.scatter(np.mean(xs), np.mean(ys), s=22 if a != "covex" else 40, color=COLOR[a], lw=0, zorder=3)
        if a in ("covex", "mooncake-v3", "confidence-cascade", "llf"):
            ax.annotate(NAME[a], (np.mean(xs), np.mean(ys)), xytext=(4, 3), textcoords="offset points", fontsize=F.FS_T - 1)
    fl = fdata.score(K.cell(seeds[0], "n32_main", "covex"))
    ax.axhline(fl["floor"] / fl["core"]["pooled_n"], color=COLOR["device-only"], ls="--", lw=0.9)
    ax.text(0.99, fl["floor"] / fl["core"]["pooled_n"] - 0.012, "device only", color=COLOR["device-only"], ha="right", va="top",
            fontsize=F.FS_T - 1, transform=ax.get_yaxis_transform())
    ax.set_xlabel("Queries with an on-time cloud response")
    ax.set_ylabel("Queries answered correctly\nby their deadline")
    F.style(ax, ygrid=True, xgrid=True)
    cap = ("Share of recall and assistance queries that received an on-time cloud response against the share answered correctly by their "
           "deadline, for COVEX and 13 baselines on a 32-device fleet. Systems that get few responses back on time stay at the device-only "
           "level because late cloud responses are replaced by the device answer. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def f3_cdf(seeds, stem="F3_latency_cdf"):
    seed = seeds[0]
    rows = Rows(stem, [seed])
    fg = F.fig(F.DOUBLE, 2.3)
    types = [("recall", "Recall", [3.0]), ("assistance", "Assistance", [2.0]), ("alert", "Alert", [1.0])]
    for i, (t, nm, dls) in enumerate(types):
        ax = fg.add_axes([0.07 + i * 0.325, 0.2, 0.27, 0.7])
        for arm in ARMS4:
            c = K.cell(seed, "n32", arm)
            oc = [o for o in dlog.outcomes(c) if dlog.qtype(o["dev"]) == t]
            lat = sorted((o["delivered"] - o["t"]) if (o["delivered"] is not None and o["has_cloud"]) else np.inf for o in oc)
            lat = np.array(lat)
            xs = np.logspace(-1, 3, 400)
            cdf = [(lat <= x).mean() for x in xs]
            ax.plot(xs, cdf, color=COLOR[arm], lw=1.2, label=NAME[arm])
            for x, y in zip(xs[::10], cdf[::10]):
                rows.add(nm, arm, float(x), float(y), cell=c, seed=seed, source="outcomes.jsonl t_delivered - t_opportunity; no cloud response counts as infinite")
        for L in dls:
            ax.axvline(L, color="#444", ls="--", lw=0.7)
        ax.set_xscale("log")
        ax.set_xlim(0.1, 1000)
        ax.set_ylim(0, 1.0)
        ax.set_xlabel("Cloud response time (s)")
        if i == 0:
            ax.set_ylabel("Fraction of queries")
            ax.legend(fontsize=F.FS_T - 1.5, loc="center left", bbox_to_anchor=(0.0, 0.62), labelspacing=0.2)
        ax.set_title(nm, fontsize=F.FS_A)
        F.style(ax, ygrid=True)
    cap = ("Distribution of cloud response time, measured from the moment a query arises until the cloud answer is delivered, on a 32-device "
           "fleet for recall, assistance and alert queries. Queries that never receive a cloud answer count as infinite. The dashed line "
           "marks the deadline of each query type. At the deadline COVEX has delivered more of every query type than any baseline. Single seed.")
    return F.save(fg, stem, cap, rows, [seed])


def f7_planner(seeds, stem="F7_planner_decisions"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.SINGLE, 2.6)
    ax = fg.add_axes([0.2, 0.22, 0.77, 0.72])
    keys = [("state_chosen_KEEP", "Hold"), ("state_chosen_TOUCH", "Keep warm"), ("state_chosen_WARM", "Warm"),
            ("state_chosen_HOLD_BACK", "Hold back"), ("session_MATERIALIZE", "Rebuild")]
    conds_ = [("n16", "16 devices"), ("half", "16 devices,\nhalf memory"), ("n32", "32 devices")]
    w = 0.16
    for gi, (c, cl) in enumerate(conds_):
        for ki, (k, kl) in enumerate(keys):
            vals = []
            for s in seeds:
                cell = K.cell(s, c, "covex")
                fdata.fetch(cell, ("coordinator_result.json",))
                co = json.load(open(fdata.cell_dir(cell) + "/coordinator_result.json"))
                v = {**co["counts"], **co["arm_stats"]}.get(k, 0)
                vals.append(v)
                rows.add("a", kl, cl.replace("\n", " "), v, cell=cell, seed=s, source="coordinator_result.json counts and arm_stats key " + k)
            ax.bar(gi + (ki - 2) * w, max(stat(vals)[0], 0.8), width=w * 0.9, color=["#9DB4CE", "#2a6fdb", "#009E73", "#E8A200", "#CC3311"][ki], lw=0,
                   label=kl if gi == 0 else None)
    ax.set_yscale("log")
    ax.set_xticks(range(3))
    ax.set_xticklabels([c[1] for c in conds_], fontsize=F.FS_T - 1)
    ax.set_ylabel("COVEX planner actions (count)")
    ax.legend(fontsize=F.FS_T - 1.5, ncol=2, loc="upper right", labelspacing=0.2, columnspacing=0.6)
    F.style(ax, ygrid=True)
    cap = ("Planner decisions taken by COVEX over a run on 16 devices, on 16 devices with half the memory and on 32 devices, on a log axis. "
           "Most epochs hold the current placement, a few thousand issue keep-warm touches and a few hundred rebuild session state. "
           "The planner has no separate refresh or reload action in this configuration, so those two are not shown. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def f9_fleet_load(seeds, stem="F9_fleet_load"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 2.3)
    a1 = fg.add_axes([0.075, 0.2, 0.40, 0.72])
    a2 = fg.add_axes([0.60, 0.2, 0.395, 0.72])
    cs = [("n16", 16), ("n20", 20), ("n24", 24), ("n32", 32)]
    for arm in ARMS4:
        load = [[offered_tokens_per_s(K.cell(s, c, arm)) for s in seeds] for c, n in cs]
        g = [K.metric(seeds, c, arm, K.gain, rows, "a", n, arm, "gain") for c, n in cs]
        t = [K.metric(seeds, c, arm, K.median_ttft, rows, "b", n, arm, "median first-token s") for c, n in cs]
        for (c, n), l in zip(cs, load):
            rows.add("load", arm, n, float(np.mean(l)), cell=K.cell(seeds[0], c, arm), source="request.jsonl.gz offered uncached prefill tokens per second (sum of prompt minus cached tokens over 1200 s)")
        xs = [stat(l)[0] for l in load]
        F.band(a1, xs, g, COLOR[arm], NAME[arm])
        F.band(a2, xs, t, COLOR[arm], NAME[arm])
    a2.set_yscale("log")
    for ax, yl, lab in ((a1, "Gain in correct responses\nover device-only", "(a)"), (a2, "Median first-token time (s)", "(b)")):
        ax.set_xlabel("Offered uncached prefill tokens per second")
        ax.set_ylabel(yl)
        F.style(ax, ygrid=True)
        F.panel_label(ax, lab, dx=-0.17)
    a1.legend(fontsize=F.FS_T - 1, loc="upper left", labelspacing=0.2)
    cap = ("Gain in correct responses over device-only and median first-token time against the load each system offers to the server, "
           "measured as uncached prefill tokens per second, for fleets of 16, 20, 24 and 32 devices. Load is a property of each cell, so "
           "the systems sit at different loads at the same fleet size. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def f11_composition(seeds, stem="F11_composition"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 2.4)
    spec = [("n16", "Default mix\n7 recall, 6 alert,\n3 assistance", K.gain, "Gain over\ndevice-only", 0),
            ("comp_mixed", "11 recall, 3 alert,\n2 assistance", K.gain, None, 0),
            ("comp_recall", "Recall only", K.gain, None, 0),
            ("comp_assist", "Assistance only", K.gain, None, 0),
            ("comp_alert", "Alert only\n(attainment)", K.alert_att, None, 1)]
    w = 0.2
    ax = fg.add_axes([0.075, 0.27, 0.91, 0.65])
    for gi, (c, lab, fn, _, _) in enumerate(spec):
        for ai, arm in enumerate(ARMS4):
            vals = K.metric(seeds, c, arm, fn, rows, "a", lab.replace("\n", " "), arm, "gain over device-only" if fn is K.gain else "alert attainment")
            m, lo, hi = stat(vals)
            x = gi + (ai - 1.5) * w
            ax.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0, label=NAME[arm] if gi == 0 else None)
            if hi - lo > 0:
                ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1)
    ax.set_xticks(range(5))
    ax.set_xticklabels([s[1] for s in spec], fontsize=F.FS_T - 1)
    ax.set_ylabel("Gain in correct responses\nover device-only")
    ax2 = ax.twinx()
    ax2.set_ylim(0, 1)
    ax2.set_ylabel("Alert attainment (last group)")
    ax2.spines["right"].set_visible(True)
    ax.set_ylim(0, 125)
    ax.legend(ncol=4, fontsize=F.FS_T - 1, loc="upper left")
    F.style(ax, ygrid=True)
    cap = ("Effect of fleet composition on a 16-device fleet. Groups show gain in correct responses over device-only for the default mix, "
           "for a recall-heavy mixed fleet, and for fleets of only recall, only assistance or only alert devices, where the last group shows alert "
           "attainment on the right axis. COVEX leads in the mixed fleets and on alerts, ties on assistance and falls behind the confidence "
           "cascade on a fleet of recall devices alone. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def f13_gpu(seeds, stem="F13_gpu_efficiency"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 2.4)
    specs = [("Correct responses\nper GPU-second", lambda sc, c: sc["pooled"] / gpu_s(c)),
             ("GPU busy fraction", lambda sc, c: gpu_s(c) / RUN_S),
             ("Uncached prefill\ntokens per GPU-second", lambda sc, c: offered_tokens_per_s(c) * RUN_S / gpu_s(c))]
    w = 0.2
    for pi, (t, fn) in enumerate(specs):
        ax = fg.add_axes([0.075 + pi * 0.325, 0.2, 0.26, 0.72])
        for gi, (c, lab) in enumerate((("n16", "16 devices"), ("n32", "32 devices"))):
            for ai, arm in enumerate(ARMS4):
                vals = []
                for s in seeds:
                    cell = K.cell(s, c, arm)
                    fdata.fetch(cell, ("coordinator_result.json",))
                    v = fn(fdata.score(cell), cell)
                    vals.append(v)
                    rows.add(t.replace("\n", " "), arm, lab, v, cell=cell, seed=s, source="coordinator_result.json budget_spent_gpu_s, request.jsonl.gz tokens, cell_core pooled correct")
                m, lo, hi = stat(vals)
                x = gi + (ai - 1.5) * w
                ax.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0, label=NAME[arm] if (pi == 0 and gi == 0) else None)
                if hi - lo > 0:
                    ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["16 devices", "32 devices"], fontsize=F.FS_T - 1)
        ax.set_ylabel(t)
        F.style(ax, ygrid=True)
        if pi == 0:
            ax.legend(fontsize=F.FS_T - 1.5, loc="upper left", labelspacing=0.2)
    cap = ("Accelerator efficiency on 16 and 32 devices. The panels show correct responses per GPU-second, the fraction of the 1,200 s run the GPU budget was "
           "spent, and uncached prefill tokens processed per GPU-second. GPU-seconds are the accelerator time charged by the coordinator. "
           "At 32 devices COVEX yields 0.57 correct responses per GPU-second against 0.37 to 0.41 for the baselines. At 16 devices the confidence cascade leads "
           "with 0.39 against 0.32 for COVEX because it keeps the GPU less busy. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def p4_normal(seeds, stem="P4_normal_operation"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 2.2)
    ax = fg.add_axes([0.07, 0.2, 0.9, 0.72])
    groups = [("Recall correct", K.recall_frac, K.dev_recall_frac), ("Assistance correct", K.assist_frac, K.dev_assist_frac), ("Alert attainment", K.alert_att, None)]
    w = 0.2
    for gi, (gl, fn, dfn) in enumerate(groups):
        for ai, arm in enumerate(ARMS4):
            vals = K.metric(seeds, "n32", arm, fn, rows, "a", gl, arm, gl)
            m, lo, hi = stat(vals)
            x = gi + (ai - 1.5) * w
            ax.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0, label=NAME[arm] if gi == 0 else None)
            if hi - lo > 0:
                ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1)
        if dfn:
            dv = stat(K.metric(seeds, "n32", "covex", dfn))[0]
            ax.plot([gi - 2.2 * w, gi + 2.2 * w], [dv, dv], color=COLOR["device-only"], ls="--", lw=1.1, label="Device only" if gi == 0 else None)
    ax.set_xticks(range(3))
    ax.set_xticklabels([g[0] for g in groups])
    ax.set_ylabel("Fraction")
    ax.set_ylim(0, 1)
    ax.legend(ncol=5, fontsize=F.FS_T - 1, loc="upper right")
    F.style(ax, ygrid=True)
    cap = ("Behaviour of COVEX and three baselines on a 32-device fleet for each query type. Bars show the fraction of recall and assistance "
           "queries answered correctly by their deadline and the alert attainment, and the dashed line shows the device-only level. "
           "COVEX is above device-only on every type and the baselines are at it. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def f15_early1(seeds=None, stem="F15_ap_vs_time_to_event"):
    path = "reports/figures/early1_results.json"
    d = json.loads(fdata.git("show", f"{fdata.sha()}:{path}").stdout)
    hs = d["horizons"]
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(F.SINGLE, 2.4)
    ax = fg.add_axes([0.17, 0.2, 0.8, 0.74])
    fmt = "epg-2fps (StudySH-EP)"
    sp = d["formats"][fmt]["splits"]["ALL"]["by_model"]
    for m, col, lab in (("32B", "#4D4D4D", "Cloud model"), ("4B", COLOR["device-only"], "Device model")):
        ap = [sp[m]["ap"][str(h)]["ap"] for h in hs]
        ci = [sp[m]["ap"][str(h)]["ci"] for h in hs]
        ax.plot(hs, ap, color=col, marker="o", ms=3, label=lab)
        ax.fill_between(hs, [c[0] for c in ci], [c[1] for c in ci], color=col, alpha=0.15, lw=0)
        for h, v, c in zip(hs, ap, ci):
            rows.add("a", lab, h, v, source=f"{path} formats[{fmt}] ALL by_model {m}, 95 percent bootstrap interval {c}", cell=None)
    base = d["formats"][fmt]["splits"]["ALL"]["base_rate_by_horizon"]
    ax.set_xlabel("Time before the event (s)")
    ax.set_ylabel("Average precision of alerts")
    ax.legend(loc="lower right", fontsize=F.FS_T - 0.5)
    F.style(ax, ygrid=True)
    cap = ("Alert average precision against the time before the event for the device model and the cloud model on the same 300 driving clips at 2 frames per second, "
           "with 95 percent bootstrap intervals over source videos. This is a committed model-level measurement and not a system run. "
           "The cloud model has the higher average precision at every horizon.")
    return F.save(fg, stem, cap, rows, [4])
