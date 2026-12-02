"""selected_v3 part 1: Fig01 to Fig11."""
import csv
import json
import os
import re

import numpy as np

from v3lib import *  # noqa: F401,F403
import v3lib as V
import figs_m as M
from ffig import Rows, stat

REPORTS = "research/d356_reports"
CITE = {"mooncake-v3": r"Mooncake~\cite{qin2025mooncake}", "confidence-cascade": r"Confidence cascade~\cite{chen2024frugalgpt,aggarwal2024automix}",
        "llf": r"LLF~\cite{mok1983llf}", "edf": r"EDF~\cite{liu1973edf}", "b7-edf-feasibility": r"EDF + feasibility~\cite{liu1973edf}",
        "simplestream": r"SimpleStream~\cite{shen2026simplestream}", "streamscout-prompted-uni25": r"StreamScout~\cite{zhang2026streamscout}",
        "eco-llm-slo": r"ECO-LLM~\cite{patidar2025ecollm}", "lmcache-v3": r"LMCache~\cite{liu2025lmcache}", "kvflow-prefetch-livefix-v3": r"KVFlow~\cite{pan2025kvflow}",
        "attentionstore-prefetch-livefix": r"AttentionStore~\cite{gao2024cachedattention}", "always-cloud-fcfs": "Always-cloud FCFS", "covex": r"\textbf{COVEX (ours)}"}
STATEFUL = {"mooncake-v3", "lmcache-v3", "kvflow-prefetch-livefix-v3", "attentionstore-prefetch-livefix"}
PLAIN = {"mooncake-v3": "Mooncake", "confidence-cascade": "Confidence cascade", "llf": "LLF", "edf": "EDF", "b7-edf-feasibility": "EDF + feasibility", "simplestream": "SimpleStream",
         "streamscout-prompted-uni25": "StreamScout", "eco-llm-slo": "ECO-LLM", "lmcache-v3": "LMCache", "kvflow-prefetch-livefix-v3": "KVFlow",
         "attentionstore-prefetch-livefix": "AttentionStore", "always-cloud-fcfs": "Always-cloud FCFS", "covex": OURS}
TEASER_ALL = list(CITE)
GREY_STATEFUL, GREY_STATELESS = "#4D4D4D", "#BFBFBF"
SINGLE, DOUBLE = 3.33, 7.0
FS = F.FS_T
FSS = F.FS_T - 1


HERE = os.path.dirname(os.path.abspath(__file__))


def teaser_cells(seed):
    """arm -> cell name for the n20 teaser: the committed s4_B3 n20 cells (COVEX, Mooncake, Confidence cascade, LLF, SimpleStream) plus any cells
    listed in cells_extra/teaser_n20.cells.txt once the remaining teaser cells have been run."""
    import conds
    d = {}
    files = ["b3a_n20.cells.txt"]
    for line in open(os.path.join(HERE, "cells_extra", "b3a_n20.cells.txt")):
        line = line.split("#", 1)[0].strip()
        if line:
            lab, br, name, role = [x.strip() for x in line.split("|")]
            fdata.allowed().add(re.sub(r"_s\d+_", "_sN_", name))
            d[conds.arm_key(name)] = fdata.for_seed(name, seed)
    extra = os.path.join(HERE, "cells_extra", "teaser_n20.cells.txt")
    if os.path.exists(extra):
        for line in open(extra):
            line = line.split("#", 1)[0].strip()
            if line:
                lab, br, name, role = [x.strip() for x in line.split("|")]
                fdata.allowed().add(re.sub(r"_s\d+_", "_sN_", name))
                d[conds.arm_key(name)] = fdata.for_seed(name, seed)
    return d


def _fig1_draw(mode, seeds, cond, rows=None):
    fg = F.fig(SINGLE, 2.5)
    ax = fg.add_axes([0.40, 0.2, 0.57, 0.77])
    tc = {s: teaser_cells(s) for s in seeds}
    present = [a for a in TEASER_ALL if all(a in tc[s] for s in seeds)]
    gains = {a: stat([fdata.score(tc[s][a])["gain"] for s in seeds])[0] for a in present}
    order = ["covex"] + sorted([a for a in present if a != "covex"], key=lambda a: -gains[a])
    for y, a in enumerate(order):
        col = F.COLOR["covex"] if a == "covex" else (GREY_STATEFUL if a in STATEFUL else GREY_STATELESS)
        vals = [fdata.score(tc[s][a])["gain"] for s in seeds]
        if rows is not None:
            for s, v in zip(seeds, vals):
                rows.add("a", PLAIN[a], y, v, cell=tc[s][a], seed=s, metric="gain over device-only", citation=CITE[a] if a != "covex" else None)
        m, lo, hi = stat(vals)
        ax.barh(y, m, color=col, height=0.72, lw=0)
        if hi - lo > 0:
            ax.errorbar(m, y, xerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1.5)
        ax.text(m + (1.5 if m >= 0 else -1.5), y, f"{m:+.0f}" if len(seeds) == 1 else f"{m:+.1f}", va="center", ha="left" if m >= 0 else "right", fontsize=FSS)
        lab = CITE[a] if mode == "pgf" else PLAIN[a]
        ax.text(-0.03, y, lab, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=FS - 0.5, fontweight="bold" if (a == "covex" and mode != "pgf") else "normal")
    ax.set_yticks([])
    ax.invert_yaxis()
    ax.axvline(0, color=F.INK, lw=0.6)
    best = max((a for a in order if a != "covex"), key=lambda a: gains[a])
    ratio = gains["covex"] / gains[best]
    yb = order.index(best)
    ax.annotate("", xy=(gains["covex"] - 0.5, 0.0), xytext=(gains[best], yb), arrowprops=dict(arrowstyle="->", color="#222", lw=1.0, connectionstyle="arc3,rad=-0.35"))
    ax.text((gains["covex"] + gains[best]) / 2 + 4, yb / 2 + 0.3, f"{ratio:.1f}$\\times$", fontsize=F.FS_A, fontweight="bold", ha="center", va="center")
    ax.set_xlim(-8, gains["covex"] * 1.12)
    ax.set_xlabel("Additional correct responses\nover the on-device model", fontsize=F.FS_T - 0.5)
    F.style(ax, xgrid=True)
    ax.spines["left"].set_visible(False)
    hs = [Patch(color=F.COLOR["covex"]), Patch(color=GREY_STATEFUL), Patch(color=GREY_STATELESS)]
    V.legend_in(fg, ax, hs, [r"\textbf{COVEX (ours)}" if mode == "pgf" else OURS, "Stateful baseline", "Stateless baseline"], locs=["lower right"], tag="Fig01")
    return fg, order, gains, ratio, best


