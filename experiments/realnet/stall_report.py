#!/usr/bin/env python3
"""Tick-stall report for one cell: every stall over a threshold with what coincided, and the impact on outcomes.

Usage: python3 stall_report.py CELL_DATA_DIR [--min-ms 500] [--sampler LOG ...] [--mine HH:MM:SS=label ...]
CELL_DATA_DIR holds h100/ (run_meta.json, lateness_detail.jsonl.gz, host_load.jsonl.gz, outcomes.jsonl) and, for a live cell, the device
uplink logs under orin1/ orin2/ orin4/ flash/.
A STALL is a run of ticks whose lateness exceeds --min-ms; its window is [issue time - lateness, issue time] (see the note in the code).
Impact: an outcome is INSIDE a stall if its deadline (t_opportunity + deadline_s) falls in a window. Counted per type
(dashcam = alert, robot = recall, assistive = SS), with how many of them ended in time.
Queue B starts a cell every 21.5 min from 14:14:11 (flash's relay); times are +-1 min.
"""
import argparse, bisect, collections, datetime, glob, gzip, json, os, re

def hms(t): return datetime.datetime.fromtimestamp(t).strftime("%H:%M:%S")
def typ(d): return {"dash": "alert", "robo": "recall", "asst": "SS"}[str(d)[:4]]

ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("--min-ms", type=float, default=500.0)
ap.add_argument("--sampler", nargs="*", default=[]); a = ap.parse_args()
h = a.root + "/h100/"
m = json.load(open(h + "run_meta.json")); t0 = m["t0_unix"]
ticks = [json.loads(l) for l in gzip.open(h + "lateness_detail.jsonl.gz", "rt")]
ticks = [r for r in ticks if r.get("kind", "tick") == "tick" or True]
big = [r for r in ticks if r["lateness_ms"] > a.min_ms]
wins = []
for r in sorted(big, key=lambda r: r["due_t"] - r["lateness_ms"] / 1000.0):
    # NOTE: the `due_t` column of lateness_detail is the run-clock time at which the tick was ISSUED (NetLateness.add stamps
    # self._clock() when it is called), not the time it was due. A late tick therefore occupied [issue - lateness, issue].
    s, e = r["due_t"] - r["lateness_ms"] / 1000.0, r["due_t"]
    if wins and s <= wins[-1]["end"] + 0.05:
        wins[-1]["end"] = max(wins[-1]["end"], e); wins[-1]["max_ms"] = max(wins[-1]["max_ms"], r["lateness_ms"]); wins[-1]["n"] += 1
    else:
        wins.append(dict(start=s, end=e, max_ms=r["lateness_ms"], n=1))
hl = [json.loads(l) for l in gzip.open(h + "host_load.jsonl.gz", "rt")] if os.path.exists(h + "host_load.jsonl.gz") else []
hl_t = [x["t"] for x in hl]
b_starts = [datetime.datetime(2026, 11, 30, 14, 14, 11).timestamp() + k * 1290 for k in range(-1, 12)]
samp = []
for f in a.sampler:
    for l in open(f):
        mm = re.match(r"== (\d\d):(\d\d):(\d\d)", l)
        if mm: samp.append(datetime.datetime(2026, 11, 30, int(mm[1]), int(mm[2]), int(mm[3])).timestamp())
ups = []
for f in glob.glob(a.root + "/*/uplink_*.jsonl"):
    d = os.path.basename(f)[7:-6]
    for l in open(f):
        r = json.loads(l); ups.append((t0 + r["t_offer"], d, r["queue_s"], r["t_start"] - r["t_offer"]))
out = dict(cell=os.path.basename(a.root.rstrip("/")), t0=hms(t0), n_stalls_over_ms=len(wins), threshold_ms=a.min_ms, stalls=[])
for w in wins:
    ts, te = t0 + w["start"], t0 + w["end"]
    near = [x for x in hl if ts - 3 <= x["t"] <= te + 3]
    busy = max((x["host_busy_frac"] for x in near), default=None)
    oth = max((x["other_cpu_cores"] for x in near), default=None)
    la = max((x["loadavg_1m"] for x in near), default=None)
    top = collections.Counter()
    for x in near:
        for u, c in x.get("other_top", []): top[u] = max(top[u], c)
    nb = min(b_starts, key=lambda b: abs(b - ts))
    ns = [s for s in samp if ts - 3 <= s <= te + 1]
    uq = [q for (to, d, q, qq) in ups if ts - 1 <= to <= te + 1]
    out["stalls"].append(dict(start=hms(ts), run_t=round(w["start"], 1), dur_s=round(w["end"] - w["start"], 2), max_ms=round(w["max_ms"]), ticks=w["n"],
        host_busy_max=busy, other_cpu_cores_max=oth, loadavg_max=la, busiest_users_cores={k: round(v, 1) for k, v in top.most_common(3)},
        nearest_queueB_start=hms(nb), secs_from_queueB_start=round(ts - nb), my_sampler_runs_in_window=[hms(s) for s in ns],
        device_uplink_offers_in_window=len(uq), device_uplink_queue_max_ms=(round(max(uq) * 1000, 1) if uq else None)))
base = collections.Counter(); inside = collections.Counter()
for l in open(h + "outcomes.jsonl"):
    o = json.loads(l); dl = o["t_opportunity"] + o["deadline_s"]; ty = typ(o["device_id"])
    ok = o.get("t_delivered") is not None and o.get("within_L")
    base[(ty, "n")] += 1; base[(ty, "ok")] += 1 if ok else 0
    if any(w["start"] <= dl <= w["end"] for w in wins):
        inside[(ty, "n")] += 1; inside[(ty, "ok")] += 1 if ok else 0
imp = {}
for ty in ("alert", "recall", "SS"):
    n, k, ni, ki = base[(ty, "n")], base[(ty, "ok")], inside[(ty, "n")], inside[(ty, "ok")]
    imp[ty] = dict(outcomes=n, deadline_inside_stall=ni, pct_inside=round(100.0 * ni / n, 3) if n else None,
                   in_time_all=round(k / n, 4) if n else None, in_time_inside=round(ki / ni, 4) if ni else None)
out["impact"] = imp
out["stall_total_s"] = round(sum(w["end"] - w["start"] for w in wins), 2); out["longest_stall_s"] = round(max([w["end"] - w["start"] for w in wins] or [0]), 2)
print(json.dumps(out, indent=1))
