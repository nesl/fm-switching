#!/usr/bin/env python3
"""Build the n16 latency-sweep report (tables only; the prose is in the template) from the per-cell data directories.
Usage: python3 final_report.py DATA_ROOT OUT_MD OUT_CSV
"""
import csv, glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
root, out_md, out_csv = sys.argv[1], sys.argv[2], sys.argv[3]
cells = []
for d in sorted(glob.glob(root + "/*_d356")):
    n = os.path.basename(d)
    m = re.match(r"^(.+?)_n16_s4_1200s_L3_epg_rq30(_qp)?_(wifi44|lat\d+ms)(_twin)?_d356$", n)
    if not m or not os.path.exists(d + "/core.json") or not os.path.getsize(d + "/core.json"):
        continue
    core = json.loads(open(d + "/core.json").read().strip().splitlines()[-1])
    for f, script in (("analysis.json", "analyze_outcomes.py"), ("stalls.json", "stall_report.py")):
        if not os.path.exists(d + "/" + f) or not os.path.getsize(d + "/" + f):
            args = [sys.executable, os.path.join(HERE, script), d] + (["--min-ms", "500"] if script == "stall_report.py" else [])
            if script == "stall_report.py" and not os.path.exists(d + "/h100/host_load.jsonl.gz"):
                continue
            open(d + "/" + f, "w").write(subprocess.run(args, capture_output=True, text=True).stdout)
    an = json.load(open(d + "/analysis.json"))
    st = json.load(open(d + "/stalls.json")) if os.path.exists(d + "/stalls.json") and os.path.getsize(d + "/stalls.json") else {}
    lv = 44.8 if m[3] == "wifi44" else float(re.sub(r"\D", "", m[3]))
    imp = st.get("impact", {})
    cal = {}
    for f in glob.glob(d + "/calib/*.json"):
        c = json.load(open(f)); cal[os.path.basename(f)[:-5]] = (c["floor"]["p50_ms"], c["d_up_ms"], c["verify"]["p50_ms"], c["err_pct"])
    bt = an["by_type"]
    cells.append(dict(level_ms=lv, arm=("COVEX" if m[1].startswith("covex") else "mooncake-v3"), kind=("twin" if m[4] else "live"), cell=n,
        run_valid=an["run_valid"], pooled_correct=core["pooled_correct"], pooled_n=core["pooled_n"], device_only_pooled=core["device_only_pooled_correct"],
        pooled_gain=core["pooled_gain"], robot_correct=core["robot_correct"], robot_n=core["robot_n"], ss_correct=core["ss_correct"], ss_n=core["ss_n"],
        ss_on_time=core["ss_on_time_frac"], robot_on_time=core["robot_on_time_frac"], alert_attain=core["dash_attain_per_episode"], alert_on_time_pooled=core["dash_on_time_pooled"],
        fb_none=sum(v.get("fallback_no_cloud_answer", 0) for v in bt.values()), fb_late=sum(v.get("fallback_late_cloud_answer", 0) for v in bt.values()),
        fb_alert_none=bt["dashcam"].get("fallback_no_cloud_answer", 0), fb_alert_late=bt["dashcam"].get("fallback_late_cloud_answer", 0),
        fb_robot_none=bt["robot"].get("fallback_no_cloud_answer", 0), fb_robot_late=bt["robot"].get("fallback_late_cloud_answer", 0),
        fb_ss_none=bt["assistive"].get("fallback_no_cloud_answer", 0), fb_ss_late=bt["assistive"].get("fallback_late_cloud_answer", 0),
        ttft_p50=an["first_token_s_overall"]["p50"], ttft_p99=an["first_token_s_overall"]["p99"], tick_p99_ms=an["tick_lateness"]["p99_ms"], tick_max_ms=an["tick_lateness"]["max_ms"],
        stalls=st.get("n_stalls_over_ms"), worst_stall_s=st.get("longest_stall_s"),
        alert_in_stall=(imp.get("alert") or {}).get("deadline_inside_stall"), alert_in_stall_pct=(imp.get("alert") or {}).get("pct_inside"),
        recall_in_stall=(imp.get("recall") or {}).get("deadline_inside_stall"), ss_in_stall=(imp.get("SS") or {}).get("deadline_inside_stall"),
        stall_times=";".join("%s+%.2fs" % (s["start"], s["dur_s"]) for s in st.get("stalls", [])), n_requests=an["n_requests"], n_errors=an["n_errors"], cal=cal))
