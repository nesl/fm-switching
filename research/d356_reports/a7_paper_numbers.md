# A7: consistency sweep of paper numbers (abstract, intro contribution bullets, section 5)

PDF: "pragya_covex_mobisys27 (60).pdf". origin/main = b6a955f3f1c38cb4cfc6044faf4cbb3a664a0e29 (figures/paper/selected_v4, v4.15).
All work CPU only, read-only on the repository, outputs in this folder.

## What was run
- `python3 -I score_all.py`: every cell named in the v4.15 rows.json files (198 cells scored, 0 invalid; 12 live cells have no cell.json on origin).
- `python3 -I cmp.py`: 224 gain rows in rows.json against my figdata.cell_core scores, 0 mismatches.
- `python3 -I full.py` (full.json): all 14 baselines plus COVEX at n16/20/24/32, seeds 4, 5, 7 (151 cells, all err None, run_valid true, digests_equal true), gains, alert attainment, prefill token split (same definition as figs_v3a.uw_stats) and cache hit rate. Token split of the four plotted arms reproduces Fig08 rows (positive control).
- `python3 -I resp.py`, `m4.py`, `m4b.py`: on-time cloud response counts and Mooncake recall counts.
- Scorer: experiments/analysis/figdata/figdata.py cell_core from origin/main, through the helper functions of experiments/analysis/ablation_screen/block_score.py (its main(), which runs git fetch, was not called).
- Gain = pooled correct-by-deadline minus device-only floor of the same fleet and seed. Register: full table of observed single-run counts per cell.

## Mismatch list

Severity: HIGH = statement false or unsupported as written, MED = number or scope wrong, LOW = rounding, scope or provenance.

