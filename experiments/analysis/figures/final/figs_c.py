"""Part C: new figures that show properties of the D356 data the existing set does not."""
import json

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon

import common as K
import dlog
import fdata
import ffig as F
import figs_a as A
from ffig import COLOR, NAME, Rows, stat

ARMS4 = A.ARMS4
OC = {"ok": "#009E73", "wrong": "#F0E442", "late": "#E69F00", "rej": "#999999"}


def _opp_outcome(r):
    if r["source"] == "cloud":
        return "ok" if r["correct"] or r["correct"] is None else "wrong"
    return "late" if r["sent"] else "rej"


def n1_day(seeds, stem="N1_day_in_the_life"):
    seed = seeds[0]
    cov, mc = K.cell(seed, "n32", "covex"), K.cell(seed, "n32", "mooncake-v3")
    rows = Rows(stem, [seed])
    ot = {a: [r for r in dlog.opp_table(K.cell(seed, "n32", a)) if r["type"] == "recall"] for a in ("covex", "mooncake-v3")}
    cnt = {}
    for r in ot["covex"]:
        cnt[r["dev"]] = cnt.get(r["dev"], 0) + 1
    med = float(np.median(list(cnt.values())))
    dev = min(sorted(cnt), key=lambda d: (abs(cnt[d] - med), d))
    fg = F.fig(F.DOUBLE, 3.1)
    ax = fg.add_axes([0.1, 0.5, 0.88, 0.40])
    for yi, (arm, cell) in enumerate((("covex", cov), ("mooncake-v3", mc))):
        y = 1 - yi
        qs = [r for r in ot[arm] if r["dev"] == dev]
        sr = {u[1]: u for u in dlog.units_timed(cell, False)}
        for r in qs:
            u = sr.get(r["opp"])
            if r["source"] == "cloud":
                ok = bool(u[3]) if u else bool(r["correct"])
                o = "ok" if ok else "wrong"
            else:
                o = "late" if r["sent"] else "rej"
            ax.scatter(r["t"], y, s=26, color=OC[o], edgecolor="k", lw=0.3, marker="o", zorder=3)
            rows.add("a", NAME[arm], r["t"], o, cell=cell, seed=seed, device=dev, opp=r["opp"],
                     source="cell.json robot_rows source_by_deadline and request.jsonl opportunity link")
        ax.text(-0.01, y, NAME[arm], transform=ax.get_yaxis_transform(), ha="right", va="center")
    ax.set_yticks([])
    ax.set_xlim(0, 1200)
    ax.set_ylim(-0.4, 1.4)
    ax.spines["left"].set_visible(False)
    ax.set_xticklabels([])
    ax.legend(handles=[Line2D([0], [0], marker="o", color="w", mfc=OC[k], mec="k", ms=5, label=l) for k, l in
                       (("ok", "On-time cloud response, correct"), ("wrong", "On-time cloud response, incorrect"),
                        ("late", "Late, device response used"), ("rej", "Rejected, device response used"))],
              ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.13), fontsize=F.FS_T - 1.5, columnspacing=0.8, handletextpad=0.2)
    F.style(ax, xgrid=True)
    ax2 = fg.add_axes([0.1, 0.16, 0.88, 0.22])
    res = [r for r in fdata.jl(cov, "residency.jsonl") if r["device_id"] == dev]
    cols = {"gpu": "#2a6fdb", "host": "#9DB4CE", "cold": "#D9D9D9"}
    res.sort(key=lambda r: r["t"])
    for i, r in enumerate(res):
        t1 = res[i + 1]["t"] if i + 1 < len(res) else 1200
        ax2.axvspan(r["t"], t1, ymin=0.5, ymax=1.0, color=cols[r["believed_tier"]], lw=0)
        rows.add("b", "belief " + r["believed_tier"], r["t"], t1, cell=cov, seed=seed, source="residency.jsonl")
    dec = fdata.jl(cov, "decision.jsonl.gz")
    tch = [r["t"] for r in dec if r["kind"] == "touch" and (r.get("note") or "").startswith(f"session={dev}|")]
    pcs = [r["t"] for r in dec if r["kind"] == "release_piece" and (r.get("note") or "").startswith(f"session={dev}|")]
    ax2.vlines(tch, 0.05, 0.4, color="#2a6fdb", lw=0.3)
    ax2.scatter(pcs, [0.22] * len(pcs), marker="v", s=14, color="#CC3311", zorder=3)
    for t in tch:
        rows.add("c", "keep-warm touch", t, 1, cell=cov, seed=seed, source="decision.jsonl.gz kind touch for this device's sessions")
    for t in pcs:
        rows.add("c", "rebuild piece", t, 1, cell=cov, seed=seed, source="decision.jsonl.gz kind release_piece for this device's sessions")
    ax2.set_xlim(0, 1200)
    ax2.set_ylim(0, 1)
    ax2.set_yticks([0.25, 0.75])
    ax2.set_yticklabels(["Events", "Belief"], fontsize=F.FS_T - 1)
    ax2.set_xlabel("Time into run (s)")
    ax2.legend(handles=[Patch(color=cols["gpu"], label="GPU-resident"), Patch(color=cols["host"], label="Host"), Patch(color=cols["cold"], label="Cold"),
                        Line2D([0], [0], color="#2a6fdb", lw=0.8, label="Keep-warm touch"),
                        Line2D([0], [0], marker="v", color="w", mfc="#CC3311", ms=4, label="Rebuild")],
               ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.5), fontsize=F.FS_T - 1.5, columnspacing=0.8, handletextpad=0.3)
    F.style(ax2)
    n = cnt[dev]
    note = [f"device {dev} chosen because its recall count ({n}) is the closest to the fleet median ({med:.1f}) over the 13 recall devices, ties broken by device index"]
    cap = (f"One recall device through a 20-minute 32-device run, with COVEX above and Mooncake below. Each mark is one recall query coloured by its outcome. "
           f"The device was chosen because its {n} recall queries are closest to the fleet median of {med:.1f}. "
           "The lower panel shows where COVEX believes this device's evidence lives together with its keep-warm touches and its rebuilds. Single seed.")
    return F.save(fg, stem, cap, rows, [seed], notes=note)


