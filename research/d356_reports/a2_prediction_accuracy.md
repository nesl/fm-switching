# A2 (reviewer Q3): how accurate are COVEX's predictions

Register: observed counts over a full table of six committed cells. No sweep, no GPU, no new run. No E-id was assigned to this review item and nothing in the repository was modified (EXPERIMENTS.md, INDEX.md and STATUS.md are not updated).

## Headline

- The first-token prediction of admitted **recall and assistance** queries is logged and joins exactly. Recall is optimistic (measured slower than predicted in 81 percent at n32, 85 percent at n16). Assistance is centred near zero.
- **STOP (alerts, error distribution):** the predicted first-token time of an admitted alert is not logged. Only the deadline outcome of admitted alerts is reported.
- Residency belief at dispatch for **recall** differs from the engine's cached fraction by a median of 0.006. Assistance is zero on both sides by construction. Alert belief is not logged (STOP).
- **STOP (before vs after the telemetry correction):** no logged value is an uncorrected belief. No before/after number is reported.

## What was run

Committed state: origin/main b6a955f3f1c38cb4cfc6044faf4cbb3a664a0e29. Cells extracted with `git archive origin/main`. Scorer figdata.cell_core from origin/main, driven through functions of block_score.py taken from local HEAD e190cc52 (it is not on origin/main). `block_score.main` was not called, so no fetch ran. A `not a git repository` message from figdata's provenance sha lookup in the mirror is harmless to scores.

Commands, from the a2 folder: `python3 -I a2.py`, `python3 -I strata.py`, `python3 -I alerts.py`, `python3 -I fig.py`.

| fleet | seed | cell | run commit | valid (err, run_valid, digests_equal) | n_errors | pooled | device floor | gain |
|---|---|---|---|---|---|---|---|---|
| n32 | 4 | covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | 9f288366 | None, True, True | 2 | 532 | 441 | +91 |
| n32 | 5 | covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | 008d5476 | None, True, True | 0 | 517 | 424 | +93 |
| n32 | 7 | covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | 3b2bded5 | None, True, True | 1 | 492 | 423 | +69 |
| n16 | 4 | covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix | acd297cc | None, True, True | 0 | 295 | 241 | +54 |
| n16 | 5 | covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | 625be4fb | None, True, True | 0 | 263 | 230 | +33 |
| n16 | 7 | covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | 0d0c9d4f | None, True, True | 2 | 267 | 224 | +43 |

The `_qp_aa` repeat cells were not used. The seed-4 n16 cell is `_qp_actionfix`, as in AppC1_half_memory.rows.json.

## Logged fields (inventory)

| quantity | where | status |
|---|---|---|
| predicted.ttft_s, predicted.completion_s | decision.jsonl.gz | null on every row of all six cells. Not usable |
| Eq. (2) estimate at admission, recall and assistance | la_decisions.jsonl.gz `est_loadaware_s`, with `uncached_u`, `queued_ahead`, `slack_s`, `decision`, `eval_seq`, `query_id` | logged, one row per arrival evaluation |
| Eq. (2) estimate, alerts | coordinator_result.json `release_infeasible_events[].est_first_token_s` | **refused alerts only**. Admitted alerts: not logged |
| booked uncached tokens u at submit | booking.jsonl.gz `booked_uncached`, `est_tokens`, `request_id` | logged for every request. The queue term U at submit is not in this file |
| measured first token, engine cached tokens | request.jsonl.gz `t_submit`, `t_first_token`, `prompt_tokens`, `cached_tokens`, `cached_fraction`, `opportunity_id`, `request_id` | logged |
| residency belief at dispatch (layer P, the shadow of the engine cache) | recall: la_decisions `p_cached_tokens` (arrival) and booking `est_tokens - booked_uncached` (dispatch) | logged for recall only. `_pb_log` (coordinator.py:2130) holds it for session-keyed sends but is never written to disk |
| D150 tier belief | residency.jsonl `believed_dist`, `telemetry_cached_tokens` | categorical tier, written at build completion and session end. It is not the fraction b_i and carries no before value |
| telemetry correction | coordinator_result.json counts `belief_corrections*`, arm_stats `pb_resyncs`, `pb_resync_changed` | aggregate counts only |

