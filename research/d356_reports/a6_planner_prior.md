# A6 (reviewer Q1): what the counterfactual evidence planner contributes beyond simple history warming, from existing evidence

Committed state: origin/main b6a955f3f1c38cb4cfc6044faf4cbb3a664a0e29. CPU only, no repository changes. Register: observed counts from committed live cells (one run per cell), unless marked otherwise.

## What was run
- Re-scored all n32 `covex-v6-*` ladder and leave-one-out cells of seeds 4, 5, 7 with `figdata.cell_core` through a copy of `experiments/analysis/ablation_screen/block_score.py` (the one change is that its `git fetch` line is removed). Command: `FM_BLOCKSCORE_ROOT=<a6>/mirror python3 -I score/block_score.py <seed> s<seed>_<full|half> score/cells/s<seed>_<full|half>.txt --out score/out`. Every listed cell is valid (err null, run_valid true, digests_equal true). All gains equal the committed reports.
- Read live counters (`cell.json`, `coordinator_result.json`) for 23 n32 cells (`counters.py`, `counters.json`).
- Read the committed reports `ablation_screen_s4.md`, `_mechanism.md`, `ablation_screen_s4_confirm_reads.md`, `ablation_confirm_s5_s7.md`, `loo_n32.md`, and the arm code.
- Gain = pooled recall plus assistance correct-by-deadline minus the device-only floor (441 / 424 / 423 for seeds 4 / 5 / 7 at n32; units 954 / 905 / 925 as printed by the scorer).

Note on one definition: `ablation_confirm_s5_s7.md` states seed-7 units as 903 in its definitions line; the scorer output and `loo_n32.md` give 925. Gains and floors agree. UNVERIFIED which text is a typo.

## Key structural finding (read from code and confirmed on counters)
In the committed COVEX arm the planner does not originate any warm rebuild.
- Warm requests come from a fixed rule below the planner: `arms_v5rules2.py:451-501` (`_candidates`: a chunk trigger at 2,048 new tokens, or a just-in-time trigger once per question cycle) and `:503-551` (`decide`: MATERIALIZE in 1,024-token slices, shed by the saturation guard, yielding to deadline work).
- The planner (`arms_v6state.py:763-913`) can only (i) add a Refresh (`:901-902`, KEEP_GPU_WARM, a touch request) on a robot session with no rebuild this epoch, or (ii) withhold a rule-issued rebuild (`:904-906`, HOLD_BACK or SLICE). Choosing WARM or KEEP for a session being rebuilt leaves the rule's request unchanged. RELOAD has no enactment branch and was never chosen.
- On all 23 cells: warms sent = rule asks minus Hold decisions enacted.

| cell (n32) | rule warm asks | Hold enacted | warms sent (session_MATERIALIZE) | asks minus Hold equals sent | Refresh asked / submitted | planner chose WARM | planner chose RELOAD |
|---|---|---|---|---|---|---|---|
| ff-cand-tl_s4_qp | 290 | 9 | 281 | yes | 4580 / 4580 | 7 | 0 |
| ff-cand-tl_s4_qp_aa | 281 | 12 | 269 | yes | 3158 / 3158 | 5 | 0 |
| ff-loo-noplantl_s4_qp | 291 | 0 | 291 | yes | 0 / 0 | 0 | 0 |
| ff_s4 | 313 | 7 | 306 | yes | 3900 / 2728 | 7 | 0 |
| ff-noplan_s4 | 311 | 0 | 311 | yes | 0 / 0 | 0 | 0 |
| ff-cand-tl_s4_half_qp | 311 | 13 | 298 | yes | 2586 / 2586 | 5 | 0 |
| ff-cand-tl_s4_half_qp_aa | 297 | 17 | 280 | yes | 3865 / 3837 | 7 | 0 |
| ff_s4_half | 351 | 7 | 344 | yes | 1616 / 423 | 8 | 0 |
| ff-noplan_s4_half | 348 | 0 | 348 | yes | 0 / 0 | 0 | 0 |
| ff-cand-tl_s5_qp | 295 | 7 | 288 | yes | 5457 / 5457 | 7 | 0 |
| ff-cand-tl_s5_qp_aa | 298 | 6 | 292 | yes | 5359 / 5359 | 7 | 0 |
| ff-loo-noplantl_s5_qp | 297 | 0 | 297 | yes | 0 / 0 | 0 | 0 |
| ff_s5 | 315 | 6 | 309 | yes | 4071 / 3261 | 5 | 0 |
| ff-cand-tl_s5_half_qp | 308 | 6 | 302 | yes | 4354 / 4354 | 5 | 0 |
| ff-cand-tl_s5_half_qp_aa | 306 | 3 | 303 | yes | 5396 / 5373 | 7 | 0 |
| ff_s5_half | 355 | 7 | 348 | yes | 2453 / 450 | 10 | 0 |
| ff-cand-tl_s7_qp | 294 | 12 | 282 | yes | 1442 / 1442 | 1 | 0 |
| ff-cand-tl_s7_qp_aa | 299 | 10 | 289 | yes | 1982 / 1883 | 2 | 0 |
| ff-loo-noplantl_s7_qp | 298 | 0 | 298 | yes | 0 / 0 | 0 | 0 |
| ff_s7 | 300 | 11 | 289 | yes | 1838 / 1269 | 2 | 0 |
| ff-cand-tl_s7_half_qp | 306 | 5 | 301 | yes | 2078 / 2069 | 3 | 0 |
| ff-cand-tl_s7_half_qp_aa | 298 | 10 | 288 | yes | 1872 / 1760 | 3 | 0 |
| ff_s7_half | 335 | 12 | 323 | yes | 894 / 392 | 5 | 0 |

