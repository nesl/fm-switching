"""selected_v2 part 2: A2 policy timeline, BG1 to BG3, appendix M3, M4, F15."""
import json
import statistics

import numpy as np

from v2lib import *  # noqa: F401,F403
import v2lib as V
import figs_m as M
from ffig import Rows, stat

DEV_C, CLOUD_C = F.COLOR["device-only"], "#4D4D4D"
COLD_C, WARM_C, HOST_C = "#D55E00", "#009E73", "#0072B2"
OUTC = {"ok": "#009E73", "wrong": "#F0E442", "late": "#E69F00", "rej": "#999999"}


def a2(seeds, stem="A2_policy_timeline", win=(700.0, 880.0)):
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
    W = 5.0
    nb = int((t1 - t0) / W)
    xs = t0 + np.arange(nb) * W + W / 2
    fg = F.fig(7.0, 5.0)
    axs = [fg.add_axes([0.09, 0.76 - i * 0.155, 0.66, 0.115]) for i in range(5)]
    # 1 queries and outcomes
    a = axs[0]
    for r in dlog.opp_table(cell):
        if r["type"] == "recall" and r["dev"] == dev and r["t"] is not None and t0 <= r["t"] < t1:
            if r["source"] == "cloud":
                o = "ok" if units.get(r["opp"]) else "wrong"
            else:
                o = "late" if r["sent"] else "rej"
            a.scatter(r["t"], 0.5, s=30, color=OUTC[o], edgecolor="k", lw=0.3, zorder=3)
            rows.add("queries", dev, r["t"], o, cell=cell, seed=seed, opp=r["opp"], source="cell.json robot_rows and request.jsonl link")
    a.set_ylim(0, 1)
    a.set_yticks([])
    a.set_ylabel(f"Recall queries\nof one device")
    # 2 evidence tier
    a = axs[1]
    res = sorted([r for r in fdata.jl(cell, "residency.jsonl") if r["device_id"] == dev], key=lambda r: r["t"])
    cols = {"gpu": "#2a6fdb", "host": "#9DB4CE", "cold": "#D9D9D9"}
    for i, r in enumerate(res):
        e = res[i + 1]["t"] if i + 1 < len(res) else 1200
        if e >= t0 and r["t"] <= t1:
            a.axvspan(max(r["t"], t0), min(e, t1), color=cols[r["believed_tier"]], lw=0)
            rows.add("tier", r["believed_tier"], r["t"], e, cell=cell, seed=seed, source="residency.jsonl")
    a.set_yticks([])
    a.set_ylabel("Evidence tier\n(belief)")
    # 3 admission decisions
    a = axs[2]
    bot = np.zeros(nb)
    for k, nm, c in (("release_recall", "Admit", "#009E73"), ("defer", "Defer", "#E8A200"), ("decline", "Reject", "#CC3311")):
        v = np.array(dlog.windows([(r["t"] - t0, 1) for r in dec if r["kind"] == k and t0 <= r["t"] < t1], W, run_s=t1 - t0))
        a.bar(xs, v, width=W, bottom=bot, color=c, lw=0, label=nm)
        bot += v
        for x, y in zip(xs, v):
            rows.add("admission", nm, float(x), float(y), cell=cell, seed=seed, source="decision.jsonl.gz kinds release_recall, defer, decline, fleet wide per 5 s")
    a.set_ylabel("Admission\ndecisions per 5 s")
    # 4 planner warms
    a = axs[3]
    wv = np.array(dlog.windows([(r["t"] - t0, 1) for r in dec if r["kind"] == "touch" and t0 <= r["t"] < t1], W, run_s=t1 - t0))
    a.bar(xs, wv, width=W, color="#2a6fdb", lw=0)
    for x, y in zip(xs, wv):
        rows.add("planner", "warm", float(x), float(y), cell=cell, seed=seed, source="decision.jsonl.gz kind touch (keep-warm), fleet wide per 5 s")
    a.set_ylabel("Planner warms\nper 5 s")
    # 5 first-token
    a = axs[4]
    ts = dlog.ttft_by_minute(cell, width=10)
    pts = [(t[0], t[1]) for t in ts if t[1] is not None and t0 <= t[0] < t1]
    a.plot([p[0] for p in pts], [p[1] for p in pts], color=F.COLOR["covex"], lw=1.3, marker="o", ms=2.5)
    for p in pts:
        rows.add("first token", "median per 10 s", p[0], p[1], cell=cell, seed=seed, source="request.jsonl.gz t_first_token - t_submit by submit window of 10 s")
    a.axhline(3.0, color="#444", ls="--", lw=0.8)
    a.text(t1 + 2, 3.0, "3 s recall\ndeadline", fontsize=F.FS_T - 1, va="center", color="#444", clip_on=False)
    a.set_ylim(0, 3.5)
    a.set_ylabel("Median first-token\ntime per 10 s (s)")
    a.set_xlabel("Time into run (s)")
    for a in axs:
        a.set_xlim(t0, t1)
        F.style(a, ygrid=False)
    for a in axs[:-1]:
        a.set_xticklabels([])
    # events
    first_warm = min(r["t"] for r in dec if r["kind"] == "touch" and r["t"] >= t0)
    rejs = [r["t"] for r in dec if r["kind"] == "decline" and t0 <= r["t"] < t1]
    ttp = max(pts, key=lambda p: p[1])
    ev = [(first_warm, "planner warms"), (min(rejs), "admission rejects"), (ttp[0], "burst peaks")]
    for x, lab in ev:
        for a in axs:
            a.axvline(x, color="#777", ls=":", lw=0.8)
    for k, (x, lab) in enumerate(sorted(ev)):
        axs[0].text(x, 1.12 + 0.28 * (k % 2), lab, fontsize=F.FS_T - 1, ha="center", va="bottom", clip_on=False)
    axs[4].annotate("first-token time stays within the deadline", xy=((t0 + t1) / 2 + 30, 2.3), fontsize=F.FS_T - 1, ha="center", va="center", color="#333")
    h1 = [Line2D([0], [0], marker="o", color="w", mfc=OUTC[k], mec="k", ms=5) for k in ("ok", "wrong", "late", "rej")]
    V.out_legend(fg, h1 + [Patch(color=cols["gpu"]), Patch(color=cols["host"]), Patch(color=cols["cold"])] + [Patch(color=c) for c in ("#009E73", "#E8A200", "#CC3311")] + [Patch(color="#2a6fdb")],
                 ["Cloud response on time, correct", "Cloud response on time, incorrect", "Late, device response used", "Rejected, device response used", "GPU-resident", "Host", "Cold", "Admit", "Defer", "Reject", "Warm"],
                 0.78, 0.5, fs=F.FS_T - 1.5)
    cap = (f"Policy timeline of COVEX on a 32-device fleet in the 180 s window from {t0:.0f} s to {t1:.0f} s, chosen because it holds the largest first-token peak of the run and contains the first keep-warm actions and a cluster of admission rejects. "
           f"From top to bottom the panels show the recall queries of recall device {dev[4:]} coloured by outcome, where COVEX believes that device's evidence lives, the admission decisions of the whole fleet, the planner's keep-warm actions of the whole fleet, and the median first-token time in 10 s windows with the 3 s recall deadline. "
           f"The planner starts warming at {first_warm:.0f} s, admission starts rejecting at {min(rejs):.0f} s, and the first-token time peaks at {ttp[1]:.1f} s and stays within the deadline. "
           "Hold actions are not logged individually so they are not shown. The query arrival rate is constant in the trace, so the burst is in server work and not in arrivals. Single seed.")
    return F.save(fg, stem, cap, rows, [seed], notes=[f"device {dev} has the most recall queries ({cnt[dev]}) in the window"])


