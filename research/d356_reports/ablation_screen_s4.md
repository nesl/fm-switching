# E40 ablation screen, seed 4: results (exploratory, single seed, no paper claim tested)

Provisional experiment E40 (research/EXPERIMENTS.md). Pre-run mechanism verification: `research/d356_reports/ablation_screen_s4_mechanism.md` (Steps 0 to 5, recorded before the sweep). Run on the H100 (queue A on GPU 2, queue B on GPU 3), 2026-12-01 22:58 to 2026-12-02 07:03 host time, tree c6fdb88403b1 (the `WTracker.items` retry fix; no policy change). **Scored by flash** with `figdata.cell_core` (scratch `scratchpad/blockscore/block_score.py`): pooled = recall plus assistance correct-by-deadline; gain = pooled minus the device-only floor of the same fleet size and seed; alert attainment = on-time share of the alert (dashcam) requests. All 44 cells ran once, all valid on the first try (`cell.json` err null, run_valid true, digests_equal true; no rerun, none skipped), none collapsed. The `mm_gate` FAIL is on every n32, n24 and n20 cell (known artefact, `reports/study_mm_gate_and_residency.md`); the H100 flagged the assistance (SS) timing as unusable under it, see check 6.

**Counts (observed):** 44 of 44 cells done: 20 full-memory (conditions 1, 2, 5) and 24 half-memory (conditions 3, 4, 6). **Four reused cells** in condition 1 (cand-tl `_qp`, its `_qp_aa` repeat, loo-noadm `_qp`, cand-tl `_loo-nq`, all n32 full memory) ran earlier on tree 0acf14d44fc3 and were not re-run; their tree identity beyond that is UNVERIFIED (mechanism report, Step 0). All other cells ran on c6fdb88403b1.

**Definitions used.** Full memory: host tier 27 GiB (110,630 tokens), default `--max-model-len 32768`, read from `header.json` and (H100) from the server argv. Half memory: `--num-gpu-blocks-override 1968 --max-model-len 31472`, host tier 13.5 GiB (55,315 tokens) in `header.json`; **the server command carries `--max-model-len` twice (32768 then 31472) and which value the server honours was NOT verified** (flash inference: the later one; the half-memory cells did behave as smaller-memory cells, with fewer requests and lower gains than their full-memory counterparts). Ladder: floor `covex-v6-base` (no planner, no warm actions); `noplan` (base of the ladder, still does JIT warming); `fair-final` (rung 3, adds the planner); `p0b` (adds residency belief P with 0b booking); `cand` (adds load-aware admission B and the question-priority flag `_qp`, no touch-latch); `cand-tl` (full COVEX, adds the touch-latch tl); `loo-noadm` (full COVEX without B); `_loo-nq` (full COVEX without qp); `_qp_aa` (repeat of full COVEX, the noise estimate).

## Per-condition tables (flash, figdata.cell_core)

### Condition 1: n32, full memory, seed 4 (device-only floor 441)

| arm | recall | assistance | pooled | gain over device-only | alert attainment |
|---|---|---|---|---|---|
| covex-v6-base (floor) | 83/242 | 397/712 | 480 | +39 | 0.007 |
| noplan | 114/242 | 404/712 | 518 | +77 | 0.182 |
| fair-final (rung 3) | 120/242 | 410/712 | 530 | +89 | 0.187 |
| p0b | 118/242 | 410/712 | 528 | +87 | 0.198 |
| cand (no tl, qp) | 117/242 | 411/712 | 528 | +87 | 0.230 |
| loo-noadm (qp) | 126/242 | 416/712 | 542 | +101 | 0.201 |
| cand-tl (full COVEX, qp) | 121/242 | 411/712 | 532 | +91 | 0.212 |
| cand-tl no qp (_loo-nq) | 127/242 | 409/712 | 536 | +95 | 0.211 |
| cand-tl A/A (qp_aa) | 120/242 | 414/712 | 534 | +93 | 0.234 |

### Condition 2: n24, full memory, seed 4 (device-only floor 373)

