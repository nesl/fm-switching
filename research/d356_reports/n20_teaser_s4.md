# D356 n20 teaser table, seed 4 (n20, standard 40:40:20 mix, `_L3_epg_rq30`, 1,200 s): 15 arms (14 baselines plus COVEX)

COVEX (`covex-v6-fair-final-cand-tl` with `_qp`) and the 14 baselines, one cell each, seed 4, n20. Five cells came from the B3 fleet sweep (cand-tl, mooncake-v3, confidence-cascade, llf, simplestream); the ten others ran on 2026-12-01 from 17:32 to 19:31 host time on queues A and B on the fixed harness tree (whole experiments tree c6fdb88403b1; the five B3 cells ran on tree 0acf14d44fc3; the fix, commit 85554e20, changes no policy). All 15 cells valid, `digests_equal` true, SA OK, no traceback. Scores: `figdata.cell_core`; pooled = recall + assistance correct-by-deadline over 634 units (159 recall + 475 assistance); device-only floor 272. **Single seed, one run per cell, no confidence intervals.**

| arm | recall | assistance | pooled | gain over device | alert attainment | errors |
|---|---|---|---|---|---|---|
| cand-tl (COVEX) | 94/159 | 245/475 | 339 | +67 | 0.520 | 0 |
| mooncake-v3 | 57/159 | 240/475 | 297 | +25 | 0.013 | 0 |
| confidence-cascade | 66/159 | 223/475 | 289 | +17 | 0.138 | 0 |
| attentionstore-prefetch-livefix | 56/159 | 215/475 | 271 | -1 | 0.011 | 5 |
| simplestream | 56/159 | 214/475 | 270 | -2 | 0.011 | 260 |
| mooncake (D356 original port) | 56/159 | 214/475 | 270 | -2 | 0.011 | 889 |
| mooncake-v2-dedup | 56/159 | 214/475 | 270 | -2 | 0.011 | 1,296 |
| eco-llm-slo | 56/159 | 214/475 | 270 | -2 | 0.011 | 8 |
| streamscout-prompted-uni25 | 56/159 | 214/475 | 270 | -2 | 0.011 | 1 |
| b7-edf-feasibility | 56/159 | 214/475 | 270 | -2 | 0.011 | 1,180 |
| always-cloud-fcfs | 56/159 | 214/475 | 270 | -2 | 0.011 | 530 |
| kvflow-prefetch-livefix-v3 | 56/159 | 214/475 | 270 | -2 | 0.011 | 1 |
| edf | 56/159 | 214/475 | 270 | -2 | 0.013 | 0 |
| lmcache-v3 | 56/159 | 214/475 | 270 | -2 | 0.011 | 805 |
| llf | 56/159 | 213/475 | 269 | -3 | 0.016 | 1 |

COVEX gain over the best baseline: +67 / +25 (mooncake-v3) = 2.68, the "2.7x" of the teaser.

## Reading (single seed; no CIs)
- Twelve of the fourteen baselines sit at the device-only floor (gain -3 to -1, alert attainment 0.011 to 0.016); only mooncake-v3 (+25) and confidence-cascade (+17) are above it, and COVEX (+67) is clearly above both. Alert attainment: COVEX 0.520 against 0.011 to 0.138.
- Regimes (from the H100's per-cell relays, not re-derived): the collapsed cells have thousands of abandoned requests (eco-llm-slo, streamscout, b7-edf-feasibility, always-cloud-fcfs, lmcache-v3, mooncake, mooncake-v2-dedup); edf, kvflow and attentionstore were not collapsed but still deliver no gain over the floor.
- eco-llm-slo at n20 (the arm that crashed at n32) ran clean on the fixed tree.
- Cells ran 21.3 to 21.7 min each; none above 30 min; lateness p99 0.15 to 0.17 ms in every cell; the largest single event 859.5 ms (lmcache-v3).

## Gaps
- Single seed (seeds 5 and 7 of these ten arms are queued and end about 21:25 and 23:15); no CIs; the B3 five cells and the ten new cells ran on two different harness trees (the fix changes no policy).
