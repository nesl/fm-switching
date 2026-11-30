# Leave-one-out ablation at n32 (D356 addendum): design, status and what is NOT separable

STATUS: seed 4 complete (5 cells scored with figdata.cell_core); seeds 5 and 7 pending. Results are added per seed.

## Question and hypotheses (as pre-registered by the user; conditions and metric are not changed after results)
H1: removing load-aware admission (B) or work booking (0b) at n32 moves COVEX substantially toward the baselines' collapse. H2: removing the residency belief (P) or the planner costs less at n32 than H1's components and more under memory pressure. Null: every single removal stays within the same-config noise band of full COVEX (the A/A repeat).

## What can be tested (Step 0, `research/d356_reports/loo_step0/`, 9bca5bde)
| removal | arm / tag | status |
|---|---|---|
| (e) -qp (question-first uplink) | `covex-v6-fair-final-cand-tl`, tag without `_qp` (`_loo-nq`) | clean, no new code |
| (d) -admission (load-aware admission B) | `covex-v6-fair-final-loo-noadm` + `_qp` | arm only, no harness change |
| (a) planner AND tl off | `covex-v6-fair-final-loo-noplantl` + `_qp` | arm only; labelled 'planner and tl off' because tl is reachable only from a planner touch (coordinator.py:1623, `_submit_touch`) and KEEP_GPU_WARM has one producer, the planner: the planner cannot be removed without tl |
| (b) -belief, (c) -booking | NOT RUN | not separable: admission requires belief and booking (see below) |
| (f) -shares | NOT AVAILABLE | typed shares are off by construction in cand-tl and rung 3 (`arms_final_ladder.py` docstring: 'No share admission ... ABSENT BY CONSTRUCTION'); the switch exists (`share_admission.py:275`, `coordinator.py:383`) but `arm_enables` is False |
| A/A | full `covex-v6-fair-final-cand-tl` `_qp` repeat, tag `_qp_aa` | noise band |

## (b) belief and (c) booking: NOT SEPARABLE (dependency evidence from Step 0)
- `coordinator.py:399-400` refuses load-aware admission B without the residency belief P and work booking 0b; `arms_final_ladder.py:606` refuses B without P + 0b.
- `coordinator.py:417-420` refuses 0b without P; `coordinator.py:491-495` refuses tl without P, resync and host engine.
- So removing P also removes resync, wire-token, host-engine, 0b and tl (7 flags), and B survives only on its own tier-belief fallback (la_rule_cold 753 + la_rule_warm 272 in the dry run); removing 0b alone changes B's INPUT (its queue term reads `in_flight_work.uncached_tokens`, which 0b books), so B stays on but prices a smaller queue. Neither is a single-component removal; a harness-core change (`la_standalone`) would be needed and was NOT approved.

## Existing ablation arms are not leave-one-out
The D354 ladder is cumulative: `noplan` is rung 3 with the planner off and has none of P, 0b, B, tl, qp; rung 3 `covex-v6-fair-final` has none of P, 0b, B, tl, qp and no planner removal; `p0b` is rung 3 + P + 0b (no B, tl, qp). Leave-one-out removes one component from the full policy.

## Matrix (per seed 4, 5, 7; n32 `_L3_epg_rq30`, 1,200 s, format B, FAIR v2, text log on, fix ON, `_d356` tag)
(e), (d), (a), A/A = 4 cells per seed; the full cand-tl n32 cell is the B3 cell of the seed. To be filled: arm x seed table (gain over the n32 device floor, dashcam, first-token p90 at minute 12, admit / defer / reject counts) and the mean difference vs full COVEX with a 95% CI over seeds (Student t, df 2 for three seeds; the A/A spread defines the per-seed noise band).

## Sanity checks required per live cell
(a): planner state_decisions 0, KEEP_GPU_WARM 0, planner deviations 0; (d): la_arrival_evals 0; (e): the harness argv carries no `--uplink-question-priority` and the uplink question wait follows the without-qp pattern (dry: median 0.0 to 0.014 s); plus the tl / resync / touch-guard counters for cand-tl and the A/A cell (not exercised in dry: touch_refused_no_confirmed_prefix, touch_guard_p_*, pb_resyncs).

## RESULTS, seed 4 (n32 `_L3_epg_rq30`; 954 units = 242 robot + 712 SS; device-only floor 441; figdata.cell_core; all cells valid; same code, same queue (A, GPU 2), run 21:44 to 00:16 host time on 2026-11-29 / 30, concurrently with queue B)
| cell | removed | robot | SS | pooled | gain over device | dashcam | n_err |
|---|---|---|---|---|---|---|---|
| full cand-tl `_qp` (the B3 cell) | none | 121/242 | 411/712 | 532 | +91 | 0.212 | 2 |
| cand-tl `_qp` A/A repeat | none | 120/242 | 414/712 | 534 | +93 | 0.234 | 1 |
| -qp (`_loo-nq`) | question-first uplink | 127/242 | 409/712 | 536 | +95 | 0.211 | 0 |
| -admission (`loo-noadm`) | load-aware admission B | 126/242 | 416/712 | 542 | +101 | 0.201 | 2 |
| -planner and tl (`loo-noplantl`) | planner AND tl | 132/242 | 419/712 | 551 | +110 | 0.221 | 0 |