| # | location | current text | correct value | source | severity |
|---|---|---|---|---|---|
| 1 (M1) | Abstract, 3rd paragraph sentence "COVEX attains 94% of the oracle's correct-by-deadline responses, 2.7x ..."; intro bullet 3 "94% of the improvement of an ideal-resource oracle" | 94% | Traces only to the captured share of the GAIN over device-only, seed 4, n20: (339-272)/(343-272) = 0.944. As correct-by-deadline it is 339/343 = 98.8%. Same quantity elsewhere at 40:40:20 full memory: n16 .794 (s4) .550 (s5), n20 .944 .829, n24 .943 .892, n32 .791 .949 (no seed 7 ceiling). The ceiling is an empirical union of cloud-correct units over a fixed cell set (lower bound), not an ideal-resource oracle run. Definition is A3's item | research/d356_reports/a2_ceiling_final/{ceiling_report.md,captured_fraction_final.csv} | HIGH |
| 2 | Intro bullet 3 "Across fleets of 16 to 32 devices, ... 2.7x that of the strongest of fourteen baselines" (and abstract 2.7x) | 2.7x across 16 to 32 | 2.68x is seed 4 at n20 only. Three-seed mean ratios n16 1.83, n20 2.46, n24 6.4 (only 5 baselines run), n32 14.9. Seed 4 per size 2.16, 2.68, 5.5, 13.0. n20 per seed 2.68, 1.55, 1.97. n16 per seed against all 14: 2.16, 1.43 (SimpleStream 23), 1.72 (best 25) | full.json; n20_teaser_3seed.md; Fig01 and Fig05 rows | HIGH |
| 3 | Abstract "while delivering the highest accelerator goodput"; intro bullet 3 "with the highest accelerator goodput" | highest | Goodput is not defined in section 5. At n32 COVEX is highest (on-time prefill 3.77 M tokens vs at most 0.12 M; on-time cloud responses mean 6652 per cell vs at most 170). At n16 it is NOT highest against all baselines: on-time prefill SimpleStream 5.05 M vs COVEX 4.48 M (on-time share 96.1% vs 88.8%); on-time cloud responses SimpleStream 11755, ECO-LLM 9693, StreamScout 9398, COVEX 9307. Both goodput readings are mine and need the authors' definition. Gain per prefill token would favour COVEX but is not stated | full.json, resp.json (3 seeds) | HIGH |
| 4 (M6) | 5.2 para 1 "The remaining baselines stay within two responses of the device-only configuration" | within 2 | Confidence cascade is +2.3 (3, -1, 5). All other non-Mooncake-v3 baselines are -1.33 to 0.0 | AppC_all_baselines rows; full.json | MED |
| 5 (M5) | 5.2 para 1 "Most of the gain of COVEX comes from recall queries" | most | n32: recall 121 of 253 gain units over 3 seeds = 47.8% (40.3 of 84.3), assistance 44.0. Per seed recall/assist 50/41, 47/46, 24/45. Only seed 4 and 5 have recall above half | n32 COVEX cells, cell_core robot and SS minus device-only | HIGH |
| 6 | 5.2 para 1 "alert attainment of 0.23 against at most 0.005 for every baseline" | 0.005 | 0.23 is right (0.2331). Largest baseline 3-seed mean is confidence cascade 0.0057, so 0.006 (per seed up to 0.0094) | full.json | LOW |
| 7 (M6) | 5.2 para 1 "COVEX is also the only policy that still delivers on-time cloud responses to alert queries at this fleet size" | only | Baselines deliver 0 to 238 on-time cloud alert responses per cell (Mooncake v3 122, 123, 55), almost all with t < 180 s. COVEX delivers 5438, 6220, 6164 | resp.json | MED |
| 8 (M2) | 5.4 para 1 "2.5x the gain of the best baseline at 1.5 s against 1.9x at 5 s" (Fig 5 caption says (b) to (d) are three-seed means) | 2.5x, 1.9x | Three-seed: 39.33/21.0 = 1.87x at 1.5 s, 45.0/32.67 = 1.38x at 5 s. 2.5x and 1.9x are seed 4 (45/18, 59/31) | Fig05 rows notes, means table panel (d) | HIGH |
| 9 (M3) | 5.4 para 1 "its advantage is largest at the tightest deadline" | at 1.5 s | Three-seed ratio largest at 2.5 s: 1.5 s 1.87, 2.5 s 1.99, 3 s 1.83, 4 s 1.60, 5 s 1.38. Absolute lead also largest at 2.5 s (22.7 vs 18.3 at 1.5 s). True only on seed 4 (2.50, 2.38, 2.16, 2.19, 1.90) | same | HIGH |
| 10 (M4) | 5.4 "At deadlines of 2.5 s or less, only 8-16 of the 132 recall responses that Mooncake sends arrive in time" | 8-16 of 132 sent | Not reproduced. 132 is the seed-4 recall opportunity count, not the number sent. Sent at 1.5 s: 12, 0, 0 (s4, s5, s7), used on time 0, 0, 0 of 132, 127, 105. At 2.5 s sent 35, 18, 20, used on time 16, 13, 10, of which cloud-correct 10, 3, 6 | mooncake-v3_n16_s{4,5,7}_..._L{1.5,2.5}_epg_rq30_d356 cell.json robot_rows and request.jsonl | HIGH |
| 11 | 5.6 para 2 "With 32 devices, every baseline spends between 97% and 99% of its prefill on responses that arrive late or remain unused" | every baseline 97-99% | Holds for the three plotted (Mooncake 98.1, cascade 98.7, LLF 97.3). All 14: 87.1% (AttentionStore) to 99.8% (ECO-LLM); KVFlow 89.1, EDF 92.4; the remainder of the low arms is preparation. Several others are 99.6 to 99.7 | full.json | MED |
| 12 | 5.6 para 2 "With 16 devices ... COVEX wastes 8% of its prefill against 27% to 57% for the baselines" | 27-57% | Holds for plotted three (LLF 27.5, Mooncake 30.8, cascade 57.4). All 14: 3.9% (SimpleStream, below COVEX 8.1) to 94.8% | full.json | HIGH if "baselines" means all, else scope |
| 13 | 5.7 "we halve the GPU memory available for the KV cache" | GPU KV only | Cells halve GPU KV (62,944 to 31,472 tokens) AND the host tier (27 to 13.5 GiB, 110,630 to 55,315 tokens). Applies to 5.8 "halved memory" too (n16 header checked; n32 half cells carry no separate check) | header.json of n16 s4 full and kv0.5r_h0.5 cells | MED |
| 14 | 5.7 "the lead narrows from 19 to 11 correct responses" | 19, 11 | Exact means 43.33-23.67 = 19.7 and 35.33-23.67 = 11.7. Printed values are differences of rounded gains (43-24, 35-24) | AppC1 rows | LOW |
| 15 (M7) | 5.9 "each live result lies within the run-to-run variation of its emulated counterpart (at most 8 correct responses apart)" | within variation, at most 8 | Max |live - twin| is 8 (Mooncake 250 ms 30 vs 22; others 6, 0; COVEX 1, 5, 2). The report gives "about 6" as the run-to-run spread, so the 8 gap exceeds it. No repeat-run measurement defines the spread | research/d356_reports/live_latency_sweep.{md,csv} | MED |
| 16 | 5.9 testbed, single run | no seed count | Seed 4 only, n16, one run per cell. Live and twin use a constant delay with NO rate cap, not the 13.6 Mbit/s uplink of 5.1, so the "validates the harness used in 5.2 to 5.8" step covers the uncapped link | live_latency_sweep.md | MED |
| 17 (M9) | Figure 7(c) label "Links emulated via Mininet-WiFi" | Mininet-WiFi | Delay is a constant per-message sender delay; no tc/netem, no Mininet in the method (5.9 text agrees with the report) | live_latency_sweep.md "How the delay was applied" | HIGH |
| 18 (M8, appendix, outside section 5) | B.1 para 2 "The configurations that read the full evidence attain the highest accuracy, yet cold evidence delays the first token beyond the recall deadline" | both full highest, both late | Cloud full cold .374 at 2.46 s median (INSIDE 3 s); cloud recent cold .327 at 1.19 s; device full cold .294 at 6.63 s (below cloud recent); device recent .281 at 3.32 s cold, .21 s warm | AppB_characterization rows panel b | HIGH |
| 19 | 5.5 "Averaged over two seeds, COVEX gains 43 ... 29.5 ... 51 without" | numbers correct | 43.0, 29.5, 51.0 reproduce (seeds 4 and 7). Mooncake without outage is 31. The COVEX drop is all seed 7 (51 to 32); seed 4 rises (51 to 54). Seeds are not named in text. 14:4:2 composition verified | Fig08 rows panel a; outage header | LOW |
| 20 | 5.1 "fourteen policies"; intro "fourteen baselines" vs Figures 1 and C | 14 vs 12 plotted | 14 arms is correct at n16, n20, n32 (three Mooncake variants counted; figures draw 12). At n24 only Mooncake-v3, LLF, cascade, SimpleStream have 3 seeds (plus old Mooncake seed 4). Deadline, outage, half-memory and live sweeps run only 2 or 3 baselines | std.txt, full.json | LOW (MED for intro "across 16 to 32") |
| 21 | 5.3 "beyond 20 devices even Mooncake no longer improves meaningfully"; "first-token time of every baseline grows to several seconds within the first minutes (Figure 5c)" | | Mooncake gain at 24 devices is 10.0 (21.7 at 20), 5.7 at 32. 5c is versus fleet size; the time course is 5a, and LLF is about 2 s there (1.0 s at 20 devices) | Fig05 rows | LOW |