def fig01(seeds, stem="Fig01_teaser", cond="n20"):
    rows = Rows(stem, seeds)
    fg, order, gains, ratio, best = _fig1_draw("pgf", seeds, cond, rows)
    missing = [PLAIN[a] for a in TEASER_ALL if a not in order]
    cap = (f"Additional correct responses over the on-device model on a 20-device fleet with the standard mix of recall, alert and assistance devices. "
           f"COVEX gains {gains['covex']:.0f} responses against {gains[best]:.0f} for the best baseline, {PLAIN[best]}, which is {ratio:.1f} times more. "
           "Darker grey bars are stateful baselines and lighter grey bars are stateless baselines. "
           f"Only {', '.join(PLAIN[a] for a in order[:-1])} and {PLAIN[order[-1]]} have been run at this fleet size, so the baselines {', '.join(missing[:-1])} and {missing[-1]} are not yet shown. Single seed.")
    return F.save(fg, stem, cap, rows, seeds, notes=[f"missing arms at {cond} (not drawn, not zero): " + ", ".join(missing)])


def _wil(k, n):
    return M.wilson(k, n)


def fig02a(seeds=None, stem="Fig02a_accuracy_by_type", alert="sh_ep"):
    rows = Rows(stem, [4], sources=[])
    ids = set(x.lower() for x in M.gj(M.LH_DEF)["lh_req_question_ids"])
    dev, cloud = M.gl(M.DEV), M.gl(M.CLOUD)
    d_rec = M._acc(dev, "RECENT", ids)
    c_full = M._acc(cloud, "D2", ids)
    ora = M.gj("results/orchestration/live2/oracle/oracle_fair_table_v2.json")["_v2_source"]["per_part"]["eval"]
    if alert == "sh_ep":
        sh = M.gj(M.SHEP)["arms"]
        a_dev = (sh["4BI|C1"]["mAP"]["value"],) + tuple(sh["4BI|C1"]["mAP"]["ci"])
        a_cl = (sh["32BI|C1"]["mAP"]["value"],) + tuple(sh["32BI|C1"]["mAP"]["ci"])
        asrc = f"{M.SHEP} arms 4BI|C1 and 32BI|C1 mAP (one frame)"
    else:
        e = M.gj("reports/figures/early1_results.json")["formats"]["epg-2fps (StudySH-EP)"]["splits"]["ALL"]["by_model"]
        a_dev = (e["4B"]["ap"]["0.5"]["ap"],) + tuple(e["4B"]["ap"]["0.5"]["ci"])
        a_cl = (e["32B"]["ap"]["0.5"]["ap"],) + tuple(e["32B"]["ap"]["0.5"]["ci"])
        asrc = "reports/figures/early1_results.json epg-2fps ALL, AP at 0.5 s lead time"
    groups = [("Recall", (d_rec["p"], d_rec["lo"], d_rec["hi"]), (c_full["p"], c_full["lo"], c_full["hi"]),
               f"{M.DEV} RECENT (k={d_rec['k']}, n={d_rec['n']}) and {M.CLOUD} D2 full history (k={c_full['k']}, n={c_full['n']}), EVAL long-history questions"),
              ("Alert", a_dev, a_cl, asrc),
              ("Assistance", (ora["acc_device"],) + tuple(ora["ci_device"]), (ora["acc_cloud"],) + tuple(ora["ci_cloud"]),
               "results/orchestration/live2/oracle/oracle_fair_table_v2.json _v2_source.per_part.eval, 730 EVAL items of the ss2 workload (k=449 device, k=520 cloud)")]
    fg = F.fig(SINGLE, 2.5)
    ax = fg.add_axes([0.17, 0.17, 0.80, 0.78])
    w = 0.36
    for gi, (g, dv, cv, src) in enumerate(groups):
        for k, (v, lo, hi) in enumerate((dv, cv)):
            x = gi + (k - 0.5) * w
            ax.bar(x, v, width=w * 0.95, color=DEV_C if False else (F.COLOR["device-only"] if k == 0 else "#4D4D4D"))
            ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], color="k", lw=0.6, capsize=1.5)
            ax.text(x, hi + 0.015, f"{v:.2f}", ha="center", fontsize=FSS)
            rows.add("a", f"{g} {'device' if k == 0 else 'cloud'}", gi, v, source=src, ci_lo=lo, ci_hi=hi)
    ax.set_xticks(range(3))
    ax.set_xticklabels([g[0] for g in groups])
    ax.set_ylabel("Accuracy (AP for alert)")
    ax.set_ylim(0, 1.0)
    F.style(ax, ygrid=True)
    V.legend_in(fg, ax, [Patch(color=F.COLOR["device-only"]), Patch(color="#4D4D4D")], ["Device (4B)", "Cloud (32B)"], tag="Fig02a")
    cap = ("Accuracy of the device and cloud models by query type. Recall compares the device with its deployed recent window against the cloud with the full history on 69 long-history questions. "
           "Alert shows the detection mAP on a single frame. Assistance pools the 730 evaluation questions from RefSpatial and RealWorldQA that the evaluation workload draws for its assistance queries. "
           "Bars carry 95 percent intervals. These are committed measurements and not system runs.")
    return F.save(fg, stem, cap, rows, [4], notes=["alert source: " + asrc])


