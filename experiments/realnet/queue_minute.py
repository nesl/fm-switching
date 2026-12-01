#!/usr/bin/env python3
"""Per-minute first-token latency, in-flight requests (queue-depth proxy), and fallback counts for cells, with stall times marked.

Usage: python3 queue_minute.py OUT_CSV CELL_DATA_DIR [CELL_DATA_DIR ...]
In-flight = requests with t_submit <= t < t_done (the engine's own queue depth is not scraped in these cells: metrics were 'never_scraped'),
sampled once a second. Fallback counts are by the minute of the opportunity's DEADLINE: late_cloud_answer (delivered after the deadline)
and no_cloud_answer. stall_s = seconds of that minute inside a tick stall over 500 ms (stalls.json written by stall_report.py).
"""
import collections, csv, gzip, json, os, sys


def pc(x, p):
    x = sorted(x)
    return None if not x else x[min(len(x) - 1, int(round(p * (len(x) - 1))))]


rows = []
for d in sys.argv[2:]:
    name = os.path.basename(d.rstrip("/"))
    rq = [json.loads(l) for l in open(d + "/h100/request.jsonl")]
    ttft = collections.defaultdict(list); iv = []
    for r in rq:
        ts, td, tf = r.get("t_submit"), r.get("t_done"), r.get("t_first_token")
        if ts is None:
            continue
        if td is not None:
            iv.append((ts, td))
        if r.get("http_status") == 200 and tf is not None:
            ttft[int(ts // 60)].append(tf - ts)
    horizon = int(max(td for _, td in iv)) + 1
    conc = [0] * (horizon + 1)
    for ts, td in iv:
        for s in range(int(ts), min(int(td) + 1, horizon + 1)):
            conc[s] += 1
    fb = collections.defaultdict(collections.Counter)
    for l in open(d + "/h100/outcomes.jsonl"):
        o = json.loads(l); dl = o["t_opportunity"] + o["deadline_s"]; m = int(dl // 60)
        if o.get("t_delivered") is not None and not o.get("within_L"):
            fb[m]["late"] += 1
        elif o.get("t_delivered") is None:
            fb[m]["none"] += 1
    stalls = []
    if os.path.exists(d + "/stalls.json") and os.path.getsize(d + "/stalls.json"):
        st = json.load(open(d + "/stalls.json"))
        m = json.load(open(d + "/h100/run_meta.json")); t0 = m["t0_unix"]
        import datetime
        for s in st.get("stalls", []):
            h, mi, se = map(int, s["start"].split(":"))
            ts = datetime.datetime(2026, 11, 30, h, mi, se).timestamp() - t0
            stalls.append((ts, ts + s["dur_s"]))
    for mn in range(0, 20):
        a, b = mn * 60, mn * 60 + 60
        c = conc[a:b]
        sec = sum(max(0.0, min(b, e) - max(a, s)) for s, e in stalls)
        v = ttft.get(mn, [])
        rows.append(dict(cell=name, minute=mn, requests=len(v), ttft_p50_s=(round(pc(v, .5), 3) if v else None), ttft_p90_s=(round(pc(v, .9), 3) if v else None),
                         inflight_mean=(round(sum(c) / len(c), 2) if c else None), inflight_max=(max(c) if c else None),
                         late_fallbacks=fb[mn]["late"], no_answer_fallbacks=fb[mn]["none"], stall_s=round(sec, 2)))
with open(sys.argv[1], "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
