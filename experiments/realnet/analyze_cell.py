#!/usr/bin/env python3
"""Secondary metrics of one live cell from its collected files (stage 2 report).

Usage: python3 analyze_cell.py CELL_DIR
CELL_DIR holds the H100 files (run_meta.json, cell.json, request.jsonl, outcomes.jsonl) in `h100/`
and the device files (device_log_*.jsonl, uplink_*.jsonl) under any of orin1/ orin2/ orin4/ flash/.
Prints one JSON object: fallbacks by device type and reason, first-token latency per minute,
per-device uplink queue_s (device uplink log, which excludes the added delay), tick lateness, run_valid.
"""
import collections, glob, json, os, sys


def pc(x, p):
    x = sorted(x)
    return None if not x else x[min(len(x) - 1, int(round(p * (len(x) - 1))))]


def typ(d):
    return {"dash": "dashcam", "robo": "robot", "asst": "assistive"}[d[:4]]


def main(root):
    m = json.load(open(root + "/h100/run_meta.json"))
    c = json.load(open(root + "/h100/cell.json"))
    out = dict(run_valid=m.get("run_valid"), wall_s=m.get("wall_s"), tick_lateness=m.get("lateness"),
               n_opportunities=m.get("n_opportunities"), n_served=m.get("n_served"), n_within_L=m.get("n_within_L"),
               n_requests=c.get("n_requests"), n_errors=c.get("n_errors"), digests_equal=m.get("digests_equal"),
               answers_without_device_ack=(m.get("realnet") or {}).get("answers_without_device_ack"),
               unmatched_wire_events=(m.get("realnet") or {}).get("unmatched_wire_events"))
    fb = collections.defaultdict(lambda: collections.Counter())
    tot = collections.Counter()
    for f in sorted(glob.glob(root + "/*/device_log_*.jsonl")):
        d = os.path.basename(f)[11:-6]
        for l in open(f):
            r = json.loads(l)
            tot[typ(d)] += 1
            if r["source"] == "device":
                reason = "late_cloud_answer" if r.get("cloud_arrived") else "no_cloud_answer"
                fb[typ(d)][reason] += 1
    out["opportunities_by_type"] = dict(tot)
    out["fallbacks_by_type_reason"] = {t: dict(v) for t, v in fb.items()}
    out["fallbacks_total"] = sum(sum(v.values()) for v in fb.values())
    # first-token latency per minute of run time (request submit to first token), successful requests only
    t0 = None
    per = collections.defaultdict(list)
    for l in open(root + "/h100/request.jsonl"):
        r = json.loads(l)
        if r.get("http_status") != 200 or r.get("t_first_token") is None or r.get("t_submit") is None:
            continue
        per[int(r["t_submit"] // 60)].append(r["t_first_token"] - r["t_submit"])
    out["first_token_s_per_minute"] = {str(k): dict(n=len(v), p50=round(pc(v, .5), 3), p99=round(pc(v, .99), 3))
                                       for k, v in sorted(per.items())}
    allv = [x for v in per.values() for x in v]
    out["first_token_s_overall"] = dict(n=len(allv), p50=round(pc(allv, .5), 3), p99=round(pc(allv, .99), 3))
    q = {}
    for f in sorted(glob.glob(root + "/*/uplink_*.jsonl")):
        d = os.path.basename(f)[7:-6]
        xs = [json.loads(l)["queue_s"] * 1000.0 for l in open(f) if l.strip()]
        q[d] = dict(n=len(xs), p50_ms=round(pc(xs, .5), 3), p99_ms=round(pc(xs, .99), 3), max_ms=round(max(xs), 3))
    out["uplink_queue_ms_per_device"] = q
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1])