| arm | recall | assistance | pooled | gain over device-only | alert attainment |
|---|---|---|---|---|---|
| covex-v6-base (floor) | 78/182 | 325/597 | 403 | +30 | 0.007 |
| noplan | 111/182 | 336/597 | 447 | +74 | 0.385 |
| fair-final (rung 3) | 103/182 | 338/597 | 441 | +68 | 0.389 |
| p0b | 101/182 | 335/597 | 436 | +63 | 0.392 |
| cand (no tl, qp) | 106/182 | 337/597 | 443 | +70 | 0.383 |
| loo-noadm (qp) | 110/182 | 335/597 | 445 | +72 | 0.379 |
| cand-tl no qp (_loo-nq) | 108/182 | 337/597 | 445 | +72 | 0.392 |
| cand-tl A/A (qp_aa) | 107/182 | 333/597 | 440 | +67 | 0.380 |

### Condition 3: n32, half memory, seed 4 (device-only floor 441)

| arm | recall | assistance | pooled | gain over device-only | alert attainment |
|---|---|---|---|---|---|
| noplan | 90/242 | 395/712 | 485 | +44 | 0.121 |
| fair-final (rung 3) | 88/242 | 402/712 | 490 | +49 | 0.118 |
| p0b | 88/242 | 400/712 | 488 | +47 | 0.154 |
| cand (no tl, qp) | 101/242 | 409/712 | 510 | +69 | 0.165 |
| loo-noadm (qp) | 102/242 | 405/712 | 507 | +66 | 0.132 |
| cand-tl (full COVEX, qp) | 98/242 | 405/712 | 503 | +62 | 0.139 |
| cand-tl no qp (_loo-nq) | 106/242 | 395/712 | 501 | +60 | 0.129 |
| cand-tl A/A (qp_aa) | 104/242 | 412/712 | 516 | +75 | 0.149 |

### Condition 4: n24, half memory, seed 4 (device-only floor 373)

| arm | recall | assistance | pooled | gain over device-only | alert attainment |
|---|---|---|---|---|---|
| noplan | 82/182 | 337/597 | 419 | +46 | 0.248 |
| fair-final (rung 3) | 94/182 | 328/597 | 422 | +49 | 0.262 |
| p0b | 98/182 | 327/597 | 425 | +52 | 0.289 |
| cand (no tl, qp) | 97/182 | 327/597 | 424 | +51 | 0.283 |
| loo-noadm (qp) | 94/182 | 328/597 | 422 | +49 | 0.289 |
| cand-tl (full COVEX, qp) | 94/182 | 323/597 | 417 | +44 | 0.281 |
| cand-tl no qp (_loo-nq) | 92/182 | 325/597 | 417 | +44 | 0.274 |
| cand-tl A/A (qp_aa) | 94/182 | 328/597 | 422 | +49 | 0.301 |

### Condition 5: n20, full memory, seed 4 (device-only floor 272)

| arm | recall | assistance | pooled | gain over device-only | alert attainment |
|---|---|---|---|---|---|
| noplan | 91/159 | 246/475 | 337 | +65 | 0.521 |
| fair-final (rung 3) | 89/159 | 243/475 | 332 | +60 | 0.497 |
| p0b | 91/159 | 246/475 | 337 | +65 | 0.521 |
| cand (no tl, qp) | 83/159 | 248/475 | 331 | +59 | 0.534 |
| loo-noadm (qp) | 90/159 | 246/475 | 336 | +64 | 0.512 |
| cand-tl no qp (_loo-nq) | 84/159 | 247/475 | 331 | +59 | 0.541 |
| cand-tl A/A (qp_aa) | 84/159 | 248/475 | 332 | +60 | 0.544 |

### Condition 6: n20, half memory, seed 4 (device-only floor 272)

