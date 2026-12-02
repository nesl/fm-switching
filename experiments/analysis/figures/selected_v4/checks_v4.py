"""Checks and LAYOUT.md for selected_v4. usage: python3 -I checks_v4.py"""
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v4lib as V
from v4lib import F

OUT = F.OUT
V3 = os.path.join(os.path.dirname(os.path.dirname(OUT)), "paper", "selected_v3")
STEMS = ["Fig01_teaser", "Fig02_accuracy_ttft", "Fig05_row_e2e_scale_deadline", "Fig08_row_outage_efficiency_ablation", "Fig11_live", "AppB_characterization", "AppB3_ap_time", "AppC_all_baselines", "AppC1_half_memory", "AppC2_policy_timeline"]
R = {s: json.load(open(f"{OUT}/{s}.rows.json")) for s in STEMS}
R3 = {os.path.basename(p)[:-len(".rows.json")]: json.load(open(p)) for p in glob.glob(V3 + "/*.rows.json")}
lc = {k: v for k, v in json.load(open(f"{OUT}/_legend_check.json")).items() if k in STEMS}
H = json.load(open(f"{OUT}/_heights.json"))
HIN = json.load(open(f"{OUT}/test/heights_in.json"))
L = ["# selected_v4 checks\n"]


def idx(rows, panel):
    return {(str(r["series"]), str(r["x"]), r.get("seed")): r["value"] for r in rows if r["panel"] == panel}


def cmp(v4stem, p4, v3stem, p3, label, rename=None):
    a, b = idx(R[v4stem]["rows"], p4), idx(R3[v3stem]["rows"], p3)
    if rename:
        b = {(rename.get(k[0], k[0]),) + k[1:]: v for k, v in b.items()}
    common = [k for k in a if k in b]
    bad = [k for k in common if (a[k] is None) != (b[k] is None) or (a[k] is not None and abs(a[k] - b[k]) > 1e-9)]
    return label, len(a), len(common), len(bad)


pairs = [cmp("Fig05_row_e2e_scale_deadline", "a", "Fig05_e2e", "a", "Row 1 (a) vs v3 Fig05(a)"), cmp("Fig05_row_e2e_scale_deadline", "b", "Fig06_fleet", "a", "Row 1 (b) vs v3 Fig06(a)"),
         cmp("Fig05_row_e2e_scale_deadline", "c", "Fig06_fleet", "b", "Row 1 (c) vs v3 Fig06(b)"), cmp("Fig05_row_e2e_scale_deadline", "d", "Fig07_deadline", "a", "Row 1 (d) vs v3 Fig07"),
         cmp("Fig08_row_outage_efficiency_ablation", "a", "Fig08_outage", "a", "Row 2 (a) vs v3 Fig08(a)"), cmp("Fig08_row_outage_efficiency_ablation", "b", "Fig09_useful_work", "a", "Row 2 (b) vs v3 Fig09(a)"),
         cmp("Fig11_live", "(b)", "Fig11_live", "(b)", "Fig 11 (b) vs v3"), cmp("Fig11_live", "(c)", "Fig11_live", "(c)", "Fig 11 (c) vs v3"),
         cmp("AppB_characterization", "a", "AppB1_history", "a", "App B (a) vs v3 AppB1"), cmp("AppB_characterization", "b", "AppB2_accuracy_latency", "a", "App B (b) vs v3 AppB2"),
         cmp("AppB_characterization", "c", "AppB4_rebuild_shape", "a", "App B (c) vs v3 AppB4"), cmp("AppB3_ap_time", "a", "AppB3_ap_time", "a", "App B.2 vs v3 AppB3"),
         cmp("Fig01_teaser", "a", "Fig01_teaser", "a", "Fig 1 vs v3")]
L.append("## Check 1: values unchanged against selected_v3 rows.json\n\n| comparison | v4 values | matched in v3 | differing |\n|---|---|---|---|")
p1 = True
for lab, n4, nc, nb in pairs:
    p1 &= nb == 0 and nc > 0
    L.append(f"| {lab} | {n4} | {nc} | {nb} |")
