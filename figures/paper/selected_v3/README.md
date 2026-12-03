# selected_v3

Every figure is an editable .pgf written by matplotlib's PGF backend with the acmart text fonts (libertine, newtxmath, T1), so the paper typesets the text. Previews: .pdf (compiled by the backend) and .png. `test/main.tex` compiles all figures in an acmart sigconf 10pt document with pdflatex and bibtex, and `GALLERY.pdf` is that compiled document.

## Paper preamble needed

```
\usepackage{pgf}
\providecommand\mathdefault[1]{#1}
\graphicspath{{figures/}}  % only needed for figures that have rasterized -imgN.png side files
```

Do not scale the figures. Figures are drawn at their final width. Citation keys used by Fig 1 are qin2025mooncake, patidar2025ecollm, chen2024frugalgpt, aggarwal2024automix, shen2026simplestream, zhang2026streamscout, mok1983llf, liu1973edf, liu2025lmcache, pan2025kvflow, gao2024cachedattention (test/refs.bib has stubs). The .pdf and .png previews show the citation as the stub [00] because they are rendered outside the paper.

Rasterized side files: none. No figure has more than 1,000 plotted artists (the largest has 225), so nothing is rasterized and there are no -imgN.png files; if a rebuild ever produces them they must stay next to the .pgf.

## Figures

| file | position | width | \input line | smallest text | rasterized files | open issue |
|---|---|---|---|---|---|---|
| Fig01_teaser | Fig 1, §1 | 3.33 in | `\input{Fig01_teaser.pgf}` | 7.0 pt | none | five arms exist at n20 (COVEX, Mooncake, Confidence cascade, LLF, SimpleStream); the eight other teaser baselines are named in the caption. Add their cell names to experiments/analysis/figures/selected_v3/cells_extra/teaser_n20.cells.txt and rebuild, no code change |
| Fig02a_accuracy_by_type | Fig 2a, §2.2 | 3.33 in | `\input{Fig02a_accuracy_by_type.pgf}` | 7.0 pt | none | alert numbers differ from the manuscript, see RECONCILIATION.md (owner choice) |
| Fig02b_ttft_by_residency | Fig 2b, §2.2 | 3.33 in | `\input{Fig02b_ttft_by_residency.pgf}` | 7.0 pt | none |  |
| Fig03_rebuild_trace | Fig 3, §2.4 | 3.33 in | `\input{Fig03_rebuild_trace.pgf}` | 7.0 pt | none | Mooncake n16 seed 4, window 144.5 to 164.5 s (n32 has no warm to cold pair) |
| Fig05_e2e | Fig 5, §5.2 | 7.0 in | `\input{Fig05_e2e.pgf}` | 7.0 pt | none |  |
| Fig06_fleet | Fig 6, §5.3 | 7.0 in | `\input{Fig06_fleet.pgf}` | 7.0 pt | none | LLF is below the device-only floor at 20 and 24 devices only |
| Fig07_deadline | Fig 7, §5.4 | 3.33 in | `\input{Fig07_deadline.pgf}` | 7.5 pt | none | y axis extended to 105 to give the legend a free corner, no value changed |
| Fig08_outage | Fig 8, §5.5 | 7.0 in | `\input{Fig08_outage.pgf}` | 7.0 pt | none | cumulative variant in extras/Fig08_outage_cumulative_alt |
| Fig09_useful_work | Fig 9, §5.3 | 7.0 in | `\input{Fig09_useful_work.pgf}` | 7.0 pt | none | seeds 4, 5 and 7, 24 cells, engine-reported tokens |
| Fig11_live | Fig 11, §5.7 | 4.6 in | `\input{Fig11_live.pgf}` | 7.5 pt | none | panels (b) and (c); the testbed photo is (a) |
| Fig11_live_7in | Fig 11, §5.7 | 7.0 in | `\input{Fig11_live_7in.pgf}` | 7.5 pt | none | wide variant |
| AppB1_history | Appendix B.1 | 3.33 in | `\input{AppB1_history.pgf}` | 7.0 pt | none |  |
| AppB2_accuracy_latency | Appendix B.2 | 3.33 in | `\input{AppB2_accuracy_latency.pgf}` | 7.5 pt | none |  |
| AppB3_ap_time | Appendix B.3 | 3.33 in | `\input{AppB3_ap_time.pgf}` | 7.5 pt | none |  |
| AppB4_rebuild_shape | Appendix B.4 | 3.33 in | `\input{AppB4_rebuild_shape.pgf}` | 7.5 pt | none |  |
| AppC1_half_memory | Appendix C.1 | 3.33 in | `\input{AppC1_half_memory.pgf}` | 7.5 pt | none |  |
| AppC2_policy_timeline | Appendix C.2 | 7.0 in | `\input{AppC2_policy_timeline.pgf}` | 7.0 pt | none | legends sit above their panels because the strips and bars leave no free corner |
| AppC3_redundant_requests | Appendix C.3 | 3.33 in | `\input{AppC3_redundant_requests.pgf}` | 7.0 pt | none |  |

Fig 4 (system figure) and Fig 10 (ablation) are not produced here. F11 composition is not built.

## Other files

- CHECKS.md, RECONCILIATION.md (Fig 2a numbers against the manuscript), test/ (main.tex, refs.bib, compile_report.txt), extras/ (Fig08 cumulative variant, Fig02a alert variant on the EARLY1 numbers, rows of the dropped cold-share panel).
- Code: experiments/analysis/figures/selected_v3/ (build_v3.py, make_test.py, checks_v3.py, make_readme.py).
