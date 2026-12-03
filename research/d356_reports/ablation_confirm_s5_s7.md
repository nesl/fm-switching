# E40 confirmation (seeds 5 and 7, plus seed 4 for the new cells): results (exploratory, no paper claim; feeds Fig 08 panels (a) and (d))

Part of E40 (provisional E-id, owner review pending). Pre-registration, CPU reads and cell design: `ablation_screen_s4_confirm_reads.md` (written before any confirmation cell ran). Screen: `ablation_screen_s4.md`. Run on the H100 (queue A GPU 2, queue B GPU 3), 2026-12-02 07:24 to 11:46 host time, tree c6fdb88403b1. Scored by flash with `figdata.cell_core` (scripts and cell lists: `experiments/analysis/ablation_screen/`, `cells/conf_s{4,5,7}_{full,half}.cells.txt`, `mooncake_s*_*.cells.txt`; command: `python3 -I block_score.py <seed> <label> cells/<file> --out OUTDIR`). Gain = pooled recall plus assistance correct-by-deadline minus the device-only floor of the same seed; device-only floors 441 (seed 4), 424 (seed 5), 423 (seed 7) of 954, 905 and 903 units. Single run per cell. **All 24 cells run for this part were valid on the first try (err null, run_valid true, digests_equal true), no reruns, no HTTP 400s.** The `mm_gate` FAIL is on every cell (known artefact).

