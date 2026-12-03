"""README.md for selected_v4 including the per-figure details moved out of the captions. usage: python3 -I make_readme.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v4lib as V
from v4lib import F

OUT = F.OUT
H = json.load(open(f"{OUT}/_heights.json"))
INFO = [("Fig01_teaser", "Fig 1, §1", "3.33"), ("Fig02_accuracy_ttft", "Fig 2, §2.2", "3.33"), ("Fig05_row_e2e_scale_deadline", "row 1, §5.2 to §5.4", "7.0"),
        ("Fig08_row_outage_efficiency_ablation", "row 2, §5.5 and §5.3", "7.0"), ("Fig11_live", "Fig 11, §5.7, panels (b) and (c)", "3.33"),
        ("AppB_characterization", "Appendix B, panels (a) to (c)", "7.0"), ("AppB3_ap_time", "Appendix B, cited in §2.2 for the alert numbers", "3.33"), ("AppC1_half_memory", "Appendix C", "3.33")]
L = ["# selected_v4 (paper layout rows)", "",
     "Each figure is one editable .pgf (matplotlib PGF backend, acmart fonts) with .pdf and .png previews, .rows.json and a placeholder .caption.txt of at most two sentences. Paper preamble needed: `\\usepackage{pgf}` and `\\providecommand\\mathdefault[1]{#1}`. No figure is scaled in LaTeX and none has rasterized side files. The full method captions, cell names, seeds and caveats that used to sit in the captions are below and in the `notes` of each .rows.json.", "",
     "| file | position | width x height (in) | \\input line |", "|---|---|---|---|"]
for s, pos, w in INFO:
    d = json.load(open(f"{OUT}/{s}.rows.json"))
    L.append(f"| {s} | {pos} | {w} x {d['size_in'][1]} | `\\input{{{s}.pgf}}` |")
L += ["", "Other files: LAYOUT.md (heights with captions), CHECKS.md, GALLERY.pdf and test/ (the compiled acmart sigconf 10pt test document with lorem ipsum body text), hold/ (Fig03, AppC2 and AppC3 as built in v3, not in the gallery), extras/ (cumulative outage variant, Fig02a alert variant, cold-share rows).", "",
      "## Per-figure details", ""]
for s, pos, w in INFO:
    d = json.load(open(f"{OUT}/{s}.rows.json"))
    L.append(f"### {s}")
    L.append(f"- seeds: {d['seeds']}, origin/main sha {d['origin_main_sha'][:9]}, {len(d['source_cells'])} source cells listed in the rows.")
    for n in d["notes"]:
        L.append(f"- {n}")
    L.append("")
L += ["## Open issues", "",
      "- The n20 teaser cells beyond COVEX, Mooncake, Confidence cascade, LLF and SimpleStream are not run, so Fig 1 shows five arms and names the missing ones in the note above. Add their cell names to experiments/analysis/figures/selected_v4/cells_extra/teaser_n20.cells.txt and rebuild, no code change.",
      "- Axis ranges set to leave a free corner for legends (no value changed): Fig 2 (b) 0 to %.1f s, Fig 8 (b) 0 to %.1f M tokens." % (H.get("Fig02_b_ymax_1.6", [0, 8.5])[1], H.get("Fig08_tokens_ymax", [0, 7.5])[1]), ""]
open(f"{OUT}/README.md", "w").write("\n".join(L))