## Joins

- Admission to request: `la_decisions.query_id == request.opportunity_id`, request kind `recall` taken from booking.jsonl.gz by `request_id`, using the highest `eval_seq` row with `t <= t_submit`. Every recall and assistance request in the six cells found such a row and its decision is CLOUD (0 unmatched).
- Request to engine report: same request.jsonl.gz row (`t_first_token`, `cached_tokens`). Belief to request: booking.jsonl.gz by `request_id`.
- Type: device id prefix (robo recall, asst assistance, dash alert).

## Definitions

- Predicted: `est_loadaware_s` = d162_price.first_token_s(u, U) = 0.06780 + 0.00018243 u + 0.00015358 U seconds (Eq. 2 without the residual). The admission comparator is this point estimate against `slack_s`.
- Measured: `t_first_token - t_submit`. Median gap from the admission evaluation to submit is 21 to 41 ms in the pooled groups. The error measured from the evaluation instant is given as a sensitivity row.
- Error: measured minus predicted. Under-prediction means measured is larger. Absolute error percentiles use numpy linear interpolation.
- Met deadline: `t_first_token <= deadline` (absolute). A request with no first token counts as a miss and is excluded from error percentiles.
- Predicted to meet: true for every admitted request (0 exceptions for recall and assistance, by the release re-check code path for alerts).
- b (belief) = (est_tokens - booked_uncached) / est_tokens. f (engine) = cached_tokens / prompt_tokens. Denominators differ: prompt_tokens exceeds est_tokens by a median of 87 tokens on recall (5th to 95th percentile 50 to 189).

## (a) Predicted vs measured first-token time, admitted recall and assistance

