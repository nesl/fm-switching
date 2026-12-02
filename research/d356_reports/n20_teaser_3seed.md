# D356 n20 teaser, three seeds (4, 5, 7): gain over the device-only floor, mean and 95% interval

Per-seed tables: `n20_teaser_s4.md`, `n20_teaser_s5.md`, `n20_teaser_s7.md` (15 arms each; n20, standard 40:40:20 mix, `_L3_epg_rq30`, 1,200 s; one run per cell per seed; scorer `figdata.cell_core`; floors 272, 281 and 254). **Method:** mean of the three per-seed gains with a two-sided 95 percent Student-t interval, half-width t(0.975, 2) x s / sqrt(3) with t = 4.303 and s the sample standard deviation of the per-seed gains; three seeds, so the intervals are wide and their coverage approximate; they describe seed-to-seed variation of single runs, not the within-cell noise. A baseline with the same gain on every seed has a zero-width interval because it sits at the device-only floor on every seed (not a precision claim). Alert attainment = mean of the per-seed values.

| arm | gain s4 | s5 | s7 | mean gain | 95% interval | mean alert attainment |
|---|---|---|---|---|---|---|
| cand-tl (COVEX) | +67 | +34 | +59 | +53.3 | [+10.6, +96.1] | 0.531 |
| mooncake-v3 | +25 | +22 | +18 | +21.7 | [+12.9, +30.4] | 0.011 |
| confidence-cascade | +17 | +1 | +30 | +16.0 | [-20.1, +52.1] | 0.147 |
| attentionstore-prefetch-livefix | -1 | -1 | +0 | -0.7 | [-2.1, +0.8] | 0.006 |
| streamscout-prompted-uni25 | -2 | -2 | -2 | -2.0 | constant | 0.010 |
| simplestream | -2 | -2 | -2 | -2.0 | constant | 0.009 |
| mooncake-v2-dedup | -2 | -2 | -2 | -2.0 | constant | 0.010 |
| mooncake | -2 | -2 | -2 | -2.0 | constant | 0.009 |
| lmcache-v3 | -2 | -2 | -2 | -2.0 | constant | 0.010 |
| llf | -3 | -2 | -1 | -2.0 | [-4.5, +0.5] | 0.016 |
| kvflow-prefetch-livefix-v3 | -2 | -2 | -2 | -2.0 | constant | 0.009 |
| edf | -2 | -2 | -2 | -2.0 | constant | 0.011 |
| eco-llm-slo | -2 | -2 | -2 | -2.0 | constant | 0.010 |
| b7-edf-feasibility | -2 | -2 | -2 | -2.0 | constant | 0.009 |
| always-cloud-fcfs | -2 | -2 | -2 | -2.0 | constant | 0.009 |

## Reading
- COVEX mean +53.3 [+10.6, +96.1], the highest mean, but its interval overlaps the intervals of mooncake-v3 (+21.7 [+12.9, +30.4]) and confidence-cascade (+16.0 [-20.1, +52.1]): at n20 three seeds do not separate COVEX from the best baselines at the 95 percent level (the n32 table did: COVEX +84.3 [+51.3, +117.4] against +5.7 [-4.7, +16.0] for the best baseline). COVEX / best baseline (mean) = 53.3 / 21.7 = 2.46; per seed 2.68, 1.55 and 1.97 against the seed's best baseline (mooncake-v3, mooncake-v3, confidence-cascade).
- Twelve baselines sit at the floor on all three seeds (mean -2.0 to -0.7); alert attainment of COVEX 0.53 (0.520, 0.520, 0.554) against 0.006 to 0.147 for every baseline.
- The two older Mooncake ports (mooncake, mooncake-v2-dedup, both -2 on every seed) are in the table; the teaser figure does not draw them.

## Gaps
- Three seeds, one run each; n = 3 interval; the five B3 cells and the ten teaser cells ran on two harness trees (the fix changes no policy).