| arm | recall | assistance | pooled | gain over device-only | alert attainment |
|---|---|---|---|---|---|
| noplan | 73/159 | 245/475 | 318 | +46 | 0.356 |
| fair-final (rung 3) | 72/159 | 242/475 | 314 | +42 | 0.370 |
| p0b | 76/159 | 242/475 | 318 | +46 | 0.335 |
| cand (no tl, qp) | 82/159 | 249/475 | 331 | +59 | 0.422 |
| loo-noadm (qp) | 74/159 | 249/475 | 323 | +51 | 0.367 |
| cand-tl (full COVEX, qp) | 81/159 | 252/475 | 333 | +61 | 0.410 |
| cand-tl no qp (_loo-nq) | 81/159 | 250/475 | 331 | +59 | 0.425 |
| cand-tl A/A (qp_aa) | 83/159 | 245/475 | 328 | +56 | 0.348 |

## Grid: conditions x ladder steps (gain differences in points; seed 4; one run per cell)

Rule fixed before the run: a step **separates** only if |difference| exceeds 3 times that condition's A/A difference AND the component fired in the cells compared. The A/A difference is |gain(cand-tl `_qp`) - gain(cand-tl `_qp_aa`)|; it exists only where both cells exist: condition 1 (91 vs 93 = 2), condition 3 (62 vs 75 = 13), condition 4 (44 vs 49 = 5), condition 6 (61 vs 56 = 5). **Conditions 2 and 5 have no second full-COVEX `_qp` cell (A/A not available), so no step is scored in them**; their differences are listed for the record.

| step (what is added) | c1 n32 full | c2 n24 full | c3 n32 half | c4 n24 half | c5 n20 full | c6 n20 half |
|---|---|---|---|---|---|---|
| A/A difference (3x bar) | 2 (6) | n/a | 13 (39) | 5 (15) | n/a | 5 (15) |
| floor to noplan (planner-less base, bundle) | +38 | +44 | n/a | n/a | n/a | n/a |
| noplan to fair-final (planner) | +12 | -6 | +5 | +3 | -5 | -4 |
| fair-final to p0b (P + 0b booking) | -2 | -5 | -2 | +3 | +5 | +4 |
| p0b to cand (B + qp flag) | 0 | +7 | +22 | -1 | -6 | +13 |
| cand to cand-tl (touch-latch) | +4 | n/a | -7 | -7 | n/a | +2 |
| loo-noadm to cand-tl (B alone) | -10 | -5 | -4 | -5 | n/a | +10 |
| _loo-nq to cand-tl (qp alone) | -4 | n/a | +2 | 0 | +1 (qp_aa) | +2 |

(n/a where the cell does not exist or the A/A is unavailable. In condition 2 the cand-tl cell is the `_qp_aa` repeat only; in condition 5 the only full-COVEX cell is `_qp_aa`.)

**What passes the 3x bar:** (a) floor to noplan in condition 1 (+38 against 6); the floor and noplan differ by a bundle of components, and the floor has no warm, touch or materialize actions (Step 2b), so this is the ladder's base step and not one component; (b) noplan to fair-final (planner) in condition 1 (+12 against 6, planner fired: `state_decisions` 101,948 against 0 in noplan), **but the same step is -6, +5, +3, -5, -4 in the other five conditions: the sign is not stable across conditions**; (c) loo-noadm to cand-tl (B alone) in condition 1 is -10, magnitude above the bar, **in the direction opposite to 'B helps'** (the cell without B scored 10 higher than full COVEX); the same step is -5, -4, -5 and +10 elsewhere, none above its bar. **Nothing else passes.** The largest candidate for a B effect is condition 3 (p0b to cand +22 against a bar of 39: 1.7 times the A/A, below the bar) and condition 6 (p0b to cand +13 and loo-noadm to cand-tl +10 against a bar of 15: below the bar).

