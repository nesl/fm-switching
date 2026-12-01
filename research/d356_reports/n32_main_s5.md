# D356 n32 main-evaluation table, seed 5 (n32, `_L3_epg_rq30`, 1,200 s): 15 arms (14 baselines plus COVEX)

COVEX (`covex-v6-fair-final-cand-tl`, `_qp`) and the 14 baselines, one cell each: the five seed-5 B3 n32 cells and the ten n32 main-eval cells (mooncake, mooncake-v2-dedup, eco-llm-slo, streamscout-prompted-uni25, b7-edf-feasibility, always-cloud-fcfs, kvflow-prefetch-livefix-v3, attentionstore-prefetch-livefix, edf, lmcache-v3; queues A and B, 03:17 to 05:22 host time, 2026-12-01). Same configuration as the B3 cells; `digests_equal` true in every cell, source agreement OK. Scores: `figdata.cell_core`; pooled = robot + SS correct-by-deadline over 905 units (193 robot + 712 SS); device-only floor 424. **Single seed, one run per cell, no confidence intervals.** **eco-llm-slo is the `_rerun` cell**: its first run crashed (`dictionary changed size during iteration` at run clock 256 s, never scored); the rerun ran valid (23 min 9 s wall, harness 1,309 s).

| arm | robot | SS | pooled | gain over device | dashcam | n_err |
|---|---|---|---|---|---|---|
| cand-tl (COVEX) | 102/193 | 415/712 | 517 | +93 | 0.246 | 0 |
| mooncake-v3 | 56/193 | 369/712 | 425 | +1 | 0.004 | 3 |
| confidence-cascade | 55/193 | 368/712 | 423 | -1 | 0.001 | 1 |
| llf | 55/193 | 368/712 | 423 | -1 | 0.004 | 0 |
| simplestream | 55/193 | 368/712 | 423 | -1 | 0.004 | 5852 |
| mooncake | 55/193 | 368/712 | 423 | -1 | 0.004 | 3502 |
| mooncake-v2-dedup | 55/193 | 368/712 | 423 | -1 | 0.004 | 3442 |
| eco-llm-slo | 55/193 | 368/712 | 423 | -1 | 0.004 | 54 |
| streamscout-prompted-uni25 | 55/193 | 368/712 | 423 | -1 | 0.004 | 4591 |
| b7-edf-feasibility | 55/193 | 368/712 | 423 | -1 | 0.004 | 3863 |
| always-cloud-fcfs | 55/193 | 368/712 | 423 | -1 | 0.004 | 3272 |
| kvflow-prefetch-livefix-v3 | 55/193 | 368/712 | 423 | -1 | 0.004 | 0 |
| attentionstore-prefetch-livefix | 55/193 | 369/712 | 424 | +0 | 0.000 | 348 |
| edf | 55/193 | 369/712 | 424 | +0 | 0.003 | 1 |
| lmcache-v3 | 55/193 | 368/712 | 423 | -1 | 0.004 | 3348 |

## Reading (single seed; no CIs)
- COVEX +93 (dashcam 0.246); every baseline between -1 and +1 (mooncake-v3 +1 best); COVEX / best baseline is not a meaningful ratio here (best baseline +1).
- All 14 baselines sit at the device-only floor: pooled 423 to 425 against the floor 424, dashcam 0.000 to 0.004. Twelve are in a queue collapse or heavy overload; attentionstore delivers zero dashcam (0.000), edf is overloaded with a low request volume (2,986 rows).
- No HTTP 400 over-context refusal on seed 5 at n32 in any cell.
- **Wall times:** 21.3 to 21.5 min per cell, except the eco-llm-slo rerun at 23 min 9 s (below the 30 min flag). Lateness p99 0.16 to 0.19 ms in every cell; the largest single events: 1,519.4 ms (eco-llm-slo rerun), 1,048 ms (always-cloud-fcfs, 427 s): valid under the p99 bar, causes unknown. The eco-llm-slo rerun's harness submit lag reached over 3 minutes in minute 12 (the load generator behind its schedule; H100 report, not independently checked).
- The `mm_gate` FAIL appears in these cells as in the committed n16 to n24 cells (a known artefact of the gate's premise; `study_mm_gate_and_residency.md`).