def fig02b(seeds=None, stem="Fig02b_ttft_by_residency"):
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(SINGLE, 2.5)
    ax = fg.add_axes([0.17, 0.2, 0.80, 0.75])
    cold, warm, conf = M._m2_data()
    edges = np.arange(0, 31000, 1500)
    hs, ls = [], []
    for pts, col, lab, ls_ in ((cold, "#D55E00", "Cold", "-"), (warm, "#009E73", "Warm in GPU", "--")):
        b = M._binned(pts, edges)
        ax.fill_between(b[:, 0] / 1000, b[:, 2], b[:, 3], color=col, alpha=0.15, lw=0)
        ax.plot(b[:, 0] / 1000, b[:, 1], color=col, ls=ls_, marker="o", ms=2.5)
        hs.append(Line2D([0], [0], color=col, ls=ls_, marker="o", ms=3))
        ls.append(lab)
        for r in b:
            rows.add("a", lab, float(r[0]), float(r[1]), source=f"{' '.join(M.ENG1)} binned median, 25th to 75th percentile {r[2]:.3f} to {r[3]:.3f}")
    drows = [r for r in M.gl(M.ENG1[3]) if r.get("kind") == "query" and r.get("conc") == 1 and r.get("role") is None and r.get("ttft_s")]
    for st, col, mk, lab in (("gpu", "#009E73", "s", "GPU restore at 11k"), ("host", "#0072B2", "D", "Host restore at 11k"), ("cold", "#D55E00", "o", "Cold restore at 11k")):
        v = [r for r in drows if r.get("state") == st]
        x = float(np.median([r["prompt_tokens"] for r in v])) / 1000 + {"gpu": -0.7, "host": 0.7, "cold": 0.0}[st]
        m, lo, hi = float(np.median([r["ttft_s"] for r in v])), float(np.percentile([r["ttft_s"] for r in v], 10)), float(np.percentile([r["ttft_s"] for r in v], 90))
        ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color=col, marker=mk, ms=5, mfc="white", lw=0.8, capsize=2, ls="none")
        hs.append(Line2D([0], [0], color=col, marker=mk, ms=5, mfc="white", ls="none"))
        ls.append(lab)
        rows.add("a", lab, x, m, source=f"{M.ENG1[3]} kind=query conc=1 state={st}, n={len(v)}, 10th to 90th percentile {lo:.3f} to {hi:.3f}")
    ax.axhline(3.0, color="#444", ls="--", lw=0.8)
    ax.text(0.5, 3.15, "3 s recall deadline", ha="left", fontsize=FSS)
    ax.set_xlabel("History length (thousand prompt tokens)")
    ax.set_ylabel("First-token time (s)")
    ax.set_xlim(0, 31)
    F.style(ax, ygrid=True)
    V.legend_in(fg, ax, hs, ls, tag="Fig02b")
    cap = ("First-token time against history length for a cold prefix that must be rebuilt and a warm prefix held in GPU memory, with the 3 s recall deadline marked. "
           "The cold time crosses the deadline at about 12 thousand tokens while the GPU-warm time stays far below it. "
           "The committed measurements contain a host-offloaded series only at one history length of about 11 thousand tokens, where restoring from host memory takes about 0.17 s against 0.10 s from the GPU and 2.7 s cold. "
           "The GPU and host points are drawn slightly offset in length so both can be seen. Bands span the 25th to 75th percentile within each length bin and bars on the points span the 10th to 90th percentile. These are committed measurements.")
    return F.save(fg, stem, cap, rows, [4])