## Did the components fire? (from `coordinator_result.json` of each cell, counters read by flash)
| component | counter | what the cells show |
|---|---|---|
| planner | `state_decisions` | 0 in every noplan cell; 56,856 to 123,852 in fair-final and later (all conditions) |
| 0b booking | `book0b_pieces`, `book0b_recalls` | absent in noplan and fair-final; 159 to 305 pieces and 106 to 187 recalls in p0b and later |
| B (load-aware admission) | `la_arrival_evals`, `la_decision_changed_vs_isolated` | 0 in p0b and loo-noadm; 640 to 1,033 evaluations in cand and cand-tl, of which 20 to 36 changed at full memory (n20 to n24; 126 to 163 at n32) and 105 to 350 at half memory |
| touch-latch (tl) | `touch_guard_p_consulted` | absent (never consulted) in the full-memory cand-tl cells at n20, n24 and n32 `_qp`/`_qp_aa`; 30 in the n32 full `_loo-nq`; consulted in half-memory cells (2 to 221, e.g. 82 in n20 half `_qp_aa`, 2 in n20 half `_qp`) |
| qp (question priority) | none read | the harness flag was confirmed live in the launch arguments by the H100 for every `_qp` cell; **no per-cell firing counter was read, so 'qp fired' is NOT established here** |
| P (residency belief) | `pb_predictions` | no read site of its own; acts only through 0b, B and tl |

## Non-separating steps classified (CLAUDE.md Rule 2)
- **Planner (noplan to fair-final):** fired. Separates in condition 1 only (+12, bar 6), with the opposite sign in conditions 2 and 5 and within the noise elsewhere. Not a settled finding either way: fired, and the effect is not stable across conditions at one seed. The planner's decisions are mostly KEEP (`state_chosen_KEEP` 75,764 of 77,110 in n20 full `_qp_aa`).
- **0b booking (fair-final to p0b):** fired (book0b counters non-zero), differences -5 to +5 everywhere, below every bar: **fired and did not help** at these cells. P has no read site of its own, so no effect can be attributed to P. Not settled (single seed).
- **B (p0b to cand, loo-noadm to cand-tl):** fired (la_decision_changed 20 to 350). Differences below the bar in every condition; the one above the bar (condition 1, loo-noadm to cand-tl, -10) points the wrong way. **Fired and did not help** at this seed; the half-memory conditions 3 and 6 show the largest same-sign differences (+22, +13, +10) but below the bar. Not settled.
- **tl (cand to cand-tl):** **unexercised** at full memory (counter absent); at half memory consulted but with small counts in some cells (2 in n20 half `_qp`); differences -7 to +4, below the bar. Not a finding about tl.
- **qp:** firing not established (no counter). The three comparisons that isolate qp (`_loo-nq` against cand-tl, in conditions 1, 3, 4, 6; cand-tl `_qp_aa` against `_loo-nq` in condition 5) differ by -4 to +2 points; the claim 'qp does nothing' is **not supported or refuted**: classify as inconclusive, firing unconfirmed.

**What the screen does not establish:** that any single component of COVEX contributes at this seed beyond the planner base step in one condition. It does not establish that any component is useless: single seed, A/A differences of 2 to 13 points, and two of the six conditions without an A/A.

## Recommendation (at most two conditions for seeds 5 and 7; no interpretation)
1. **Condition 1 (n32 full memory):** the only condition where a step (the planner, +12) passes the bar and the one with the smallest A/A (2); a confirmation run tests whether the planner step and the wrong-signed B step repeat.
2. **Condition 6 (n20 half memory):** a low A/A (5) and the largest B-related differences next to condition 3 (+13, +10, bar 15); condition 3 has larger differences (+22) but a large A/A (13), so its bar (39) is out of reach at one seed. A confirmation run on conditions 1 and 6 for the 8 (or 9 in condition 1) arms is 17 cells per seed. This is a recommendation for the owner to decide; no seed 5 or 7 cell has been queued.

