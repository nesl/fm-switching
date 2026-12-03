# D356 n32 main evaluation, three seeds (4, 5, 7): gain over the device-only floor, mean and 95% interval

Per-seed tables: `n32_main_s4.md`, `n32_main_s5.md`, `n32_main_s7.md` (15 arms each; the seed-4 eco-llm-slo cell crashed twice, `dictionary changed size during iteration`, and was re-run on the fixed harness tree on 2026-12-01: see the update note in `n32_main_s4.md`). One run per cell per seed; scorer `figdata.cell_core`; gain = pooled (robot + SS correct-by-deadline) minus the device-only floor of the same seed (441/954 on seed 4, 424/905 on seed 5, 423/925 on seed 7). Dashcam = on-time attainment per episode (mean of the per-seed values).

**Method for the interval:** mean of the per-seed gains with a two-sided 95 percent Student-t interval, half-width t(0.975, n-1) x s / sqrt(n), n = 3 seeds (t = 4.303), n = 3 for every arm; s is the sample standard deviation of the per-seed gains. Three seeds is a very small sample: the interval is wide and its coverage is approximate; it describes seed-to-seed variation of one run per seed, not the within-cell sampling noise.

| arm | gain s4 | s5 | s7 | mean gain | 95% interval | mean dashcam | n |
|---|---|---|---|---|---|---|---|
| cand-tl (COVEX) | +91 | +93 | +69 | +84.3 | [+51.3, +117.4] | 0.233 | 3 |
| mooncake-v3 | +7 | +1 | +9 | +5.7 | [-4.7, +16.0] | 0.003 | 3 |
| confidence-cascade | +3 | -1 | +5 | +2.3 | [-5.3, +9.9] | 0.005 | 3 |
| llf | 0 | -1 | 0 | -0.3 | [-1.8, +1.1] | 0.003 | 3 |
| edf | 0 | 0 | -1 | -0.3 | [-1.8, +1.1] | 0.003 | 3 |
| attentionstore-prefetch-livefix | 0 | 0 | 0 | 0.0 | constant (0) | 0.000 | 3 |
| simplestream | -2 | -1 | -1 | -1.3 | [-2.8, +0.1] | 0.004 | 3 |
| kvflow-prefetch-livefix-v3 | -2 | -1 | -1 | -1.3 | [-2.8, +0.1] | 0.003 | 3 |
| mooncake | -1 | -1 | -1 | -1.0 | constant (-1) | 0.003 | 3 |
| mooncake-v2-dedup | -1 | -1 | -1 | -1.0 | constant (-1) | 0.003 | 3 |
| streamscout-prompted-uni25 | -1 | -1 | -1 | -1.0 | constant (-1) | 0.003 | 3 |
| b7-edf-feasibility | -1 | -1 | -1 | -1.0 | constant (-1) | 0.003 | 3 |
| always-cloud-fcfs | -1 | -1 | -1 | -1.0 | constant (-1) | 0.003 | 3 |
| lmcache-v3 | -1 | -1 | -1 | -1.0 | constant (-1) | 0.003 | 3 |
| eco-llm-slo | -1 | -1 | -1 | -1.0 | constant (-1) | 0.003 | 3 |

## Reading
- COVEX +84.3 [+51.3, +117.4] excludes zero and every baseline's interval; the best baseline mooncake-v3 +5.7 [-4.7, +16.0] and confidence-cascade +2.3 [-5.3, +9.9] include zero; no baseline's interval excludes zero on the positive side.
- **The constant rows are not a precision claim.** A baseline whose gain is -1 on every seed has a zero-width interval because it sits at the device-only floor on every seed (it delivers the device answers and nothing from the cloud that arrives on time); the interval reports no seed-to-seed variation because there is none to report, not that the arm's effect is known to within 0. The appropriate reading is "no measurable gain at n32 on three seeds".
- Dashcam on-time attainment: COVEX 0.233 against 0.000 to 0.005 for every baseline.
- The -1 versus 0 offsets are within the device-only pooled count (a one-question difference), not an effect.

## Gaps
- Three seeds, one run each; n = 3 interval. eco-llm-slo: the seed-4 cell is the re-run on the fixed harness tree (whole experiments tree c6fdb88403b1, the others 0acf14d44fc3; the fix changes no policy); the earlier crashes (3 in 6 runs at n32, all eco-llm-slo) were a harness bug in the in-flight work tracker.
