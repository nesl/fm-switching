# R1 full memory breakdown (E41), n32, seeds 4, 5, 7, 12 cells

Register: full table of observed counts, one run per cell, one A/A repeat per seed for cand-tl only.

## Plain answers
**Does preparation raise recall gain? No, not in these cells.**
| recall gain | s4 | s5 | s7 | mean |
|---|---|---|---|---|
| cand-tl minus planner-off | -11 | +1 | -4 | -4.7 |
| cand-tl A/A difference, absolute | 1 | 1 | 1 | 1.0 |
| planner-off minus cand-tl A/A twin | +12 | 0 | +3 | +5.0 |

Planner-off has more recall gain than cand-tl on seeds 4 and 7, and one less on seed 5, which equals the A/A difference. The pre-registered bar (more than 3 x A/A on all three seeds) was set on POOLED gain. Applying the same form to recall is descriptive only: 11 > 3, 1 is not, 4 > 3, signs mixed, so no separation. Pooled gain: planner-off minus cand-tl +11, -3, +6 against bars 6, 0, 6, does not separate (seed 7 equals its bar, seed 5's bar is degenerate). Assistance gain difference 0, -2, +2 (A/A 3, 1, 3).

**What does it cost alerts?**
| cand-tl minus planner-off | s4 | s5 | s7 | mean |
|---|---|---|---|---|
| alert attainment | -0.087 | -0.075 | -0.081 | -0.081 |
| A/A attainment difference, absolute | 0.022 | 0.002 | 0.023 | 0.016 |
| on-time cloud alert instants | -2319 | -2028 | -2075 | -2141 |
| A/A on-time instant difference, absolute | 522 | 53 | 633 | 403 |

cand-tl attains 0.233 against 0.314 for planner-off (means), with 25 to 30 percent fewer on-time cloud alert instants. On every seed both differences exceed 3 x A/A (descriptive, alerts were not in the registered bar. The margin on seeds 4 and 7 is small). cand-tl also sends fewer alert queries to the cloud (6638 against 8686 mean).

**Preparation tokens.** cand-tl spends 729 / 513 / 697 k uncached prefill tokens on preparation (mean 646 k, 12.3 percent of its 5.25 M total), of which touches are only 26 / 33 / 10 k. Simple-warm spends 2085 / 1518 / 1673 k (33.6 percent). Planner-off spends 0. Total prefill is nearly the same in all four arms (mean 5.24 to 5.30 M). Planner-off has 903 k more on-time tokens and 197 k fewer late or unused tokens than cand-tl (means).

**Cache hit rate.** Paper definition: cand-tl 0.916, A/A 0.912, planner-off 0.854, simple-warm 0.912. With preparation rows excluded: cand-tl 0.836, A/A 0.835, planner-off 0.854, simple-warm 0.820. Recall queries: 0.847, 0.854, 0.847, 0.894. Alert queries: 0.854, 0.853, 0.870, 0.833. The cand-tl advantage over planner-off in the paper-definition rate comes from the preparation rows themselves (touches carry 14 to 55 M nearly fully cached prompt tokens per cell). It does not appear on query requests.

**Simple-warm against cand-tl (secondary).** Recall -12, -5, -4. Assistance -5, -7, -12. Pooled -17, -12, -16 (separates under the registered bar, as already recorded by flash). Alert attainment -0.072, -0.069, -0.083.

## FLAG for the paper (STOP for that claim, nothing changed)
The Fig. 6(c) hit rate counts preparation requests in numerator and denominator. At 32 devices COVEX's "92 percent of prompt tokens from retained evidence" is 84 percent on query requests only (preparation is 55 percent of its prompt tokens). Mooncake stays 17 percent, confidence cascade 67, LLF 52, so COVEX still leads at 32. At 16 devices the query-only rates are COVEX 0.871, Mooncake 0.869, confidence cascade 0.799, LLF 0.880, so COVEX is not the highest there (a5_r1_hitcheck.txt, three-seed means, committed Fig. 6 arms). The Fig. 6(b) shares in the text (about 72 percent on time, 12 percent preparation at 32) reproduce (71.8, 12.3).

## Definitions
- Gain, attainment, on-time alert instants: as in a5_per_type.md (figdata.cell_core, device-only floor of the same seed: recall 71, 55, 52 and assistance 370, 369, 371, identical across the four arms).
- PREPARATION request: a request.jsonl row with an empty opportunity_id. Joined by decision_id to decision.jsonl, every such row is kind release_piece (warm-ahead piece, MATERIALIZE) or touch (Refresh, KEEP_GPU_WARM). Row counts equal decision counts in all 12 cells (asserted). No other preparation request kind exists in these cells. state_action rows are decisions, not requests. All preparation rows are on recall devices in all 12 cells (checked).
- Prefill tokens = max(0, prompt_tokens - cached_tokens), engine reported. Rows without usage (refused, abandoned, no status) are skipped.
- Outcome split: the committed function itself, extracted from experiments/analysis/figures/selected_v4/figs_v3a.py:467-488 (uw_stats) at origin/main 1c7ebf4f and executed unchanged except that the cell name is passed in. preparation = no opportunity id. late or unused = alert opportunities with a cloud payload not within the deadline, plus recall and assistance opportunities that sent a request and whose scored source is not cloud (figs_v3a.py:471-472, dlog.opp_table). on time = every other query row. Drawn by figs_v4.py:406-446 (p_tokens), which is the paper's Fig. 6(b).
- Cache hit rate = sum cached_tokens / sum prompt_tokens over ALL rows with usage, preparation included: figs_v3a.py:476-480 and 488 (hit=C / P), drawn by figs_v4.py:448-463 (p_hit), the paper's Fig. 6(c). The per-type and query-only rates are my extension of the same ratio to subsets (not in the paper): recall = query rows of recall devices, alert = query rows of alert devices.

## The simple-warm seed-7 HTTP 400s
- 121 rows, all robo004, all warm pieces (decision kind release_piece, no opportunity id), t 514.9 to 919.3 s, first one right after an accepted piece of 32,681 prompt tokens against the 32,768 limit. Later accepted robo004 pieces belong to its next session. A further 11 piece rows of this cell have no status (132 rows without usage in total).
- Effect on token numbers: they carry no engine usage, so they add ZERO to preparation tokens, to total tokens and to both sides of every hit rate. Simple-warm s7 preparation (1673 k) counts accepted pieces only. This is correct as engine prefill (a rejected request is not prefilled, engine side UNVERIFIED beyond the 400 status).
- Constructed bounds, not measurements, had they been counted: their decision piece_tokens sum to 20,599 (+1.2 percent of s7 preparation). The harness booked 595,153 uncached tokens for them (21 percent of the 2.82 M booked on all pieces of that cell).
- The harness charged them: build path 3,984 charges (includes the 121), 514 GPU-seconds against 337 and 307 on seeds 4 and 5, total 1,144.8 of 1,200 (no budget refusal). How much of that excess is due to the refused pieces cannot be separated from the logs (UNVERIFIED), nor can their effect on the booked queue and therefore on admission.
- robo004 on seed 7 has 18 recall queries with 0 correct and 0 on-time cloud answers in all four arms (and 0 device-correct), so no scored robo004 query differs. Indirect effects on other devices are not excluded.

## Consistency check (CLAUDE.md, seven)
1. Committed values: pooled gain and attainment of all 12 cells equal research/AUTONOMOUS_LOOP_2026-11-26.md (2026-12-02 19:07 and 19:10). cand-tl on-time, late, preparation tokens and hit rate equal Fig08 rows.json panel b at 32 devices exactly on 3 of 3 seeds. No disagreement.
2. Plausibility: total uncached prefill 5.2 to 5.3 M tokens per 1,200 s run (about 4.4 k tokens/s averaged), nearly equal across arms. No new latency or rate claim. Not compared to the A6000 or 3090 Ti curves, which are a different model and GPU.
3. Distribution: per seed shown. Touch count varies strongly (1,442 to 5,457 in cand-tl, 14 to 55 M prompt tokens), which moves the paper-definition hit rate (0.879 on s7 against 0.939 on s5) while the query-only rate stays 0.83 to 0.84.
4. Definitions: above. "Preparation" here equals the paper's token category.
5. Claim linkage: E41 / reviewer Q1. These numbers do not support that preparation raises recall gain at 32 devices full memory, and show an alert cost. They do not speak to half memory or 16 devices.
6. Proxy: attainment measures timely cloud coverage of alert episodes, not alert correctness. Hit rate is engine-reported cached tokens, and including keep-warm requests makes it a poor proxy for how much of a query's evidence was retained.
7. Control: A/A shown beside every difference. Same fairness digest and device-only floors across the four arms within each seed. Harness env (format B, FAIR v2, text log, belief memo and decision buffer unset, FM_HELDOUT empty) passes in all 12. All cells err None, run_valid, digests_equal.

## Mechanism verification and null classification
I ran no sweep and no new Step 1 to 5. The dry Steps 0 to 5 and Step 2b diffs are in research/d356_reports/r1_planner_vs_warm.md (not re-run by me). Its ABSENT-dry links (Refresh, budget, eviction) show live as touches 1,442 to 5,457 in cand-tl and 0 in both new arms, and no budget refusal in any cell. No live per-request trace (Step 3) was produced by me (UNVERIFIED). Rule 2 for the recall null: fired and did not help (cand-tl issued 265 to 290 pieces and 1,442 to 5,457 touches, planner-off none, and disabling them moved alerts and token use). It is not a settled negative: three seeds, one A/A repeat each, and the recall query hit rate is also unchanged (0.847 both), which is an observation, not an explanation.

## Caveats
- planner-off removes the planner AND rule warming (literal Keep always). This contrast is "no preparation at all", not the planner alone.
- Run commits differ in every cell. Against the seed-4 cand-tl commit, the r1 cells' trees differ in live2 coordinator.py, share_admission.py, arm files and logging files (git diff --name-only). The prep report states a dry digest identity for cand-tl on patched and unpatched trees. Live equivalence of the trees is UNVERIFIED.
- Queues A and B (two GPUs) are mixed across arms and seeds.
- EXPERIMENTS.md on origin/main still shows E41 as PENDING.
- No causal claim is made beyond the numbers.

## What was run
origin/main 1c7ebf4f811d47bd1c4d841599d12a904624f198 (moved from the b6a955f3 of a5_per_type.md; no fetch by me; fdata's sha was pinned so its fetch is never called). In /tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/review/a5: python3 -I code/r1_score.py (a5_r1_cells.json), python3 -I code/r1_tables.py (a5_r1_tables.md, asserts pass), python3 -I code/r1_hitcheck.py (a5_r1_hitcheck.txt, uses the A5 mirror).

## Paper-ready summary
At 32 devices with full memory, removing all evidence preparation does not lower the recall gain of COVEX, which differs from the variant without preparation by -11, 1 and -4 responses on the three seeds while repeated runs differ by 1. Preparation takes about 12 percent of the prefill tokens, and alert attainment is 0.23 with it against 0.31 without it. Warming every recall history that is expected to be queried soon takes about 34 percent of the prefill and lowers the pooled gain on every seed, from a mean of 84 to 69 responses. The higher cache hit rate of COVEX over the variant without preparation disappears when preparation requests are left out of the rate.

## Full tables (per seed, mean, and differences to cand-tl)

### 1. Gain over device-only (responses) and alerts

| metric | arm | s4 | s5 | s7 | mean |
|---|---|---|---|---|---|
| recall gain | cand-tl | +50 | +47 | +24 | +40.3 |
| recall gain | cand-tl A/A | +49 | +46 | +25 | +40.0 |
| recall gain | planner-off | +61 | +46 | +28 | +45.0 |
| recall gain | simple-warm | +38 | +42 | +20 | +33.3 |
| recall gain | *A/A minus cand-tl* | -1.0 | -1.0 | +1.0 | -0.3 |
| recall gain | *planner-off minus cand-tl* | +11.0 | -1.0 | +4.0 | +4.7 |
| recall gain | *simple-warm minus cand-tl* | -12.0 | -5.0 | -4.0 | -7.0 |
| assistance gain | cand-tl | +41 | +46 | +45 | +44.0 |
| assistance gain | cand-tl A/A | +44 | +47 | +42 | +44.3 |
| assistance gain | planner-off | +41 | +44 | +47 | +44.0 |
| assistance gain | simple-warm | +36 | +39 | +33 | +36.0 |
| assistance gain | *A/A minus cand-tl* | +3.0 | +1.0 | -3.0 | +0.3 |
| assistance gain | *planner-off minus cand-tl* | +0.0 | -2.0 | +2.0 | +0.0 |
| assistance gain | *simple-warm minus cand-tl* | -5.0 | -7.0 | -12.0 | -8.0 |
| pooled gain | cand-tl | +91 | +93 | +69 | +84.3 |
| pooled gain | cand-tl A/A | +93 | +93 | +67 | +84.3 |
| pooled gain | planner-off | +102 | +90 | +75 | +89.0 |
| pooled gain | simple-warm | +74 | +81 | +53 | +69.3 |
| pooled gain | *A/A minus cand-tl* | +2.0 | +0.0 | -2.0 | +0.0 |
| pooled gain | *planner-off minus cand-tl* | +11.0 | -3.0 | +6.0 | +4.7 |
| pooled gain | *simple-warm minus cand-tl* | -17.0 | -12.0 | -16.0 | -15.0 |
| alert attainment | cand-tl | 0.212 | 0.246 | 0.241 | 0.233 |
| alert attainment | cand-tl A/A | 0.234 | 0.244 | 0.218 | 0.232 |
| alert attainment | planner-off | 0.299 | 0.321 | 0.322 | 0.314 |
| alert attainment | simple-warm | 0.140 | 0.178 | 0.158 | 0.158 |
| alert attainment | *A/A minus cand-tl* | +0.022 | -0.002 | -0.023 | -0.001 |
| alert attainment | *planner-off minus cand-tl* | +0.087 | +0.075 | +0.081 | +0.081 |
| alert attainment | *simple-warm minus cand-tl* | -0.072 | -0.069 | -0.083 | -0.075 |
| on-time cloud alert instants | cand-tl | 5438 | 6220 | 6163 | 5940.3 |
| on-time cloud alert instants | cand-tl A/A | 5960 | 6273 | 5530 | 5921.0 |
| on-time cloud alert instants | planner-off | 7757 | 8248 | 8238 | 8081.0 |
| on-time cloud alert instants | simple-warm | 3569 | 4416 | 4010 | 3998.3 |
| on-time cloud alert instants | *A/A minus cand-tl* | +522.0 | +53.0 | -633.0 | -19.3 |
| on-time cloud alert instants | *planner-off minus cand-tl* | +2319.0 | +2028.0 | +2075.0 | +2140.7 |
| on-time cloud alert instants | *simple-warm minus cand-tl* | -1869.0 | -1804.0 | -2153.0 | -1942.0 |

### 2a. Preparation requests (rows in request.jsonl without opportunity_id)

| metric | arm | s4 | s5 | s7 | mean |
|---|---|---|---|---|---|
| warm piece rows (release_piece) | cand-tl | 275 | 287 | 278 | 280.0 |
| warm piece rows (release_piece) | cand-tl A/A | 265 | 290 | 286 | 280.3 |
| warm piece rows (release_piece) | planner-off | 0 | 0 | 0 | 0.0 |
| warm piece rows (release_piece) | simple-warm | 3548 | 4196 | 3984 | 3909.3 |
| warm piece rows (release_piece) | *A/A minus cand-tl* | -10.0 | +3.0 | +8.0 | +0.3 |
| warm piece rows (release_piece) | *planner-off minus cand-tl* | -275.0 | -287.0 | -278.0 | -280.0 |
| warm piece rows (release_piece) | *simple-warm minus cand-tl* | +3273.0 | +3909.0 | +3706.0 | +3629.3 |
| touch rows (touch) | cand-tl | 4580 | 5457 | 1442 | 3826.3 |
| touch rows (touch) | cand-tl A/A | 3158 | 5359 | 1883 | 3466.7 |
| touch rows (touch) | planner-off | 0 | 0 | 0 | 0.0 |
| touch rows (touch) | simple-warm | 0 | 0 | 0 | 0.0 |
| touch rows (touch) | *A/A minus cand-tl* | -1422.0 | -98.0 | +441.0 | -359.7 |
| touch rows (touch) | *planner-off minus cand-tl* | -4580.0 | -5457.0 | -1442.0 | -3826.3 |
| touch rows (touch) | *simple-warm minus cand-tl* | -4580.0 | -5457.0 | -1442.0 | -3826.3 |
| rows without engine usage (not counted in tokens) | cand-tl | 1 | 3 | 0 | 1.3 |
| rows without engine usage (not counted in tokens) | cand-tl A/A | 0 | 4 | 0 | 1.3 |
| rows without engine usage (not counted in tokens) | planner-off | 0 | 0 | 0 | 0.0 |
| rows without engine usage (not counted in tokens) | simple-warm | 0 | 28 | 132 | 53.3 |
| rows without engine usage (not counted in tokens) | *A/A minus cand-tl* | -1.0 | +1.0 | +0.0 | +0.0 |
| rows without engine usage (not counted in tokens) | *planner-off minus cand-tl* | -1.0 | -3.0 | +0.0 | -1.3 |
| rows without engine usage (not counted in tokens) | *simple-warm minus cand-tl* | -1.0 | +25.0 | +132.0 | +52.0 |
| warm pieces, uncached prefill tokens (k) | cand-tl | 703.0 | 479.8 | 686.8 | 623.2 |
| warm pieces, uncached prefill tokens (k) | cand-tl A/A | 603.5 | 547.7 | 900.4 | 683.9 |
| warm pieces, uncached prefill tokens (k) | planner-off | 0.0 | 0.0 | 0.0 | 0.0 |
| warm pieces, uncached prefill tokens (k) | simple-warm | 2085.3 | 1518.1 | 1673.5 | 1759.0 |
| warm pieces, uncached prefill tokens (k) | *A/A minus cand-tl* | -99.446 | +67.915 | +213.666 | +60.712 |
| warm pieces, uncached prefill tokens (k) | *planner-off minus cand-tl* | -702.987 | -479.831 | -686.770 | -623.196 |
| warm pieces, uncached prefill tokens (k) | *simple-warm minus cand-tl* | +1382.269 | +1038.311 | +986.698 | +1135.759 |
| touches, uncached prefill tokens (k) | cand-tl | 26.3 | 33.5 | 9.9 | 23.2 |
| touches, uncached prefill tokens (k) | cand-tl A/A | 17.2 | 33.0 | 9.3 | 19.8 |
| touches, uncached prefill tokens (k) | planner-off | 0.0 | 0.0 | 0.0 | 0.0 |
| touches, uncached prefill tokens (k) | simple-warm | 0.0 | 0.0 | 0.0 | 0.0 |
| touches, uncached prefill tokens (k) | *A/A minus cand-tl* | -9.077 | -0.475 | -0.615 | -3.389 |
| touches, uncached prefill tokens (k) | *planner-off minus cand-tl* | -26.253 | -33.460 | -9.916 | -23.210 |
| touches, uncached prefill tokens (k) | *simple-warm minus cand-tl* | -26.253 | -33.460 | -9.916 | -23.210 |
| PREPARATION uncached prefill tokens (k) | cand-tl | 729.2 | 513.3 | 696.7 | 646.4 |
| PREPARATION uncached prefill tokens (k) | cand-tl A/A | 620.7 | 580.7 | 909.7 | 703.7 |
| PREPARATION uncached prefill tokens (k) | planner-off | 0.0 | 0.0 | 0.0 | 0.0 |
| PREPARATION uncached prefill tokens (k) | simple-warm | 2085.3 | 1518.1 | 1673.5 | 1759.0 |
| PREPARATION uncached prefill tokens (k) | *A/A minus cand-tl* | -108.523 | +67.440 | +213.051 | +57.323 |
| PREPARATION uncached prefill tokens (k) | *planner-off minus cand-tl* | -729.240 | -513.291 | -696.686 | -646.406 |
| PREPARATION uncached prefill tokens (k) | *simple-warm minus cand-tl* | +1356.016 | +1004.851 | +976.782 | +1112.550 |
| warm pieces, prompt tokens (M) | cand-tl | 1.62 | 1.55 | 1.65 | 1.61 |
| warm pieces, prompt tokens (M) | cand-tl A/A | 1.43 | 1.58 | 1.75 | 1.59 |
| warm pieces, prompt tokens (M) | planner-off | 0.00 | 0.00 | 0.00 | 0.00 |
| warm pieces, prompt tokens (M) | simple-warm | 37.07 | 43.85 | 41.56 | 40.82 |
| warm pieces, prompt tokens (M) | *A/A minus cand-tl* | -0.197 | +0.034 | +0.104 | -0.020 |
| warm pieces, prompt tokens (M) | *planner-off minus cand-tl* | -1.624 | -1.549 | -1.645 | -1.606 |
| warm pieces, prompt tokens (M) | *simple-warm minus cand-tl* | +35.443 | +42.301 | +39.910 | +39.218 |
| touches, prompt tokens (M) | cand-tl | 45.43 | 54.53 | 13.84 | 37.93 |
| touches, prompt tokens (M) | cand-tl A/A | 31.07 | 53.64 | 19.08 | 34.59 |
| touches, prompt tokens (M) | planner-off | 0.00 | 0.00 | 0.00 | 0.00 |
| touches, prompt tokens (M) | simple-warm | 0.00 | 0.00 | 0.00 | 0.00 |
| touches, prompt tokens (M) | *A/A minus cand-tl* | -14.358 | -0.891 | +5.239 | -3.337 |
| touches, prompt tokens (M) | *planner-off minus cand-tl* | -45.425 | -54.527 | -13.838 | -37.930 |
| touches, prompt tokens (M) | *simple-warm minus cand-tl* | -45.425 | -54.527 | -13.838 | -37.930 |

### 2b. Prefill (uncached) tokens by outcome, figs_v3a.uw_stats (thousand tokens)

| metric | arm | s4 | s5 | s7 | mean |
|---|---|---|---|---|---|
| on time | cand-tl | 3608.1 | 3863.4 | 3827.6 | 3766.4 |
| on time | cand-tl A/A | 3857.4 | 3911.2 | 3574.8 | 3781.2 |
| on time | planner-off | 4567.7 | 4708.9 | 4731.4 | 4669.3 |
| on time | simple-warm | 2279.5 | 2788.8 | 2618.4 | 2562.2 |
| on time | *A/A minus cand-tl* | +249.326 | +47.790 | -252.761 | +14.785 |
| on time | *planner-off minus cand-tl* | +959.634 | +845.466 | +903.825 | +902.975 |
| on time | *simple-warm minus cand-tl* | -1328.655 | -1074.615 | -1209.225 | -1204.165 |
| late or unused | cand-tl | 855.3 | 840.4 | 802.4 | 832.7 |
| late or unused | cand-tl A/A | 790.5 | 781.2 | 828.0 | 799.9 |
| late or unused | planner-off | 771.1 | 572.5 | 562.7 | 635.5 |
| late or unused | simple-warm | 843.9 | 903.3 | 1009.0 | 918.8 |
| late or unused | *A/A minus cand-tl* | -64.837 | -59.190 | +25.653 | -32.791 |
| late or unused | *planner-off minus cand-tl* | -84.156 | -267.823 | -239.639 | -197.206 |
| late or unused | *simple-warm minus cand-tl* | -11.364 | +62.982 | +206.632 | +86.083 |
| preparation | cand-tl | 729.2 | 513.3 | 696.7 | 646.4 |
| preparation | cand-tl A/A | 620.7 | 580.7 | 909.7 | 703.7 |
| preparation | planner-off | 0.0 | 0.0 | 0.0 | 0.0 |
| preparation | simple-warm | 2085.3 | 1518.1 | 1673.5 | 1759.0 |
| preparation | *A/A minus cand-tl* | -108.523 | +67.440 | +213.051 | +57.323 |
| preparation | *planner-off minus cand-tl* | -729.240 | -513.291 | -696.686 | -646.406 |
| preparation | *simple-warm minus cand-tl* | +1356.016 | +1004.851 | +976.782 | +1112.550 |
| total | cand-tl | 5192.6 | 5217.1 | 5326.6 | 5245.4 |
| total | cand-tl A/A | 5268.6 | 5273.1 | 5312.6 | 5284.8 |
| total | planner-off | 5338.9 | 5281.4 | 5294.1 | 5304.8 |
| total | simple-warm | 5208.6 | 5210.3 | 5300.8 | 5239.9 |
| total | *A/A minus cand-tl* | +75.966 | +56.040 | -14.057 | +39.316 |
| total | *planner-off minus cand-tl* | +146.238 | +64.352 | -32.500 | +59.363 |
| total | *simple-warm minus cand-tl* | +15.997 | -6.782 | -25.811 | -5.532 |
| preparation share of total | cand-tl | 0.140 | 0.098 | 0.131 | 0.123 |
| preparation share of total | cand-tl A/A | 0.118 | 0.110 | 0.171 | 0.133 |
| preparation share of total | planner-off | 0.000 | 0.000 | 0.000 | 0.000 |
| preparation share of total | simple-warm | 0.400 | 0.291 | 0.316 | 0.336 |
| preparation share of total | *A/A minus cand-tl* | -0.023 | +0.012 | +0.040 | +0.010 |
| preparation share of total | *planner-off minus cand-tl* | -0.140 | -0.098 | -0.131 | -0.123 |
| preparation share of total | *simple-warm minus cand-tl* | +0.260 | +0.193 | +0.185 | +0.213 |
| on-time share of total | cand-tl | 0.695 | 0.741 | 0.719 | 0.718 |
| on-time share of total | cand-tl A/A | 0.732 | 0.742 | 0.673 | 0.716 |
| on-time share of total | planner-off | 0.856 | 0.892 | 0.894 | 0.880 |
| on-time share of total | simple-warm | 0.438 | 0.535 | 0.494 | 0.489 |
| on-time share of total | *A/A minus cand-tl* | +0.037 | +0.001 | -0.046 | -0.002 |
| on-time share of total | *planner-off minus cand-tl* | +0.161 | +0.151 | +0.175 | +0.162 |
| on-time share of total | *simple-warm minus cand-tl* | -0.257 | -0.205 | -0.225 | -0.229 |

### 3. Cache hit rate (sum cached_tokens / sum prompt_tokens)

| metric | arm | s4 | s5 | s7 | mean |
|---|---|---|---|---|---|
| overall, PAPER definition (all rows incl. preparation) | cand-tl | 0.929 | 0.939 | 0.879 | 0.916 |
| overall, PAPER definition (all rows incl. preparation) | cand-tl A/A | 0.913 | 0.938 | 0.886 | 0.912 |
| overall, PAPER definition (all rows incl. preparation) | planner-off | 0.852 | 0.854 | 0.855 | 0.854 |
| overall, PAPER definition (all rows incl. preparation) | simple-warm | 0.905 | 0.919 | 0.913 | 0.912 |
| overall, PAPER definition (all rows incl. preparation) | *A/A minus cand-tl* | -0.016 | -0.001 | +0.007 | -0.003 |
| overall, PAPER definition (all rows incl. preparation) | *planner-off minus cand-tl* | -0.077 | -0.085 | -0.024 | -0.062 |
| overall, PAPER definition (all rows incl. preparation) | *simple-warm minus cand-tl* | -0.025 | -0.019 | +0.034 | -0.003 |
| all query rows (preparation excluded) | cand-tl | 0.832 | 0.839 | 0.838 | 0.836 |
| all query rows (preparation excluded) | cand-tl A/A | 0.835 | 0.841 | 0.829 | 0.835 |
| all query rows (preparation excluded) | planner-off | 0.852 | 0.854 | 0.855 | 0.854 |
| all query rows (preparation excluded) | simple-warm | 0.822 | 0.822 | 0.815 | 0.820 |
| all query rows (preparation excluded) | *A/A minus cand-tl* | +0.004 | +0.003 | -0.009 | -0.001 |
| all query rows (preparation excluded) | *planner-off minus cand-tl* | +0.021 | +0.015 | +0.017 | +0.018 |
| all query rows (preparation excluded) | *simple-warm minus cand-tl* | -0.009 | -0.016 | -0.024 | -0.016 |
| recall query rows | cand-tl | 0.839 | 0.867 | 0.835 | 0.847 |
| recall query rows | cand-tl A/A | 0.853 | 0.865 | 0.843 | 0.854 |
| recall query rows | planner-off | 0.861 | 0.836 | 0.843 | 0.847 |
| recall query rows | simple-warm | 0.883 | 0.906 | 0.892 | 0.894 |
| recall query rows | *A/A minus cand-tl* | +0.013 | -0.002 | +0.007 | +0.006 |
| recall query rows | *planner-off minus cand-tl* | +0.021 | -0.031 | +0.008 | -0.001 |
| recall query rows | *simple-warm minus cand-tl* | +0.043 | +0.039 | +0.057 | +0.046 |
| alert query rows | cand-tl | 0.851 | 0.855 | 0.857 | 0.854 |
| alert query rows | cand-tl A/A | 0.853 | 0.857 | 0.849 | 0.853 |
| alert query rows | planner-off | 0.868 | 0.870 | 0.872 | 0.870 |
| alert query rows | simple-warm | 0.835 | 0.835 | 0.830 | 0.833 |
| alert query rows | *A/A minus cand-tl* | +0.002 | +0.002 | -0.009 | -0.002 |
| alert query rows | *planner-off minus cand-tl* | +0.017 | +0.015 | +0.015 | +0.015 |
| alert query rows | *simple-warm minus cand-tl* | -0.015 | -0.020 | -0.027 | -0.021 |

### Context: query requests sent, share of queries with an on-time cloud answer, accelerator budget

| metric | arm | s4 | s5 | s7 | mean |
|---|---|---|---|---|---|
| recall query requests | cand-tl | 183 | 149 | 154 | 162.0 |
| recall query requests | cand-tl A/A | 186 | 151 | 161 | 166.0 |
| recall query requests | planner-off | 204 | 127 | 142 | 157.7 |
| recall query requests | simple-warm | 158 | 132 | 120 | 136.7 |
| recall query requests | *A/A minus cand-tl* | +3.0 | +2.0 | +7.0 | +4.0 |
| recall query requests | *planner-off minus cand-tl* | +21.0 | -22.0 | -12.0 | -4.3 |
| recall query requests | *simple-warm minus cand-tl* | -25.0 | -17.0 | -34.0 | -25.3 |
| alert query requests | cand-tl | 6123 | 7001 | 6790 | 6638.0 |
| alert query requests | cand-tl A/A | 6644 | 6997 | 6121 | 6587.3 |
| alert query requests | planner-off | 8431 | 8822 | 8804 | 8685.7 |
| alert query requests | simple-warm | 4083 | 5073 | 4699 | 4618.3 |
| alert query requests | *A/A minus cand-tl* | +521.0 | -4.0 | -669.0 | -50.7 |
| alert query requests | *planner-off minus cand-tl* | +2308.0 | +1821.0 | +2014.0 | +2047.7 |
| alert query requests | *simple-warm minus cand-tl* | -2040.0 | -1928.0 | -2091.0 | -2019.7 |
| recall on-time cloud share | cand-tl | 0.661 | 0.720 | 0.649 | 0.677 |
| recall on-time cloud share | cand-tl A/A | 0.707 | 0.731 | 0.649 | 0.695 |
| recall on-time cloud share | planner-off | 0.781 | 0.637 | 0.635 | 0.684 |
| recall on-time cloud share | simple-warm | 0.500 | 0.570 | 0.445 | 0.505 |
| recall on-time cloud share | *A/A minus cand-tl* | +0.045 | +0.010 | +0.000 | +0.019 |
| recall on-time cloud share | *planner-off minus cand-tl* | +0.120 | -0.083 | -0.014 | +0.008 |
| recall on-time cloud share | *simple-warm minus cand-tl* | -0.161 | -0.150 | -0.204 | -0.172 |
| assistance on-time cloud share | cand-tl | 0.763 | 0.806 | 0.815 | 0.795 |
| assistance on-time cloud share | cand-tl A/A | 0.817 | 0.767 | 0.777 | 0.787 |
| assistance on-time cloud share | planner-off | 0.858 | 0.834 | 0.931 | 0.875 |
| assistance on-time cloud share | simple-warm | 0.515 | 0.597 | 0.595 | 0.569 |
| assistance on-time cloud share | *A/A minus cand-tl* | +0.055 | -0.039 | -0.038 | -0.007 |
| assistance on-time cloud share | *planner-off minus cand-tl* | +0.096 | +0.028 | +0.116 | +0.080 |
| assistance on-time cloud share | *simple-warm minus cand-tl* | -0.247 | -0.209 | -0.220 | -0.225 |
| harness GPU-seconds charged (limit 1200) | cand-tl | 940.9 | 953.8 | 954.0 | 949.6 |
| harness GPU-seconds charged (limit 1200) | cand-tl A/A | 960.2 | 966.8 | 964.0 | 963.7 |
| harness GPU-seconds charged (limit 1200) | planner-off | 955.0 | 963.1 | 952.8 | 957.0 |
| harness GPU-seconds charged (limit 1200) | simple-warm | 866.9 | 942.3 | 1144.8 | 984.7 |
| harness GPU-seconds charged (limit 1200) | *A/A minus cand-tl* | +19.310 | +12.990 | +10.000 | +14.100 |
| harness GPU-seconds charged (limit 1200) | *planner-off minus cand-tl* | +14.110 | +9.230 | -1.210 | +7.377 |
| harness GPU-seconds charged (limit 1200) | *simple-warm minus cand-tl* | -73.980 | -11.560 | +190.820 | +35.093 |

### Cells

| arm | seed | cell | err / run_valid / digests / n_errors | run commit | fairness digest | recall floor | assistance floor |
|---|---|---|---|---|---|---|---|
| cand-tl | 4 | covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | None / True / True / 2 | 9f28836672 | 89ad411cef7b | 71 | 370 |
| cand-tl A/A | 4 | covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_aa_d356 | None / True / True / 1 | 920c90e1b9 | 89ad411cef7b | 71 | 370 |
| planner-off | 4 | covex-v6-fair-final-r1-planoff_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | None / True / True / 1 | b6b08a0bbb | 89ad411cef7b | 71 | 370 |
| simple-warm | 4 | covex-v6-fair-final-r1-simplewarm_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | None / True / True / 0 | f42e31c2d3 | 89ad411cef7b | 71 | 370 |
| cand-tl | 5 | covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | None / True / True / 0 | 008d54769d | 47bf76953507 | 55 | 369 |
| cand-tl A/A | 5 | covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_aa_d356 | None / True / True / 1 | 92e708814c | 47bf76953507 | 55 | 369 |
| planner-off | 5 | covex-v6-fair-final-r1-planoff_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | None / True / True / 0 | d18b466326 | 47bf76953507 | 55 | 369 |
| simple-warm | 5 | covex-v6-fair-final-r1-simplewarm_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | None / True / True / 1 | 685964e245 | 47bf76953507 | 55 | 369 |
| cand-tl | 7 | covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | None / True / True / 1 | 3b2bded5af | 2ab8a883e009 | 52 | 371 |
| cand-tl A/A | 7 | covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_aa_d356 | None / True / True / 0 | 9c50b99208 | 2ab8a883e009 | 52 | 371 |
| planner-off | 7 | covex-v6-fair-final-r1-planoff_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | None / True / True / 0 | 234e1558ee | 2ab8a883e009 | 52 | 371 |
| simple-warm | 7 | covex-v6-fair-final-r1-simplewarm_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | None / True / True / 122 | 0d35454c4e | 2ab8a883e009 | 52 | 371 |