def fig03(seeds=None, stem="Fig03_rebuild_trace", seed=4):
    rows = Rows(stem, [seed])
    best = None
    for cn, arm in (("n32", "mooncake-v3"), ("n16", "mooncake-v3"), ("n16", "llf")):
        cell = K.cell(seed, cn, arm)
        rs = dlog.requests(cell)
        rec = [r for r in rs if r["dev"].startswith("robo") and r["opp"] and r["prompt"] and r["tft"] is not None]
        bydev = {}
        for r in sorted(rec, key=lambda r: r["t"]):
            bydev.setdefault(r["dev"], []).append(r)
        cold = lambda r: (r["cached"] or 0) <= 0.05 * r["prompt"] and r["prompt"] - (r["cached"] or 0) >= 3000
        pairs = [(a, b) for l in bydev.values() for a, b in zip(l, l[1:]) if cold(b) and (a["cached"] or 0) >= 0.8 * a["prompt"]]
        for R in [r for r in rec if cold(r)]:
            for a, b in pairs:
                if b["dev"] != R["dev"] and R["t"] - 5 <= b["t"] <= R["t"] + 15 and b is not R:
                    alerts = [x for x in rs if x["dev"].startswith("dash") and x["ttft"] is not None and R["t"] - 4 <= x["t"] <= R["t"] + 16]
                    miss = sum(1 for x in alerts if x["ttft"] > 1.0)
                    if best is None or miss > best[0]:
                        best = (miss, cn, arm, cell, R, a, b)
        if best is not None and cn == "n32":
            break
    miss, cn, arm, cell, R, A, B = best
    t0, t1 = R["t"] - 4.0, R["t"] + 16.0
    rs = dlog.requests(cell)
    fg = F.fig(SINGLE, 3.6)
    axs = [fg.add_axes([0.2, 0.62, 0.77, 0.35]), fg.add_axes([0.2, 0.35, 0.77, 0.23]), fg.add_axes([0.2, 0.12, 0.77, 0.15])]
    ax = axs[0]
    for r in rs:
        if t0 <= r["t"] <= t1 and not (r is R or r is B):
            ax.vlines(r["t"], 0.0, 0.35, color="#9A9A9A", lw=0.4)
            rows.add("lane 1", "other request", r["t"], r["dev"][:4], cell=cell, seed=seed, source="request.jsonl.gz t_submit")
    for rr, col in ((R, "#D55E00"), (B, "#E8A200")):
        ax.barh(0.68, rr["ttft"], left=rr["t"], height=0.22, color=col, lw=0)
        rows.add("lane 1", "cold recall rebuild", rr["t"], rr["ttft"], cell=cell, seed=seed, device=rr["dev"], prompt_tokens=rr["prompt"], cached_tokens=rr["cached"],
                 source="request.jsonl.gz bar from t_submit to t_first_token")
    ax.set_ylim(0, 1.75)
    ax.set_yticks([])
    ax.set_ylabel("Accelerator", fontsize=FS)
    al = [x for x in rs if x["dev"].startswith("dash") and x["ttft"] is not None and t0 <= x["t"] <= t1]
    ax = axs[1]
    ok = [x for x in al if x["ttft"] <= 1.0]
    mi = [x for x in al if x["ttft"] > 1.0]
    ax.scatter([x["t"] for x in ok], [x["ttft"] for x in ok], s=5, color="#4D4D4D", lw=0)
    ax.scatter([x["t"] for x in mi], [x["ttft"] for x in mi], s=9, color="#CC3311", marker="x", lw=0.6)
    for x in al:
        rows.add("lane 2", "alert first-token time", x["t"], x["ttft"], cell=cell, seed=seed, device=x["dev"], missed=x["ttft"] > 1.0, source="request.jsonl.gz t_first_token - t_submit")
    ax.axhline(1.0, color="#444", ls="--", lw=0.8)
    ax.set_ylabel("Alert first-token\ntime (s)", fontsize=FS)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.9)
    ax = axs[2]
    ax.barh(0.5, B["ttft"], left=B["t"], height=0.35, color="#E8A200", lw=0)
    ax.scatter([B["t"]], [0.5], s=18, color="#CC3311", zorder=3)
    ax.annotate(f"evicted, rebuilt ({(B['cached'] or 0) / B['prompt'] * 100:.0f}% cached)", xy=(B["t"], 0.5), xytext=(B["t"] - 0.4, 0.5), ha="right", va="center", fontsize=FSS)
    ax.text(t0 + 0.2, 0.05, f"previous query at {A['t']:.0f} s was {A['cached'] / A['prompt'] * 100:.0f}% cached", fontsize=FSS, va="bottom")
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    ax.set_ylabel("Recall\ndevice B", fontsize=FS)
    ax.set_xlabel("Time into run (s)")
    rows.add("lane 3", "evicted, rebuilt", B["t"], B["ttft"], cell=cell, seed=seed, device=B["dev"], cached_tokens=B["cached"], prompt_tokens=B["prompt"],
             previous_query_t=A["t"], previous_cached_tokens=A["cached"], previous_prompt_tokens=A["prompt"], source="request.jsonl.gz cached_tokens, same device, consecutive recall requests")
    for a in axs:
        a.set_xlim(t0, t1)
        F.style(a, ygrid=False)
    for a in axs[:2]:
        a.set_xticklabels([])
    fg.canvas.draw()
    V.legend_in(fg, axs[0], [Patch(color="#D55E00"), Patch(color="#E8A200"), Line2D([0], [0], color="#9A9A9A", lw=1)],
                ["Cold rebuild, device A", "Cold rebuild, device B", "Other requests"], tag="Fig03a", locs=["upper right", "center right", "lower right", "upper left"])
    V.legend_in(fg, axs[1], [Line2D([0], [0], marker="o", color="w", mfc="#4D4D4D", ms=3), Line2D([0], [0], marker="x", color="#CC3311", ms=4, lw=0), Line2D([0], [0], color="#444", ls="--", lw=0.8)],
                ["On time", "Missed", "1 s alert deadline"], tag="Fig03b", ncol=2)
    cap = (f"A cold recall rebuild on the accelerator in Mooncake on a {cn[1:]}-device fleet, in a {t1 - t0:.0f} s window from {t0:.0f} s. "
           f"The top lane shows the rebuild of recall device A as a bar from submission to first token and every other request as a thin tick. "
           f"The middle lane shows the first-token time of the {len(al)} alert queries submitted in the window with the 1 s deadline dashed, of which {len(mi)} missed. "
           f"The bottom lane shows recall device B, whose previous query at {A['t']:.0f} s found its evidence {A['cached'] / A['prompt'] * 100:.0f}% cached and whose next query at {B['t']:.0f} s found it uncached, so the evidence had been evicted and was rebuilt. "
           "Eviction is inferred from the cached-token telemetry between the two queries. Single seed.")
    return F.save(fg, stem, cap, rows, [seed], notes=[f"cell {cell}, window {t0:.1f} to {t1:.1f} s", "n32 Mooncake sends only 2 recall requests and has no warm to cold pair, so the n16 cell is used for the three lanes" if cn == "n16" else ""])


ORDER_A = ["confidence-cascade", "mooncake-v3", "llf", "covex"]


