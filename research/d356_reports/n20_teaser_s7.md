# D356 n20 teaser table, seed 7 (n20, standard 40:40:20 mix, `_L3_epg_rq30`, 1,200 s): 15 arms (14 baselines plus COVEX)

Same design as `n20_teaser_s4.md` and `n20_teaser_s5.md`: COVEX (`covex-v6-fair-final-cand-tl` with `_qp`) and the 14 baselines, one cell each, seed 7, n20. Five cells came from the B3 fleet sweep (cand-tl, mooncake-v3, confidence-cascade, llf, simplestream; tree 0acf14d44fc3); the ten others ran on 2026-12-01 from 21:10 to 23:08 host time on the fixed harness tree (c6fdb88403b1; the fix, commit 85554e20, changes no policy). All 15 cells valid, `digests_equal` true, SA OK, no traceback. Scores: `figdata.cell_core`; pooled = recall + assistance correct-by-deadline over 619 units (141 recall + 478 assistance); device-only floor 254. **Single seed, one run per cell, no confidence intervals.**

| arm | recall | assistance | pooled | gain over device | alert attainment | errors |
|---|---|---|---|---|---|---|
| cand-tl (COVEX) | 67/141 | 246/478 | 313 | +59 | 0.554 | 1 |
| confidence-cascade | 54/141 | 230/478 | 284 | +30 | 0.147 | 0 |
| mooncake-v3 | 42/141 | 230/478 | 272 | +18 | 0.011 | 0 |
| attentionstore-prefetch-livefix | 36/141 | 218/478 | 254 | +0 | 0.000 | 1 |
| llf | 36/141 | 217/478 | 253 | -1 | 0.016 | 1 |
| simplestream | 36/141 | 216/478 | 252 | -2 | 0.009 | 64 |
| mooncake | 36/141 | 216/478 | 252 | -2 | 0.009 | 1202 |
| mooncake-v2-dedup | 36/141 | 216/478 | 252 | -2 | 0.010 | 1196 |
| eco-llm-slo | 36/141 | 216/478 | 252 | -2 | 0.011 | 1294 |
| streamscout-prompted-uni25 | 36/141 | 216/478 | 252 | -2 | 0.010 | 0 |
| b7-edf-feasibility | 36/141 | 216/478 | 252 | -2 | 0.009 | 2035 |
| always-cloud-fcfs | 36/141 | 216/478 | 252 | -2 | 0.009 | 97 |
| kvflow-prefetch-livefix-v3 | 36/141 | 216/478 | 252 | -2 | 0.009 | 0 |
| edf | 36/141 | 216/478 | 252 | -2 | 0.010 | 4 |
| lmcache-v3 | 36/141 | 216/478 | 252 | -2 | 0.009 | 487 |

COVEX gain over the best baseline: +59 / +30 (confidence-cascade) = 1.97 (seed 4: 2.68, seed 5: 1.55).

## Reading (single seed; no CIs)
- COVEX +59 (alert attainment 0.554); confidence-cascade +30 and mooncake-v3 +18 are the only baselines clearly above the floor; the other twelve sit at -2 to 0.
- On seed 7 the best baseline is confidence-cascade (+30), not mooncake-v3 (+25 and +22 on seeds 4 and 5, +18 here): the best-baseline identity changes with the seed.
- HTTP 400 over-context refusals (all on `robo004`, 378 to 563 image parts, message text not stored: the over-context reading is an inference): edf 4, always-cloud-fcfs 10, lmcache-v3 10 (the same ten requests as always-cloud-fcfs), attentionstore 1; each a miss, none changes a pooled score materially (the cells are at the floor).
- Cells ran 21.3 to 22.0 min; none above 30 min; lateness p99 0.15 to 0.19 ms; the largest single event 994.4 ms (b7-edf-feasibility).

## Gaps
- Single seed; no CIs; the five B3 cells and the ten new cells ran on two different harness trees (the fix changes no policy).