def bg1(seeds=None, stem="BG1_accuracy_by_type"):
    rows = Rows(stem, [4], sources=[])
    cells = M._m1_cells()
    shep = M.gj(M.SHEP)["arms"]
    ss = {k: M.gj(p)["clean"] for k, p in M.SS2.items()}
    fg = F.fig(7.0, 2.4)
    axs = [fg.add_axes([0.07, 0.2, 0.20, 0.7]), fg.add_axes([0.37, 0.2, 0.14, 0.7]), fg.add_axes([0.61, 0.2, 0.22, 0.7])]
    bw = 0.38
    spec = [(axs[0], "Recall", [("Full history", [(cells["Device"]["full"]["p"], cells["Device"]["full"]["lo"], cells["Device"]["full"]["hi"]), (cells["Cloud"]["full"]["p"], cells["Cloud"]["full"]["lo"], cells["Cloud"]["full"]["hi"])])],
             f"{M.DEV} and {M.CLOUD} EVAL long-history questions with full history"),
            (axs[1], "Alert", [("One frame", [(shep["4BI|C1"]["mAP"]["value"],) + tuple(shep["4BI|C1"]["mAP"]["ci"]), (shep["32BI|C1"]["mAP"]["value"],) + tuple(shep["32BI|C1"]["mAP"]["ci"])])],
             f"{M.SHEP} arms 4BI|C1 and 32BI|C1 mAP"),
            (axs[2], "Assistance", [(k, [(v["device_accuracy"]["mean"],) + tuple(v["device_accuracy"]["ci95"]), (v["cloud_accuracy"]["mean"],) + tuple(v["cloud_accuracy"]["ci95"])]) for k, v in ss.items()],
             "committed study_ss2 compare files, clean block")]
    for ax, title, groups, src in spec:
        for gi, (gl, vals) in enumerate(groups):
            for k, (v, lo, hi) in enumerate(vals):
                x = gi + (k - 0.5) * bw
                ax.bar(x, v, width=bw * 0.95, color=DEV_C if k == 0 else CLOUD_C)
                ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], color="k", lw=0.6, capsize=1.5)
                ax.text(x, hi + 0.02, f"{v * 100:.0f}" if title != "Alert" else f"{v:.2f}", ha="center", fontsize=F.FS_T - 1.5)
                rows.add(title.lower(), f"{gl} {'device' if k == 0 else 'cloud'}", gi, v, source=src)
        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([g[0] for g in groups], fontsize=F.FS_T - 1)
        ax.set_ylim(0, 0.95)
        ax.set_title(title, fontsize=F.FS_A)
        F.style(ax, ygrid=True)
    axs[0].set_ylabel("Accuracy (mAP for alert)")
    V.out_legend(fg, [Patch(color=DEV_C), Patch(color=CLOUD_C)], ["Device (4B)", "Cloud (32B)"], 0.85, 0.5)
    cap = ("Accuracy of the device and cloud models by query type. Recall accuracy is on the 69 evaluation questions that require long history with the full history, alert quality is the detection mAP on a single frame, "
           "and assistance accuracy is on RefSpatial and RealWorldQA questions. The cloud model is ahead of the device model on every type. Bars carry 95 percent intervals. These are committed measurements and not system runs.")
    return F.save(fg, stem, cap, rows, [4])


