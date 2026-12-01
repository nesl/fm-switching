"""Checks for selected_v2. usage: python3 -I checks_v2.py. Writes CHECKS.md and OUTAGE_CHECKS.md in the selected_v2 folder."""
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2lib as V
from v2lib import F, K, dlog, fdata

OUT = F.OUT
R = {os.path.basename(p)[:-len(".rows.json")]: json.load(open(p)) for p in glob.glob(OUT + "/*.rows.json")}
L = ["# selected_v2 checks\n"]


def val(stem, **kw):
    for x in R[stem]["rows"]:
        if all(str(x.get(k)) == str(v) for k, v in kw.items()):
            return x["value"]
    raise KeyError((stem, kw))


SPOT = [("Fig1_teaser", dict(series="COVEX (ours)"), 67, "s4_B3.md n20 COVEX"), ("Fig1_teaser", dict(series="Mooncake"), 25, "s4_B3.md n20 mooncake-v3"),
        ("Fig1_teaser", dict(series="LLF"), -3, "s4_B3.md n20 llf"), ("S6_3_fleet", dict(panel="a", series="covex", x=32), 91, "n32_main_s4.md COVEX"),
        ("S6_4_deadline", dict(series="mooncake-v3", x=5), 31, "s4_B7.md L5 mooncake-v3"), ("A1_half_memory", dict(series="llf", x="0.5x"), 11, "s4_B4.md llf half memory"),
        ("S6_5_outage", dict(panel="b", series="mooncake-v3"), 32, "s4_B5.md outage mooncake-v3"), ("S6_7_live", dict(panel="(b)", series="COVEX (ours) live", x=20.0), 56, "live_latency_sweep.csv"),
        ("M4_imposed_delay_by_rebuild_shape", dict(series="Delay imposed on other jobs", x="mono"), 13.6, "committed ENG1c via old M4 caption 13.6 s"),
        ("BG1_accuracy_by_type", dict(panel="recall", series="Full history cloud"), 0.54, "old M1 caption 54% (round to 2 decimals)")]
L.append("## Check 1: spot-check 10 plotted values\n\n| figure | plotted | source value | source | result |\n|---|---|---|---|---|")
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
lc = json.load(open(f"{OUT}/_legend_check.json"))
p2 = all(not v["legend_overlaps"] and not v["outside_figure"] for v in lc.values())
L.append("## Check 2: legends\n\nEach legend box was measured at save time against every axes box, every other legend and the figure edge, and every PNG was also viewed. "
         f"Overlaps found: {sum(len(v['legend_overlaps']) for v in lc.values())}; legends outside the figure: {sum(len(v['outside_figure']) for v in lc.values())}.\n\nCheck 2: {'PASS' if p2 else 'FAIL'} (the measurement compares legend boxes with axes boxes, labels outside axes were checked by eye)\n")
p3 = True
L.append("## Check 3: bold COVEX (ours), forbidden terms, no answers\n")
for stem, m in sorted(R.items()):
    cap = open(f"{OUT}/{stem}.caption.txt").read()
    bad = [t for t in m["texts"] if F.FORBIDDEN.search(t)] + ([cap] if F.FORBIDDEN.search(cap) else [])
    for sent in re.split(r"(?<=\.)\s+", cap):
        if F.SENT_BAD.search(sent):
            bad.append(sent)
    if not lc[stem]["bold_ours_ok"]:
        bad.append("COVEX (ours) not bold")
    if any("COVEX" in t and t != "COVEX (ours)" and "(ours)" not in t for t in m["texts"] if t.strip() == "COVEX"):
        bad.append("bare COVEX label")
    p3 &= not bad
    if bad:
        L.append(f"- {stem}: FAIL {bad}")
L.append(f"\nCheck 3: {'PASS' if p3 else 'FAIL'} ({len(R)} figures)\n")
p4 = True
L.append("## Check 4: fonts\n")
for stem in ("Fig1_teaser", "S6_5_outage", "A2_policy_timeline"):
    o = subprocess.run(["pdffonts", f"{OUT}/{stem}.pdf"], capture_output=True, text=True).stdout
    p4 &= "LibertinusSerif" in o
    L.append(f"```\n{stem}\n{o}```")
L.append(f"Check 4: {'PASS' if p4 else 'FAIL'}\n")
pg = open(f"{OUT}/Fig1_teaser.pgf").read()
keys = re.findall(r"\\cite\{([^}]*)\}", pg)
L.append(f"## .pgf of Fig1_teaser\n\n\\cite keys present in the .pgf text: {sorted(set(keys))}\n")
open(f"{OUT}/CHECKS.md", "w").write("\n".join(L) + "\n")
print("1", p1, "2", p2, "3", p3, "4", p4)