## Cells
n32, standard mix, `_d356`: full memory (host 27 GiB) and half memory (`--num-gpu-blocks-override 1968`, `max-model-len 31472` honoured, host 13.5 GiB; confirmed from the engine log: `max_seq_len=31472`, 31,488 GPU KV tokens against 62,944 at full memory). Arms: floor `covex-v6-base`, `covex-v6-fair-final`, `cand-tl` (`_qp`), a `cand-tl` A/A (`_qp_aa`), and `mooncake-v3`. New: seeds 5 and 7 floor and fair-final at full memory; seeds 5 and 7 floor, fair-final, cand-tl `_qp`, `_qp_aa` at half memory; the floor at half memory on seed 4 (never run before); `mooncake-v3` at half memory on seeds 4, 5, 7; an extra `p0b` seed 5 full (not used in any figure). **Reused (older cells, code tree UNVERIFIED):** cand-tl `_qp` and `_qp_aa` at full memory for seeds 4, 5, 7 (the seed-4 ones are the screen's). **Prefix caching is ENABLED in every cell** (the launch argv carries `--no-enable-prefix-caching` then `--enable-prefix-caching`; the engine parsed `enable_prefix_caching True`).

## Gain over device-only, n32 (alert attainment in brackets)
| memory | arm | seed 4 | seed 5 | seed 7 | three-seed mean |
|---|---|---|---|---|---|
| full | floor | +39 (0.007) | +54 (0.007) | +37 (0.003) | 43.33 |
| full | fair-final | +89 (0.187) | +73 (0.198) | +64 (0.210) | 75.33 |
| full | cand-tl `_qp` | +91 (0.212) | +93 (0.246) | +69 (0.241) | 84.33 |
| full | cand-tl `_qp_aa` | +93 (0.234) | +93 (0.244) | +67 (0.218) | 84.33 |
| full | mooncake-v3 | +7 (0.004) | +1 (0.004) | +9 (0.002) | 5.67 |
| half | floor | +34 (0.006) | +40 (0.007) | +45 (0.003) | 39.67 |
| half | fair-final | +49 (0.118) | +42 (0.118) | +35 (0.124) | 42.00 |
| half | cand-tl `_qp` | +62 (0.139) | +52 (0.159) | +47 (0.160) | 53.67 |
| half | cand-tl `_qp_aa` | +75 (0.149) | +48 (0.159) | +40 (0.178) | 54.33 |
| half | mooncake-v3 | -1 (0.004) | +6 (0.004) | +13 (0.002) | 6.00 |

A/A difference |`_qp` minus `_qp_aa`|: full 2, 0, 2 (mean 1.33); half 13, 4, 7 (mean 8.00).

## Pre-registered hypotheses, scored mechanically (the bar is 3 times the seed's and condition's A/A difference)
- **H1, floor to fair-final: holds at FULL memory, fails at HALF memory.** Full: +50, +19, +27 against bars 6, 0, 6, positive on all three seeds. Half: +15, +2, -10 against bars 39, 12, 21: below the bar on every seed and negative on seed 7. (The floor at half memory is new; this is the first read of that step.)
- **H2, fair-final to cand-tl: listed, no separation claimed.** Full: +2, +20, +5; half: +13, +10, +12 against bars 39, 12, 21: no seed exceeds its bar at half memory.
- **Panel (d) rule (the user's, fixed before seed 7):** all three conditions hold (half-memory means 39.67, 42.00, 53.67; steps +2.33 and +11.67; A/A difference 8.00; margin 3.67), so panel (d) shows both groups. Details in the loop log. Caveat: the first step is small and fair-final is below the floor on seed 7; the margin of the admission step over the A/A difference is 3.67 with one A/A repeat per seed.

## Mooncake
`mooncake-v3`: full +7, +1, +9; half -1, +6, +13; alert attainment 0.002 to 0.004. It served 2,055 to 2,133 requests at half memory (the floor 3,331 to 3,473; fair-final 5,135 to 5,201; cand-tl 7,740 to 11,032): not a matched denominator.

## Outage panel (Fig08 (a)): no-outage reference cells and the two-seed bars (n20, mix c3-11-2, 20 devices; seeds 4 and 7)
Seven new no-outage cells (the existing cand-tl seed-4 cell reused); all valid. Gain over device-only (seed 4 / seed 7, mean): COVEX no outage 51 / 51 (51.0), outage 54 / 32 (43.0); Mooncake no outage 37 / 25 (31.0), outage 32 / 27 (29.5); Confidence cascade no outage 26 / 12 (19.0), outage 27 / 12 (19.5); LLF no outage 19 / 17 (18.0), outage 24 / 19 (21.5). Outage: 14 recall devices disconnected for 300 s, from 622.0 s (seed 4) and 741.0 s (seed 7), both from the D347 placement rule; the user ruled the 119 s offset acceptable (seed variation, not a confound; each pair is within one seed and trace); post-reconnection window 278 s (seed 4) and 159 s (seed 7). Post-reconnection recall statistics (the 14 reconnected devices, 120 s after reconnection, count / sent to cloud / delivered on time; median and p90 first-token seconds of those sent), `outage_panel_reconnect_stats.md`: seed 4: COVEX 47 / 18 / 11 (2.145, 4.067); Mooncake 47 / 7 / 7 (1.756, 2.526); cascade 47 / 25 / 5 (4.438, 12.539); LLF 47 / 4 / 4 (0.527, 2.174); seed 7: COVEX 32 / 28 / 24 (0.976, 3.718); Mooncake 32 / 6 / 5 (2.627, 2.876); cascade 32 / 24 / 14 (1.367, 5.565); LLF 32 / 1 / 1 (0.662, 0.662). The seed-4 values reproduce only with the stored outcome delivery flag; under the committed delivery rule delivered is 11 / 6 / 3 / 3. Medians over 1 to 7 queries are fragile.

## Rule 2 classification of what did not separate
The floor-to-fair-final step at half memory and the fair-final-to-cand-tl step at both memory settings are inside the bar: the planner and the evidence-management bundle fired (screen counters), so the half-memory first step is **fired and did not help** at this seed set, and the cand-tl step cannot be split into B, touch-latch and question priority (no arm with exactly one of the three exists; read 1b). Not settled findings (three seeds, one run each).

## Results consistency check (CLAUDE.md, flash)
1. Cross-check: the seed-4 cells are the committed screen cells (identical numbers: floor full +39, fair-final full +89 and half +49, cand-tl +91 and +62); no other prior value exists for the new cells. 2. Plausibility: scores, not latencies; lateness p99 0.152 to 0.203 ms, max 107 ms, all under the 50 ms p99 bar; two reference cells (mooncake-v3 and confidence-cascade, seed 4) have a lateness maximum of 1.2 ms (populated records of 41,555 samples for one; UNEXPLAINED, not a validity item). 3. Distribution: the full-memory cand-tl pair differs by 0 on seed 5 (a degenerate zero A/A bar); the floor is 3,331 to 3,496 requests on every seed (a stable light load, not a short-circuit: the scores differ by seed); request counts differ by arm and seed. 4. Definitions: as in the screen report (half memory = 31,472 honoured, 13.5 GiB; gain; alert attainment = mean per-episode on-time attainment of the dashcam alerts, D232 (2)). 5. Claim linkage: bears on what COVEX's mechanisms add over a basic scheduler and on Fig 08 panels (a) and (d); `research/CLAIMS.md` mapping not re-read (UNVERIFIED). 6. Proxy validity: the assistance column sits under the known `mm_gate` FAIL (timing flagged unusable by the H100); unvalidated as a timing measure. 7. Controls: the floor (lowest in every condition except half memory on seed 7, where fair-final is below it) and the A/A repeats (0 to 13 points) are the controls; the cand-tl full-memory cells are older cells (tree UNVERIFIED).

## Open items
- Idle drivers, watchdogs and supervisors on the H100: stopping them needs the user's word in the H100 session.
- Decision-log diff noplan vs p0b at n20: done in the reads report (different decisions, coincidental equal scores).
- Per-device attainment (worst device): `experiments/analysis/ablation_screen/device_attainment.py` written, run on the screen's condition 1 only (the floor and every arm have a worst dashcam device near 0.007); not run for the confirmation cells.
- The two unexplained 1.2 ms lateness maxima; `mm_gate`; items_retries not exposed; the 25 HTTP 400 rows of the n20 seed-7 teaser (robo004).