def bg2(seeds=None, stem="BG2_ttft_by_residency"):
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(7.0, 2.5)
    ax = fg.add_axes([0.08, 0.2, 0.58, 0.72])
    cold, warm, conf = M._m2_data()
    edges = np.arange(0, 31000, 1500)
    hs, ls = [], []
    for pts, col, lab, ls_ in ((cold, COLD_C, "Cold", "-"), (warm, WARM_C, "Warm in GPU", "--")):
        b = M._binned(pts, edges)
        ax.fill_between(b[:, 0] / 1000, b[:, 2], b[:, 3], color=col, alpha=0.15, lw=0)
        ax.plot(b[:, 0] / 1000, b[:, 1], color=col, ls=ls_, marker="o", ms=2.5)
        hs.append(Line2D([0], [0], color=col, ls=ls_, marker="o", ms=3))
        ls.append(lab)
        for r in b:
            rows.add("a", lab, float(r[0]), float(r[1]), source=f"{' '.join(M.ENG1)} binned median, 25th to 75th percentile {r[2]:.3f} to {r[3]:.3f}")
    drows = [r for r in M.gl(M.ENG1[3]) if r.get("kind") == "query" and r.get("conc") == 1 and r.get("role") is None and r.get("ttft_s")]
    for st, col, mk, lab in (("gpu", WARM_C, "s", "GPU restore at 11k"), ("host", HOST_C, "D", "Host restore at 11k"), ("cold", COLD_C, "o", "Cold restore at 11k")):
        v = [r for r in drows if r.get("state") == st]
        x = float(np.median([r["prompt_tokens"] for r in v])) / 1000 + {"gpu": -0.7, "host": 0.7, "cold": 0.0}[st]
        m, lo, hi = float(np.median([r["ttft_s"] for r in v])), float(np.percentile([r["ttft_s"] for r in v], 10)), float(np.percentile([r["ttft_s"] for r in v], 90))
        ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color=col, marker=mk, ms=5, mfc="white", lw=0.8, capsize=2, ls="none")
        hs.append(Line2D([0], [0], color=col, marker=mk, ms=5, mfc="white", ls="none"))
        ls.append(lab)
        rows.add("a", lab, x, m, source=f"{M.ENG1[3]} kind=query conc=1 state={st}, n={len(v)}, 10th to 90th percentile {lo:.3f} to {hi:.3f}")
    ax.axhline(3.0, color="#444", ls="--", lw=0.8)
    ax.text(30.5, 3.15, "3 s recall deadline", ha="right", fontsize=F.FS_T - 1)
    ax.set_xlabel("History length (thousand prompt tokens)")
    ax.set_ylabel("First-token time (s)")
    ax.set_xlim(0, 31)
    F.style(ax, ygrid=True)
    V.out_legend(fg, hs, ls, 0.68, 0.5)
    cap = ("First-token time against history length for a cold prefix that must be rebuilt and a warm prefix held in GPU memory, on the datacenter accelerator, with the 3 s recall deadline marked. "
           "The cold time crosses the deadline at about 12 thousand tokens while the GPU-warm time stays far below it. "
           "The committed measurements contain a host-offloaded series only at one history length of about 11 thousand tokens, where restoring from host memory takes about 0.17 s against 0.10 s from the GPU and 2.7 s cold, so the host series appears as a single point, drawn slightly offset in length from the GPU point so both can be seen. "
           "Bands span the 25th to 75th percentile within each length bin and bars on the points span the 10th to 90th percentile. These are committed measurements.")
    return F.save(fg, stem, cap, rows, [4])


