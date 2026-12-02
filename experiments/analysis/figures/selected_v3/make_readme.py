"""Writes figures/paper/selected_v3/README.md. usage: python3 -I make_readme.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import v3lib as V
from v3lib import F

OUT = F.OUT
lc = json.load(open(f"{OUT}/_legend_check.json"))
ROWS = [("Fig01_teaser", "Fig 1, §1", "3.33 in", "five arms exist at n20 (COVEX, Mooncake, Confidence cascade, LLF, SimpleStream); the eight other teaser baselines are named in the caption. Add their cell names to experiments/analysis/figures/selected_v3/cells_extra/teaser_n20.cells.txt and rebuild, no code change"),
        ("Fig02a_accuracy_by_type", "Fig 2a, §2.2", "3.33 in", "alert numbers differ from the manuscript, see RECONCILIATION.md (owner choice)"),
        ("Fig02b_ttft_by_residency", "Fig 2b, §2.2", "3.33 in", ""),
        ("Fig03_rebuild_trace", "Fig 3, §2.4", "3.33 in", "Mooncake n16 seed 4, window 144.5 to 164.5 s (n32 has no warm to cold pair)"),
        ("Fig05_e2e", "Fig 5, §5.2", "7.0 in", ""), ("Fig06_fleet", "Fig 6, §5.3", "7.0 in", "LLF is below the device-only floor at 20 and 24 devices only"),
        ("Fig07_deadline", "Fig 7, §5.4", "3.33 in", "y axis extended to 105 to give the legend a free corner, no value changed"),
        ("Fig08_outage", "Fig 8, §5.5", "7.0 in", "cumulative variant in extras/Fig08_outage_cumulative_alt"),
        ("Fig09_useful_work", "Fig 9, §5.3", "7.0 in", "seeds 4, 5 and 7, 24 cells, engine-reported tokens"),
        ("Fig11_live", "Fig 11, §5.7", "4.6 in", "panels (b) and (c); the testbed photo is (a)"), ("Fig11_live_7in", "Fig 11, §5.7", "7.0 in", "wide variant"),
        ("AppB1_history", "Appendix B.1", "3.33 in", ""), ("AppB2_accuracy_latency", "Appendix B.2", "3.33 in", ""), ("AppB3_ap_time", "Appendix B.3", "3.33 in", ""),
        ("AppB4_rebuild_shape", "Appendix B.4", "3.33 in", ""), ("AppC1_half_memory", "Appendix C.1", "3.33 in", ""),
        ("AppC2_policy_timeline", "Appendix C.2", "7.0 in", "legends sit above their panels because the strips and bars leave no free corner"),
        ("AppC3_redundant_requests", "Appendix C.3", "3.33 in", "")]
L = ["# selected_v3", "",
     "Every figure is an editable .pgf written by matplotlib's PGF backend with the acmart text fonts (libertine, newtxmath, T1), so the paper typesets the text. Previews: .pdf (compiled by the backend) and .png. `test/main.tex` compiles all figures in an acmart sigconf 10pt document with pdflatex and bibtex, and `GALLERY.pdf` is that compiled document.", "",
     "## Paper preamble needed", "",
     "```", r"\usepackage{pgf}", r"\providecommand\mathdefault[1]{#1}", r"\graphicspath{{figures/}}  % only needed for figures that have rasterized -imgN.png side files", "```", "",
     "Do not scale the figures. Figures are drawn at their final width. Citation keys used by Fig 1 are qin2025mooncake, patidar2025ecollm, chen2024frugalgpt, aggarwal2024automix, shen2026simplestream, zhang2026streamscout, mok1983llf, liu1973edf, liu2025lmcache, pan2025kvflow, gao2024cachedattention (test/refs.bib has stubs). The .pdf and .png previews show the citation as the stub [00] because they are rendered outside the paper.", "",
     "Rasterized side files: none. No figure has more than 1,000 plotted artists (the largest has %d), so nothing is rasterized and there are no -imgN.png files; if a rebuild ever produces them they must stay next to the .pgf." % max(v.get("artists") or 0 for k, v in lc.items() if os.path.exists(f"{OUT}/{k}.pgf")), "",
     "## Figures", "", "| file | position | width | \\input line | smallest text | rasterized files | open issue |", "|---|---|---|---|---|---|---|"]
for s, pos, w, note in ROWS:
    L.append(f"| {s} | {pos} | {w} | `\\input{{{s}.pgf}}` | {lc[s]['min_fontsize']} pt | none | {note} |")
L += ["", "Fig 4 (system figure) and Fig 10 (ablation) are not produced here. F11 composition is not built.", "",
      "## Other files", "", "- CHECKS.md, RECONCILIATION.md (Fig 2a numbers against the manuscript), test/ (main.tex, refs.bib, compile_report.txt), extras/ (Fig08 cumulative variant, Fig02a alert variant on the EARLY1 numbers, rows of the dropped cold-share panel).",
      "- Code: experiments/analysis/figures/selected_v3/ (build_v3.py, make_test.py, checks_v3.py, make_readme.py).", ""]
open(f"{OUT}/README.md", "w").write("\n".join(L))
print("ok")