def _dev_ontime(cell):
    oc = {o["opp"]: o for o in dlog.outcomes(cell)}
    tb = {r["opp"]: r for r in dlog.opp_table(cell)}
    out = []
    for o in oc.values():
        if o["kind"] == "monitor":
            out.append((o["dev"], o["t"], 1 if o["within"] else 0))
        elif o["opp"] in tb:
            out.append((o["dev"], o["t"], 1 if tb[o["opp"]]["source"] == "cloud" else 0))
    return out


def n2_heatmap(seeds, stem="N2_fleet_heatmap"):
    seed = seeds[0]
    rows = Rows(stem, [seed])
    fg = F.fig(F.DOUBLE, 3.0)
    W = 30
    arms = ("covex", "mooncake-v3")
    data = {a: _dev_ontime(K.cell(seed, "n32", a)) for a in arms}
    devs = sorted({d for a in arms for d, _, _ in data[a]}, key=lambda d: ({"robo": 0, "asst": 1, "dash": 2}[d[:4]], d))
    axs = [fg.add_axes([0.1 + i * 0.4, 0.16, 0.37, 0.72]) for i in range(2)]
    im = None
    for ax, a in zip(axs, arms):
        M = np.full((len(devs), 40), np.nan)
        num = np.zeros_like(M)
        den = np.zeros_like(M)
        for d, t, v in data[a]:
            if t is None:
                continue
            i, j = devs.index(d), min(int(t // W), 39)
            num[i, j] += v
            den[i, j] += 1
        M = np.where(den > 0, num / np.maximum(den, 1), np.nan)
        for i, d in enumerate(devs):
            for j in range(40):
                if den[i, j]:
                    rows.add("a", NAME[a], f"{d}@{j * W}", float(M[i, j]), cell=K.cell(seed, "n32", a), seed=seed, n=int(den[i, j]),
                             source="outcomes.jsonl and cell.json rows: share of the device's queries in the window answered on time by the cloud")
        im = ax.imshow(M, aspect="auto", cmap="viridis", vmin=0, vmax=1, extent=[0, 1200, len(devs), 0], interpolation="nearest")
        ax.set_title(NAME[a], fontsize=F.FS_A)
        ax.set_xlabel("Time into run (s)")
        nr = sum(d.startswith("robo") for d in devs)
        na = sum(d.startswith("asst") for d in devs)
        for y in (nr, nr + na):
            ax.axhline(y, color="white", lw=1.2)
        ax.set_yticks([nr / 2, nr + na / 2, nr + na + (len(devs) - nr - na) / 2])
        ax.set_yticklabels(["Recall", "Assistance", "Alert"] if ax is axs[0] else [], fontsize=F.FS_T - 0.5)
        ax.tick_params(axis="y", length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    cb = fg.colorbar(im, cax=fg.add_axes([0.915, 0.16, 0.014, 0.72]))
    cb.set_label("Queries answered on time\nby the cloud", fontsize=F.FS_T - 0.5)
    cb.ax.tick_params(labelsize=F.FS_T - 1)
    cap = ("Share of each device's queries answered on time by the cloud in 30 s windows over a 32-device run, with COVEX on the left and Mooncake on the "
           "right. Devices are grouped into recall, assistance and alert types and blank cells hold no query. "
           "Mooncake serves under a tenth of each device's queries on time from the first five minutes onward, whereas COVEX serves about half in the first five minutes and about two fifths afterwards. Single seed.")
    return F.save(fg, stem, cap, rows, [seed])


def _sankey(ax, cols, flows, x0, width, colors, scale):
    """cols: list of dict node->value; flows: list of dict (a,b)->value between col i and i+1; nodes stacked from the top."""
    pos = []
    for ci, nodes in enumerate(cols):
        y = 0
        p = {}
        for n, v in nodes.items():
            p[n] = [y, y + v * scale]
            y += v * scale + 0.015
        pos.append(p)
    xs = [x0 + i * width * 3.6 for i in range(len(cols))]
    for ci, p in enumerate(pos):
        for n, (a, b) in p.items():
            ax.add_patch(plt_rect(xs[ci], a, width, b - a, colors.get(n, "#888")))
    for ci, fl in enumerate(flows):
        used_a = {n: pos[ci][n][0] for n in pos[ci]}
        used_b = {n: pos[ci + 1][n][0] for n in pos[ci + 1]}
        for (a, b), v in fl.items():
            h = v * scale
            ya, yb = used_a[a], used_b[b]
            used_a[a] += h
            used_b[b] += h
            xa, xb = xs[ci] + width, xs[ci + 1]
            t = np.linspace(0, 1, 20)
            s = 3 * t ** 2 - 2 * t ** 3
            top = ya + (yb - ya) * s
            xx = xa + (xb - xa) * t
            ax.fill(np.r_[xx, xx[::-1]], np.r_[top, (top + h)[::-1]], color=colors.get(b, "#888"), alpha=0.35, lw=0)
    return pos, xs


def plt_rect(x, y, w, h, c):
    from matplotlib.patches import Rectangle
    return Rectangle((x, y), w, h, color=c, lw=0)


def n3_flow(seeds, stem="N3_decision_flow"):
    seed = seeds[0]
    rows = Rows(stem, [seed])
    fg = F.fig(F.DOUBLE, 3.0)
    colors = {"Admitted": "#2a6fdb", "Deferred then admitted": "#E8A200", "Rejected": "#999999", "On time": "#009E73", "Late": "#CC3311",
              "Device response": "#BBBBBB", "Correct": "#2a6fdb", "Incorrect": "#D9D9D9"}
    summ = {}
    for k, arm in enumerate(("covex", "mooncake-v3")):
        cell = K.cell(seed, "n32", arm)
        ax = fg.add_axes([0.04 + k * 0.5, 0.1, 0.46, 0.76])
        ot = [r for r in dlog.opp_table(cell) if r["type"] in ("recall", "assistance")]
        units = {(u[1] if u[0] == "R" else (u[4], u[2])): u[3] for u in dlog.units_timed(cell, False)}
        dec = fdata.jl(cell, "decision.jsonl.gz")
        deferred = {o for r in dec if r["kind"] == "defer" for o in r["opportunity_ids"]}
        F1, F2, F3 = {}, {}, {}
        n1, n2, n3 = {}, {}, {}
        for r in ot:
            a = "Rejected" if not r["sent"] else ("Deferred then admitted" if r["opp"] in deferred else "Admitted")
            if not r["sent"]:
                b = "Device response"
            else:
                b = "On time" if r["source"] == "cloud" else "Late"
            u = units.get((r["dev"], r["t"]) if r["type"] == "assistance" else r["opp"])
            if u is None:
                continue
            c = "Correct" if u else "Incorrect"
            for d, key in ((n1, a), (n2, b), (n3, c)):
                d[key] = d.get(key, 0) + 1
            F1[(a, b)] = F1.get((a, b), 0) + 1
            F2[(b, c)] = F2.get((b, c), 0) + 1
        tot = sum(n1.values())
        scale = 0.85 / tot
        order = lambda d, o: {k: d[k] for k in o if k in d}
        cols = [order(n1, ["Admitted", "Deferred then admitted", "Rejected"]), order(n2, ["On time", "Late", "Device response"]), order(n3, ["Correct", "Incorrect"])]
        pos, xs = _sankey(ax, cols, [F1, F2], 0.0, 0.07, colors, scale)
        for ci, nodes in enumerate(cols):
            for n, v in nodes.items():
                y = (pos[ci][n][0] + pos[ci][n][1]) / 2
                if v / tot >= 0.04:
                    ax.text(xs[ci] + 0.035, y, f"{n}\n{v}", fontsize=F.FS_T - 2, va="center", ha="center", color="white" if n in ("Admitted", "Correct", "Rejected") else "black")
                rows.add(NAME[arm], f"col{ci}", n, v, cell=cell, seed=seed, source="decision.jsonl.gz defer rows, cell.json rows and canon units")
        ax.set_xlim(-0.02, 0.62)
        for ci, hd in enumerate(("Admission", "Timeliness", "Final answer")):
            ax.text(xs[ci] + 0.035, -0.035, hd, ha="center", fontsize=F.FS_T - 1)
        ax.set_ylim(0.95, -0.06)
        ax.axis("off")
        ax.set_title(f"{NAME[arm]} ({tot} queries)", fontsize=F.FS_A)
        summ[arm] = dict(tot=tot, adm=n1.get("Admitted", 0) + n1.get("Deferred then admitted", 0), rej=n1.get("Rejected", 0), ontime=n2.get("On time", 0), cor=n3.get("Correct", 0))
    cap = ("Path of every recall and assistance query on a 32-device fleet from the admission decision through timeliness to the correctness of the answer finally delivered, "
           "for COVEX on the left and Mooncake on the right. "
           f"COVEX admits {summ['covex']['adm']} of {summ['covex']['tot']} queries and {summ['covex']['ontime']} of them arrive on time, and it rejects {summ['covex']['rej']} so the device response is used at no cloud cost. "
           f"Mooncake admits {summ['mooncake-v3']['adm']} queries and rejects {summ['mooncake-v3']['rej']}, so nearly every Mooncake answer is a device response. "
           f"The final answer is correct for {summ['covex']['cor']} queries under COVEX and {summ['mooncake-v3']['cor']} under Mooncake. Single seed.")
    return F.save(fg, stem, cap, rows, [seed])


def n4_prediction(seeds, stem="N4_prediction_accuracy"):
    seed = seeds[0]
    rows = Rows(stem, [seed])
    fg = F.fig(F.DOUBLE, 2.5)
    panels = [("L1.5", "16 devices, 1.5 s deadline", 1.5), ("n16", "16 devices, 3 s deadline", 3.0), ("n32", "32 devices, 3 s deadline", 3.0)]
    notes = []
    for i, (cn, ttl, L) in enumerate(panels):
        ax = fg.add_axes([0.065 + i * 0.325, 0.2, 0.27, 0.68])
        c = K.cell(seed, cn, "covex")
        la = fdata.jl(c, "la_decisions.jsonl.gz")
        rq = {r["opp"]: r for r in dlog.requests(c) if r["opp"]}
        pts = [(x["est_loadaware_s"], rq[x["query_id"]]["ttft"]) for x in la
               if not x["is_single_shot"] and x["decision"] == "CLOUD" and x["query_id"] in rq and rq[x["query_id"]]["ttft"] is not None]
        e, a = np.array(pts).T
        ax.scatter(e, a, s=5, color=COLOR["covex"], alpha=0.5, lw=0, label="COVEX admission estimate")
        for p, q in pts:
            rows.add(ttl, "COVEX", float(p), float(q), cell=c, seed=seed, source="la_decisions.jsonl.gz est_loadaware_s against request.jsonl.gz t_first_token - t_submit, admitted recall queries")
        mc = K.cell(seed, cn, "mooncake-v3")
        fdata.fetch(mc, ("coordinator_result.json",))
        st_ = json.load(open(fdata.cell_dir(mc) + "/coordinator_result.json"))["arm_stats"]
        mean_pred = st_["pred_ttft_recall_sum_s"] / st_["pred_ttft_recall_n"]
        act = dlog.median([r["ttft"] for r in dlog.requests(mc) if r["ttft"] is not None and r["dev"].startswith("robo")])
        ax.scatter([mean_pred], [act], marker="D", s=26, color=COLOR["mooncake-v3"], zorder=4, label="Mooncake mean prediction vs median actual")
        rows.add(ttl, "Mooncake aggregate", mean_pred, act, cell=mc, seed=seed,
                 source="coordinator_result.json arm_stats pred_ttft_recall_sum_s / pred_ttft_recall_n against request.jsonl.gz median recall first-token time; per-query predictions are not logged")
        lim = 8
        ax.plot([0, lim], [0, lim], color="#777", lw=0.7)
        ax.axhline(L, color="#444", ls="--", lw=0.7)
        ax.axvline(L, color="#444", ls="--", lw=0.7)
        ax.set_xlim(0, lim)
        ax.set_ylim(0, lim)
        ax.set_title(ttl, fontsize=F.FS_T)
        ax.set_xlabel("Predicted first-token time (s)")
        if i == 0:
            ax.set_ylabel("Actual first-token time (s)")
            ax.legend(fontsize=F.FS_T - 2, loc="upper left")
        F.style(ax, ygrid=True)
        notes.append(f"{ttl}: n={len(pts)}, correlation {np.corrcoef(e, a)[0, 1]:.2f}, Mooncake mean prediction {mean_pred:.2f} s vs median actual {act:.2f} s")
    cap = ("Predicted against actual first-token time for recall queries that COVEX admitted, on 16 devices at 1.5 s and 3 s deadlines and on 32 devices, "
           "with the deadline dashed on both axes and the diagonal marking a perfect prediction. COVEX estimates track the actual time and err on the low side. "
           "Mooncake does not log predictions per query, so the diamond pairs its mean prediction over all recall evaluations with the median actual first-token time of the few recall requests it sent, which are different populations. Single seed.")
    return F.save(fg, stem, cap, rows, [seed], notes=notes)


def n5_wasted(seeds, stem="N5_wasted_accelerator"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 2.4)
    a1 = fg.add_axes([0.1, 0.2, 0.37, 0.7])
    w = 0.2
    for gi, (c, lab) in enumerate((("n16", "16 devices"), ("n32", "32 devices"))):
        for ai, arm in enumerate(ARMS4):
            vals = []
            for s in seeds:
                cell = K.cell(s, c, arm)
                fdata.fetch(cell, ("coordinator_result.json",))
                gs = json.load(open(fdata.cell_dir(cell) + "/coordinator_result.json"))["budget_spent_gpu_s"]
                late = {o["opp"] for o in dlog.outcomes(cell) if (o["kind"] == "monitor" and o["has_cloud"] and not o["within"])}
                tb = {r["opp"] for r in dlog.opp_table(cell) if r["sent"] and r["source"] != "cloud"}
                late |= tb
                rs = dlog.requests(cell)
                unc = lambda r: max(0, (r["prompt"] or 0) - (r["cached"] or 0))
                tot = sum(unc(r) for r in rs)
                wasted = sum(unc(r) for r in rs if r["opp"] in late)
                v = gs * wasted / tot if tot else 0.0
                vals.append(v)
                rows.add("a", arm, lab, v, cell=cell, seed=s, wasted_uncached_tokens=wasted, total_uncached_tokens=tot, gpu_s_charged=gs,
                         source="request.jsonl.gz and outcomes.jsonl; GPU-seconds apportioned from coordinator_result budget_spent_gpu_s by uncached prefill tokens")
            m, lo, hi = stat(vals)
            x = gi + (ai - 1.5) * w
            a1.bar(x, m, width=w * 0.92, color=COLOR[arm], lw=0, label=NAME[arm] if gi == 0 else None)
            if hi - lo > 0:
                a1.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=0.6, capsize=1)
    a1.set_xticks([0, 1])
    a1.set_xticklabels(["16 devices", "32 devices"])
    a1.set_ylabel("GPU-seconds spent on\nlate cloud responses")
    a1.legend(fontsize=F.FS_T - 1.5, loc="upper left", labelspacing=0.2)
    F.style(a1, ygrid=True)
    F.panel_label(a1, "(a)", dx=-0.17)
    a2 = fg.add_axes([0.62, 0.2, 0.37, 0.7])
    import csv
    txt = fdata.git("show", f"{fdata.sha()}:{A.REPORTS}/s4_B6_wasted_cloud.csv").stdout
    data = list(csv.DictReader(txt.splitlines()))
    arms_csv = {"cand-tl (COVEX)": "covex", "mooncake-v3": "mooncake-v3", "confidence-cascade": "confidence-cascade", "llf": "llf"}
    for gi, (comp, lab) in enumerate((("c0-1-0", "Recall only"), ("c3-11-2", "11 recall, 3 alert,\n2 assistance"))):
        for ai, arm in enumerate(ARMS4):
            r = [d for d in data if d["comp"] == comp and arms_csv[d["arm"]] == arm][0]
            v = int(r["dev_correct_sent"]) / int(r["cloud_sent"])
            rows.add("b", arm, lab.replace("\n", " "), v, source=f"{A.REPORTS}/s4_B6_wasted_cloud.csv dev_correct_sent / cloud_sent", cell=None)
            x = gi + (ai - 1.5) * w
            a2.bar(x, v, width=w * 0.92, color=COLOR[arm], lw=0)
    a2.set_xticks([0, 1])
    a2.set_xticklabels(["Recall only", "11 recall, 3 alert,\n2 assistance"], fontsize=F.FS_T - 1)
    a2.set_ylabel("Recall requests sent although\nthe device was already correct")
    F.style(a2, ygrid=True)
    F.panel_label(a2, "(b)", dx=-0.17)
    cap = ("Accelerator work spent on cloud responses that arrived too late to count. Panel (a) apportions the GPU-seconds charged to each run to late "
           "cloud responses by their share of uncached prefill tokens, for 16 and 32 devices. Panel (b) shows the share of recall requests sent to the cloud "
           "although the device answer was already correct, for a fleet of recall devices only and for the mixed fleet. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)


def n6_belief(seeds, stem="N6_belief_accuracy"):
    seed = seeds[0]
    rows = Rows(stem, [seed])
    fg = F.fig(F.DOUBLE, 2.4)
    notes = []
    for i, (cn, ttl) in enumerate((("n16", "16 devices, full memory"), ("half", "16 devices, half memory"))):
        ax = fg.add_axes([0.075 + i * 0.5, 0.2, 0.4, 0.68])
        c = K.cell(seed, cn, "covex")
        res = {}
        for r in fdata.jl(c, "residency.jsonl"):
            res.setdefault(r["session_id"], []).append((r["t"], r["believed_dist"]["gpu"], r["telemetry_cached_tokens"]))
        for v in res.values():
            v.sort()
        reqs = fdata.jl(c, "request.jsonl.gz")
        xs, ys = [], []
        for q in reqs:
            if not str(q.get("device_id", "")).startswith("robo") or not q.get("opportunity_id") or q.get("session_id") not in res:
                continue
            b = [x for x in res[q["session_id"]] if x[0] <= q["t_submit"]]
            if not b:
                continue
            xs.append(b[-1][1])
            ys.append(q.get("cached_fraction") or 0.0)
            rows.add(ttl, "COVEX", b[-1][1], ys[-1], cell=c, seed=seed, source="residency.jsonl believed_dist gpu before t_submit against request.jsonl cached_fraction, recall requests")
        xs, ys = np.array(xs), np.array(ys)
        ax.scatter(xs + np.random.default_rng(1).uniform(-0.01, 0.01, len(xs)), ys, s=5, color=COLOR["covex"], alpha=0.35, lw=0)
        bins = np.linspace(0, 1, 6)
        for lo, hi in zip(bins[:-1], bins[1:]):
            m = (xs >= lo) & (xs <= hi if hi == 1 else xs < hi)
            if m.sum() >= 3:
                ax.plot([(lo + hi) / 2], [ys[m].mean()], marker="s", color="k", ms=4)
        ax.plot([0, 1], [0, 1], color="#777", lw=0.7)
        ax.set_xlabel("Believed GPU residency (probability)")
        if i == 0:
            ax.set_ylabel("Engine-reported cached fraction")
        ax.set_title(f"{ttl} (n = {len(xs)})", fontsize=F.FS_T)
        F.style(ax, ygrid=True)
        notes.append(f"{ttl}: n={len(xs)}, correlation {np.corrcoef(xs, ys)[0, 1]:.2f}")
    cap = ("COVEX residency belief against the cached fraction the serving engine reports for each recall request, on 16 devices with full memory and with half "
           "memory. Each dot is one request, black squares are bin means and the diagonal marks a belief that matches the engine. "
           "The belief is only weakly related to the engine value, with correlations of 0.10 with full memory and minus 0.25 with half memory, and the belief is sampled at the last residency record before the request, so this proxy is unvalidated. Single seed.")
    return F.save(fg, stem, cap, rows, [seed], notes=notes)


def n7_tradeoff(seeds, stem="N7_tradeoff"):
    rows = Rows(stem, seeds)
    fg = F.fig(F.DOUBLE, 3.0)
    ax = fg.add_axes([0.08, 0.17, 0.62, 0.78])
    fams = [("n16", "o", "16 devices"), ("n20", "s", "20 devices"), ("n24", "s", "24 devices"), ("n32", "s", "32 devices"), ("half", "^", "Half memory"),
            ("outage", "v", "Outage"), ("L1.5", "D", "Deadline 1.5 s"), ("L2.5", "D", "Deadline 2.5 s"), ("L4", "D", "Deadline 4 s"),
            ("L5", "D", "Deadline 5 s"), ("comp_mixed", "P", "11:3:2 mix")]
    mk = {"n16": "o", "n20": "s", "n24": "p", "n32": "h", "half": "^", "outage": "v", "L1.5": "<", "L2.5": ">", "L4": "D", "L5": "d", "comp_mixed": "P"}
    for cn, _, lab in fams:
        for arm in ARMS4:
            xs = K.metric(seeds, cn, arm, K.recall_frac, rows, lab, None, arm, "recall correct")
            ys = K.metric(seeds, cn, arm, K.alert_att, rows, lab, None, arm, "alert attainment")
            ax.scatter(np.mean(xs), np.mean(ys), marker=mk[cn], s=26, color=COLOR[arm], edgecolor="k", lw=0.3, zorder=3)
    ax.set_xlabel("Recall queries answered correctly by their deadline")
    ax.set_ylabel("Alert attainment")
    ax.set_xlim(0.15, 0.85)
    ax.set_ylim(-0.02, 1.0)
    F.style(ax, ygrid=True, xgrid=True)
    h1 = [Line2D([0], [0], marker="o", color="w", mfc=COLOR[a], mec="k", ms=5, label=NAME[a]) for a in ARMS4]
    h2 = [Line2D([0], [0], marker=mk[c], color="w", mfc="#BBB", mec="k", ms=5, label=l) for c, _, l in fams]
    fg.legend(handles=h1 + h2, loc="center left", bbox_to_anchor=(0.72, 0.5), fontsize=F.FS_T - 1, labelspacing=0.3, ncol=1)
    cap = ("Recall correctness against alert attainment for COVEX and three baselines in every evaluation condition, which are the fleet sizes, "
           "half memory, the outage, five deadlines and the mixed fleet. COVEX has the highest recall correctness in every condition shown "
           "and the highest alert attainment in all but three. Mooncake and LLF lead on alert attainment under the outage, with half memory and at the 1.5 s deadline. Single seed.")
    return F.save(fg, stem, cap, rows, seeds)
