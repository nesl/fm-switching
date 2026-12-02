# selected_v4 checks

## Check 1: values unchanged against selected_v3 rows.json

| comparison | v4 values | matched in v3 | differing |
|---|---|---|---|
| Row 1 (a) vs v3 Fig05(a) | 73 | 73 | 0 |
| Row 1 (b) vs v3 Fig06(a) | 16 | 16 | 0 |
| Row 1 (c) vs v3 Fig06(b) | 16 | 16 | 0 |
| Row 1 (d) vs v3 Fig07 | 20 | 20 | 0 |
| Row 2 (a) vs v3 Fig08(a) | 160 | 160 | 0 |
| Row 2 (b) vs v3 Fig09(a) | 24 | 24 | 0 |
| Fig 11 (b) vs v3 | 12 | 12 | 0 |
| Fig 11 (c) vs v3 | 12 | 12 | 0 |
| App B (a) vs v3 AppB1 | 4 | 4 | 0 |
| App B (b) vs v3 AppB2 | 5 | 5 | 0 |
| App B (c) vs v3 AppB4 | 6 | 6 | 0 |
| App B.2 vs v3 AppB3 | 12 | 12 | 0 |
| Fig 1 vs v3 | 13 | 3 | 0 |
| App C.3 timeline vs the held version (queries, tier, admission, planner, first token) | 170 | 170 | 0 (held rows missing: 0) |
| Fig 2 (a) recall and assistance vs v3 Fig02a | 4 | 4 | 0 |
| Fig 2 (b) curves vs v3 Fig02b | 18 | 18 | 0 |
| Fig 2 (b) host point vs v3 host restore | 1 | 1 | 0 (0.167 s) |

Check 1: PASS

## Check 2: legends (inside the axes with zero overlap, shared rows above the panels)

- AppB3_ap_time: inside (overlaps 0)
- AppB_characterization: inside (overlaps 0), above (overlaps 0), inside (overlaps 0)
- AppC1_half_memory: shared row above the panels (overlaps 0)
- AppC2_policy_timeline: inside (overlaps 0), inside (overlaps 0), inside (overlaps 0)
- AppC_all_baselines: shared row above the panels (overlaps 0)
- Fig01_teaser: shared row above the panels (overlaps 0)
- Fig02_accuracy_ttft: shared row above the panels (overlaps 0), shared row above the panels (overlaps 0)
- Fig05_row_e2e_scale_deadline: shared row above the panels (overlaps 0)
- Fig08_row_outage_efficiency_ablation: shared row above the panels (overlaps 0), shared row above the panels (overlaps 0)
- Fig11_live: shared row above the panels (overlaps 0)

Check 2: PASS

## Check 3: smallest text at final size

- AppB3_ap_time: 7.0 pt, clipped []
- AppB_characterization: 8.5 pt, clipped []
- AppC1_half_memory: 9.5 pt, clipped []
- AppC2_policy_timeline: 9.5 pt, clipped []
- AppC_all_baselines: 9.5 pt, clipped []
- Fig01_teaser: 9.5 pt, clipped []
- Fig02_accuracy_ttft: 9.5 pt, clipped []
- Fig05_row_e2e_scale_deadline: 9.5 pt, clipped []
- Fig08_row_outage_efficiency_ablation: 9.5 pt, clipped []
- Fig11_live: 9.5 pt, clipped []

Captions are placeholders of at most two sentences. Check 3: PASS

## Check 4: test document

```
errors: []
overfull boxes: []
undefined citations: []
return codes: [('pdflatex', 0), ('bibtex', 0), ('pdflatex', 0), ('pdflatex', 0)]
```
GALLERY.pdf is the compiled acmart sigconf 10pt document with lorem ipsum body text.

Check 4: PASS

## Check 5: LAYOUT.md written

Check 5: PASS