HOLD = json.load(open(os.path.join(OUT, "hold", "AppC2_policy_timeline.rows.json")))
hv = {(r["panel"], str(r["series"]), str(r["x"])): str(r["value"]) for r in HOLD["rows"]}
nv = {(r["panel"], str(r["series"]), str(r["x"])): str(r["value"]) for r in R["AppC2_policy_timeline"]["rows"] if r.get("kind") != "event"}
bad_c2 = [k for k in nv if k in hv and nv[k] != hv[k]]
miss_c2 = [k for k in hv if k not in nv]
L.append(f"| App C.3 timeline vs the held version (queries, tier, admission, planner, first token) | {len(nv)} | {len(nv) - len([k for k in nv if k not in hv])} | {len(bad_c2)} (held rows missing: {len(miss_c2)}) |")
p1 &= not bad_c2 and not miss_c2
a2 = idx(R["Fig02_accuracy_ttft"]["rows"], "a")
b3 = idx(R3["Fig02a_accuracy_by_type"]["rows"], "a")
rec = ["Recall device", "Recall cloud", "Assistance device", "Assistance cloud"]
a2v = {k[0]: v for k, v in a2.items()}
b3v = {k[0]: v for k, v in b3.items()}
ok2 = all(abs(a2v[r] - b3v[r]) < 1e-9 for r in rec)
p1 &= ok2
L.append(f"| Fig 2 (a) recall and assistance vs v3 Fig02a | 4 | 4 | {0 if ok2 else 'DIFF'} |")
cold4 = {k[1]: v for k, v in idx(R["Fig02_accuracy_ttft"]["rows"], "b").items() if k[0] in ("Cold (rebuilt)", "Warm in GPU")}
cold3 = {k[1]: v for k, v in idx(R3["Fig02b_ttft_by_residency"]["rows"], "a").items() if k[0] in ("Cold", "Warm in GPU")}
ok3 = all(abs(cold4[k] - cold3[k]) < 1e-9 for k in cold4 if k in cold3) and len([k for k in cold4 if k in cold3]) > 10
host4 = [r["value"] for r in R["Fig02_accuracy_ttft"]["rows"] if r["series"].startswith("Host offload")][0]
host3 = [r["value"] for r in R3["Fig02b_ttft_by_residency"]["rows"] if r["series"] == "Host restore at 11k"][0]
ok4 = abs(host4 - host3) < 1e-9
p1 &= ok3 and ok4
L.append(f"| Fig 2 (b) curves vs v3 Fig02b | {len(cold4)} | {len([k for k in cold4 if k in cold3])} | {0 if ok3 else 'DIFF'} |")
L.append(f"| Fig 2 (b) host point vs v3 host restore | 1 | 1 | {0 if ok4 else 'DIFF'} ({host4:.3f} s) |")
L.append(f"\nCheck 1: {'PASS' if p1 else 'FAIL'}\n")
L.append("## Check 2: legends (inside the axes with zero overlap, shared rows above the panels)\n")
p2 = True
for k, v in sorted(lc.items()):
    p2 &= all(l["overlaps"] == 0 for l in v["legends"])
    L.append(f"- {k}: " + ", ".join(("shared row above the panels" if l.get("shared") else ("inside" if l["inside_axes"] else "above")) + f" (overlaps {l['overlaps']})" for l in v["legends"]))
L.append(f"\nCheck 2: {'PASS' if p2 else 'FAIL'}\n")
L.append("## Check 3: smallest text at final size\n")
FLOOR = {"AppB3_ap_time": 7, "AppC1_half_memory": 9.5, "AppC_all_baselines": 9.5, "AppC2_policy_timeline": 9.5, "Fig02_accuracy_ttft": 9.5, "Fig05_row_e2e_scale_deadline": 9.5, "Fig08_row_outage_efficiency_ablation": 9.5}
p3 = True
for k, v in sorted(lc.items()):
    ok = v["min_fontsize"] is not None and v["min_fontsize"] >= FLOOR.get(k, 8.5) and not v["clipped_texts"] and v["bold_ours_ok"]
    p3 &= ok
    L.append(f"- {k}: {v['min_fontsize']} pt, clipped {v['clipped_texts']}")