## Checked and reproduced
- Fig 1 teaser: COVEX +67, Mooncake +25, cascade +17, others -1 to -3 (seed 4, n20); 67/25 = 2.68.
- 5.2: 84 (84.33), Mooncake 6 (5.67); COVEX median first-token per minute at most 0.70 s (seed 4); Mooncake "about 4 s" (3.6 to 4.6 s per minute seed 4, 3.66 s three-seed run median; this is first-token time, not a logged queue).
- 5.3: 43 to 84; best baseline 24 to 6 (23.67 to 5.67, best of all 14 at n16 and n32); 1.8x and 15x (1.83, 14.88; 84.3/5.7 as rounded = 14.8). No "approximately 14x" exists in this PDF. Trend endpoints hold on every seed. COVEX first token 0.35 to 0.46 s at every size.
- 5.4: 16 devices, 1.5 to 5 s, COVEX leads the plotted baselines on every seed and deadline; retains 39.3 of 45.0 at 1.5 s; COVEX sends fewer recall requests at 1.5 s (100, 78, 56) than at 5 s (132, 127, 87).
- 5.6: COVEX 71.8% on time, 12.3% preparation; fewer total prefill tokens than all 14 baselines at n32 (5.25 M vs at least 6.09 M); cache hit 91.6% vs Mooncake 17.1%; 16-device COVEX waste 8.1%.
- 5.7: 43 to 35 (43.33, 35.33); Mooncake 23.67 both.
- 5.8: 43, 75, 84 (43.33, 75.33, 84.33); 40, 42, 54 (39.67, 42.0, 53.67); Mooncake 5.67 and 6.0. Per-seed half-memory evidence step +15, +2, -10. "Evidence management accounts for most of the gain" holds for the 41 above Base (32 of 41), not of the 84 total (32 of 84).
- Overhead: 3.18/4.86 ms (n16), 5.26/7.80 ms (n32), CPU 28.6% and 40.9% of one core. Seed 4 only; the n16 cell is not concurrency-comparable to n32 (a3_overhead.md). Epoch 0.1 s in header.
- 5.1 setup: H100 NVL (95,830 MiB), EPYC 9354 2x32 (research/HOST_H100.md); vLLM 0.31.0 (reports/comparability_ledger.md); prefix caching enabled (header server command, last flag wins); 13.6 Mbit/s and 44 ms (figdata labels); 40:40:20 (8:8:4 at n20); run 1200 s; deadlines 1, 2, 3 s; seeds 4, 5, 7; load index at n16 1.41, 1.23, 1.54 (research/AUTONOMOUS_LOOP_2026-11-26.md, mean of minutes 1 to 3 with minute 0 dropped, from always-cloud logs, later minutes undercounted).
- 5.9: 16 devices (3 Orins + 13 virtual), RTT 20/44.8/250 ms, live lead 27, 37, 28.