cells.sort(key=lambda c: (c["level_ms"], c["arm"] != "COVEX", c["kind"] != "live"))
cols = [k for k in cells[0] if k != "cal"]
with open(out_csv, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader()
    for c in cells: w.writerow({k: c[k] for k in cols})
def get(l, a, k):
    for c in cells:
        if c["level_ms"] == l and c["arm"] == a and c["kind"] == k: return c
    return None
L = []
L.append("| level | COVEX live | COVEX twin | mooncake-v3 live | mooncake-v3 twin | COVEX minus mooncake, live | twin |\n|---|---|---|---|---|---|---|")
for l in sorted({c["level_ms"] for c in cells}):
    g = lambda a, k: (get(l, a, k) or {}).get("pooled_gain")
    d = lambda k: (g("COVEX", k) - g("mooncake-v3", k)) if g("COVEX", k) is not None and g("mooncake-v3", k) is not None else "n/a"
    L.append("| %g ms | %s | %s | %s | %s | %s | %s |" % (l, g("COVEX", "live"), g("COVEX", "twin"), g("mooncake-v3", "live"), g("mooncake-v3", "twin"), d("live"), d("twin")))
T1 = "\n".join(L)
rows = ["| level | arm | live/twin | pooled gain | robot correct | SS correct | SS on-time | alert attainment | fallbacks (no answer / late) | first token p50 / p99 (s) | valid |\n|---|---|---|---|---|---|---|---|---|---|---|"]
for c in cells:
    rows.append("| %g ms | %s | %s | %+d (%d/%d) | %d/%d | %d/%d | %.3f | %.3f | %d / %d | %.2f / %.2f | %s |" % (c["level_ms"], c["arm"], c["kind"], c["pooled_gain"], c["pooled_correct"], c["pooled_n"], c["robot_correct"], c["robot_n"], c["ss_correct"], c["ss_n"], c["ss_on_time"], c["alert_attain"], c["fb_none"], c["fb_late"], c["ttft_p50"], c["ttft_p99"], c["run_valid"]))
T2 = "\n".join(rows)
rows = ["| level | arm | live/twin | tick p99 / max (ms) | stalls over 500 ms | worst stall (s) | alert deadlines inside stalls | recall | SS | stall times (H100 clock, start+duration) |\n|---|---|---|---|---|---|---|---|---|---|"]
for c in cells:
    rows.append("| %g ms | %s | %s | %.2f / %.0f | %s | %s | %s (%s%%) | %s | %s | %s |" % (c["level_ms"], c["arm"], c["kind"], c["tick_p99_ms"], c["tick_max_ms"], c["stalls"], c["worst_stall_s"], c["alert_in_stall"], c["alert_in_stall_pct"], c["recall_in_stall"], c["ss_in_stall"], c["stall_times"] or "none"))
T3 = "\n".join(rows)
rows = ["| level | arm | host | floor p50 (ms) | delay added (ms) | verified RTT p50 (ms) | error |\n|---|---|---|---|---|---|---|"]
for c in cells:
    if c["kind"] != "live": continue
    for h in ("orin1", "orin2", "orin4", "flash"):
        if h in c["cal"]:
            f, du, v, e = c["cal"][h]; rows.append("| %g ms | %s | %s | %.3f | %.3f | %.3f | %+.2f %% |" % (c["level_ms"], c["arm"], h, f, du, v, e))
T4 = "\n".join(rows)
open(out_md, "w").write(json.dumps(dict(T1=T1, T2=T2, T3=T3, T4=T4)))
print(len(cells), "cells")