A/A noise band at seed 4: the two full-cand-tl cells differ by 2 pooled points (532 vs 534; robot 121 vs 120; SS 411 vs 414; dashcam 0.212 vs 0.234). Per the rule (an effect only if the gain falls outside the A/A spread for the seed): -qp (+4 over the B3 cell, +2 over the A/A cell) is INSIDE the noise band; -admission (+10 and +8) and -planner and tl (+19 and +17) are OUTSIDE it, and in the SAME direction: removing them RAISED the pooled score. Dashcam is flat across all five cells (0.20 to 0.23): no removal changes it.

Sanity checks (H100 counters; every removed component inactive in its live cell): -admission la_arrival_evals = 0; -planner and tl state_decisions 0, state_deviations 0, state_touch_emitted 0, submitted_touch 0, KEEP_GPU_WARM and touch_* absent; -qp: the harness argv carries no `--uplink-question-priority` flag. First live values of the tl / engine_resync / touch-guard counters at n32: -qp cell touch_issued 4,455 (gpu 4,453, host 2), touch_guard_p_consulted 30 / allowed 30, pb_resyncs 10,118; A/A cell touch_issued 3,158, pb_resyncs 9,350, no touch refusals; -admission cell touch_issued 4,530, pb_resyncs 9,873; -planner and tl: pb_resyncs 5,852, la_arrival_evals 987.

Hypotheses (as pre-registered; all outcomes reportable): H1 (removing load-aware admission or work booking moves COVEX substantially toward collapse at n32): NOT SUPPORTED for admission at seed 4: removing admission raised the pooled score (+101 vs +91 and +93), the cell did not queue (first-token medians 398 to 500 ms) and did not move toward the baselines (+0 to +7). Work booking was not tested (not separable). H2 (removing the belief or the planner costs less at n32 than H1's components, more under memory pressure): the planner-and-tl removal cost nothing at n32 on seed 4 (it raised pooled by about 18); the belief was not tested (not separable); the memory-pressure half is not tested here (n32 1x only). Null (every single removal stays within the A/A band): REJECTED for two of three removals at seed 4 (admission and planner-and-tl), in the direction of improvement, not degradation. ONE SEED: nothing here is a settled finding until seeds 5 and 7 are in; the per-seed mean difference with a 95% CI over seeds (Student t, df 2) and the first-token p90 and admit/defer/reject columns (flash agent running) follow.

### Seed 4 n32: first-token latency and admission counts per cell (flash agent; `research/d356_reports/loo_n32_seed4_metrics.md`, `loo_n32_seed4_ttft_by_minute.csv`)
TTFT = (t_first_token - t_submit) in ms from request.jsonl.gz; minute = floor(t_submit / 60); linear-interpolation quantiles over answered rows. Recall admit = `counts.recall_CLOUD` (decision kind `release_recall`); defer = `counts.recall_DEFER` (kind `defer`, 0.5 s); reject = `counts.recall_REJECT` (kind `decline`); the monitor stream has no defer or reject kind: 'sent' = `release_monitor`, 'infeasible-skipped' = `release_infeasible`.
| cell | TTFT p50 / p90 ms at minute 3 | minute 6 | minute 12 (p90 headline) | recall admit / defer / reject | monitor sent / infeasible-skipped |
|---|---|---|---|---|---|
| full cand-tl (B3 cell) | 468 / 1,102 | 417 / 789 | 567 / 1,028 | 832 / 40 / 121 | 6,123 / 6,442 |
| A/A repeat | 446 / 1,082 | 438 / 811 | 508 / 960 | 857 / 24 / 97 | 6,644 / 5,615 |
| -qp | 525 / 1,126 | 460 / 830 | 510 / 1,005 | 836 / 40 / 118 | 6,100 / 5,932 |
| -admission | 493 / 910 | 500 / 1,163 | 398 / 804 | 897 / 4 / 57 | 5,739 / 6,994 |
| -planner and tl | 454 / 1,103 | 391 / 710 | 498 / 1,030 | 838 / 33 / 116 | 6,220 / 6,420 |
At minute 12 all five cells have 0 unanswered requests (the p90 column is clean); unanswered rows occur only at the ends of runs (minutes 13 to 19; minute 19 is end-of-run censoring, biased low). The A/A pair differs by 68 ms at the minute-12 p90 (960 vs 1,028), by 7% in monitor-sent, and moves recall defer 40 to 24 and reject 121 to 97: the run-to-run noise floor for these columns. -qp (1,005) and -planner and tl (1,030) are inside it; -admission (804) is 224 ms below the B3 cell, outside it, with far fewer recall defers and rejects (4 and 57 vs 24 to 40 and 97 to 121) and more recalls admitted to the cloud (897 vs 832 to 857). Reading (single cells; mechanism not tested): with admission off, recalls that admission would have deferred or rejected were sent to the cloud, and the server did not queue (first-token p90 at minute 12 did not rise), which fits the pooled gain (+101 vs +91 and +93); this says that at n32 on seed 4 the admission rule is conservative; it does not say it is useless in other conditions. n_requests in the CSV includes touch/state rows; -planner and tl has none (about 7.3k rows vs about 11.5k elsewhere): not missing data.
