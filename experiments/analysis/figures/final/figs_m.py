"""Committed-measurement figures (M-series, F16) rebuilt from the committed source files named in each stem's earlier caption.
Read-only: files are read with git show from the pinned origin/main sha. Paper terms and current deadlines (recall 3 s, assistance 2 s, alert 1 s)."""
import json
import math

import numpy as np
from matplotlib.patches import Patch

import fdata
import ffig as F
from ffig import COLOR, Rows

DEV_C, CLOUD_C = COLOR["device-only"], "#4D4D4D"
WARM_C, COLD_C = "#009E73", "#D55E00"
LH_DEF = "results/orchestration/live2/lh_req/lh_req_definition.json"
DEV = "results/sember/study_orin_rec/orin_rec_part2.jsonl"
CLOUD = "results/sember/study_acc2/acc2_requests.jsonl"
ANA = "results/sember/study_orin_rec/orin_rec_part2_analysis.json"
WARM = "results/sember/study_orin_rec/orin_rec_warm_meta.json"
ENG1 = [f"results/cost/study_eng1/eng1_part{p}_requests_h100nvl.jsonl" for p in "ABCD"]
CONF = "results/orchestration/live2/v5/engine_actions_32b_confirmation_m2.json"
ENG1C = "results/cost/study_eng1c/eng1c_results.json"
SHEP = "results/dashcam/study_sh_ep/sh_ep_results.json"
SS2 = {"RefSpatial": "results/casestudy/study_ss2/refspatial_compare.json", "RealWorldQA": "results/casestudy/study_ss2/realworldqa_compare.json"}


def raw(path):
    r = fdata.git("show", f"{fdata.sha()}:{path}")
    if r.returncode != 0:
        raise FileNotFoundError(path)
    return r.stdout


def gj(path):
    return json.loads(raw(path))


def gl(path):
    return [json.loads(l) for l in raw(path).splitlines() if l.strip()]


def wilson(k, n, z=1.959964):
    if n == 0:
        return 0, 0, 0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h


def _acc(data, rep, ids, lh=True, split="EVAL"):
    sub = [r for r in data if r["rep"] == rep and r["split"] == split and (r["question_id"].lower() in ids if lh else True)]
    ans = [r for r in sub if not r.get("over_context")]
    k = sum(1 for r in ans if r.get("correct"))
    p, lo, hi = wilson(k, len(ans))
    return dict(k=k, n=len(ans), p=p, lo=lo, hi=hi, oc=len(sub) - len(ans))


def _m1_cells():
    ids = set(x.lower() for x in gj(LH_DEF)["lh_req_question_ids"])
    dev, cloud = gl(DEV), gl(CLOUD)
    want = gj(ANA)["accuracy_by_rep_split_wilson95"]
    for rep in ("RECENT", "D2"):
        c = _acc(dev, rep, ids, lh=False)
        assert (c["k"], c["n"]) == (want[f"{rep}_EVAL"]["k"], want[f"{rep}_EVAL"]["n"]), "positive control failed"
    return {t: {rk: _acc(d, rv, ids) for rk, rv in (("recent", "RECENT"), ("full", "D2"))} for t, d in (("Device", dev), ("Cloud", cloud))}


def _acc_panel(ax, cells, rows, panel, stem):
    bw = 0.4
    for gi, t in enumerate(("Device", "Cloud")):
        col = DEV_C if t == "Device" else CLOUD_C
        for k, rk in enumerate(("recent", "full")):
            c = cells[t][rk]
            x = gi * 1.3 + (k - 0.5) * bw
            ax.bar(x, c["p"], width=bw * 0.95, color=col if rk == "full" else "white", edgecolor=col, hatch="///" if rk == "recent" else None, lw=0.8)
            ax.errorbar(x, c["p"], yerr=[[c["p"] - c["lo"]], [c["hi"] - c["p"]]], color="k", lw=0.7, capsize=2)
            ax.text(x, c["hi"] + 0.02, f"{c['p'] * 100:.0f}%", ha="center", fontsize=F.FS_T - 1)
            rows.add(panel, f"{t} {rk}", gi, c["p"], cell=None, source=f"{DEV if t == 'Device' else CLOUD} EVAL LH-REQ, k={c['k']} n={c['n']}, over-context excluded {c['oc']}")
    ax.set_xticks([0, 1.3])
    ax.set_xticklabels(["Device (4B)", "Cloud (32B)"])
    ax.set_ylabel("Accuracy on 69 long-history questions")
    ax.set_ylim(0, 0.75)
    ax.legend(handles=[Patch(facecolor="white", edgecolor="#555", hatch="///", label="Recent window"), Patch(color="#555", label="Full history")],
              loc="upper left", fontsize=F.FS_T - 1)
    F.style(ax, ygrid=True)