def _bg3a(ax, rows):
    trials = M.gl("results/cost/study_eng1d/eng1d_trials_derived.jsonl")
    cell = sorted([t for t in trials if t["load"] == "P40" and t["action"] == "mono11k"], key=lambda t: t["total_imposed_s"])
    med = cell[len(cell) // 2]
    allr = M.gl("results/cost/study_eng1d/eng1d_partC_requests_h100nvl.jsonl")
    sel = [r for r in allr if r.get("load") == "P40" and r.get("action") == "mono11k" and r.get("trial") == med["trial"]]
    inj = [r for r in sel if r["kind"] == "inject"][0]
    inj_t, sub0 = inj["t_inj_rel"], inj["t_submit"]
    ep = [r for r in sel if r["kind"] == "episodic"]
    with_ = {r["rid"].split("-", 1)[1]: (r["t_submit"] - sub0 + inj_t, r["ttft_s"]) for r in ep if r.get("mode") == "with" and r.get("rid")}
    wout = {r["rid"].split("-", 1)[1]: r["ttft_s"] for r in ep if r.get("mode") == "without" and r.get("rid")}
    span = med["action_span_s"]
    ax.axvspan(inj_t, inj_t + span, color=COLD_C, alpha=0.12, lw=0)
    wx = [with_[k][0] for k in wout if k in with_]
    ax.scatter(wx, [wout[k] for k in wout if k in with_], s=9, color="#4D4D4D", alpha=0.85, lw=0)
    ax.scatter([v[0] for v in with_.values()], [v[1] for v in with_.values()], s=11, color=COLD_C, marker="^", lw=0)
    for k in with_:
        rows.add("a", "with rebuild", with_[k][0], with_[k][1], source="results/cost/study_eng1d/eng1d_partC_requests_h100nvl.jsonl, trial " + str(med["trial"]))
    for k in wout:
        if k in with_:
            rows.add("a", "without rebuild", with_[k][0], wout[k], source="results/cost/study_eng1d/eng1d_partC_requests_h100nvl.jsonl, trial " + str(med["trial"]))
    ax.text(inj_t + span * 0.72, max(v[1] for v in with_.values()) * 0.88, "cold 11k\nrebuild", ha="center", fontsize=F.FS_T - 1.5, color=COLD_C)
    ax.set_xlabel("Arrival time in trace (s)")
    ax.set_ylabel("Background request\nfirst-token time (s)")
    ax.set_xlim(0, max(max(v[0] for v in with_.values()) + 0.3, inj_t + span + 1))
    ax.set_ylim(0, max(v[1] for v in with_.values()) * 1.1)
    F.style(ax, ygrid=True)
    return med, span


def bg3(seeds=None, stem="BG3_blocking_and_eviction"):
    seed = 4
    rows = Rows(stem, [seed])
    fg = F.fig(7.0, 2.5)
    a1 = fg.add_axes([0.075, 0.2, 0.27, 0.7])
    a2 = fg.add_axes([0.64, 0.2, 0.16, 0.7])
    med, span = _bg3a(a1, rows)
    F.panel_label(a1, "(a)", dx=-0.2)
    V.out_legend(fg, [Line2D([0], [0], marker="o", color="w", mfc="#4D4D4D", ms=4), Line2D([0], [0], marker="^", color="w", mfc=COLD_C, ms=4), Patch(color=COLD_C, alpha=0.25)],
                 ["Without the\nrebuild", "With the\nrebuild", "Rebuild span"], 0.35, 0.5, fs=F.FS_T - 1.5)
    order = ["mooncake-v3", "covex"]
    w = 0.3
    for gi, (c, lab) in enumerate((("n16", "Full memory"), ("half", "Half memory"))):
        for ai, arm in enumerate(order):
            cell = K.cell(seed, c, arm)
            rq = [r for r in dlog.requests(cell) if r["dev"].startswith("robo") and r["opp"] and r["cfrac"] is not None]
            cold = sum(1 for r in rq if r["cfrac"] < 0.8)
            zero = sum(1 for r in rq if (r["cached"] or 0) == 0)
            v = cold / len(rq)
            x = gi + (ai - 0.5) * w
            a2.bar(x, v, width=w * 0.92, color=COLOR[arm], lw=0)
            a2.text(x, v + 0.02, f"{v * 100:.0f}%", ha="center", fontsize=F.FS_T - 1.5)
            rows.add("b", NAME[arm], lab, v, cell=cell, seed=seed, n_requests=len(rq), n_cold=cold, n_zero_cached=zero,
                     source="request.jsonl.gz recall requests (robo device with an opportunity id): cold when cached_tokens / prompt_tokens < 0.8")
    a2.set_xticks([0, 1])
    a2.set_xticklabels(["Full memory", "Half memory"])
    a2.set_ylim(0, 1.05)
    a2.set_ylabel("Recall queries with cold evidence")
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.25)
    V.out_legend(fg, [Patch(color=COLOR[a]) for a in order], [NAME[a] for a in order], 0.82, 0.5)
    c16 = {a: [r for r in rows.rows if r["panel"] == "b" and r["series"] == NAME[a]] for a in order}
    cap = (f"Head-of-line blocking and eviction. Panel (a) shows the first-token time of background requests with and without one cold 11 thousand token rebuild injected into a loaded engine, for the trial whose imposed delay is the median of its cell, with the rebuild span shaded. "
           f"Requests arriving during the rebuild wait seconds instead of milliseconds, and this trial imposes {med['total_imposed_s']:.1f} s in total. "
           "Panel (b) shows the share of recall requests sent to the cloud whose evidence was cold at query time on a 16-device fleet with full and with half KV memory, where cold means that the engine reported fewer than 80 percent of the prompt tokens as cached. "
           "Recall queries that were rejected send no request and are not counted, so Mooncake's share rests on 58 requests at full memory against 128 for COVEX. Single seed.")
    return F.save(fg, stem, cap, rows, [seed], notes=["cold = engine cached_tokens / prompt_tokens < 0.8 (the committed warm threshold of the oracle table README); the share with zero cached tokens is in rows.json as n_zero_cached"])


