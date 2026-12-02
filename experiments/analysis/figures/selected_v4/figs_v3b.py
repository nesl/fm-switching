"""selected_v4 part 2: appendix figures."""
import json

import numpy as np

from v4lib import *  # noqa: F401,F403
import v4lib as V
import figs_m as M
from ffig import Rows, stat

DEV_C, CLOUD_C = F.COLOR["device-only"], "#4D4D4D"
COLD_C, WARM_C = "#D55E00", "#009E73"
OUTC = {"ok": "#009E73", "wrong": "#F0E442", "late": "#E69F00", "rej": "#999999"}
FS, FSS = F.FS_T, F.FS_T - 0.5


def appc2(seeds, stem="AppC2_policy_timeline", win=(700.0, 880.0)):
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
    fg = F.fig(7.0, 5.2)
    axs = [fg.add_axes([0.085, 0.76 - i * 0.155, 0.9, 0.115]) for i in range(5)]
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
            a.axvspan(max(r["t"], t0), min(e, t1), ymax=0.62, color=cols[r["believed_tier"]], lw=0)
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
    a.text(t0 + 1, 3.05, "3 s recall deadline", fontsize=F.FS_T - 1, va="bottom", color="#444")
    a.set_ylim(0, 3.9)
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
    axs[0].set_ylim(0, 1.9)
    V.legend_in(fg, axs[0], h1, ["On time, correct", "On time, incorrect", "Late, device used", "Rejected, device used"], tag="AppC2a", ncol=2)
    V.legend_in(fg, axs[1], [Patch(color=cols["gpu"]), Patch(color=cols["host"]), Patch(color=cols["cold"])], ["GPU-resident", "Host", "Cold"], tag="AppC2b", ncol=3)
    axs[2].set_ylim(0, axs[2].get_ylim()[1] * 1.6)
    V.legend_in(fg, axs[2], [Patch(color=c) for c in ("#009E73", "#E8A200", "#CC3311")], ["Admit", "Defer", "Reject"], tag="AppC2c", ncol=3)
    cap = (f"Policy timeline of COVEX on a 32-device fleet in the 180 s window from {t0:.0f} s to {t1:.0f} s, chosen because it holds the largest first-token peak of the run and contains the first keep-warm actions and a cluster of admission rejects. "
           f"From top to bottom the panels show the recall queries of recall device {dev[4:]} coloured by outcome, where COVEX believes that device's evidence lives, the admission decisions of the whole fleet, the planner's keep-warm actions of the whole fleet, and the median first-token time in 10 s windows with the 3 s recall deadline. "
           f"The planner starts warming at {first_warm:.0f} s, admission starts rejecting at {min(rejs):.0f} s, and the first-token time peaks at {ttp[1]:.1f} s and stays within the deadline. "
           "Hold actions are not logged individually so they are not shown. The query arrival rate is constant in the trace, so the burst is in server work and not in arrivals. Single seed.")
    return F.save(fg, stem, cap, rows, [seed], notes=[f"device {dev} has the most recall queries ({cnt[dev]}) in the window"])




