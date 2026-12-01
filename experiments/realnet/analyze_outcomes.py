#!/usr/bin/env python3
"""Per-cell metrics from the files every cell (live or emulated twin) writes: outcomes, requests, run_meta, lateness detail.

Usage: python3 analyze_outcomes.py CELL_DATA_DIR   (the dir holds h100/ with run_meta.json outcomes.jsonl request.jsonl lateness_detail.jsonl.gz)
Fallback reasons (the same definition for live and twin): an opportunity that is not answered by the cloud in time falls back;
  no_cloud_answer = the cloud never delivered an answer for it, late_cloud_answer = delivered after its deadline.
Prints one JSON object.
"""
import collections, datetime, glob, gzip, json, os, sys


def pc(x, p):
    x = sorted(x)
    return None if not x else x[min(len(x) - 1, int(round(p * (len(x) - 1))))]


def typ(d):
    return {"dash": "dashcam", "robo": "robot", "asst": "assistive"}[str(d)[:4]]


def main(root):
    h = root + "/h100/"
    m = json.load(open(h + "run_meta.json"))
    c = json.load(open(h + "cell.json"))
    out = dict(run_valid=m.get("run_valid"), wall_s=m.get("wall_s"), n_requests=c.get("n_requests"), n_errors=c.get("n_errors"),
               digests_equal=m.get("digests_equal"), tick_lateness=m.get("lateness"))
    cnt = collections.defaultdict(collections.Counter)
    for l in open(h + "outcomes.jsonl"):
        o = json.loads(l)
        t = typ(o["device_id"])
        cnt[t]["opportunities"] += 1
        if o.get("t_delivered") is not None and o.get("within_L"):
            cnt[t]["cloud_in_time"] += 1
        elif o.get("t_delivered") is not None:
            cnt[t]["fallback_late_cloud_answer"] += 1
        else:
            cnt[t]["fallback_no_cloud_answer"] += 1
    out["by_type"] = {t: dict(v) for t, v in cnt.items()}
    out["fallbacks_total"] = sum(v["fallback_late_cloud_answer"] + v["fallback_no_cloud_answer"] for v in cnt.values())
    out["opportunities_total"] = sum(v["opportunities"] for v in cnt.values())
    per = collections.defaultdict(list)
    for l in open(h + "request.jsonl"):
        r = json.loads(l)
        if r.get("http_status") != 200 or r.get("t_first_token") is None or r.get("t_submit") is None:
            continue
        per[int(r["t_submit"] // 60)].append(r["t_first_token"] - r["t_submit"])
    out["first_token_s_per_minute"] = {str(k): dict(n=len(v), p50=round(pc(v, .5), 3), p99=round(pc(v, .99), 3)) for k, v in sorted(per.items())}
    allv = [x for v in per.values() for x in v]
    out["first_token_s_overall"] = dict(n=len(allv), p50=round(pc(allv, .5), 3), p99=round(pc(allv, .99), 3))
    t0 = m.get("t0_unix")
    ev = []
    if os.path.exists(h + "lateness_detail.jsonl.gz"):
        rows = [json.loads(l) for l in gzip.open(h + "lateness_detail.jsonl.gz", "rt")]
        big = [r for r in rows if r["lateness_ms"] > 100]
        out["tick_events_over_100ms"] = len(big)
        clusters = []
        for r in big:
            if clusters and r["due_t"] - clusters[-1]["end"] < 2.0:
                clusters[-1]["end"] = r["due_t"]; clusters[-1]["max_ms"] = max(clusters[-1]["max_ms"], r["lateness_ms"]); clusters[-1]["n"] += 1
            else:
                clusters.append(dict(start=r["due_t"], end=r["due_t"], max_ms=r["lateness_ms"], n=1))
        for k in clusters:
            k["clock"] = datetime.datetime.fromtimestamp(t0 + k["start"]).strftime("%H:%M:%S") if t0 else None
            k["max_ms"] = round(k["max_ms"], 1)
        out["tick_event_clusters"] = clusters[:20]
    q = {}
    for f in sorted(glob.glob(root + "/*/uplink_*.jsonl")):
        d = os.path.basename(f)[7:-6]
        xs = [json.loads(l)["queue_s"] * 1000.0 for l in open(f) if l.strip()]
        if xs:
            q[d] = dict(n=len(xs), p50_ms=round(pc(xs, .5), 3), p99_ms=round(pc(xs, .99), 3), max_ms=round(max(xs), 3))
    out["uplink_queue_ms_per_device"] = q
    cal = glob.glob(root + "/calib/*.json")
    if cal:
        out["applied_delay_per_host"] = {os.path.basename(f)[:-5]: {k: json.load(open(f)).get(k) for k in ("d_up_ms",)} |
                                         {"floor_p50_ms": json.load(open(f))["floor"]["p50_ms"], "verify_p50_ms": json.load(open(f))["verify"]["p50_ms"],
                                          "err_pct": json.load(open(f))["err_pct"]} for f in cal if os.path.basename(f) != "echo_pids.txt"}
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1])