def m1(stem="M1_lhreq_accuracy_by_tier_rep"):
    rows = Rows(stem, [4], sources=[])
    cells = _m1_cells()
    fg = F.fig(F.SINGLE, 2.5)
    ax = fg.add_axes([0.2, 0.15, 0.77, 0.8])
    _acc_panel(ax, cells, rows, "a", stem)
    d, c = cells["Device"], cells["Cloud"]
    cap = (f"Accuracy on the 69 evaluation questions that require long history, with the recent window and with the full history. "
           f"Full history raises accuracy from {d['recent']['p'] * 100:.0f}% to {d['full']['p'] * 100:.0f}% on the device tier and from {c['recent']['p'] * 100:.0f}% to {c['full']['p'] * 100:.0f}% on the cloud tier. "
           "Bars carry Wilson 95 percent intervals and over-context rows are excluded from the denominator. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def _m2_data():
    rows = [r for f in ENG1 for r in gl(f) if not r.get("error") and r.get("ttft_s") is not None and r.get("prompt_tokens") is not None]
    cc = lambda r: r.get("cached_tokens") or 0
    cold = [(r["prompt_tokens"], r["ttft_s"]) for r in rows if cc(r) == 0]
    warm = [(r["prompt_tokens"], r["ttft_s"]) for r in rows if 0 < r["prompt_tokens"] - cc(r) <= 1024]
    conf = [r for r in gj(CONF)["requests"] if r.get("ttft_s") is not None and r.get("prompt_tokens")]
    return cold, warm, conf


def _binned(points, edges):
    pts = np.array(points)
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        s = pts[(pts[:, 0] >= a) & (pts[:, 0] < b), 1]
        if len(s) >= 10:
            out.append(((a + b) / 2, np.median(s), np.percentile(s, 25), np.percentile(s, 75)))
    return np.array(out)


def _m2_panel(ax, rows, panel):
    cold, warm, conf = _m2_data()
    edges = np.arange(0, 31000, 1500)
    for pts, col, lab, ls in ((cold, COLD_C, "Cold, prefix rebuilt", "-"), (warm, WARM_C, "Warm, prefix reused", "--")):
        b = _binned(pts, edges)
        ax.fill_between(b[:, 0] / 1000, b[:, 2], b[:, 3], color=col, alpha=0.15, lw=0)
        ax.plot(b[:, 0] / 1000, b[:, 1], color=col, ls=ls, marker="o", ms=2.5, label=lab)
        for r in b:
            rows.add(panel, lab, float(r[0]), float(r[1]), source=f"{' '.join(ENG1)} binned median, 25th to 75th percentile {r[2]:.3f} to {r[3]:.3f}")
    ax.axhline(3.0, color="#444", ls="--", lw=0.7)
    ax.text(30, 3.15, "3 s recall deadline", ha="right", fontsize=F.FS_T - 1)
    ax.set_xlabel("History length (thousand prompt tokens)")
    ax.set_ylabel("First-token time (s)")
    ax.set_xlim(0, 31)
    ax.legend(loc="upper left", fontsize=F.FS_T - 1)
    F.style(ax, ygrid=True)
    return _binned(cold, edges)


def m2(stem="M2_ttft_vs_history_cold_warm"):
    rows = Rows(stem, [4], sources=[])
    fg = F.fig(F.SINGLE, 2.5)
    ax = fg.add_axes([0.17, 0.2, 0.8, 0.75])
    b = _m2_panel(ax, rows, "a")
    cross = next((b[i - 1, 0] + (3 - b[i - 1, 1]) / (b[i, 1] - b[i - 1, 1]) * (b[i, 0] - b[i - 1, 0]) for i in range(1, len(b)) if b[i - 1, 1] < 3 <= b[i, 1]), None)
    cap = ("First-token time against history length for a cold prefix that must be rebuilt and a warm prefix that is reused, on the datacenter accelerator, with the 3 s recall deadline marked. "
           f"The cold time crosses the deadline at about {cross / 1000:.0f} thousand tokens while the warm time stays far below it at every length. Bands span the 25th to 75th percentile within each length bin. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def f16(stem="F16_history_and_warm"):
    rows = Rows(stem, [4], sources=[])
    cells = _m1_cells()
    fg = F.fig(F.DOUBLE, 2.5)
    a1 = fg.add_axes([0.075, 0.18, 0.38, 0.77])
    _acc_panel(a1, cells, rows, "a", stem)
    F.panel_label(a1, "(a)", dx=-0.17)
    a2 = fg.add_axes([0.6, 0.18, 0.38, 0.77])
    _m2_panel(a2, rows, "b")
    F.panel_label(a2, "(b)", dx=-0.17)
    d, c = cells["Device"], cells["Cloud"]
    cap = (f"Why history and warm state matter. Panel (a) shows accuracy on the 69 long-history questions with the recent window and with full history, which rises from {d['recent']['p'] * 100:.0f}% to {d['full']['p'] * 100:.0f}% on the device and from {c['recent']['p'] * 100:.0f}% to {c['full']['p'] * 100:.0f}% on the cloud. "
           "Panel (b) shows first-token time against history length for a cold and a warm prefix with the 3 s recall deadline marked. These are committed measurements and not system runs.")
    return F.save(fg, stem, cap, rows, [4])


def m3(stem="M3_accuracy_vs_latency"):
    rows = Rows(stem, [4], sources=[])
    dev, cloud, warm = gl(DEV), gl(CLOUD), gj(WARM)["warm_summary"]

    def cell(rs, rep):
        sub = [r for r in rs if r.get("rep") == rep and r.get("split") == "EVAL" and not r.get("over_context")]
        k = sum(1 for r in sub if r.get("correct"))
        p, lo, hi = wilson(k, len(sub))
        return dict(acc=p, lo=lo, hi=hi, ttft=float(np.median([r["ttft_s"] for r in sub if r.get("ttft_s") is not None])))
    dr, dd, cr, cd = cell(dev, "RECENT"), cell(dev, "D2"), cell(cloud, "RECENT"), cell(cloud, "D2")
    dw = dict(dr, ttft=warm["ttft_p50"])
    fg = F.fig(F.SINGLE, 2.6)
    ax = fg.add_axes([0.18, 0.18, 0.79, 0.78])
    for pt, col, mk, filled, lab in ((dr, DEV_C, "o", False, "Device, recent, cold"), (dd, DEV_C, "^", False, "Device, full, cold"),
                                    (cr, CLOUD_C, "o", False, "Cloud, recent, cold"), (cd, CLOUD_C, "^", False, "Cloud, full, cold"),
                                    (dw, DEV_C, "o", True, "Device, recent, warm")):
        ax.errorbar(pt["ttft"], pt["acc"], yerr=[[pt["acc"] - pt["lo"]], [pt["hi"] - pt["acc"]]], color=col, lw=0.8, capsize=2)
        ax.scatter([pt["ttft"]], [pt["acc"]], marker=mk, s=28, facecolors=col if filled else "white", edgecolors=col, linewidths=1.2, zorder=3, label=lab)
        rows.add("a", lab, pt["ttft"], pt["acc"], source=f"{DEV if 'Device' in lab else CLOUD} EVAL accuracy with Wilson interval, median first-token time" + (f"; warm from {WARM}" if "warm" in lab else ""))
    ax.axvline(3.0, color="#444", ls="--", lw=0.7)
    ax.text(3.12, 0.437, "3 s recall deadline", fontsize=F.FS_T - 1, va="top")
    ax.set_xlabel("Median first-token time (s)")
    ax.set_ylabel("Accuracy on evaluation questions")
    ax.set_xlim(-0.2, 7.4)
    ax.set_ylim(0.22, 0.44)
    ax.legend(fontsize=F.FS_T - 1.5, loc="upper right", labelspacing=0.2)
    F.style(ax, ygrid=True, xgrid=True)
    cap = (f"Accuracy against median first-token time for the device and cloud tiers with the recent window and with full history. Full history buys accuracy but a cold device pays {dd['ttft']:.2f} s against the 3 s recall deadline. "
           f"A warm recent-window device answer arrives in {dw['ttft']:.2f} s against {dr['ttft']:.2f} s cold at unchanged accuracy. Bars carry Wilson 95 percent intervals. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def m4(stem="M4_imposed_delay_by_rebuild_shape"):
    rows = Rows(stem, [4], sources=[])
    cells = gj(ENG1C)["D"]["cells"]
    shapes = [("mono", "Monolithic\n11k rebuild"), ("piece2048", "2048-token\npieces"), ("piece1024", "1024-token\npieces")]

    def agg(caps, shape, field):
        v = [cells[f"{c}|{l}|{shape}"]["all"][field] for c in caps for l in ("P25", "S2") if f"{c}|{l}|{shape}" in cells]
        return float(np.median(v)), min(v), max(v)
    imp = {s: agg(["27", "38", "60"], s, "imposed_median") for s, _ in shapes}
    own = {s: agg(["27", "38", "60"], s, "job_ttft_median") for s, _ in shapes}
    fit = {s: agg(["256"], s, "imposed_median")[0] for s, _ in shapes}
    fg = F.fig(F.SINGLE, 2.5)
    ax = fg.add_axes([0.17, 0.22, 0.8, 0.73])
    bw = 0.38
    for off, d, col, lab in ((-bw / 2, imp, COLD_C, "Delay imposed on other jobs"), (bw / 2, own, "#4D4D4D", "Rebuilding job's own first token")):
        for i, (s, _) in enumerate(shapes):
            m, lo, hi = d[s]
            ax.bar(i + off, m, width=bw * 0.95, color=col, label=lab if i == 0 else None)
            ax.errorbar(i + off, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.7, capsize=2)
            ax.text(i + off, hi + 0.3, f"{m:.1f}", ha="center", fontsize=F.FS_T - 1)
            rows.add("a", lab, s, m, source=f"{ENG1C} D.cells median over KV pools 27 38 60 and loads P25 S2, min {lo:.2f} max {hi:.2f}")
    ax.set_xticks(range(3))
    ax.set_xticklabels([l for _, l in shapes], fontsize=F.FS_T - 1)
    ax.set_ylabel("Time (s)")
    ax.set_ylim(0, 19)
    ax.legend(fontsize=F.FS_T - 1, loc="upper right")
    F.style(ax, ygrid=True)
    cap = (f"Delay that a rebuild of a long history imposes on other jobs sharing the engine under KV pressure, for a monolithic prefill and for pieces of 2048 and 1024 tokens. "
           f"The monolithic rebuild imposes a median of {imp['mono'][0]:.1f} s while 1024-token pieces impose {imp['piece1024'][0]:.1f} s, at the cost of a slightly later first token for the rebuilding job. "
           f"When the pool fits the histories every shape imposes about {max(fit.values()):.1f} s. Whiskers span the minimum and maximum over six pressure cells. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def m7(stem="M7_shep_detection_and_cost"):
    rows = Rows(stem, [4], sources=[])
    d = gj(SHEP)
    arms, cost = d["arms"], d["cost"]
    conds = ["C1", "C3", "C6", "EP-B", "EP-G"]
    fg = F.fig(F.DOUBLE, 2.5)
    a1 = fg.add_axes([0.07, 0.2, 0.40, 0.72])
    a2 = fg.add_axes([0.6, 0.2, 0.39, 0.72])
    x = np.arange(len(conds))
    bw = 0.38
    for off, model, col, lab in ((-bw / 2, "4BI", DEV_C, "Device (4B)"), (bw / 2, "32BI", CLOUD_C, "Cloud (32B)")):
        v = [arms[f"{model}|{c}"]["mAP"] for c in conds]
        a1.bar(x + off, [m["value"] for m in v], width=bw * 0.95, color=col, label=lab)
        a1.errorbar(x + off, [m["value"] for m in v], yerr=[[m["value"] - m["ci"][0] for m in v], [m["ci"][1] - m["value"] for m in v]], fmt="none", ecolor="k", lw=0.7, capsize=2)
        for c, m in zip(conds, v):
            rows.add("a", lab, c, m["value"], source=f"{SHEP} arms {model}|{c} mAP, 95 percent clip bootstrap {m['ci']}")
    a1.set_xticks(x)
    a1.set_xticklabels(conds)
    a1.set_xlabel("Episode condition")
    a1.set_ylabel("Sudden-hazard detection mAP")
    a1.set_ylim(0, 0.8)
    a1.legend(fontsize=F.FS_T - 1, loc="upper right")
    F.style(a1, ygrid=True)
    F.panel_label(a1, "(a)", dx=-0.16)
    cold = [cost[f"4BI|{c}"]["ttft_cold_s"]["p50"] for c in conds]
    warm = [(cost[f"4BI|{c}"].get("ttft_warm_s") or {}).get("p50") for c in conds]
    for off, s, col, lab in ((-bw / 2, cold, COLD_C, "Cold"), (bw / 2, warm, WARM_C, "Warm")):
        xs = [xi + off for xi, v in zip(x, s) if v is not None]
        a2.bar(xs, [v for v in s if v is not None], width=bw * 0.95, color=col, label=lab)
        for c, v in zip(conds, s):
            if v is not None:
                rows.add("b", lab, c, v, source=f"{SHEP} cost 4BI|{c} first-token p50")
    a2.axhline(1.0, color="#444", ls="--", lw=0.7)
    a2.text(4.45, 1.03, "1 s alert deadline", ha="right", fontsize=F.FS_T - 1)
    a2.set_xticks(x)
    a2.set_xticklabels(conds)
    a2.set_xlabel("Episode condition")
    a2.set_ylabel("Device first-token time, median (s)")
    a2.set_ylim(0, 2.1)
    a2.legend(fontsize=F.FS_T - 1, loc="upper left")
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.16)
    g = d["h1_gap"]
    cap = (f"Alert detection by the device and cloud models at five episode conditions, with the cost of episode context on the device. Panel (a) shows that the cloud model detects better at every condition with a gap of {g['C1']['gap'] * 100:.1f} to {g['C6']['gap'] * 100:.1f} points and that extra frames do not help the device model. "
           f"Panel (b) shows that the full-history condition costs the device {cost['4BI|EP-G']['ttft_cold_s']['p50']:.2f} s cold against {cost['4BI|EP-G']['ttft_warm_s']['p50']:.2f} s warm, with the 1 s alert deadline marked. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def m8(stem="M8_ss2_accuracy_gap_by_dataset"):
    rows = Rows(stem, [4], sources=[])
    data = {k: gj(p)["clean"] for k, p in SS2.items()}
    fg = F.fig(F.SINGLE, 2.5)
    ax = fg.add_axes([0.17, 0.22, 0.8, 0.7])
    bw = 0.36
    for off, fld, col, lab in ((-bw / 2, "device_accuracy", DEV_C, "Device (4B)"), (bw / 2, "cloud_accuracy", CLOUD_C, "Cloud (32B)")):
        for i, ds in enumerate(data):
            v = data[ds][fld]
            ax.bar(i + off, v["mean"], width=bw * 0.95, color=col, label=lab if i == 0 else None)
            ax.errorbar(i + off, v["mean"], yerr=[[v["mean"] - v["ci95"][0]], [v["ci95"][1] - v["mean"]]], color="k", lw=0.7, capsize=2)
            ax.text(i + off, v["mean"] - 0.03, f"{v['mean'] * 100:.0f}%", ha="center", va="top", color="white", fontsize=F.FS_T - 1)
            rows.add("a", lab, ds, v["mean"], source=f"{SS2[ds]} clean {fld}, 95 percent interval {v['ci95']}")
    for i, ds in enumerate(data):
        pd = data[ds]["paired_difference"]
        top = max(data[ds]["cloud_accuracy"]["ci95"][1], data[ds]["device_accuracy"]["ci95"][1])
        ax.text(i, top + 0.03, f"gap +{pd['delta_cloud_minus_device'] * 100:.1f} points", ha="center", fontsize=F.FS_T - 1)
    ax.set_xticks(range(2))
    ax.set_xticklabels([f"{k}\n(n = {data[k]['device_accuracy']['n']})" for k in data], fontsize=F.FS_T - 1)
    ax.set_ylabel("Assistance accuracy")
    ax.set_ylim(0, 0.95)
    ax.legend(fontsize=F.FS_T - 1, loc="upper left")
    F.style(ax, ygrid=True)
    rf, rw = data["RefSpatial"], data["RealWorldQA"]
    cap = (f"Accuracy of the device and cloud models on assistance queries from two datasets. The cloud model is ahead on both and the gap is much larger on RefSpatial spatial reasoning ({rf['paired_difference']['delta_cloud_minus_device'] * 100:.1f} points) than on RealWorldQA general visual questions ({rw['paired_difference']['delta_cloud_minus_device'] * 100:.1f} points). "
           "Bars carry 95 percent intervals and the gaps are paired differences. This is a committed measurement.")
    return F.save(fg, stem, cap, rows, [4])


def p2(stem="P2_motivation"):
    import hashlib
    rows = Rows(stem, [4], sources=[])
    ORA = "results/orchestration/live2/oracle/oracle_fair_table_v2.json"
    RH = "research/d355_gap/reduced_history_table.md"
    EARLY = "reports/figures/early1_results.json"
    rawo = raw(ORA).encode()
    if not hashlib.sha256(rawo).hexdigest().startswith("b7261deaf9e8"):
        raise RuntimeError("oracle table sha changed, refusing to build P2")
    t = json.loads(rawo)["table"]
    ss = {"Cloud (32B)": t["single_shot|cloud|COLD"], "Device (4B)": t["single_shot|device|NA"]}
    early = gj(EARLY)
    hs = early["horizons"]
    by = early["formats"]["epg-2fps (StudySH-EP)"]["splits"]["ALL"]["by_model"]
    rh = raw(RH)
    mem = [("Full history", "full", 0.536), ("Recent window", "recent", 0.203), ("Uniform 25%", "uni25", 0.377), ("Uniform 10%", "uni10", 0.232), ("Query-pruned 30%", "qdp30", 0.377)]
    for _, key, v in mem:
        line = [l for l in rh.splitlines() if l.startswith(f"| {key} |")][0]
        assert f"{v:.3f}" in line, (key, line)
    fg = F.fig(F.DOUBLE, 2.4)
    a1 = fg.add_axes([0.07, 0.2, 0.17, 0.7])
    a2 = fg.add_axes([0.38, 0.2, 0.25, 0.7])
    a3 = fg.add_axes([0.82, 0.2, 0.16, 0.7])
    for i, (k, v) in enumerate(ss.items()):
        a1.bar(i, v["acc"], color=CLOUD_C if "Cloud" in k else DEV_C, width=0.6)
        a1.text(i, v["acc"] + 0.02, f"{v['acc']:.2f}", ha="center", fontsize=F.FS_T - 1)
        rows.add("a", k, i, v["acc"], source=f"{ORA} single_shot entry, k={v['k']} n={v['n']}; the table banner reads DRAFT v2 (D345)")
    a1.set_xticks([0, 1])
    a1.set_xticklabels(["Cloud\n(32B)", "Device\n(4B)"], fontsize=F.FS_T - 1)
    a1.set_ylim(0, 1)
    a1.set_ylabel("Assistance accuracy")
    F.panel_label(a1, "(a)", dx=-0.4)
    for m, col, lab in (("32B", CLOUD_C, "Cloud (32B)"), ("4B", DEV_C, "Device (4B)")):
        ap = [by[m]["ap"][str(h)]["ap"] for h in hs]
        ci = [by[m]["ap"][str(h)]["ci"] for h in hs]
        a2.plot(hs, ap, color=col, marker="o", ms=2.5, label=lab)
        a2.fill_between(hs, [c[0] for c in ci], [c[1] for c in ci], color=col, alpha=0.15, lw=0)
        for h, v in zip(hs, ap):
            rows.add("b", lab, h, v, source=f"{EARLY} formats epg-2fps ALL by_model {m}")
    a2.set_xlabel("Time before the event (s)")
    a2.set_ylabel("Alert average precision")
    a2.set_ylim(0, 1)
    a2.legend(fontsize=F.FS_T - 1, loc="lower left")
    F.panel_label(a2, "(b)", dx=-0.2)
    ys = list(range(len(mem)))[::-1]
    a3.barh(ys, [m[2] for m in mem], color=["#4D4D4D"] + ["#999999"] * 4, height=0.6)
    for y, (l, _, v) in zip(ys, mem):
        a3.text(v + 0.01, y, f"{v:.2f}", va="center", fontsize=F.FS_T - 1)
        rows.add("c", l, y, v, source=f"{RH} column acc/69 (errors counted as wrong), cloud 32B, cold prefill")
    a3.set_yticks(ys)
    a3.set_yticklabels([m[0] for m in mem], fontsize=F.FS_T - 1)
    a3.set_xlim(0, 0.8)
    a3.set_xlabel("Recall accuracy (69 questions)")
    F.panel_label(a3, "(c)", dx=-0.9)
    for a in (a1, a2, a3):
        F.style(a, ygrid=a is not a3)
    cap = ("Committed measurements that motivate the design. Panel (a) shows assistance accuracy of the cloud and device models on 730 evaluation items. "
           "Panel (b) shows alert average precision against the time before the event with 95 percent bootstrap bands. "
           "Panel (c) shows recall accuracy on 69 long-history questions for the full history, the recent window and three reduced histories. These are not system runs.")
    return F.save(fg, stem, cap, rows, [4])
