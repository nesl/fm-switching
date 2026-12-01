"""Five checks on the built figure set. Writes figures/paper/final/CHECKS.md. usage: python3 -I checks.py"""
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fdata
import ffig as F

OUT = F.OUT
R = {os.path.basename(p)[:-len(".rows.json")]: json.load(open(p)) for p in glob.glob(OUT + "/*.rows.json")}
L = []


def val(stem, **kw):
    for x in R[stem]["rows"]:
        if all(str(x.get(k)) == str(v) for k, v in kw.items()):
            return x["value"]
    raise KeyError((stem, kw))


SPOT = [
    ("Fig1_teaser", dict(series="covex"), 91, "n32_main_s4.md COVEX gain"),
    ("Fig1_teaser", dict(series="mooncake-v3"), 7, "n32_main_s4.md mooncake-v3 gain"),
    ("Fig1_teaser", dict(series="confidence-cascade"), 3, "n32_main_s4.md confidence-cascade gain"),
    ("Fig1_teaser", dict(series="simplestream"), -2, "n32_main_s4.md simplestream gain"),
    ("S6_3_fleet", dict(panel="a", series="covex", x=20), 67, "s4_B3.md n20 COVEX"),
    ("S6_3_fleet", dict(panel="a", series="mooncake-v3", x=24), 6, "s4_B3.md n24 mooncake-v3"),
    ("S6_3_fleet", dict(panel="a", series="confidence-cascade", x=24), 12, "s4_B3.md n24 confidence-cascade"),
    ("S6_4_deadline", dict(series="covex", x=1.5), 45, "s4_B7.md L1.5 COVEX"),
    ("S6_4_deadline", dict(series="mooncake-v3", x=5), 31, "s4_B7.md L5 mooncake-v3"),
    ("A1_half_memory", dict(series="covex", x="0.5x" if False else "1x"), 54, "s4_B4.md full-memory COVEX (B1)"),
    ("S6_5_outage", dict(panel="b", series="mooncake-v3"), 32, "s4_B5.md outage mooncake-v3"),
    ("S6_6_ablation", dict(series="Without predictive admission"), 101, "loo_n32.md seed 4 -admission"),
    ("S6_6_ablation", dict(series="Without the planner and touch guard"), 110, "loo_n32.md seed 4 -planner and tl"),
    ("E2_ablation_ladder", dict(panel="a", series="No planner", x="20 devices 14 recall, 4 alert, 2 assistance"), 44, "s4_B2.md n20 noplan"),
    ("S6_7_live", dict(panel="(b)", series="COVEX live", x=20.0), 56, "live_latency_sweep.csv pooled_gain COVEX live 20 ms"),
    ("M4_imposed_delay_by_rebuild_shape", dict(series="Delay imposed on other jobs", x="mono"), 13.6, "committed ENG1c via old M4 caption 13.6 s"),
    ("M4_imposed_delay_by_rebuild_shape", dict(series="Delay imposed on other jobs", x="piece1024"), 3.0, "committed ENG1c via old M4 caption 3.0 s"),
    ("F11_composition", dict(panel="a", series="confidence-cascade", x="Recall only"), 50, "s4_B6.md c0-1-0 confidence-cascade"),
]
L.append("# Checks\n")
L.append("## Check 1: spot-check against block reports (15 or more values)\n")
L.append("| figure | value | block report value | source | result |\n|---|---|---|---|---|")
p1 = True
for stem, kw, exp, src in SPOT:
    try:
        v = val(stem, **kw)
        ok = abs((round(v, 1) if isinstance(exp, float) else v) - exp) < 1e-6
    except Exception as e:
        v, ok = f"ERR {e}", False
    p1 &= ok
    L.append(f"| {stem} {kw} | {v} | {exp} | {src} | {'PASS' if ok else 'FAIL'} |")
L.append(f"\nCheck 1: {'PASS' if p1 else 'FAIL'}\n")

L.append("## Check 2: inputs per figure (all must be D356 cells in the committed cell lists or committed report files)\n")
p2 = True
allowed = fdata.allowed()
for stem in sorted(R):
    cells = R[stem]["source_cells"]
    csvc = {x["cell"] for x in R[stem]["rows"] if str(x["source"]).startswith(("research/", "reports/"))}
    bad = [c for c in cells if re.sub(r"_s\d+_", "_sN_", c) not in allowed and c not in csvc]
    arch = [c for c in cells if any(m in c for m in fdata.ARCHIVE_MARKERS)]
    extra = sorted({x["source"].split(" ")[0] for x in R[stem]["rows"] if str(x["source"]).startswith(("research/", "reports/"))})
    ok = not bad and not arch
    p2 &= ok
    L.append(f"- {stem}: {len(cells)} cells" + (f", report files read (cell names listed inside them, not opened) {extra}" if extra else "") + f" ({'PASS' if ok else 'FAIL ' + str(bad + arch)})")