| fleet | type | seed | admitted | abs err median s | p90 | p99 | max | signed median s | under | over | predicted median s | measured median s | met / predicted-met | fraction |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| n32 | recall | 4 | 183 | 0.311 | 1.016 | 3.373 | 3.75 | +0.206 | 145 | 38 | 0.871 | 1.086 | 165/183 | 0.902 |
| n32 | recall | 5 | 149 | 0.282 | 0.808 | 1.802 | 2.60 | +0.237 | 123 | 26 | 0.725 | 0.932 | 141/149 | 0.946 |
| n32 | recall | 7 | 154 | 0.222 | 0.866 | 4.534 | 5.74 | +0.206 | 127 | 27 | 0.787 | 0.998 | 139/154 | 0.903 |
| n32 | recall | pooled | 486 | 0.266 | 0.945 | 3.370 | 5.74 | +0.209 | 395 | 91 | 0.789 | 1.005 | 445/486 | 0.916 |
| n32 | assistance | 4 | 649 | 0.111 | 0.529 | 1.295 | 2.53 | +0.000 | 325 | 324 | 0.595 | 0.598 | 633/649 | 0.975 |
| n32 | assistance | 5 | 697 | 0.125 | 0.389 | 1.206 | 1.68 | +0.007 | 361 | 335 | 0.624 | 0.629 | 684/697 | 0.981 |
| n32 | assistance | 7 | 661 | 0.106 | 0.422 | 1.527 | 5.78 | +0.008 | 346 | 315 | 0.533 | 0.550 | 644/661 | 0.974 |
| n32 | assistance | pooled | 2007 | 0.115 | 0.441 | 1.341 | 5.78 | +0.006 | 1032 | 974 | 0.588 | 0.599 | 1961/2007 | 0.977 |
| n32 | both | 4 | 832 | 0.137 | 0.666 | 1.739 | 3.75 | +0.026 | 470 | 362 | 0.642 | 0.654 | 798/832 | 0.959 |
| n32 | both | 5 | 846 | 0.141 | 0.468 | 1.415 | 2.60 | +0.027 | 484 | 361 | 0.636 | 0.690 | 825/846 | 0.975 |
| n32 | both | 7 | 815 | 0.122 | 0.526 | 2.501 | 5.78 | +0.029 | 473 | 342 | 0.565 | 0.606 | 783/815 | 0.961 |
| n32 | both | pooled | 2493 | 0.134 | 0.551 | 1.732 | 5.78 | +0.029 | 1427 | 1065 | 0.613 | 0.639 | 2406/2493 | 0.965 |
| n16 | recall | 4 | 128 | 0.242 | 0.606 | 1.723 | 1.76 | +0.224 | 116 | 12 | 0.592 | 0.840 | 124/128 | 0.969 |
| n16 | recall | 5 | 127 | 0.191 | 0.544 | 1.082 | 1.23 | +0.167 | 98 | 28 | 0.586 | 0.783 | 124/127 | 0.976 |
| n16 | recall | 7 | 85 | 0.209 | 0.440 | 1.032 | 1.06 | +0.209 | 75 | 10 | 0.527 | 0.736 | 83/85 | 0.976 |
| n16 | recall | pooled | 340 | 0.216 | 0.552 | 1.572 | 1.76 | +0.205 | 289 | 50 | 0.581 | 0.790 | 331/340 | 0.974 |
| n16 | assistance | 4 | 352 | 0.086 | 0.299 | 0.744 | 1.55 | +0.020 | 197 | 155 | 0.454 | 0.492 | 351/352 | 0.997 |
| n16 | assistance | 5 | 352 | 0.090 | 0.305 | 0.662 | 1.72 | +0.004 | 179 | 173 | 0.446 | 0.468 | 349/352 | 0.991 |
| n16 | assistance | 7 | 357 | 0.083 | 0.243 | 0.500 | 0.68 | +0.014 | 202 | 155 | 0.464 | 0.479 | 357/357 | 1.000 |
| n16 | assistance | pooled | 1061 | 0.086 | 0.274 | 0.670 | 1.72 | +0.013 | 578 | 483 | 0.455 | 0.482 | 1057/1061 | 0.996 |
| n16 | both | 4 | 480 | 0.113 | 0.396 | 1.416 | 1.76 | +0.060 | 313 | 167 | 0.490 | 0.570 | 475/480 | 0.990 |
| n16 | both | 5 | 479 | 0.111 | 0.383 | 0.846 | 1.72 | +0.037 | 277 | 201 | 0.478 | 0.536 | 473/479 | 0.987 |
| n16 | both | 7 | 442 | 0.091 | 0.302 | 0.660 | 1.06 | +0.038 | 277 | 165 | 0.481 | 0.513 | 440/442 | 0.995 |
| n16 | both | pooled | 1401 | 0.105 | 0.352 | 0.862 | 1.76 | +0.044 | 867 | 533 | 0.485 | 0.539 | 1388/1401 | 0.991 |

Sensitivity, error measured from the evaluation instant (median / p90 / p99 s), pooled seeds:

- n32 recall: 0.293 / 1.002 / 3.401
- n32 assistance: 0.122 / 0.462 / 1.358
- n16 recall: 0.248 / 0.585 / 1.604
- n16 assistance: 0.093 / 0.301 / 0.696

Mean absolute error and share within a band, pooled seeds:

- n32 recall: mean abs 0.439 s, mean signed +0.327 s, within 0.1 s 0.208, within 0.5 s 0.720
- n32 assistance: mean abs 0.202 s, mean signed +0.018 s, within 0.1 s 0.447, within 0.5 s 0.916
- n16 recall: mean abs 0.272 s, mean signed +0.236 s, within 0.1 s 0.227, within 0.5 s 0.879
- n16 assistance: mean abs 0.126 s, mean signed +0.024 s, within 0.1 s 0.564, within 0.5 s 0.977