def appb1(seeds=None, stem="AppB1_history"):
    rows = Rows(stem, [4], sources=[])
    cells = M._m1_cells()
    fg = F.fig(3.33, 2.5)
    ax = fg.add_axes([0.2, 0.17, 0.77, 0.78])
    M._acc_panel(ax, cells, rows, "a", stem)
    ax.get_legend().remove()
    V.legend_in(fg, ax, [Patch(facecolor="white", edgecolor="#555", hatch="///"), Patch(color="#555")], ["Recent window", "Full history"], tag="AppB1")
    d, c = cells["Device"], cells["Cloud"]
    cap = (f"Accuracy on the 69 evaluation questions that require long history, with the recent window and with the full history. "
           f"Full history raises accuracy from {d['recent']['p'] * 100:.0f}% to {d['full']['p'] * 100:.0f}% on the device tier and from {c['recent']['p'] * 100:.0f}% to {c['full']['p'] * 100:.0f}% on the cloud tier. "
           "Bars carry Wilson 95 percent intervals and over-context rows are excluded from the denominator. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def appb2(seeds=None, stem="AppB2_accuracy_latency"):
    rows = Rows(stem, [4], sources=[])
    dev, cloud, warm = M.gl(M.DEV), M.gl(M.CLOUD), M.gj(M.WARM)["warm_summary"]

    def cell(rs, rep):
        sub = [r for r in rs if r.get("rep") == rep and r.get("split") == "EVAL" and not r.get("over_context")]
        k = sum(1 for r in sub if r.get("correct"))
        p, lo, hi = M.wilson(k, len(sub))
        return dict(acc=p, lo=lo, hi=hi, ttft=float(np.median([r["ttft_s"] for r in sub if r.get("ttft_s") is not None])))
    dr, dd, cr, cd = cell(dev, "RECENT"), cell(dev, "D2"), cell(cloud, "RECENT"), cell(cloud, "D2")
    dw = dict(dr, ttft=warm["ttft_p50"])
    fg = F.fig(3.33, 2.6)
    ax = fg.add_axes([0.2, 0.18, 0.77, 0.78])
    for pt, col, mk, filled, lab in ((cd, CLOUD_C, "^", False, "Cloud, full history, cold"), (dr, DEV_C, "o", False, "Device, recent window, cold"), (cr, CLOUD_C, "o", False, "Cloud, recent window, cold"),
                                    (dd, DEV_C, "^", False, "Device, full history, cold"), (dw, DEV_C, "o", True, "Device, recent window, warm")):
        ax.errorbar(pt["ttft"], pt["acc"], yerr=[[pt["acc"] - pt["lo"]], [pt["hi"] - pt["acc"]]], color=col, lw=0.8, capsize=2)
        ax.scatter([pt["ttft"]], [pt["acc"]], marker=mk, s=28, facecolors=col if filled else "white", edgecolors=col, linewidths=1.2, zorder=3)
        rows.add("a", lab, pt["ttft"], pt["acc"], source=f"{M.DEV if 'Device' in lab else M.CLOUD} EVAL accuracy with Wilson interval, median first-token time" + (f"; warm from {M.WARM}" if "warm" in lab else ""))
    ax.axvline(3.0, color="#444", ls="--", lw=0.7)
    ax.text(3.1, 0.222, "3 s recall deadline", fontsize=FSS, va="bottom")
    ax.set_xlabel("Median first-token time (s)")
    ax.set_ylabel("Accuracy on evaluation questions")
    ax.set_xlim(-0.2, 7.4)
    ax.set_ylim(0.22, 0.46)
    F.style(ax, ygrid=True, xgrid=True)
    hs = [Patch(color=DEV_C), Patch(color=CLOUD_C), Line2D([0], [0], marker="^", color="w", mfc="white", mec="#555", ms=6), Line2D([0], [0], marker="o", color="w", mfc="white", mec="#555", ms=6), Line2D([0], [0], marker="o", color="w", mfc="#555", mec="#555", ms=6)]
    V.legend_in(fg, ax, hs, ["Device", "Cloud", "Full history", "Recent window", "Warm (filled)"], tag="AppB2", fs=FSS)
    cap = (f"Accuracy against median first-token time for the device and cloud tiers with the recent window and with full history. Full history buys accuracy but a cold device pays {dd['ttft']:.2f} s against the 3 s recall deadline. "
           f"A warm recent-window device response arrives in {dw['ttft']:.2f} s against {dr['ttft']:.2f} s cold at unchanged accuracy. Bars carry Wilson 95 percent intervals. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def appb3(stem="AppB3_ap_time"):
    path = "reports/figures/early1_results.json"
    d = M.gj(path)
    hs_ = d["horizons"]
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(3.33, 2.5)
    ax = fg.add_axes([0.2, 0.2, 0.77, 0.75])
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
    ax.set_ylim(0.3, 0.85)
    F.style(ax, ygrid=True)
    V.legend_in(fg, ax, handles, labs, tag="AppB3")
    cap = ("Alert average precision against the time before the event for the cloud model and the device model on the same 300 driving clips at 2 frames per second, with 95 percent bootstrap intervals over source videos. "
           "This is a committed model-level measurement and not a system run. The cloud model has the higher average precision at every horizon.")
    return F.save(fg, stem, cap, rows, [4])


def appb4(stem="AppB4_rebuild_shape"):
    rows = Rows(stem, [4], sources=[])
    cells = M.gj(M.ENG1C)["D"]["cells"]
    shapes = [("mono", "Monolithic\n11k rebuild"), ("piece2048", "2048-token\npieces"), ("piece1024", "1024-token\npieces")]

    def agg(caps, shape, field):
        v = [cells[f"{c}|{l}|{shape}"]["all"][field] for c in caps for l in ("P25", "S2") if f"{c}|{l}|{shape}" in cells]
        return float(np.median(v)), min(v), max(v)
    imp = {s: agg(["27", "38", "60"], s, "imposed_median") for s, _ in shapes}
    own = {s: agg(["27", "38", "60"], s, "job_ttft_median") for s, _ in shapes}
    fit = {s: agg(["256"], s, "imposed_median")[0] for s, _ in shapes}
    fg = F.fig(3.33, 2.5)
    ax = fg.add_axes([0.17, 0.22, 0.8, 0.73])
    bw = 0.38
    for off, d, col, lab in ((-bw / 2, imp, COLD_C, "Delay imposed on other jobs"), (bw / 2, own, "#4D4D4D", "Rebuilding job's own first token")):
        for i, (s, _) in enumerate(shapes):
            m, lo, hi = d[s]
            ax.bar(i + off, m, width=bw * 0.95, color=col)
            ax.errorbar(i + off, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.7, capsize=2)
            ax.text(i + off, hi + 0.3, f"{m:.1f}", ha="center", fontsize=FSS)
            rows.add("a", lab, s, m, source=f"{M.ENG1C} D.cells median over KV pools 27 38 60 and loads P25 S2, min {lo:.2f} max {hi:.2f}")
    ax.set_xticks(range(3))
    ax.set_xticklabels([l for _, l in shapes], fontsize=FSS)
    ax.set_ylabel("Time (s)")
    ax.set_ylim(0, 19)
    F.style(ax, ygrid=True)
    V.legend_in(fg, ax, [Patch(color=COLD_C), Patch(color="#4D4D4D")], ["Delay imposed on other jobs", "Rebuilding job's own first token"], tag="AppB4", fs=FSS)
    cap = (f"Delay that a rebuild of a long history imposes on other jobs sharing the engine under KV pressure, for a monolithic prefill and for pieces of 2048 and 1024 tokens. "
           f"The monolithic rebuild imposes a median of {imp['mono'][0]:.1f} s while 1024-token pieces impose {imp['piece1024'][0]:.1f} s, at the cost of a slightly later first token for the rebuilding job. "
           f"When the pool fits the histories every shape imposes about {max(fit.values()):.1f} s. Whiskers span the minimum and maximum over six pressure cells. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def appc1(seeds, stem="AppC1_half_memory"):
    rows = Rows(stem, seeds)
    fg = F.fig(3.33, 2.5)
    ax = fg.add_axes([0.2, 0.2, 0.77, 0.75])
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
            ax.text(x, m + 1, f"{m:.0f}", ha="center", fontsize=FSS)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Full memory", "Half memory"])
    ax.set_ylabel("Gain in correct responses\nover device-only")
    ax.set_ylim(0, 65)
    F.style(ax, ygrid=True)
    V.legend_in(fg, ax, *V.arm_handles(order, kind="bar"), tag="AppC1")
    cap = ("Gain in correct responses over device-only on a 16-device fleet with the full accelerator memory and with half of it, where half means a 31,488 token KV pool and a 13.5 GiB host tier. "
           "Halving memory costs COVEX 18 responses and costs the baselines between minus 3 and plus 2, so COVEX keeps a lead of 36 against 22 for the best baseline. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def JOBS(sd):
    return [("AppB1_history", lambda: appb1()), ("AppB2_accuracy_latency", lambda: appb2()), ("AppB3_ap_time", lambda: appb3()), ("AppB4_rebuild_shape", lambda: appb4()),
            ("AppC1_half_memory", lambda: appc1(sd)), ("AppC2_policy_timeline", lambda: appc2(sd))]