(`ff` = covex-v6-fair-final. `ff` without a suffix is rung 3: planner on, no residency belief, booking, load-aware admission, touch latch or query-first uplink. RELOAD 0 means the counter is absent.)

## Existing comparisons, and exactly what each changes

| comparison | what changes besides "the planner" | isolates the planner? |
|---|---|---|
| noplan vs fair-final | `plan_state` only (the four derived flags forced True, `arms_v6ablate.py:200-211`). Rule warming stays on both sides. Neither side has belief P, booking 0b, admission B, tl or qp. With the planner on, KEEP_GPU_WARM, touch_requests, HOLD_BACK/SLICE, qcache_key_fix and the planner's deficit weights also become live. | Yes for the counterfactual layer, but on rung 3, not on COVEX. |
| loo-noplantl vs cand-tl (`_qp`) | `plan_state` only as declared (`arms_v6loo.py`). The touch latch tl becomes unreachable (it is only reached from a planner touch), so "planner and tl off". Rule warming, P, 0b, B, deficit weights, qp stay. | Yes for the counterfactual layer (Refresh, Hold, tl) on top of the fixed warm rule. It is not "planner off, no warming". |
| noplan vs p0b | planner plus P, engine resync, wire tokens, host engine model, 0b (bundle). | No. |
| floor (covex-v6-base) vs noplan | about twelve live differences (rule warming with chunking and JIT, guard, D162 pricing, offload controls, state-priced costs, belief_apply, alert release re-check, deficit ordering and hooks, c5attr, piecewise release), no planner. | No (bundle without the planner). |
| floor vs fair-final (the paper's "+Evid." step) | that bundle plus the planner. | No. |
| stateoff vs noplan | identical dry decision logs; stateoff removes five flags. Not used. | No. |

## Numbers

### noplan to fair-final (planner on rung 3), seed 4 only (screen)
| condition | n32 full | n24 full | n32 half | n24 half | n20 full | n20 half |
|---|---|---|---|---|---|---|
| gain difference | +12 | -6 | +5 | +3 | -5 | -4 |
| bar (3 x cand-tl A/A of that condition) | 6 | n/a | 39 | 15 | n/a | 15 |

Only n32 full passes the bar, and the sign flips across conditions. The A/A used is that of cand-tl, not of fair-final. No noplan cell exists for seeds 5 or 7 (dropped from the confirmation).

### loo-noplantl vs full COVEX, n32 full memory, three seeds (re-scored)
Planner contribution = gain(full) minus gain(loo-noplantl). Positive means the counterfactual layer helps.

| quantity | seed 4 | seed 5 | seed 7 |
|---|---|---|---|
| gain, cand-tl `_qp` | +91 | +93 | +69 |
| gain, cand-tl `_qp_aa` | +93 | +93 | +67 |
| gain, loo-noplantl | +110 | +85 | +60 |
| contribution vs `_qp` | -19 | +8 | +9 |
| contribution vs mean of the two full cells | -18 | +8 | +8 |
| A/A difference, and 3 x A/A | 2, 6 | 0, 0 | 2, 6 |
| robot correct, full / loo | 121 / 132 | 102 / 101 | 76 / 75 |
| assistance correct, full / loo | 411 / 419 | 415 / 408 | 416 / 408 |
| alert attainment, full / loo | 0.212 / 0.221 | 0.246 / 0.254 | 0.241 / 0.223 |
| warms sent, full / loo | 281 / 291 | 288 / 297 | 282 / 298 |
| Refresh requests, full / loo | 4,580 / 0 | 5,457 / 0 | 1,442 / 0 |

Three-seed mean contribution -0.7; the committed 95 percent t interval for the removal effect (+0.7 [-36.6, +38.0], df 2) mirrors to -0.7 [-38.0, +36.6]. Magnitudes exceed the literal 3 x A/A bar on all three seeds but the sign is not the same (seed 4 favours removal), and the seed-5 bar is zero. No loo-noplantl cell exists at half memory (checked in the origin/main run listing), so the planner is not isolated on COVEX under memory pressure.

### noplan vs p0b decision-log diff, n20 seed 4 full memory (committed, not re-run)
12,568 of 12,813 positions differ (first at index 92, t = 21.7 vs 21.8); 6,320 rows only in noplan, 8,876 only in p0b (1,347 state_action and 1,347 touch rows only in p0b); `within_L` differs on 6,214 of 16,307 common opportunities. Both cells score recall 91/159, assistance 246/475, pooled 337. The equal scores are two equal sums, not equal decisions. This is a bundle (planner plus P plus 0b) between two live runs, so part of the row differences is ordinary live timing; it is not evidence about the planner.

### Bundle context (not planner isolation)
| step | memory | seed 4 | seed 5 | seed 7 |
|---|---|---|---|---|
| floor to fair-final | full | +50 | +19 | +27 |
| floor to fair-final | half | +15 | +2 | -10 |
| floor to noplan (no planner) | full | +38 | no cell | no cell |

At seed 4, n32 full, the planner-free bundle accounts for +38 of the +50 and the planner step for +12 (single run each; the seed-5 and seed-7 split is not available). At n24 full floor to noplan is +44.

## Paper-consistency flags (code against paper text; owner decision needed)
1. Section 4.4 and Algorithm 1 present Warm as an action the planner picks against Keep with a margin, and argue against a fixed warming rule. In the committed code every warm rebuild is issued by a fixed rule; the planner only vetoes it (3 to 17 Hold decisions per planner-on cell) or adds Refresh.
2. Reload is listed as a planner action. It is never chosen in the 23 cells and has no enactment branch.
3. The text says the next query time is "capped at a fixed horizon" for the benefit. `v5/cf_planner.py:672` computes `horizon_s` (cap 120 s) but only records it (`:689`, `:786`); the gain uses `p_question` = elapsed time over the estimated question gap (`arms_v6state.py:742-761`).
4. Figure C.1's "Planner warms per 5 s" lane and the appendix sentence about the planner preparing evidence from 726 s plot decision kind `touch` (`figures/selected_v4/figs_v4.py:1142`, `:1169`), which is Refresh, not Warm.
5. Section 5.8 says "the evidence that the planner prepares remains resident", crediting the planner. The measured step adds a bundle in which the preparation (warming) is rule-issued.

## Rule 2 classification
- Counterfactual layer at n32 full (loo-noplantl vs cand-tl): fired (about 100k state decisions, 1,400 to 5,500 Refresh requests per cell, 6 to 12 Holds) and did not help consistently across three seeds. Not a settled negative: one run per cell, sign mixed, no live negative control beyond the removal itself.
- Counterfactual layer at half memory on COVEX: not run (no cells).
- Counterfactual choice of Warm: unexpressible (the choice cannot originate or alter a warm). Reload: unexercised and without an enactment path.
- Planner against no warming at all: never measured on COVEX.

## Results consistency check (CLAUDE.md, seven)
1. Cross-check: all re-scored gains equal `loo_n32.md`, `ablation_screen_s4.md` and `ablation_confirm_s5_s7.md` (ratio 1.00). Pass.
2. Physical plausibility: only scores and counts; no latency or rate newly derived. Not applicable.
3. Distribution: all per-seed values listed. The seed-5 full A/A is 0 points, a degenerate bar. Flagged.
4. Definitions: "planner" has two meanings (the paper's five actions; the code's `plan_state` limb, which excludes rule warming). Flagged above. Half memory = `--num-gpu-blocks-override 1968 --max-model-len 31472`, host 13.5 GiB. Seed-7 unit count text mismatch noted above.
5. Claim linkage: bears on the paper's Section 4.4 and 5.8 attribution; `research/CLAIMS.md` C5 (joint timing beats decomposed policies) is not tested by these removals. Does not touch KV transfer scoping.
6. Proxy validity: the assistance column sits under the known `mm_gate` FAIL (timing flagged unusable by the H100); unvalidated as a timing measure.
7. Control: full COVEX and its A/A repeat score within 0 to 2 points on each seed at full memory; floor cells are lowest at full memory. Reused cand-tl cells ran on earlier trees (UNVERIFIED tree identity).

## Caveats
Live loo-noplantl against cand-tl decision-log diff was not computed (the dry diff is in r1_prep.md). Seed-7 minute-level latency tables of the leave-one-out cells were not recomputed. No figure panel was produced.

## Paper-ready summary
With 32 devices and full cloud memory, COVEX scored 19 correct responses fewer than, 8 more than and 9 more than a variant without counterfactual evaluation of evidence actions on the three seeds, where both keep the same warm-ahead rule. These single runs therefore show no consistent gain from counterfactual evaluation beyond rule-based history warming in this setting. The comparison has not been run with halved memory, and a comparison against COVEX without any evidence preparation has not been run at either memory size.