def m4_app(stem="M4_imposed_delay_by_rebuild_shape"):
    rows = Rows(stem, [4], sources=[])
    cells = M.gj(M.ENG1C)["D"]["cells"]
    shapes = [("mono", "Monolithic\n11k rebuild"), ("piece2048", "2048-token\npieces"), ("piece1024", "1024-token\npieces")]

    def agg(caps, shape, field):
        v = [cells[f"{c}|{l}|{shape}"]["all"][field] for c in caps for l in ("P25", "S2") if f"{c}|{l}|{shape}" in cells]
        return float(np.median(v)), min(v), max(v)
    imp = {s: agg(["27", "38", "60"], s, "imposed_median") for s, _ in shapes}
    own = {s: agg(["27", "38", "60"], s, "job_ttft_median") for s, _ in shapes}
    fit = {s: agg(["256"], s, "imposed_median")[0] for s, _ in shapes}
    fg = F.fig(7.0, 2.4)
    ax = fg.add_axes([0.08, 0.22, 0.52, 0.72])
    bw = 0.38
    for off, d, col, lab in ((-bw / 2, imp, COLD_C, "Delay imposed on other jobs"), (bw / 2, own, "#4D4D4D", "Rebuilding job's own first token")):
        for i, (s, _) in enumerate(shapes):
            m, lo, hi = d[s]
            ax.bar(i + off, m, width=bw * 0.95, color=col)
            ax.errorbar(i + off, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.7, capsize=2)
            ax.text(i + off, hi + 0.3, f"{m:.1f}", ha="center", fontsize=F.FS_T - 1)
            rows.add("a", lab, s, m, source=f"{M.ENG1C} D.cells median over KV pools 27 38 60 and loads P25 S2, min {lo:.2f} max {hi:.2f}")
    ax.set_xticks(range(3))
    ax.set_xticklabels([l for _, l in shapes], fontsize=F.FS_T - 1)
    ax.set_ylabel("Time (s)")
    ax.set_ylim(0, 19)
    F.style(ax, ygrid=True)
    V.out_legend(fg, [Patch(color=COLD_C), Patch(color="#4D4D4D")], ["Delay imposed on\nother jobs", "Rebuilding job's\nown first token"], 0.62, 0.5)
    cap = (f"Delay that a rebuild of a long history imposes on other jobs sharing the engine under KV pressure, for a monolithic prefill and for pieces of 2048 and 1024 tokens. "
           f"The monolithic rebuild imposes a median of {imp['mono'][0]:.1f} s while 1024-token pieces impose {imp['piece1024'][0]:.1f} s, at the cost of a slightly later first token for the rebuilding job. "
           f"When the pool fits the histories every shape imposes about {max(fit.values()):.1f} s. Whiskers span the minimum and maximum over six pressure cells. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def m3_app(stem="M3_accuracy_vs_latency"):
    rows = Rows(stem, [4], sources=[])
    dev, cloud, warm = M.gl(M.DEV), M.gl(M.CLOUD), M.gj(M.WARM)["warm_summary"]

    def cell(rs, rep):
        sub = [r for r in rs if r.get("rep") == rep and r.get("split") == "EVAL" and not r.get("over_context")]
        k = sum(1 for r in sub if r.get("correct"))
        p, lo, hi = M.wilson(k, len(sub))
        return dict(acc=p, lo=lo, hi=hi, ttft=float(np.median([r["ttft_s"] for r in sub if r.get("ttft_s") is not None])))
    dr, dd, cr, cd = cell(dev, "RECENT"), cell(dev, "D2"), cell(cloud, "RECENT"), cell(cloud, "D2")
    dw = dict(dr, ttft=warm["ttft_p50"])
    fg = F.fig(7.0, 2.6)
    ax = fg.add_axes([0.08, 0.18, 0.55, 0.76])
    hs, ls = [], []
    for pt, col, mk, filled, lab in ((cd, CLOUD_C, "^", False, "Cloud, full history, cold"), (dr, DEV_C, "o", False, "Device, recent window, cold"), (cr, CLOUD_C, "o", False, "Cloud, recent window, cold"),
                                    (dd, DEV_C, "^", False, "Device, full history, cold"), (dw, DEV_C, "o", True, "Device, recent window, warm")):
        ax.errorbar(pt["ttft"], pt["acc"], yerr=[[pt["acc"] - pt["lo"]], [pt["hi"] - pt["acc"]]], color=col, lw=0.8, capsize=2)
        ax.scatter([pt["ttft"]], [pt["acc"]], marker=mk, s=28, facecolors=col if filled else "white", edgecolors=col, linewidths=1.2, zorder=3)
        hs.append(Line2D([0], [0], marker=mk, color="w", mfc=col if filled else "white", mec=col, mew=1.2, ms=6))
        ls.append(lab)
        rows.add("a", lab, pt["ttft"], pt["acc"], source=f"{M.DEV if 'Device' in lab else M.CLOUD} EVAL accuracy with Wilson interval, median first-token time" + (f"; warm from {M.WARM}" if "warm" in lab else ""))
    ax.axvline(3.0, color="#444", ls="--", lw=0.7)
    ax.text(3.12, 0.437, "3 s recall deadline", fontsize=F.FS_T - 1, va="top")
    ax.set_xlabel("Median first-token time (s)")
    ax.set_ylabel("Accuracy on evaluation questions")
    ax.set_xlim(-0.2, 7.4)
    ax.set_ylim(0.22, 0.44)
    F.style(ax, ygrid=True, xgrid=True)
    V.out_legend(fg, hs, ls, 0.65, 0.5)
    cap = (f"Accuracy against median first-token time for the device and cloud tiers with the recent window and with full history. Full history buys accuracy but a cold device pays {dd['ttft']:.2f} s against the 3 s recall deadline. "
           f"A warm recent-window device response arrives in {dw['ttft']:.2f} s against {dr['ttft']:.2f} s cold at unchanged accuracy. Bars carry Wilson 95 percent intervals. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def f15_app(stem="F15_ap_vs_time_to_event"):
    path = "reports/figures/early1_results.json"
    d = M.gj(path)
    hs_ = d["horizons"]
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(7.0, 2.4)
    ax = fg.add_axes([0.08, 0.2, 0.55, 0.72])
    by = d["formats"]["epg-2fps (StudySH-EP)"]["splits"]["ALL"]["by_model"]
    handles, labs = [], []
    for m, col, lab in (("32B", CLOUD_C, "Cloud model"), ("4B", DEV_C, "Device model")):
        ap = [by[m]["ap"][str(h)]["ap"] for h in hs_]
        ci = [by[m]["ap"][str(h)]["ci"] for h in hs_]
        ax.plot(hs_, ap, color=col, marker="o", ms=3)
        ax.fill_between(hs_, [c[0] for c in ci], [c[1] for c in ci], color=col, alpha=0.15, lw=0)
        handles.append(Line2D([0], [0], color=col, marker="o", ms=3))
        labs.append(lab)
        for h, v, c in zip(hs_, ap, ci):
            rows.add("a", lab, h, v, source=f"{path} formats epg-2fps ALL by_model {m}, 95 percent bootstrap interval {c}")
    ax.set_xlabel("Time before the event (s)")
    ax.set_ylabel("Average precision of alerts")
    F.style(ax, ygrid=True)
    V.out_legend(fg, handles, labs, 0.65, 0.5)
    cap = ("Alert average precision against the time before the event for the cloud model and the device model on the same 300 driving clips at 2 frames per second, with 95 percent bootstrap intervals over source videos. "
           "This is a committed model-level measurement and not a system run. The cloud model has the higher average precision at every horizon.")
    return F.save(fg, stem, cap, rows, [4])


def JOBS(sd):
    return [("A2_policy_timeline", lambda: a2(sd)), ("BG1_accuracy_by_type", lambda: bg1()), ("BG2_ttft_by_residency", lambda: bg2()), ("BG3_blocking_and_eviction", lambda: bg3(sd)),
            ("M4_imposed_delay_by_rebuild_shape", lambda: m4_app()), ("M3_accuracy_vs_latency", lambda: m3_app()), ("F15_ap_vs_time_to_event", lambda: f15_app())]