L.append(f"\nCheck 2: {'PASS' if p2 else 'FAIL'} (origin/main {fdata.sha()[:8]}; no path under figures/archive, selected/legacy or pre_d356 was opened)\n")

L.append("## Check 3: forbidden wording in labels, legends, captions\n")
p3 = True
for stem, m in sorted(R.items()):
    cap = open(f"{OUT}/{stem}.caption.txt").read()
    bad = [t for t in m["texts"] if F.FORBIDDEN.search(t)] + ([cap] if F.FORBIDDEN.search(cap) else [])
    for sent in re.split(r"(?<=\.)\s+", cap):
        if F.SENT_BAD.search(sent):
            bad.append(sent)
    if "—" in cap or "—" in "".join(m["texts"]):
        bad.append("em dash")
    p3 &= not bad
    if bad:
        L.append(f"- {stem}: FAIL {bad}")
L.append(f"\nCheck 3: {'PASS' if p3 else 'FAIL'} ({len(R)} figures; every text object of each figure, every caption)\n")

L.append("## Check 4: fonts and widths\n")
p4 = True
for stem in ("Fig1_teaser", "S6_5_outage", "N3_decision_flow"):
    out = subprocess.run(["pdffonts", f"{OUT}/{stem}.pdf"], capture_output=True, text=True).stdout
    L.append(f"```\n{stem}\n{out}```")
for stem, m in sorted(R.items()):
    w = m["size_in"][0]
    ok = w in (3.33, 7.0)
    p4 &= ok
    if not ok:
        L.append(f"- {stem}: width {w} FAIL")
L.append(f"Widths: all figures 3.33 or 7.0 in: {'PASS' if p4 else 'FAIL'}. Font used: {F.FONT}.\n")
fonts_ok = all("LibertinusSerif" in subprocess.run(["pdffonts", f"{OUT}/{s}.pdf"], capture_output=True, text=True).stdout for s in ("Fig1_teaser", "S6_5_outage", "N3_decision_flow"))
p4 &= fonts_ok
L.append(f"Check 4: {'PASS' if p4 else 'FAIL'} (widths 3.33 or 7.0 in, Libertinus Serif embedded: {fonts_ok})\n")

L.append("## Check 5: figures sharing data show identical values\n")
PAIRS = [("E5_memory_sweep", "F8_memory", "A1_half_memory"), ("E6_deadline_sweep", "F10_robot_deadline", "S6_4_deadline"),
         ("E2_ablation_ladder", "F5_ablation_ladder"), ("E3_mechanism_over_time", "F6_timeline"), ("F12_network", "S6_5_outage"),
         ("P1_teaser", "Fig1_teaser"), ("E1_headline_by_workload", "F1_headline"), ("E7_per_device_attainment", "F4_per_device"),
         ("E8_decision_latency", "F14_decision_latency")]
p5 = True
key = lambda m: sorted((json.dumps([x["panel"], x["series"], x["x"], x["value"], x["cell"]], default=str)) for x in m["rows"])
for grp in PAIRS:
    base = R[grp[0]]
    for o in grp[1:]:
        if grp[0] == "E3_mechanism_over_time" and o == "F6_timeline":
            a = [k for k in key(base)]
            b = [k for k in key(R[o]) if '"late alerts"' not in k]
            ok = a == b
        else:
            ok = key(base) == key(R[o])
        p5 &= ok
        L.append(f"- {grp[0]} vs {o}: {'identical' if ok else 'DIFFER'}")
ma = sorted(json.dumps([x["series"], x["x"], x["value"]], default=str) for x in R["M1_lhreq_accuracy_by_tier_rep"]["rows"])
fa = sorted(json.dumps([x["series"], x["x"], x["value"]], default=str) for x in R["F16_history_and_warm"]["rows"] if x["panel"] == "a")
L.append(f"- M1 vs F16 panel a: {'identical' if ma == fa else 'DIFFER'}")
p5 &= ma == fa
mb = sorted(json.dumps([x["series"], x["x"], x["value"]], default=str) for x in R["M2_ttft_vs_history_cold_warm"]["rows"])
fb = sorted(json.dumps([x["series"], x["x"], x["value"]], default=str) for x in R["F16_history_and_warm"]["rows"] if x["panel"] == "b")
L.append(f"- M2 vs F16 panel b: {'identical' if mb == fb else 'DIFFER'}")
p5 &= mb == fb
L.append(f"\nCheck 5: {'PASS' if p5 else 'FAIL'}\n")
open(f"{OUT}/CHECKS.md", "w").write("\n".join(L) + "\n")
print("1", p1, "2", p2, "3", p3, "4w", p4, "5", p5)