Misses among admitted (pooled): n32 recall 41 (median 0.47 s past the deadline), n32 assistance 46 (0.48 s, one with no first token), n16 recall 9 (1.10 s, one with no first token), n16 assistance 4 (0.18 s).
The scorer's `cloud_payload.on_time` agrees with the first-token test on every recall and assistance request that has both (3,792 true and 98 false; 4 rows have no on_time value).

### Alerts (deadline outcome only, error distribution is a STOP)

Every admitted alert passed the wire-time re-check (coordinator.py:1457 onward returns before submit when infeasible), so all were predicted to meet. This rests on code reading plus the non-zero alert refusal count in each cell. The deadline is `t_opportunity + deadline_s` from outcomes.jsonl.gz, which matches the logged `deadline_abs` on all refused events of every cell.

| fleet | seed | admitted | first token by deadline | fraction | no first token | measured median s | refused |
|---|---|---|---|---|---|---|---|
| n32 | 4 | 6123 | 5519 | 0.901 | 4 | 0.421 | 6442 |
| n32 | 5 | 7001 | 6324 | 0.903 | 2 | 0.409 | 4863 |
| n32 | 7 | 6790 | 6246 | 0.920 | 4 | 0.397 | 5459 |
| n32 | pooled | 19914 | 18089 | 0.908 | 10 | | |
| n16 | 4 | 9228 | 8819 | 0.956 | 2 | 0.363 | 1812 |
| n16 | 5 | 9200 | 8861 | 0.963 | 0 | 0.345 | 1758 |
| n16 | 7 | 9418 | 9128 | 0.969 | 4 | 0.338 | 1552 |
| n16 | pooled | 27846 | 26808 | 0.963 | 6 | | |

n16 seed 7: the scorer's on_time counts 9,130 against 9,128 by the first-token test.

## (b) Residency belief at dispatch vs engine cached fraction

| fleet | type | seed | n | abs err median | p90 | p99 | mean signed (b - f) | b above f by > 0.01 | below by > 0.01 | token err median | token err p90 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| n32 | recall | 4 | 183 | 0.0063 | 0.0174 | 0.1164 | +0.0041 | 36 | 8 | 16 | 80 |
| n32 | recall | 5 | 149 | 0.0064 | 0.0143 | 0.3695 | +0.0078 | 31 | 1 | 16 | 32 |
| n32 | recall | 7 | 154 | 0.0057 | 0.0118 | 0.8601 | +0.0258 | 22 | 4 | 16 | 32 |
| n32 | recall | pooled | 486 | 0.0061 | 0.0147 | 0.4282 | +0.0121 | 89 | 13 | 16 | 32 |
| n16 | recall | 4 | 128 | 0.0054 | 0.0123 | 0.0205 | +0.0066 | 17 | 0 | 16 | 32 |
| n16 | recall | 5 | 126 | 0.0060 | 0.0126 | 0.0691 | +0.0048 | 18 | 3 | 16 | 32 |
| n16 | recall | 7 | 85 | 0.0055 | 0.0100 | 0.0185 | +0.0065 | 9 | 0 | 16 | 32 |
| n16 | recall | pooled | 339 | 0.0057 | 0.0115 | 0.0394 | +0.0059 | 44 | 3 | 16 | 32 |

- Assistance (2,004 at n32, 1,060 at n16 with a usage block): belief 0 and engine cached tokens 0 on every request. This is a property of single-shot requests and is not evidence of accuracy.
- Token error is |believed cached tokens - engine cached tokens| and does not depend on the denominator. The engine counts in 16-token blocks, and the median error is one block. Above 256 tokens: 30 of 486 at n32, 6 of 339 at n16.
- Stratum where the engine served less than half from cache: n32 84 of 486, median 0.004, p90 0.098, max 0.96. n16 43 of 339, median 0.004, p90 0.008, max 0.045. Of these cold cases the belief was also below 0.5 in 80 of 84 (n32) and 43 of 43 (n16). The belief was below 0.5 while the engine was not in 1 case at each size.
- Mean belief vs mean engine fraction, pooled: n32 0.827 vs 0.815, n16 0.861 vs 0.855.
- The dispatch belief already contains the corrections from all earlier completions. These numbers describe the corrected belief only.