def fig05(seeds, stem="Fig05_e2e"):
    rows = Rows(stem, seeds)
    fg = F.fig(DOUBLE, 2.6)
    a1 = fg.add_axes([0.095, 0.2, 0.38, 0.64])
    a2 = fg.add_axes([0.60, 0.2, 0.38, 0.64])
    for arm in ORDER_A:
        per = [dlog.ttft_by_minute(K.cell(s, "n32", arm), width=60) for s in seeds]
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
        a1.text(20.3, L, f"{L} s", fontsize=FSS, va="center", ha="left", color="#444", clip_on=False)
    a1.set_xlim(0, 20)
    a1.set_xlabel("Time into run (min)")
    a1.set_ylabel("Median first-token time (s)")
    F.style(a1, ygrid=True)
    F.panel_label(a1, "(a)", dx=-0.2)
    groups = [("Recall\ncorrect", K.recall_frac, K.dev_recall_frac), ("Assistance\ncorrect", K.assist_frac, K.dev_assist_frac), ("Alert\nattainment", K.alert_att, None)]
    w = 0.2
    for gi, (gl, fn, dfn) in enumerate(groups):
        for ai, arm in enumerate(ORDER_A):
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
    a2.set_xticklabels([g[0] for g in groups], fontsize=FSS)
    a2.set_ylim(0, 1)
    a2.set_ylabel("Fraction")
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.16)
    hs, ls_ = V.arm_handles(ORDER_A)
    V.legend_in(fg, a1, hs, ls_, tag="Fig05a")
    V.legend_in(fg, a2, [Patch(color=COLOR[a]) for a in ORDER_A] + [Line2D([0], [0], color=COLOR["device-only"], ls="--", lw=1.3)], ls_ + ["Device only"], tag="Fig05b")
    cap = ("End-to-end behaviour on a 32-device fleet. Panel (a) shows the median first-token time of cloud requests submitted in each minute on a log axis with the 1 s alert and 3 s recall deadlines marked. "
           "The confidence cascade line ends at minute 12.5 because no request submitted after that minute received a first token before the run ended. "
           "Mooncake settles at about 4 s from the second minute, LLF near 2 s, and COVEX stays under 0.7 s. "
           "Panel (b) shows correct recall responses, correct assistance responses and alert attainment with the device-only level dashed for recall and assistance. "
           "Device-only alert attainment is 0 by definition because the metric counts cloud responses, so no dashed line is drawn for alerts. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def fig06(seeds, stem="Fig06_fleet"):
    rows = Rows(stem, seeds)
    fg = F.fig(DOUBLE, 2.4)
    a1 = fg.add_axes([0.095, 0.2, 0.38, 0.72])
    a2 = fg.add_axes([0.58, 0.2, 0.36, 0.72])
    cs = [("n16", 16), ("n20", 20), ("n24", 24), ("n32", 32)]
    last, data = {}, {}
    for arm in ARMS4:
        g = [K.metric(seeds, c, arm, K.gain, rows, "a", n, arm, "gain over device-only (true value; drawn at zero when negative)") for c, n in cs]
        t = [K.metric(seeds, c, arm, K.median_ttft, rows, "b", n, arm, "median first-token time s") for c, n in cs]
        data[arm] = (g, t)
        last[arm] = (stat(g[-1])[0], stat(t[-1])[0])
    neg = sorted({n for arm in ARMS4 for (c, n), vs in zip(cs, data[arm][0]) if stat(vs)[0] < 0})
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
        a2.text(33.7, L, f"{L} s", fontsize=FSS, color="#444", va="center", clip_on=False)
    for ax, yl, lab in ((a1, "Gain in correct responses\nover device-only", "(a)"), (a2, "Median first-token time (s)", "(b)")):
        ax.set_xticks([16, 20, 24, 32])
        ax.set_xlabel("Number of devices")
        ax.set_ylabel(yl)
        F.style(ax, ygrid=True)
        F.panel_label(ax, lab, dx=-0.2)
    V.legend_in(fg, a1, *V.arm_handles(V.order_by({a: last[a][0] for a in ARMS4})), tag="Fig06a")
    V.legend_in(fg, a2, *V.arm_handles(V.order_by({a: last[a][1] for a in ARMS4})), tag="Fig06b")
    who = ", ".join(map(str, neg[:-1])) + (" and " if len(neg) > 1 else "") + str(neg[-1]) if neg else ""
    cap = ("Effect of fleet size from 16 to 32 devices. Panel (a) shows gain in correct responses over device-only and panel (b) shows the median first-token time of all answered cloud requests on a log axis with the 1 s alert and 3 s recall deadlines marked. "
           f"Gains below the device-only configuration are drawn at zero (LLF at {who} devices). "
           "COVEX keeps a gain of 54 to 91 responses with a median first-token time under 0.6 s at every size while the three baselines fall to within 7 responses of the device-only floor by 32 devices. "
           "The 16-device point of COVEX uses the committed fix-on cell of the teaser block. Single seed.")
    return F.save(fg, stem, cap, rows, seeds, notes=[f"fleet sizes with a negative gain: {neg}"])


DEADLINES = [(1.5, "L1.5"), (2.5, "L2.5"), (3, "L3"), (4, "L4"), (5, "L5")]


def fig07(seeds, stem="Fig07_deadline"):
    rows = Rows(stem, seeds)
    fg = F.fig(SINGLE, 2.5)
    ax = fg.add_axes([0.18, 0.2, 0.79, 0.74])
    last = {}
    for arm in ARMS4:
        g = [K.metric(seeds, c, arm, K.gain, rows, "a", L, arm, "gain over device-only") for L, c in DEADLINES]
        F.band(ax, [L for L, _ in DEADLINES], g, COLOR[arm])
        last[arm] = stat(g[-1])[0]
    ax.axvline(3, color="#444", ls=":", lw=0.9)
    ax.set_xlabel("Recall deadline (s)")
    ax.set_ylabel("Gain in correct responses\nover device-only")
    ax.set_xticks([L for L, _ in DEADLINES])
    F.style(ax, ygrid=True)
    hs7, ls7 = V.arm_handles(V.order_by(last))
    ax.set_ylim(5, 105)
    V.legend_in(fg, ax, hs7 + [Line2D([0], [0], color="#444", ls=":", lw=0.9)], ls7 + ["Deployed deadline"], tag="Fig07", ncol=1)
    cap = ("Gain in correct responses over device-only on a 16-device fleet as the recall deadline is relaxed from 1.5 s to 5 s, with the assistance deadline fixed at 2 s and the alert deadline at 1 s. "
           "The dotted line marks the deployed 3 s recall deadline. COVEX leads at every deadline and the lead is largest at the tightest deadline, where it is 45 responses against 18 for Mooncake. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def _win(seed, arm, dev):
    u = dlog.units_timed(K.cell(seed, "outage", arm), dev)
    return np.array(dlog.windows([(t, ok) for _, _, t, ok, _ in u if t is not None], 30))


def fig08(seeds, stem="Fig08_outage", cumulative=False):
    rows = Rows(stem, seeds)
    fg = F.fig(DOUBLE, 2.7)
    a1 = fg.add_axes([0.075, 0.2, 0.58, 0.66])
    a2 = fg.add_axes([0.78, 0.2, 0.19, 0.66])
    xs = np.arange(40) * 30 + 15
    a1.axvspan(622, 922, color="#E8E8E8", lw=0, zorder=0)
    a1.text(772, 0.04, "outage", transform=a1.get_xaxis_transform(), ha="center", va="bottom", fontsize=FS, color="#555")
    per, stats = {}, {}
    for arm in ARMS4:
        g = [_win(s, arm, False) - _win(s, arm, True) for s in seeds]
        per[arm] = g
        for k, s in enumerate(seeds):
            for i in range(40):
                rows.add("a", arm, int(xs[i]), float(g[k][i]), cell=K.cell(s, "outage", arm), seed=s, source="outcomes.jsonl and cell.json rows binned in 30 s, canon unit correctness minus the device-only twin of the same cell")
        m = np.mean(g, axis=0)
        stats[arm] = {k: float(np.mean(m[sel])) for k, sel in (("before", (xs > 120) & (xs < 600)), ("during", (xs > 640) & (xs < 910)), ("after", (xs > 940) & (xs < 1180)))}
        y = np.cumsum(m) if cumulative else m
        a1.plot(xs, y, color=COLOR[arm], lw=1.2, marker="o", ms=1.8)
        if len(seeds) > 1 and not cumulative:
            a1.fill_between(xs, np.min(g, 0), np.max(g, 0), color=COLOR[arm], alpha=0.18, lw=0)
    a1.axhline(0, color=F.INK, lw=0.5)
    a1.set_xlim(0, 1200)
    a1.set_xlabel("Time into run (s)")
    a1.set_ylabel(("Cumulative gain over\ndevice-only" if cumulative else "Gain over device-only\nper 30 s window"))
    F.style(a1, ygrid=True)
    F.panel_label(a1, "(a)", dx=-0.1)
    order = V.order_by({a: float(np.mean(np.cumsum(np.mean(per[a], axis=0))[-1:])) if cumulative else float(np.mean(per[a], axis=0)[-1]) + 1e-3 * float(np.mean(per[a])) for a in ARMS4})
    for i, arm in enumerate(order):
        vals = K.metric(seeds, "outage", arm, K.gain, rows, "b", NAME[arm], arm, "gain over device-only")
        m = stat(vals)[0]
        a2.bar(i, m, color=COLOR[arm], width=0.75, lw=0)
        a2.text(i, m + 1, f"{m:+.0f}" if len(seeds) == 1 else f"{m:+.1f}", ha="center", fontsize=FSS)
    a2.set_xticks([])
    a2.set_ylabel("Whole-run gain over device-only")
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.5)
    hs, ls_ = V.arm_handles(order)
    V.legend_in(fg, a1, hs, ls_, tag="Fig08", locs=["upper left"] if cumulative else None)
    f = lambda a, k: stats[a][k]
    cap = ("Link outage on a 20-device fleet of 14 recall, 4 alert and 2 assistance devices, in which the 14 recall devices lose their link from 622 s to 922 s. "
           + ("Panel (a) shows the cumulative gain over device-only from 0 to 1,200 s with the outage shaded, ending at the whole-run values of panel (b). " if cumulative else
              "Panel (a) shows the gain over device-only in each 30 s window, which is the correct responses delivered by the deadline minus the device-only count in the same window, with the outage shaded. ")
           + "Panel (b) shows the whole-run gain. "
           f"Averaged over the windows, COVEX gains {f('covex', 'before'):.1f} responses per window before the outage, {f('covex', 'during'):.1f} during it and {f('covex', 'after'):.1f} after it, "
           f"while Mooncake gains {f('mooncake-v3', 'before'):.1f}, {f('mooncake-v3', 'during'):.1f} and {f('mooncake-v3', 'after'):.1f}. "
           "During the outage the four systems differ by at most one response in most windows because the offline recall devices use their own models. Single seed.")
    return F.save(fg, stem, cap, rows, seeds, notes=[json.dumps(stats)])


def _uw_cells():
    d = {}
    for line in open(os.path.join(HERE, "cells_extra", "useful_work_s57.cells.txt")):
        line = line.split("#", 1)[0].strip()
        if line:
            lab, br, name, role = [x.strip() for x in line.split("|")]
            arm, c, s = lab.split()
            fdata.allowed().add(re.sub(r"_s\d+_", "_sN_", name))
            d[(arm, int(c[1:]), int(s[1:]))] = name
    return d


def uw_cell(seed, c, arm, tab=None):
    tab = tab or _uw_cells()
    if seed == 4:
        return K.cell(4, "n16" if c == 16 else "n32", arm)
    return tab[(arm, c, seed)]


def uw_stats(seed, c, arm):
    cell = uw_cell(seed, c, arm)
    s = fdata.score(cell)
    rs = dlog.requests(cell)
    late = {o["opp"] for o in dlog.outcomes(cell) if o["kind"] == "monitor" and o["has_cloud"] and not o["within"]}
    late |= {r["opp"] for r in dlog.opp_table(cell) if r["sent"] and r["source"] != "cloud"}
    ontime = lt = prep = P = C = 0
    for r in rs:
        if r["prompt"] is None:
            continue
        unc = max(0, r["prompt"] - (r["cached"] or 0))
        P += r["prompt"]
        C += r["cached"] or 0
        if not r["opp"]:
            prep += unc
        elif r["opp"] in late:
            lt += unc
        else:
            ontime += unc
    fdata.fetch(cell, ("coordinator_result.json",))
    co = json.load(open(fdata.cell_dir(cell) + "/coordinator_result.json"))
    return dict(cell=cell, ontime=ontime, late=lt, prep=prep, total=ontime + lt + prep, hit=C / P, gpu_spent=co["budget_spent_gpu_s"], gpu_limit=co["budget_gpu_s"])


def fig09(seeds=None, stem="Fig09_useful_work", seeds_used=(4, 5, 7)):
    rows = Rows(stem, list(seeds_used))
    tab = _uw_cells()
    arms = ["covex", "mooncake-v3", "confidence-cascade", "llf"]
    st = {(s, c, a): uw_stats(s, c, a) for s in seeds_used for c in (16, 32) for a in arms}
    for s in seeds_used:
        cs = st[(s, 32, "confidence-cascade")]
        if cs["gpu_spent"] < cs["gpu_limit"] - 0.5:
            raise RuntimeError(f"confidence cascade did not exhaust its GPU budget at 32 devices on seed {s}: {cs['gpu_spent']} of {cs['gpu_limit']}")
    for (s, c, a), v in st.items():
        rows.add("a", a, f"n{c}", v["total"] / 1e6, cell=v["cell"], seed=s, ontime_tokens=v["ontime"], late_or_unused_tokens=v["late"], preparation_tokens=v["prep"], cache_hit_rate=v["hit"], budget_spent_gpu_s=v["gpu_spent"], budget_limit_gpu_s=v["gpu_limit"],
                 source="request.jsonl.gz prompt_tokens - cached_tokens (engine reported), split by opportunity link and the late set of outcomes.jsonl and cell.json rows")
    fg = F.fig(DOUBLE, 3.1)
    ax = fg.add_axes([0.075, 0.37, 0.45, 0.54])
    a2 = fg.add_axes([0.62, 0.37, 0.36, 0.54])
    cat = [("ontime", "On-time responses used", "#009E73"), ("late", "Late or unused", "#D55E00"), ("prep", "Evidence preparation", "#56B4E9")]
    w = 0.2
    for gi, c in enumerate((16, 32)):
        for ai, a in enumerate(arms):
            x = gi + (ai - 1.5) * w
            bot = 0.0
            for key, lab, col in cat:
                m = np.mean([st[(s, c, a)][key] for s in seeds_used]) / 1e6
                ax.bar(x, m, width=w * 0.92, bottom=bot, color=col, lw=0)
                bot += m
            tots = [st[(s, c, a)]["total"] / 1e6 for s in seeds_used]
            m, lo, hi = stat(tots)
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1.2)
    ax.set_xticks([gi + (ai - 1.5) * w for gi in range(2) for ai in range(4)])
    ax.set_xticklabels([(V.OURS_PGF if a == "covex" else {"mooncake-v3": "Mooncake", "confidence-cascade": "Cascade", "llf": "LLF"}[a]) for _ in range(2) for a in arms], rotation=60, ha="right", fontsize=FSS)
    ax.text(0.0, -0.62, "16 devices", transform=ax.get_xaxis_transform(), ha="center", fontsize=FS)
    ax.text(1.0, -0.62, "32 devices", transform=ax.get_xaxis_transform(), ha="center", fontsize=FS)
    ax.set_ylabel("Prefill tokens (millions)")
    ax.set_ylim(0, 9.5)
    F.style(ax, ygrid=True)
    F.panel_label(ax, "(a)", dx=-0.14)
    V.legend_in(fg, ax, [Patch(color=c) for _, _, c in cat], [l for _, l, _ in cat], tag="Fig09a")
    for gi, c in enumerate((16, 32)):
        for ai, a in enumerate(arms):
            x = gi + (ai - 1.5) * w
            m, lo, hi = stat([st[(s, c, a)]["hit"] for s in seeds_used])
            a2.bar(x, m, width=w * 0.92, color=COLOR[a], lw=0)
            a2.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1.2)
    a2.set_xticks([0, 1])
    a2.set_xticklabels(["16 devices", "32 devices"])
    a2.set_ylabel("Cache hit rate")
    a2.set_ylim(0, 1.3)
    a2.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.2)
    V.legend_in(fg, a2, *V.arm_handles(arms, kind="bar"), tag="Fig09b", ncol=2, locs=["upper right", "upper left"])
    mean = lambda key, c, a: np.mean([st[(s, c, a)][key] for s in seeds_used])
    tot32 = {a: mean("total", 32, a) / 1e6 for a in arms}
    cap = ("Prefill work offered to the engine on 16 and 32 devices, averaged over seeds 4, 5 and 7 with the per-seed range as the error bar. "
           "Panel (a) splits the prefill tokens, which are the prompt tokens minus the cached tokens as reported by the engine, into tokens for queries whose cloud response was used on time, tokens for queries whose cloud response arrived late or was not used, and tokens for evidence preparation requests that belong to no query. "
           f"At 32 devices late or unused work is {mean('late', 32, 'covex') / mean('total', 32, 'covex') * 100:.0f}% of the {tot32['covex']:.2f} million tokens of COVEX and {mean('late', 32, 'mooncake-v3') / mean('total', 32, 'mooncake-v3') * 100:.0f}% of the {tot32['mooncake-v3']:.2f} million of Mooncake. "
           f"Panel (b) shows the share of prompt tokens served from the cache, which is {np.mean([st[(s, 32, 'covex')]['hit'] for s in seeds_used]) * 100:.0f}% for COVEX and {np.mean([st[(s, 32, 'mooncake-v3')]['hit'] for s in seeds_used]) * 100:.0f}% for Mooncake at 32 devices. "
           "The confidence cascade exhausted its 1,200 GPU-second harness budget at 32 devices on every seed.")
    return F.save(fg, stem, cap, rows, list(seeds_used), notes=["cells used per seed are listed in the rows (cell field)", "seeds 4, 5 and 7 are always used for this figure"])