## Not traced or not verified
- "about 10k lines of Python" (not counted; no committed count found).
- "ideal-resource oracle" as an object (only the empirical ceiling found; A3).
- "accelerator goodput" definition (item 3).
- "8-16 of 132" (item 10).
- Live results: no per-cell cell.json for the 12 live and twin cells on origin/main or other branches searched by name; values trace only to live_latency_sweep.csv (run_valid True, n_errors 0). err and digests_equal UNVERIFIED.
- 5.2 and 5.3 explanations (most baselines forward every query; prefill demand exceeds capacity at 32 devices, load index measured at n16 only).
- External citations (5G median, Wi-Fi percentiles, deadline sources) not checked.
- The PDF Figure 6/7 arrangement (memory panel in 6(d), ablation in 7(a)) is not the v4.15 Fig08 row (ablation at (d)); values match the v4.15 AppC1 and Fig08 rows, but the PDF build files themselves were not traced.
- Relayed A4/A2 items, not number checks: rho targets appear only symbolically in the paper (grep of the text, confirmed; cell headers carry dashcam p 0.25 and robot p 0.9 with robot L 5.0 s, meaning not audited). Code alert deficit vs Eq. 5, and 4.3 / 4.5 wording, UNVERIFIED here.

## Results consistency check (CLAUDE.md)
1. Cross-check: 224 figure gain rows equal my scores; n20 teaser, n32 main, ceiling, overhead and live reports agree. No 2x disagreement.
2. Physical plausibility: no new latency or size measurement. UNVERIFIED not applicable.
3. Distribution: per-seed values reported where a mean hides a flip (items 2, 5, 9, 19). Identical floor values across arms are real device-only collapse (n20 -2 on every seed).
4. Definition audit: "memory halved" includes host tier (item 13); "baselines" means plotted three in some sentences and all 14 in others (items 11, 12, 20); "goodput" undefined; "oracle" is an empirical ceiling.
5. Claim linkage: paper-consistency audit only; no claim in research/CLAIMS.md is newly supported or weakened here (not reviewed against CLAIMS.md).
6. Proxy validity: first-token time used for "queue"; on-time prefill tokens and on-time cloud responses used by me as two readings of goodput, flagged as my choices.
7. Control validation: plotted four arms' token split and hit rate reproduce Fig08 rows; device floors equal across arms. No null results claimed. Mechanism verification not applicable (no sweep).

## Paper-ready summary
All plotted gain values reproduce from the committed cells. Several sentences are stated more strongly than the cells allow, mainly the 94 percent and 2.7 times headline scope, the goodput superlative at 16 devices, the deadline sensitivity ratios and ranking, the Mooncake recall counts, and the source of the 32 device gain. The three seed deadline ratios are 1.87 at 1.5 s and 1.38 at 5 s, and recall accounts for 47.8 percent of the 32 device gain.