### Before vs after the telemetry correction: STOP

No logged value is the belief without the correction. residency.jsonl holds the D150 categorical tier at other instants, and the arrival-time `p_cached_tokens` against the dispatch value is not a before/after pair. No number is given.

## Logging-only changes an instrumented run (R3) would need (line numbers on origin/main b6a955f3, experiments/orchestration/live2/)

1. Alert prediction: coordinator.py:2024-2027, add to the booking row `queued_uncached_ahead=int(self._w.total())` (read before `self._w.on_submit` at line 2039) and `est_first_token_s=d162_price.first_token_s(self._uncached_last_charged, that W)`. This covers all kinds. The alternative is to keep the feasible `_rr` dict at coordinator.py:1458-1466 (alerts) in a sidecar.
2. Belief for alerts, pieces and touches: coordinator.py:2124 already computes `pf, ptok` for every send. Add `request_id`, `n`, `ptok` to a sidecar (or extend `_pb_log` at lines 2129-2133 to all keys, add `request_id`, and write it next to `write_booking_log` at line 2958).
3. Before vs after: add a second, observe-only PredictiveBelief next to the primary (constructed near coordinator.py:502), send it the same `observe_send` at line 2125, and at lines 2355-2360 call `observe_completion(request_id, None, t)` on it so it never resyncs. Log both `p_cached_fraction` values at line 2124. Whether the uncorrected copy may still receive `prompt_tokens` has to be ruled first, since that is also engine telemetry. For the D150 tier belief, log `_bu.before`, `_bu.after`, `ct`, `request_id` after coordinator.py:2373.
These lines add reads and a new sidecar only. A digest check against a committed cell should confirm that no decision moves (UNVERIFIED here).

## Results consistency check

1. Committed measurements:

| quantity | this run | prior | source | ratio | agree |
|---|---|---|---|---|---|
| gain n32 seeds 4,5,7 mean | 84.3 (91, 93, 69) | 84 | paper section 5 | 1.00 | agree |
| gain n16 seeds 4,5,7 | 54, 33, 43 | 54, 33, 43 | AppC1_half_memory.rows.json | 1.00 | agree |
| first-token mean abs error, recall | 0.44 s (n32), 0.27 s (n16) | 0.059 s warm | cost_model_gate_d162.json fit_check | 7.4, 4.6 | **disagree** |
| first-token mean abs error, assistance | 0.20 s (n32), 0.13 s (n16) | 0.059 s warm | same | 3.4, 2.1 | **disagree** |

The D162 figure is the error of the fit on its own seed-4 healthy-zone fit rows (n=30,506 warm) from earlier cells, so population and stack are not matched to these admitted deadline queries. This is a likely reason but it is **UNVERIFIED** and the recall bias is not explained. Signed error on recall correlates weakly with prompt length (r 0.19, 0.11), booked uncached tokens (0.26, 0.46) and queue (-0.14, -0.15). The paper should not quote the offline fit error as the online accuracy.

