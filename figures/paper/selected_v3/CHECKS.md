# selected_v3 checks

## Check 1: spot-check plotted values

| figure | plotted | source value | source | result |
|---|---|---|---|---|
| Fig01_teaser | 67 | 67 | s4_B3.md n20 COVEX | PASS |
| Fig01_teaser | 25 | 25 | s4_B3.md n20 mooncake-v3 | PASS |
| Fig01_teaser | -2 | -2 | s4_B3_addendum.md n20 simplestream | PASS |
| Fig06_fleet | 91 | 91 | n32_main_s4.md COVEX | PASS |
| Fig07_deadline | 31 | 31 | s4_B7.md L5 mooncake-v3 | PASS |
| AppC1_half_memory | 11 | 11 | s4_B4.md llf half memory | PASS |
| Fig08_outage | 32 | 32 | s4_B5.md outage mooncake-v3 | PASS |
| Fig11_live | 56.0 | 56 | live_latency_sweep.csv | PASS |
| AppB4_rebuild_shape | 13.561675000000001 | 13.6 | committed ENG1c via old M4 caption 13.6 s | PASS |
| Fig02a_accuracy_by_type | 0.5362318840579711 | 0.54 | old M1 caption 54% (full history) | PASS |
| Fig02a_accuracy_by_type | 0.7123287671232876 | 0.71 | oracle_fair_table_v2 cloud 0.712329 | PASS |

Check 1: PASS

## Smallest text per figure at final size

- AppB1_history: 7.0 pt
- AppB2_accuracy_latency: 7.5 pt
- AppB3_ap_time: 7.5 pt
- AppB4_rebuild_shape: 7.5 pt
- AppC1_half_memory: 7.5 pt
- AppC2_policy_timeline: 7.0 pt
- AppC3_redundant_requests: 7.0 pt
- Fig01_teaser: 7.0 pt
- Fig02a_accuracy_by_type: 7.0 pt
- Fig02b_ttft_by_residency: 7.0 pt
- Fig03_rebuild_trace: 7.0 pt
- Fig05_e2e: 7.0 pt
- Fig06_fleet: 7.0 pt
- Fig07_deadline: 7.5 pt
- Fig08_outage: 7.0 pt
- Fig09_useful_work: 7.0 pt
- Fig11_live: 7.5 pt
- Fig11_live_7in: 7.5 pt

## Check 2: legends

Each legend was measured at save time against every line, marker, bar, error bar and annotation in its axes (translucent bands excluded) and was required to lie inside the axes. Every PNG was also viewed at its paper width.

- AppB1_history: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- AppB2_accuracy_latency: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- AppB3_ap_time: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- AppB4_rebuild_shape: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- AppC1_half_memory: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- AppC2_policy_timeline: 0 inside, 3 above as a single row (no zero-overlap position inside), overlaps 0
- AppC3_redundant_requests: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- Fig01_teaser: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- Fig02a_accuracy_by_type: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- Fig02b_ttft_by_residency: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- Fig03_rebuild_trace: 2 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- Fig05_e2e: 0 inside, 2 above as a single row (no zero-overlap position inside), overlaps 0
- Fig06_fleet: 2 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- Fig07_deadline: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- Fig08_outage: 0 inside, 1 above as a single row (no zero-overlap position inside), overlaps 0
- Fig09_useful_work: 2 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- Fig11_live: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0
- Fig11_live_7in: 1 inside, 0 above as a single row (no zero-overlap position inside), overlaps 0

Check 2: PASS (zero overlap everywhere; figures listed as above-row had no zero-overlap position inside the axes)

## Check 3: fonts

```
Fig01_teaser
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
LLYZRU+LinLibertineT                 Type 1            Custom           yes yes yes     11  0
XEDHET+LinLibertineTB                Type 1            Custom           yes yes yes     12  0
GBCFZE+txsys                         Type 1            Builtin          yes yes yes     13  0
```
```
Fig08_outage
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
HYXQTF+LinLibertineT                 Type 1            Custom           yes yes yes     11  0
ZTIDEL+LinLibertineTB                Type 1            Custom           yes yes yes     12  0
```
```
AppC2_policy_timeline
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
HMJTZB+LinLibertineT                 Type 1            Custom           yes yes yes     11  0
```
Minimum rendered font size over all figures: 7.0 pt; clipped texts: none flagged. Wording (forbidden terms, no 'answers', bold COVEX, caption punctuation) checked on 18 figures.

Check 3: PASS

## Check 4: test document, scaling, PNG files

```
errors: []
overfull boxes: ['Overfull \\vbox (1.096pt too high) has occurred while \\output is active []']
undefined citations: []
return codes: [('pdflatex', 0), ('bibtex', 0), ('pdflatex', 0), ('pdflatex', 0)]
```
The test document compiles with pdflatex and bibtex with no errors and every citation key resolved. The one overfull vbox in the log is on the title page (front matter), not from a figure. No figure is scaled in LaTeX (no scalebox, resizebox or width option on any figure input: True). Every figure has .pgf, .pdf and .png: True. Rasterized side files (stem-imgN.png) written by the backend: none, because no figure has more than 1,000 plotted artists (largest: 225).

Check 4: PASS

## Gallery order

Order of figures in test/main.tex (and so GALLERY.pdf): ['Fig01', 'Fig02', 'Fig03', 'Fig04', 'Fig05', 'Fig06', 'Fig07', 'Fig08', 'Fig09', 'Fig10', 'Fig11', 'AppB1', 'AppB2', 'AppB3', 'AppB4', 'AppC1', 'AppC2', 'AppC3']

Expected: ['Fig01', 'Fig02', 'Fig03', 'Fig04', 'Fig05', 'Fig06', 'Fig07', 'Fig08', 'Fig09', 'Fig10', 'Fig11', 'AppB1', 'AppB2', 'AppB3', 'AppB4', 'AppC1', 'AppC2', 'AppC3']

Check: PASS

## Check 5: Fig 2a number reconciliation and Fig 3 window

Reported in RECONCILIATION.md (recall and assistance match the manuscript, alert differs and needs an owner choice). Fig 3 uses Mooncake n16 seed 4, window 144.5 to 164.5 s (details in the caption and rows.json notes).

Check 5: PASS (reported)