def appc3(seeds, stem="AppC3_redundant_requests"):
    rows = Rows(stem, seeds)
    fg = F.fig(SINGLE, 2.5)
    a2 = fg.add_axes([0.2, 0.22, 0.77, 0.72])
    w = 0.2
    arms = ["covex", "mooncake-v3", "confidence-cascade", "llf"]
    arms_csv = {"cand-tl (COVEX)": "covex", "mooncake-v3": "mooncake-v3", "confidence-cascade": "confidence-cascade", "llf": "llf"}
    data = list(csv.DictReader(fdata.git("show", f"{fdata.sha()}:{REPORTS}/s4_B6_wasted_cloud.csv").stdout.splitlines()))
    order = V.order_by({a: [int(d["dev_correct_sent"]) / int(d["cloud_sent"]) for d in data if d["comp"] == "c3-11-2" and arms_csv[d["arm"]] == a][0] for a in arms})
    for gi, (comp, lab) in enumerate((("c0-1-0", "Recall only"), ("c3-11-2", "11 recall, 3 alert,\n2 assistance"))):
        for ai, arm in enumerate(order):
            r = [d for d in data if d["comp"] == comp and arms_csv[d["arm"]] == arm][0]
            v = int(r["dev_correct_sent"]) / int(r["cloud_sent"])
            rows.add("a", arm, lab.replace("\n", " "), v, source=f"{REPORTS}/s4_B6_wasted_cloud.csv dev_correct_sent / cloud_sent", cell=None)
            a2.bar(gi + (ai - 1.5) * w, v, width=w * 0.92, color=COLOR[arm], lw=0)
    a2.set_xticks([0, 1])
    a2.set_xticklabels(["Recall only", "11 recall, 3 alert,\n2 assistance"], fontsize=FSS)
    a2.set_ylabel("Recall requests sent although\nthe device was already correct", fontsize=FS - 0.5)
    a2.set_ylim(0, 0.6)
    F.style(a2, ygrid=True)
    V.legend_in(fg, a2, *V.arm_handles(order, kind="bar"), tag="AppC3")
    cap = ("Share of recall requests sent to the cloud for questions whose device response was already correct, on a 16-device fleet of recall devices only and on the mixed fleet. "
           "The share measures how often a system asks the cloud when the device alone would have been right, and it is similar across systems in the mixed fleet. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def fig11(seeds=None, stem="Fig11_live", width=4.6):
    path = f"{REPORTS}/live_latency_sweep.csv"
    data = list(csv.DictReader(fdata.git("show", f"{fdata.sha()}:{path}").stdout.splitlines()))
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(width, 2.4)
    gap = 0.12
    pw = (1 - 0.2 - gap - 0.03) / 2
    a1 = fg.add_axes([0.2 if width < 5 else 0.11, 0.2, pw if width < 5 else 0.36, 0.72])
    a2 = fg.add_axes([0.2 + pw + gap if width < 5 else 0.60, 0.2, pw if width < 5 else 0.36, 0.72])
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
    hs = [Line2D([0], [0], color=COLOR["covex"], lw=1.3, marker="o", ms=3), Line2D([0], [0], color=COLOR["mooncake-v3"], lw=1.3, marker="o", ms=3), Line2D([0], [0], color="#555", lw=1.2), Line2D([0], [0], color="#555", lw=1.2, ls="--")]
    V.legend_in(fg, a2, hs, [OURS, "Mooncake", "Live", "Emulated"], tag="Fig11", locs=["lower right", "lower left", "center right"])
    cap = ("Live testbed against the emulated network at three round-trip times on a 16-device fleet. "
           "For each system the solid line joins the live runs and the dashed line joins the emulated runs of the same cells, with one translucent band between them. "
           "Panel (b) shows gain in correct responses over device-only and panel (c) shows alert attainment. "
           "COVEX gains 55 to 60 responses at every round-trip time in both live and emulated runs against 22 to 30 for Mooncake. "
           "COVEX alert attainment stays between 0.67 and 0.74 while that of Mooncake varies between 0.48 and 0.69 with no consistent difference between live and emulated runs. Single seed.")
    return F.save(fg, stem, cap, rows, [4])