## Results consistency check (CLAUDE.md, seven checks; flash)
1. **Cross-check against committed measurements.** The four reused condition-1 cells are the committed cells (not re-measured). Prior committed value for the same arm: the n20 seed-4 teaser COVEX gain was +67 (`n20_teaser_s4.md`, floor 272); this screen's full-memory n20 repeat of the same arm scored +60 (ratio 0.90, agree; the difference of 7 is inside the 2 to 13 point A/A range seen here). No committed value exists for the other arms at these fleet sizes and memory settings; **not cross-checked**.
2. **Physical plausibility.** The screen measures scores, not latencies; no throughput or latency figure was derived, so no comparison with `results/cost/cost_matrix.csv` was made. Lateness (a harness quantity): p99 0.158 to 0.203 ms, max 106.8 ms in all 44 cells, under the 50 ms p99 bar. Request counts range from 3,272 (floor n32) to 11,953 (cand n32 full); not a matched denominator across arms.
3. **Distribution sanity.** (i) **Noplan and p0b score identically in condition 5** (recall 91/159, assistance 246/475, pooled 337, alert attainment 0.521 for both) and have the same pooled score (318) in condition 6; two different arms with identical counts to the unit is a constant where a spread is expected. **A decision-log diff for that pair at n20 was NOT run** (the dry Step 2b diff was done at n32 only and differed by 11,982 decisions); until it is, the p0b step at n20 is unread. (ii) the n20 and n24 full-memory tables hold seven or eight arms inside a 6 to 11 point band; (iii) the half-memory abandoned counts vary (2 to 42) with no relation to the arm that the data support.
4. **Definition audit.** Definitions are stated above (half memory, full memory, arm names, gain, pooled, alert attainment). 'win-10' and 'sum-200' are not used. The name 'half memory' covers the engine override plus a 13.5 GiB host tier; the double `--max-model-len` is unverified.
5. **Claim linkage.** The screen measures which ladder step moves the gain over device-only in six conditions. It bears on the question 'what do COVEX's mechanisms add over a basic scheduler' and on no paper claim directly; I did not re-read `research/CLAIMS.md` for this report (UNVERIFIED mapping). Nothing in it is a KV transfer between tiers (FORMULATION.md §Scoping is not touched).
6. **Proxy validity.** 'Gain' sums recall and assistance correct-by-deadline; the assistance part (SS) depends on timing that the H100 flagged as unusable under the known `mm_gate` FAIL. The same scorer and caveat apply to every D356 table; the assistance counts move little across arms (e.g. 397 to 416 of 712 in condition 1), so the gain differences come mostly from the recall part, but **the assistance column is not validated as a timing measure; the gains are reported as before and marked unvalidated on that column**. Alert attainment is the dashcam on-time share.
7. **Validate the control.** The floor arm is the positive control: it scores lowest in both conditions where it ran (+39 and +30 against +62 to +101) and issues no warm, touch or materialize actions (Step 2b), as designed. The A/A repeat is the noise control (2, 13, 5, 5 points). The control arm's committed value was not available for an independent cross-check (check 1).

## Mechanism verification: status of Steps 0 to 5
Step 0, 1, 2, 3, 5 were recorded before the sweep (mechanism report). Step 2 read sites: planner `arms_v6state.py:765` and `coordinator.py:1260`; B `hybrid/hybrid_arm.py:426-427`; 0b `coordinator.py:1727, 1749, 1839`; tl `coordinator.py:1623-1632`; qp `fleet/links.py:158`; P has no read site of its own (`coordinator.py:2112`). Step 2b (decision diffs, dry, n32): differing decisions 33,026 (floor vs noplan), 4,429 (noplan vs fair-final), 11,982 (fair-final vs p0b), 13,139 (p0b vs cand-tl, B), 0 and not testable dry for qp and tl. Step 4: the ladder arms are the controls; the first cells of condition 1 showed the planner-less arms collapsing toward the floor (floor +39 against noplan +77). The read sites were NOT re-read by flash during this report (UNVERIFIED beyond the mechanism report).

## Open items
- Seeds 5 and 7: not queued (owner's decision).
- Decision-log diff of noplan vs p0b at n20 (identical scores).
- Server startup log line for `max_model_len` of one half-memory cell (which of the two values is honoured).
- Per-cell firing counter for qp (none read).
- The 25 HTTP 400 rows of the n20 seed-7 teaser were read earlier (robo004, 378 to 563 image parts), not part of this screen.
- Scratch scoring tables: `scratchpad/blockscore/out/abl_c1.md` to `abl_c6.md` (copied below).
