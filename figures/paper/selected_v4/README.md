# selected_v4 (paper layout rows)

Each figure is one editable .pgf (matplotlib PGF backend, acmart fonts) with .pdf and .png previews, .rows.json and .caption.txt. Paper preamble needed: `\usepackage{pgf}` and `\providecommand\mathdefault[1]{#1}`. No figure is scaled in LaTeX and none has rasterized side files.

| file | position | width x height (in) | \input line |
|---|---|---|---|
| Fig01_teaser | Fig 1, §1 | 3.33 x 2.5 | `\input{Fig01_teaser.pgf}` |
| Fig02_accuracy_ttft | Fig 2, §2.2 | 3.33 x 1.6 | `\input{Fig02_accuracy_ttft.pgf}` |
| Fig05_row_e2e_scale_deadline | row 1, §5.2 to §5.4 | 7.0 x 1.6 | `\input{Fig05_row_e2e_scale_deadline.pgf}` |
| Fig08_row_outage_efficiency_ablation | row 2, §5.5 and §5.3 | 7.0 x 1.6 | `\input{Fig08_row_outage_efficiency_ablation.pgf}` |
| Fig11_live | Fig 11, §5.7, panels (b) and (c) | 3.33 x 1.6 | `\input{Fig11_live.pgf}` |
| AppB_characterization | Appendix B, panels (a) to (c) | 7.0 x 1.8 | `\input{AppB_characterization.pgf}` |
| AppB3_ap_time | Appendix B, cited in §2.2 for the alert numbers | 3.33 x 2.5 | `\input{AppB3_ap_time.pgf}` |
| AppC1_half_memory | Appendix C | 3.33 x 2.5 | `\input{AppC1_half_memory.pgf}` |

Other files: LAYOUT.md (heights with captions), CHECKS.md, GALLERY.pdf and test/ (the compiled acmart sigconf 10pt test document with lorem ipsum body text), hold/ (Fig03, AppC2 and AppC3 as built in v3, not in the gallery), extras/ (cumulative outage variant, Fig02a alert variant, cold-share rows).

Open issues: the n20 teaser cells beyond COVEX, Mooncake, Confidence cascade, LLF and SimpleStream are not run, so Fig 1 names the eight missing arms in its caption and rebuilds unchanged when their cell names are added to experiments/analysis/figures/selected_v4/cells_extra/teaser_n20.cells.txt. Fig 1 keeps the v3 height of 2.5 in and was not shrunk. Fig 2 (b) uses a y range of 0 to 14 s so the legend has a free corner; no value is changed.
