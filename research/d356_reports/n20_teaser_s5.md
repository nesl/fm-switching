# D356 n20 teaser table, seed 5 (n20, standard 40:40:20 mix, `_L3_epg_rq30`, 1,200 s): 15 arms (14 baselines plus COVEX)

Same design as `n20_teaser_s4.md`: COVEX (`covex-v6-fair-final-cand-tl` with `_qp`) and the 14 baselines, one cell each, seed 5, n20. Five cells came from the B3 fleet sweep (cand-tl, mooncake-v3, confidence-cascade, llf, simplestream; tree 0acf14d44fc3); the ten others ran on 2026-12-01 from 19:21 to 21:20 host time on the fixed harness tree (c6fdb88403b1; the fix, commit 85554e20, changes no policy). All 15 cells valid, `digests_equal` true, SA OK, no traceback. Scores: `figdata.cell_core`; pooled = recall + assistance correct-by-deadline over 639 units (159 recall + 480 assistance); device-only floor 281. **Single seed, one run per cell, no confidence intervals.**

| arm | recall | assistance | pooled | gain over device | alert attainment | errors |
|---|---|---|---|---|---|---|
| cand-tl (COVEX) | 67/159 | 248/480 | 315 | +34 | 0.520 | 0 |
| mooncake-v3 | 64/159 | 239/480 | 303 | +22 | 0.010 | 1 |
| confidence-cascade | 60/159 | 222/480 | 282 | +1 | 0.155 | 0 |
| attentionstore-prefetch-livefix | 62/159 | 218/480 | 280 | -1 | 0.006 | 0 |
| simplestream | 62/159 | 217/480 | 279 | -2 | 0.008 | 180 |
| mooncake (D356 original port) | 62/159 | 217/480 | 279 | -2 | 0.008 | 1,126 |
| mooncake-v2-dedup | 62/159 | 217/480 | 279 | -2 | 0.009 | 327 |
| eco-llm-slo | 62/159 | 217/480 | 279 | -2 | 0.008 | 966 |
| streamscout-prompted-uni25 | 62/159 | 217/480 | 279 | -2 | 0.008 | 2 |
| b7-edf-feasibility | 62/159 | 217/480 | 279 | -2 | 0.008 | 935 |
| always-cloud-fcfs | 62/159 | 217/480 | 279 | -2 | 0.008 | 1,011 |
| kvflow-prefetch-livefix-v3 | 62/159 | 217/480 | 279 | -2 | 0.008 | 0 |
| edf | 62/159 | 217/480 | 279 | -2 | 0.009 | 0 |
| lmcache-v3 | 62/159 | 217/480 | 279 | -2 | 0.009 | 256 |
| llf | 62/159 | 217/480 | 279 | -2 | 0.016 | 0 |

COVEX gain over the best baseline: +34 / +22 (mooncake-v3) = 1.55 (seed 4: 2.68).

## Reading (single seed; no CIs)
- Twelve of the fourteen baselines again sit at the device-only floor (gain -2 to -1, alert attainment 0.006 to 0.016); mooncake-v3 (+22) and confidence-cascade (+1) are the only ones above it, and COVEX (+34) leads with alert attainment 0.520 (baselines 0.006 to 0.155).
- The COVEX gain at n20 is smaller on seed 5 (+34) than on seed 4 (+67) while mooncake-v3's is similar (+22 and +25), so the ratio to the best baseline falls from 2.68 to 1.55; the recall streams differ by seed (159 recall units in both, but the assistance units are 475 and 480 and the traces differ), so the two seeds are not directly comparable and one run per cell does not say which is typical.
- eco-llm-slo at n20 ran clean on the fixed tree on both seeds.
- Cells ran 21.3 to 21.8 min; none above 30 min; lateness p99 0.15 to 0.17 ms; the largest single event 1,278.5 ms (mooncake-v2-dedup), valid under the p99 bar.

## Gaps
- Single seed; no CIs; seed 7 of these ten arms is queued (ends about 23:00); the five B3 cells and the ten new cells ran on two different harness trees.