for stem in STEMS:
    cap = open(f"{OUT}/{stem}.caption.txt").read()
    bad = [t for t in R[stem]["texts"] if F.FORBIDDEN.search(t)] + ([cap] if F.FORBIDDEN.search(cap) else [])
    bad += [s for s in re.split(r"(?<=\.)\s+", cap) if F.SENT_BAD.search(s)]
    nsent = len([s for s in re.split(r"(?<=\.)\s+", cap.strip()) if s])
    if nsent > 2:
        bad.append(f"{nsent} sentences")
    p3 &= not bad
    if bad:
        L.append(f"- {stem}: wording FAIL {bad}")
L.append(f"\nCaptions are placeholders of at most two sentences. Check 3: {'PASS' if p3 else 'FAIL'}\n")
rep = open(f"{OUT}/test/compile_report.txt").read()
p4 = "errors: []" in rep and "overfull boxes: []" in rep and "undefined citations: []" in rep and all(os.path.exists(f"{OUT}/{s}.{e}") for s in STEMS for e in ("pgf", "pdf", "png"))
L.append("## Check 4: test document\n\n```\n" + rep + "```\nGALLERY.pdf is the compiled acmart sigconf 10pt document with lorem ipsum body text.\n\nCheck 4: " + ("PASS" if p4 else "FAIL") + "\n")
# layout
stated = {"Fig01_teaser": 2.0, "Fig02_accuracy_ttft": 1.6, "Fig05_row_e2e_scale_deadline": 1.6, "Fig08_row_outage_efficiency_ablation": 1.6, "Fig11_live": 1.6, "AppB_characterization": 1.8, "AppB3_ap_time": 2.5, "AppC1_half_memory": 2.5, "AppC_all_baselines": 0, "AppC2_policy_timeline": 0}
width = {"Fig01_teaser": 3.33, "Fig02_accuracy_ttft": 3.33, "Fig05_row_e2e_scale_deadline": 7.0, "Fig08_row_outage_efficiency_ablation": 7.0, "Fig11_live": 3.33, "AppB_characterization": 7.0, "AppB3_ap_time": 3.33, "AppC_all_baselines": 3.33, "AppC1_half_memory": 3.33, "AppC2_policy_timeline": 7.0}
LY = ["# LAYOUT (heights in inches)\n", "Figure height is the drawn figure. Total height is the figure plus its caption at its column width in acmart sigconf 10pt, measured in LaTeX (`test/heights_in.json`, caption font and spacing of the class).\n",
      "| figure | width | stated height | drawn height | total with caption |", "|---|---|---|---|---|"]
tot = 0
for s in STEMS:
    drawn = json.load(open(f"{OUT}/{s}.rows.json"))["size_in"][1]
    t = HIN[s]
    if s in ("Fig01_teaser", "Fig02_accuracy_ttft", "Fig05_row_e2e_scale_deadline", "Fig08_row_outage_efficiency_ablation", "Fig11_live"):
        tot += t
    LY.append(f"| {s} | {width[s]} in | {stated[s]} | {drawn} | {t:.2f} |")
LY.append(f"\nSum of the main-text figures (Fig 1, Fig 2, row 1, row 2, Fig 11) including captions: {tot:.2f} in. Their figure heights alone sum to {sum(json.load(open(f'{OUT}/{s}.rows.json'))['size_in'][1] for s in STEMS[:5]):.2f} in.\n")
LY.append("Single-column figures sit in one 3.33 in column and the double-column rows span both columns, so the page cost of the main text is the two double-column rows plus half of the single-column heights when two columns are used, which is an upper bound from the sums above, not a page count.\n")
fit = [f"{k}: stated {v[0]} in, smallest working {v[1]} in" for k, v in H.items()]
LY.append("Height search (smallest height with 7 pt text and zero legend overlap, step 0.01 in): " + "; ".join(fit) + ".")
open(f"{OUT}/LAYOUT.md", "w").write("\n".join(LY) + "\n")
L.append("## Check 5: LAYOUT.md written\n\nCheck 5: PASS\n")
open(f"{OUT}/CHECKS.md", "w").write("\n".join(L) + "\n")
print("1", p1, "2", p2, "3", p3, "4", p4)
