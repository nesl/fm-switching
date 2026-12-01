#!/usr/bin/env python3
"""One row per cell of the StudyREAL-NET stage 2 runs -> CSV and a Markdown table.

Usage: python3 build_sweep_table.py DATA_ROOT OUT_CSV [OUT_MD]
DATA_ROOT holds one directory per cell (named like the run dir) with h100/ files, core.json (figdata.cell_core + device-only floor),
and optionally stalls.json (stall_report.py) and calib/ (per-host delay calibration, live cells).
"""
import csv, glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = []


def parse(name):
    m = re.match(r"^(?P<arm>.+?)_n(?P<n>\d+)_s4_1200s_L3_epg_rq30(?P<qp>_qp)?_(?P<lv>wifi44|lat\d+ms)(?P<tw>_twin)?_d356$", name)
    if not m:
        return None
    lv = 44.8 if m["lv"] == "wifi44" else float(re.sub(r"\D", "", m["lv"]))
    return dict(n=int(m["n"]), level_ms=lv, arm=("COVEX cand-tl _qp" if m["arm"].startswith("covex") else m["arm"]), kind=("twin" if m["tw"] else "live"))


for d in sorted(glob.glob(os.path.join(sys.argv[1], "*_d356"))):
    name = os.path.basename(d)
    meta = parse(name)
    if meta is None or not os.path.exists(d + "/core.json") or not os.path.getsize(d + "/core.json"):
        continue
    core = json.loads(open(d + "/core.json").read().strip().splitlines()[-1])
    if not os.path.exists(d + "/analysis.json"):
        out = subprocess.run([sys.executable, os.path.join(HERE, "analyze_outcomes.py"), d], capture_output=True, text=True).stdout
        open(d + "/analysis.json", "w").write(out)
    an = json.load(open(d + "/analysis.json"))
    if not os.path.exists(d + "/stalls.json") and os.path.exists(d + "/h100/host_load.jsonl.gz") and os.path.exists(d + "/h100/lateness_detail.jsonl.gz"):
        out = subprocess.run([sys.executable, os.path.join(HERE, "stall_report.py"), d, "--min-ms", "500"], capture_output=True, text=True).stdout
        open(d + "/stalls.json", "w").write(out)
    st = json.load(open(d + "/stalls.json")) if os.path.exists(d + "/stalls.json") and os.path.getsize(d + "/stalls.json") else {}
    bt = an.get("by_type", {})
    fb_late = sum(v.get("fallback_late_cloud_answer", 0) for v in bt.values())
    fb_none = sum(v.get("fallback_no_cloud_answer", 0) for v in bt.values())
    imp = st.get("impact", {})
    row = dict(meta, cell=name, run_valid=an.get("run_valid"),
               pooled_correct=core.get("pooled_correct"), pooled_n=core.get("pooled_n"), pooled_gain_over_device_only=core.get("pooled_gain"),
               robot_correct=core.get("robot_correct"), robot_n=core.get("robot_n"), robot_on_time_frac=core.get("robot_on_time_frac"),
               ss_correct=core.get("ss_correct"), ss_n=core.get("ss_n"), ss_on_time_frac=core.get("ss_on_time_frac"),
               alert_attain_per_episode=core.get("dash_attain_per_episode"), alert_on_time_pooled=core.get("dash_on_time_pooled"),
               fallbacks_total=an.get("fallbacks_total"), fallback_no_cloud_answer=fb_none, fallback_late_cloud_answer=fb_late,
               ttft_p50_s=(an.get("first_token_s_overall") or {}).get("p50"), ttft_p99_s=(an.get("first_token_s_overall") or {}).get("p99"),
               tick_p99_ms=(an.get("tick_lateness") or {}).get("p99_ms"), tick_max_ms=(an.get("tick_lateness") or {}).get("max_ms"),
               stalls_over_500ms=st.get("n_stalls_over_ms"), worst_stall_s=st.get("longest_stall_s"),
               alert_inside_stall=(imp.get("alert") or {}).get("deadline_inside_stall"), alert_inside_stall_pct=(imp.get("alert") or {}).get("pct_inside"),
               recall_inside_stall=(imp.get("recall") or {}).get("deadline_inside_stall"), ss_inside_stall=(imp.get("SS") or {}).get("deadline_inside_stall"),
               n_requests=an.get("n_requests"), n_errors=an.get("n_errors"))
    ROWS.append(row)
ROWS.sort(key=lambda r: (r["n"], -r["level_ms"] if False else r["level_ms"], r["arm"], r["kind"]))
cols = list(ROWS[0].keys()) if ROWS else []
with open(sys.argv[2], "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(ROWS)
if len(sys.argv) > 3:
    with open(sys.argv[3], "w") as fh:
        fh.write("| n | level | arm | live/twin | pooled gain | robot correct | SS correct | SS on-time | alert attainment | fallbacks (none/late) | stalls >500 ms | worst stall | alerts in stall | valid |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
        for r in ROWS:
            fh.write("| %d | %g ms | %s | %s | %s | %s/%s | %s/%s | %s | %s | %s/%s | %s | %s s | %s (%s%%) | %s |\n" % (
                r["n"], r["level_ms"], r["arm"], r["kind"], r["pooled_gain_over_device_only"], r["robot_correct"], r["robot_n"], r["ss_correct"], r["ss_n"],
                r["ss_on_time_frac"], r["alert_attain_per_episode"], r["fallback_no_cloud_answer"], r["fallback_late_cloud_answer"],
                r["stalls_over_500ms"], r["worst_stall_s"], r["alert_inside_stall"], r["alert_inside_stall_pct"], r["run_valid"]))
print(len(ROWS), "rows ->", sys.argv[2])
