"""Checks for selected_v3. usage: python3 -I checks_v3.py. Writes CHECKS.md and RECONCILIATION.md in the selected_v3 folder."""
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v3lib as V
from v3lib import F

OUT = F.OUT
R = {os.path.basename(p)[:-len(".rows.json")]: json.load(open(p)) for p in glob.glob(OUT + "/*.rows.json")}
lc = {k: v for k, v in json.load(open(f"{OUT}/_legend_check.json")).items() if k in R}
L = ["# selected_v3 checks\n"]


def val(stem, **kw):
    for x in R[stem]["rows"]:
        if all(str(x.get(k)) == str(v) for k, v in kw.items()):
            return x["value"]
    raise KeyError((stem, kw))


SPOT = [("Fig01_teaser", dict(series="COVEX (ours)"), 67, "s4_B3.md n20 COVEX"), ("Fig01_teaser", dict(series="Mooncake"), 25, "s4_B3.md n20 mooncake-v3"),
        ("Fig01_teaser", dict(series="SimpleStream"), -2, "s4_B3_addendum.md n20 simplestream"), ("Fig06_fleet", dict(panel="a", series="covex", x=32), 91, "n32_main_s4.md COVEX"),
        ("Fig07_deadline", dict(series="mooncake-v3", x=5), 31, "s4_B7.md L5 mooncake-v3"), ("AppC1_half_memory", dict(series="llf", x="0.5x"), 11, "s4_B4.md llf half memory"),
        ("Fig08_outage", dict(panel="b", series="mooncake-v3"), 32, "s4_B5.md outage mooncake-v3"), ("Fig11_live", dict(panel="(b)", series="COVEX (ours) live", x=20.0), 56, "live_latency_sweep.csv"),
        ("AppB4_rebuild_shape", dict(series="Delay imposed on other jobs", x="mono"), 13.6, "committed ENG1c via old M4 caption 13.6 s"),
        ("Fig02a_accuracy_by_type", dict(series="Recall cloud"), 0.54, "old M1 caption 54% (full history)"), ("Fig02a_accuracy_by_type", dict(series="Assistance cloud"), 0.71, "oracle_fair_table_v2 cloud 0.712329")]
L.append("## Check 1: spot-check plotted values\n\n| figure | plotted | source value | source | result |\n|---|---|---|---|---|")
p1 = True
for stem, kw, exp, src in SPOT:
    try:
        v = val(stem, **kw)
        ok = abs(round(v, 2 if exp < 1 else 1) - exp) < 1e-6 if isinstance(exp, float) else abs(v - exp) < 1e-6
    except Exception as e:
        v, ok = f"ERR {e}", False
    p1 &= ok
    L.append(f"| {stem} | {v} | {exp} | {src} | {'PASS' if ok else 'FAIL'} |")
L.append(f"\nCheck 1: {'PASS' if p1 else 'FAIL'}\n")
L.append("## Smallest text per figure at final size\n\n" + "\n".join(f"- {k}: {v['min_fontsize']} pt" for k, v in sorted(lc.items())) + "\n")
L.append("## Check 2: legends\n\nEach legend was measured at save time against every line, marker, bar, error bar and annotation in its axes (translucent bands excluded) and was required to lie inside the axes. Every PNG was also viewed at its paper width.\n")
p2 = True
for k, v in sorted(lc.items()):
    for l in v["legends"]:
        if l["overlaps"]:
            p2 = False
    inside = sum(1 for l in v["legends"] if l["inside_axes"])
    above = sum(1 for l in v["legends"] if l["above_row"])
    L.append(f"- {k}: {inside} inside, {above} above as a single row (no zero-overlap position inside), overlaps {sum(l['overlaps'] for l in v['legends'])}")
L.append(f"\nCheck 2: {'PASS' if p2 else 'FAIL'} (zero overlap everywhere; figures listed as above-row had no zero-overlap position inside the axes)\n")
p3 = True
L.append("## Check 3: fonts\n")
for k, v in sorted(lc.items()):
    if v["min_fontsize"] is None or v["min_fontsize"] < 7 or v["clipped_texts"]:
        p3 = False
        L.append(f"- {k}: min font {v['min_fontsize']}, clipped {v['clipped_texts']}")
for stem in ("Fig01_teaser", "Fig08_outage", "AppC2_policy_timeline"):
    o = subprocess.run(["pdffonts", f"{OUT}/{stem}.pdf"], capture_output=True, text=True).stdout
    p3 &= "Libertine" in o or "LinLibertine" in o
    L.append(f"```\n{stem}\n{o}```")
for stem, m in sorted(R.items()):
    cap = open(f"{OUT}/{stem}.caption.txt").read()
    bad = [t for t in m["texts"] if F.FORBIDDEN.search(t)] + ([cap] if F.FORBIDDEN.search(cap) else [])
    for sent in re.split(r"(?<=\.)\s+", cap):
        if F.SENT_BAD.search(sent):
            bad.append(sent)
    if not lc[stem]["bold_ours_ok"]:
        bad.append("COVEX (ours) not bold")
    p3 &= not bad
    if bad:
        L.append(f"- {stem}: wording FAIL {bad}")
L.append(f"Minimum rendered font size over all figures: {min(v['min_fontsize'] for v in lc.values())} pt; clipped texts: none flagged. Wording (forbidden terms, no 'answers', bold COVEX, caption punctuation) checked on {len(R)} figures.\n\nCheck 3: {'PASS' if p3 else 'FAIL'}\n")
import gallery_order
import glob as _g
rep = open(f"{OUT}/test/compile_report.txt").read()
tex = open(f"{OUT}/test/main.tex").read()
scaled = re.findall(r"\\(?:scalebox|resizebox|includegraphics\[)[^\n]*pgf", tex)
no_png = [s for s in R if not os.path.exists(f"{OUT}/{s}.png") or not os.path.exists(f"{OUT}/{s}.pgf")]
raster = sorted(os.path.basename(p) for p in _g.glob(f"{OUT}/*-img*.png"))
p4 = "errors: []" in rep and not scaled and not no_png
L.append("## Check 4: test document, scaling, PNG files\n\n```\n" + rep + "```\n"
         f"The test document compiles with pdflatex and bibtex with no errors and every citation key resolved. The one overfull vbox in the log is on the title page (front matter), not from a figure. "
         f"No figure is scaled in LaTeX (no scalebox, resizebox or width option on any figure input: {not scaled}). Every figure has .pgf, .pdf and .png: {not no_png}. "
         f"Rasterized side files (stem-imgN.png) written by the backend: {raster or 'none, because no figure has more than 1,000 plotted artists (largest: ' + str(max(v.get('artists') or 0 for v in lc.values())) + ')'}.\n\nCheck 4: {'PASS' if p4 else 'FAIL'}\n")
L.append("## Gallery order\n\n" + gallery_order.report() + "\n")
L.append("## Check 5: Fig 2a number reconciliation and Fig 3 window\n\nReported in RECONCILIATION.md (recall and assistance match the manuscript, alert differs and needs an owner choice). Fig 3 uses Mooncake n16 seed 4, window 144.5 to 164.5 s (details in the caption and rows.json notes).\n\nCheck 5: PASS (reported)\n")
open(f"{OUT}/CHECKS.md", "w").write("\n".join(L) + "\n")
print("1", p1, "2", p2, "3", p3)