2. Plausibility: median (u + U) / measured first token is 4.0k to 5.3k tok/s, below the 5,600 tok/s cold prefill rate cited in d162_price.py. Up to 5.2 percent of requests (n32 assistance) exceed 11,200 tok/s. U books a queued request's whole uncached count until its first token, so part of it may already be done (interpretation, UNVERIFIED).
3. Distribution: per-seed rows above. Errors vary across requests and seeds. The belief error has a long tail (p99 0.43 at n32 recall pooled, 0.86 at seed 7) that the median hides, and the cold stratum is reported. Assistance (b) is a constant zero and is labelled as by construction.
4. Definitions: listed above. The paper's Eq. (2) deadline test has upload and decode terms. The code compares the first-token estimate with the remaining slack, and the measured test used here is the same comparison. The gate uses no residual quantile.
5. Claim linkage: a search of research/CLAIMS.md for predict, belief, admission and first token found no entry. The results bear on paper sections 3.3 (Eq. 2), 4.3 and 4.5. They support usable accuracy of the belief and of the assistance prediction, and qualify the recall prediction as optimistic.
6. Proxy validity: no proxy was built. The dispatch belief is the exact inversion of the booked value (recall booking = max(tokens - P cached, 1), never clipped here). It equals the directly logged arrival-time value on 824 of 825 recall requests. The one difference (6,032 vs 14,688 tokens) is a belief that changed between evaluation and dispatch.
7. Control: gains reproduce the committed values. The la_decisions row count equals arm_stats la_arrival_evals in all six cells, the summed estimate matches within 1 ms, every row matches the D162 formula within 0.5 us, and the formula reproduces every refused-alert estimate exactly. No null is claimed, so Rule 2 classification does not apply. The mechanism verification protocol was not run because no causal claim is tested.

## Caveats and items for the paper authors

- Admitted requests only. Nothing here measures whether refused or deferred requests would have missed.
- Recall and assistance have no separate wire-time re-check in these cells (`release_recheck_out_of_scope_*` equals their request counts). Their feasibility is the arrival gate, re-evaluated each epoch while pending. Section 4.5 says feasibility is checked again at release. For these two types that is the same gate and not a second test. 23 of 3,889 recall and assistance requests with a usage block were submitted more than 0.2 s after their last evaluation (cause UNVERIFIED).
- Paper section 4.3 says the correction works in both directions. In layer P, which prices recall admission and booking, `observe_completion` (predictive_belief.py) changes blocks on resync only when the engine reports fewer cached tokens than P predicted. Upward mismatches are counted in `pb_resyncs` and change nothing there (5 to 59 per cell). The belief can still rise through later sends and completions, and the separate D150 tier flag is corrected both ways. This is from code reading, UNVERIFIED by a trace, and worth a wording check.

## One traced request (n32 seed 4, r425, recall)

u = 1,447 booked (est 9,751, P cached 8,304), U = 1,056. Predicted 0.0678 + 0.000182431*1447 + 0.000153581*1056 = 0.494 s. Slack 2.937 s, decision CLOUD. Measured 0.887 s, first token at 67.029 against deadline 69.057, met. Belief 0.852, engine 8,272 / 9,962 = 0.830.

## Paper-ready summary

For admitted recall and assistance queries, the median absolute error of the first-token prediction is 0.13 s with 32 devices and 0.11 s with 16 devices, and 96.5% and 99.1% of them return the first token before the deadline. Recall predictions are optimistic, with a median absolute error of 0.27 s and 0.22 s and with 81% and 85% of requests slower than predicted, whereas assistance errors are centred near zero. At dispatch, the residency belief for recall evidence differs from the cached fraction that the engine later reports by a median of 0.006 and a 90th percentile of at most 0.015. Alert queries admitted as on time return the first token before the deadline in 90.8% of cases with 32 devices and 96.3% with 16 devices.

## Files

- Figure: A2_ttft_error_cdf.pdf, .pgf, .png, .rows.json (CDF of signed error, 9.5 pt Libertinus, no error bars; 28 points below -1 s and 20 above 2 s of 3,892 are outside the axis). Colour departs from the arm palette because the lines are query types of one arm (COVEX blue for recall, ink for assistance). The PGF was not test-compiled in the paper.
- Scripts: a2.py, strata.py, alerts.py, fig.py. Data: a2_results.json, a2_summary.json, a2_strata.json, a2_alerts.json.
