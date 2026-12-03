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


## R3 additions (E43): one instrumented cand-tl cell, alert prediction and alert belief

This section closes the A2 STOP on the alert predicted first-token time and the alert residency belief. The before-versus-after telemetry-correction STOP stays open (the tracker was dropped by the user and not built). **Register: observed counts over a full table of one cell (n32, seed 4, full memory, 40:40:20, 1,200 s, h100nvl GPU 3, engine model tag 32BI, engine prefix and multimodal caching on, so every time is a warm-engine time, not a cold prefill).** CPU-only analysis of committed files, read from origin/main 5ebd01204477f05c579f97e8c7aa4baa3fdb0863. Cell: `covex-v6-fair-final-cand-tl-predlog_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356`, run commit 5af72ce5.

### Headline

- **Admitted alerts (6,065 with a first token):** predicted against measured first-token time has a median absolute error of 0.071 s, 90th percentile 0.247 s, 99th 0.612 s, maximum 6.64 s. The median signed error is -0.007 s from wire time and +0.026 s from the decision instant. 62.0% are within 0.1 s and 98.4% within 0.5 s.
- **Alert deadline:** all 6,070 admitted were predicted to meet. 5,452 (89.8%) returned the first token by the deadline. The met fraction falls from 98.9% when the prediction used under half of the remaining time to 57.2% when it used 90% or more. The test carries no margin.
- **Alert residency belief:** median absolute difference from the engine's cached fraction 0.0067, 90th percentile 0.018, 99th 0.023, maximum 0.46. 7 of 6,065 differ by more than 256 tokens. **No alert decision reads this belief** (see below).
- **Recall and assistance** reproduce the A2 picture: recall optimistic (148 of 185 slower than predicted, median absolute error 0.246 s), assistance centred (median signed -0.007 s, median absolute 0.110 s).
- **Pre-registered score match is not met as written:** gain +96 against +91 and +93, difference 5 and 3, bound 2. The look at it (below) finds no sign of a logging effect, but one cell cannot show equivalence.
- **No completion time is predicted anywhere:** the logger records a first-token prediction only, and decision.jsonl `predicted.ttft_s` and `completion_s` are null on all 23,180 rows. No completion error is reported.

### Coverage

11,815 rows in pred_log.jsonl.gz, 11,815 unique request_id, matched one to one with request.jsonl.gz and booking.jsonl.gz. kind, device_id, session_id, opportunity_id, decision_id, t_submit, est_tokens and booked_uncached agree on every row. Every row has an estimate and all five belief fields. The logged deadline_abs equals t_opportunity + deadline_s from outcomes.jsonl.gz on all 6,908 rows that have one (maximum difference 2e-13 s).

| type (log kind) | rows | null fields and why | no first token (excluded from time error) | no engine usage block (excluded from belief) |
|---|---|---|---|---|
| alert (monitor) | 6,070 | session_id 6,070: alerts are not session sends | 5 (1 ReadError, 4 with no HTTP status) | 5 |
| recall (recall, robo) | 185 | none | 0 | 0 |
| assistance (recall, asst) | 653 | none | 0 | 1 (HTTP 200) |
| touch | 4,625 | opportunity_id and deadline_abs: background work | 0 | 0 |
| piece | 282 | opportunity_id and deadline_abs: background work | 0 | 0 |

Not in the log: refused requests. 6,604 alerts were refused at release (release_infeasible_events) and never sent, so they have a prediction and no outcome. The errors below are for admitted alerts only, a population truncated by the admission test itself.

### Does the logger record the value the coordinator used

Line numbers on origin/main 5ebd0120, experiments/orchestration/live2/. The log dict `_pred_rows` is read only by its writer (coordinator.py:897).

| quantity | value the decision reads | what the logger records | verdict |
|---|---|---|---|
| alert first-token estimate | release_recheck.py:231 (estimate) and :236 (`feasible`), called at coordinator.py:1474 with u from :1428; the decision read is `if not _rr["feasible"]` at coordinator.py:1484 | a recomputation at coordinator.py:2048-2054: same function, same u (copied at :1519), same `_w.total()` accessor before `on_submit`, same t | same inputs by code reading; not the same variable |
| recall and assistance first-token estimate | the arrival gate: hybrid_arm.py:553-554, called at :427, read at :439 and :441; logged in la_decisions.jsonl.gz | the release-time recomputation, with the coordinator's W instead of the gate's in-flight queue | **not the decision value.** Use la_decisions |
| touch and piece estimate | no deadline test reads it | analysis value | not a decision value |
| recall residency belief | coordinator.py:1859-1861 (booked u) and the gate roster at :1227 | a second `p_cached_fraction` at :2152, recorded at :2156-2160 | equal: logged p_cached_tokens equals est_tokens - booked u on 185 of 185 (assistance 653 of 653) and equals the gate row's p_cached_tokens on 185 of 185 |
| alert residency belief | none: alert u is `B.epg_prompt_tokens(n_new)`, the newly appended frames (coordinator.py:1428) | layer P pre-send shadow value | a diagnostic quantity; it does not enter the alert estimate |

Checks on the data:
- The D162 formula reproduces all 11,815 logged estimates exactly.
- Alerts: 0 of 6,070 admitted rows have estimate > deadline_abs - t_submit (smallest margin 0.35 ms, 71 within 10 ms). All 6,604 refused events have estimate > remaining (smallest excess 0.29 ms), match the formula exactly, and none was sent.
- The admitted alerts' re-check values are not saved, so equality cannot be compared row by row. The first-token drain runs from the backend I/O thread (procsplit.py:455-463), so a change of W between :1474 and :2048 is not excluded.
- W rebuilt from request.jsonl (booked u of earlier requests still before first token) equals the logged value on 10,191 of 11,815 rows at the decision instant and on 11,271 at wire time. The logged value is never below the wire-time rebuild. This is consistent with W being read between the two instants. It is a plausibility check, with failed requests dropped from the rebuild at once.
- Recall and assistance: u is identical to the gate's on 185 and 653 rows. The estimate is identical (to 2 us) on 105 and 244. Absolute difference median / p90 / max: recall 0.000 / 0.154 / 1.70 s, assistance 0.005 / 0.162 / 2.37 s. At release, 1 recall and 2 assistance rows had a logged estimate above the remaining time; these types have no release re-check in this arm.

### (a) Predicted against measured first-token time, per type

Predicted: logged est_first_token_s = 0.06780 + 0.00018243 u + 0.00015358 U. Measured: t_first_token - request t_submit (wire time), the A2 definition. Error: measured - predicted. Percentiles by numpy linear interpolation. The "slower" column counts measured above predicted.

| type | n | predicted median s | measured median s | abs err median | p90 | p99 | max | mean abs | signed median | signed mean | slower / faster | within 0.1 / 0.25 / 0.5 s | within factor 2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| alert | 6,065 | 0.445 | 0.420 | 0.071 | 0.247 | 0.612 | 6.64 | 0.119 | -0.007 | +0.013 | 2,876 / 3,189 | .620 / .903 / .984 | .956 |
| recall (release estimate) | 185 | 0.818 | 1.015 | 0.252 | 0.903 | 1.753 | 1.83 | 0.372 | +0.200 | +0.234 | 149 / 36 | .254 / .497 / .751 | .908 |
| assistance (release estimate) | 653 | 0.663 | 0.599 | 0.099 | 0.467 | 1.544 | 5.37 | 0.205 | -0.039 | -0.059 | 231 / 422 | .504 / .779 / .911 | .904 |
| touch | 4,625 | 0.629 | 0.538 | 0.153 | 0.851 | 2.176 | 6.43 | 0.319 | -0.043 | -0.086 | 1,821 / 2,804 | .382 / .650 / .822 | .856 |
| piece | 282 | 0.893 | 1.160 | 0.332 | 1.327 | 6.172 | 7.02 | 0.652 | +0.244 | +0.362 | 194 / 88 | .177 / .369 / .624 | .826 |

Signed error quantiles (s), percentiles 1 / 5 / 25 / 50 / 75 / 95 / 99: alert -0.378 / -0.235 / -0.076 / -0.007 / +0.065 / +0.264 / +0.591; recall -1.110 / -0.541 / +0.024 / +0.200 / +0.418 / +1.121 / +1.753; assistance -1.252 / -0.578 / -0.150 / -0.039 / +0.043 / +0.306 / +1.328; touch -1.894 / -1.069 / -0.207 / -0.043 / +0.089 / +0.604 / +1.652; piece -2.740 / -0.681 / -0.054 / +0.244 / +0.575 / +1.692 / +6.172.

Recall and assistance with the **decision value** (gate estimate, as A2):

| type | n | abs err median | p90 | p99 | max | mean abs | signed median | slower / faster | from the evaluation instant: median / p90 / p99 |
|---|---|---|---|---|---|---|---|---|---|
| recall | 185 | 0.246 | 0.898 | 1.772 | 2.41 | 0.376 | +0.198 | 148 / 37 | 0.285 / 0.948 / 1.824 |
| assistance | 653 | 0.110 | 0.468 | 1.546 | 5.37 | 0.212 | -0.007 | 302 / 351 | 0.117 / 0.468 / 1.552 |

Sensitivity, measured from the decision instant (pred_log t_submit, which the deadline test uses; wire delay median 39 ms, p99 157 ms, max 3.2 s), median / p90 / p99 abs error and signed median: alert 0.077 / 0.253 / 0.697, +0.026; recall 0.291 / 0.995 / 1.793, +0.238; assistance 0.097 / 0.449 / 1.531, -0.006; touch 0.149 / 0.839 / 2.162, +0.005; piece 0.365 / 1.824 / 6.246, +0.290.

By 300 s window, alert median abs error 0.064, 0.069, 0.075, 0.078 s; recall 0.174, 0.276, 0.344, 0.268 s (40 to 54 rows each); assistance 0.072, 0.103, 0.107, 0.111 s.

### Calibration of the first-token prediction

The prediction is a point value, so calibration is measured against predicted bins and against the deadline.

Alert, ten equal-count bins by predicted time (about 607 rows each):

| predicted median s | measured median s | predicted mean | measured mean | measured p90 | share slower |
|---|---|---|---|---|---|
| 0.195 | 0.182 | 0.172 | 0.196 | 0.266 | .702 |
| 0.254 | 0.242 | 0.249 | 0.264 | 0.357 | .468 |
| 0.312 | 0.301 | 0.311 | 0.345 | 0.482 | .465 |
| 0.364 | 0.352 | 0.364 | 0.382 | 0.540 | .453 |
| 0.416 | 0.401 | 0.418 | 0.427 | 0.600 | .415 |
| 0.474 | 0.478 | 0.475 | 0.505 | 0.691 | .495 |
| 0.533 | 0.517 | 0.536 | 0.550 | 0.723 | .454 |
| 0.604 | 0.591 | 0.605 | 0.616 | 0.803 | .454 |
| 0.689 | 0.681 | 0.693 | 0.690 | 0.906 | .452 |
| 0.812 | 0.740 | 0.818 | 0.794 | 1.023 | .384 |

The lowest bin is slower than predicted in 70% of rows. Least-squares fit measured = a + b predicted (b, a): alert 0.93, 0.046; recall 1.09, 0.146; assistance 0.63, 0.211; touch 0.80, 0.092; piece 1.05, 0.291. Rank correlation: alert .79, recall .80, assistance .68, touch .77, piece .69.

Recall, five bins (37 rows each), predicted median to measured median (share slower): 0.29 to 0.40 (.84), 0.60 to 0.83 (.86), 0.82 to 1.01 (.78), 1.12 to 1.46 (.89), 1.89 to 2.02 (.65). Assistance (about 131 each): 0.37 to 0.33 (.34), 0.54 to 0.52 (.44), 0.66 to 0.62 (.41), 0.83 to 0.74 (.33), 1.14 to 0.89 (.25).

Deadline calibration, met / n by (logged estimate / time remaining at the decision instant):

| ratio | alert | recall | assistance |
|---|---|---|---|
| under 0.25 | 590/593 (99.5%) | 77/77 | 140/140 |
| 0.25 to 0.5 | 1,952/1,978 (98.7%) | 70/70 | 399/401 |
| 0.5 to 0.75 | 1,922/2,065 (93.1%) | 22/26 | 74/81 |
| 0.75 to 0.9 | 667/873 (76.4%) | 5/9 | 14/16 |
| 0.9 to 1.0 | 321/561 (57.2%) | 0/2 | 11/13 |
| above 1.0 | none (refused) | 0/1 | 2/2 |

Deadline totals: alert 5,452 of 6,070 met (89.8%), 5 with no first token, median miss 0.105 s past the deadline; recall 174 of 185 (94.1%), median miss 0.40 s; assistance 640 of 653 (98.0%), median miss 0.56 s. The scorer's on_time agrees with the first-token test on every recall and assistance row, and differs on 1 alert (5,453 against 5,452).

### (b) Residency belief against engine cached fraction, per type

b = logged p_cached_tokens / p_prompt_tokens. f = engine cached_tokens / prompt_tokens. Engine prompt minus belief prompt, median tokens: alert 0, recall +87, assistance +3, touch -360, piece -20, so only the alert comparison shares a denominator exactly. Token error is |believed cached - engine cached|.

| type | n | abs err median | p90 | p99 | max | mean signed (b - f) | b above f by > 0.01 / below | within 0.01 / 0.05 | token err median | p90 | p99 | rows > 256 tokens | mean b / mean f |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| alert | 6,065 | 0.0067 | 0.0185 | 0.0230 | 0.463 | +0.0081 | 2,150 / 4 | .645 / .999 | 32 | 32 | 32 | 7 | .780 / .772 |
| recall | 185 | 0.0062 | 0.0188 | 0.303 | 0.429 | +0.0050 | 35 / 10 | .757 / .941 | 16 | 128 | 5,016 | 18 | .829 / .824 |
| assistance | 652 | 0.0000 | 0.0000 | 0.0000 | 0.225 | -0.0003 | 0 / 1 | .998 / .998 | 0 | 0 | 0 | 0 | .000 / .000 |
| touch | 4,625 | 0.0006 | 0.0008 | 0.035 | 0.129 | -0.0011 | 0 / 88 | .981 / .998 | 352 | 400 | 432 | 4,547 | .998 / .999 |
| piece | 282 | 0.0014 | 0.102 | 0.728 | 0.947 | +0.0084 | 27 / 20 | .833 / .883 | 0 | 1,102 | 12,092 | 43 | .403 / .394 |

- Assistance is zero on both sides on all but one row by construction of single-shot requests. It is not evidence of accuracy.
- The touch token error mostly follows the 360-token prompt definition gap and should not be read as a cache error.
- Alert strata: engine f < 0.5 (722 rows) median 0.000, p90 0.007, max 0.46, and 25 of them were believed at or above 0.5. f >= 0.5 (5,343) median 0.0072, p90 0.018, max 0.074. b < 0.9 (3,497) median 0.012, p90 0.018; b >= 0.9 (2,568) median 0.0055, maximum 0.0078. Believed zero on 638, engine zero on 637.
- Recall strata: b < 0.9 (71) median 0.0065, p90 0.092; b >= 0.9 (114) median 0.0060, p90 0.011, maximum 0.019. 7 of 185 rows differ by more than 0.1.
- Piece belief is the weakest: 11 of 153 engine-cold rows were believed at or above 0.5, and 7 of 129 the reverse.

Alert belief calibration (bin of b: n, mean b, mean f): 0: 638, .000, .001; (0, .25): 8, .199, .203; .25 to .5: 51, .385, .376; .5 to .75: 230, .633, .622; .75 to .85: 1,134, .800, .783; .85 to .9: 1,436, .879, .869; .9 to .95: 2,174, .929, .923; .95 and above: 394, .951, .947. The belief sits 0.005 to 0.017 above the engine in the bins from 0.25 up. Recall bins are similar with fewer rows, except 0.5 to 0.75 (7 rows, .633 against .686); 0.95 and above: 78, .980, .974.

Booked uncached u against engine uncached (prompt - cached), medians in tokens: alert 380 against 374 (p90 abs difference 14; cell sums 3,418,748 against 3,437,788), so the alert time error does not come from u. Recall 915 against 1,024 (median difference +103, which the model prices at about 0.019 s, small beside the +0.20 s bias). Assistance 1,166 against 1,169. Touch 15 against 3 (sums 69,375 against 26,807). Piece 1,034 against 1,006 (p90 abs difference 1,079). For alerts the layer P belief would have given u = 346 at the median, 32 below the engine.

### Mechanism verification (logging run, no causal claim)

Steps 0, 2 (dry), 2b (dry), 3 (dry) and 4 were drafted in r3_prep.md before the run. The live record:

| step | outcome |
|---|---|
| 0 invalidators | Sidecar written and committed (ca8c5097): yes. Switch changes a decision: dry digests identical (below). Tree differs from the reference: yes, 9f288366 to 5af72ce5 adds the logger blocks, new arm files and a copy-retry in share_admission.WTracker.items; offline identity of cand-tl is recorded in r1_planner_vs_warm.md section 4. Score within A/A noise: **not met** (see score look). Lateness p99 0.194 ms against 0.194 (qp) and 0.201 (A/A); epoch decision time p50 / p99 5.16 / 8.20 ms against 5.26 / 7.80 and 5.68 / 8.33; epoch overruns 0 in all three; errors 1 against 2 and 1 |
| 1 chain | none tested |
| 2 quantities, live | alert estimate 0.080 to 0.944 s, 2,200 distinct values, read at release_recheck.py:231-236 and coordinator.py:1484 (the logged copy is analysis only). Alert belief 127 distinct values, read by no decision. Recall estimate 0.10 to 2.93 s (184 distinct), assistance 0.11 to 2.82 s (623), both analysis copies; decision values at hybrid_arm.py:439. Recall belief read at coordinator.py:1861 |
| 2b switch reaches no decision | dry only (review_dry_proofs.txt, not re-run here): cand-tl and predlog digests identical without qp (08b7933efa1a6b92) and with forced qp (52ecd30c3fcd850b), counts and arm stats identical. Dry digests depend on the interpreter (r1 report). Live logs differ by timing, so no live diff |
| 3 traced unit, live | below |
| 4 negative control | the committed cand-tl cells (qp and qp_aa) contain no pred_log.jsonl.gz. No live decision comparison is possible |
| 5 alternative explanations | not applicable to a logging run. Measured time includes upload, server scheduling and cache effects that the first-token model omits |

Traced unit, alert r14, device dash010, first admitted alert with a non-empty queue: prompt 2,070 tokens (KV bytes are not logged), booked u = 380, queued ahead U = 1,056. Predicted 0.067798 + 0.000182431 x 380 + 0.000153581 x 1,056 = 0.2993 s. Decision instant 6.310 s, deadline 7.235 s, remaining 0.925 s: admitted. Wire time 6.3146 s, first token 6.5791 s: measured 0.2645 s, met. Belief 1,728 of 2,070 (0.835), engine 1,696 of 2,070 (0.819). No accelerator budget refusal and no KV figure bound it; the feasibility test passed. Quality score is not part of this unit. Same device at 4.91 s, refused: u = 1,056, U = 5,461, predicted 1.099 s against 0.825 s remaining.

### Pre-registered score match: not met as written

| cell | run commit | pooled | gain (floor 441) | robot of 242 | SS of 712 | alert attainment |
|---|---|---|---|---|---|---|
| predlog | 5af72ce5 | 537 | +96 | 127 | 410 | .209 |
| cand-tl qp | 9f288366 | 532 | +91 | 121 | 411 | .212 |
| cand-tl qp_aa | 920c90e1 | 534 | +93 | 120 | 414 | .234 |

All three valid (err none, run_valid, digests_equal, harness env OK). r3_prep.md required a match within the A/A difference of 2. The differences are 5 and 3. The look it asked for: per-question flips over 812 common questions are 23 up / 15 down against qp (95% bootstrap CI of the net, -4 to +20), 25 / 20 against qp_aa (-8 to +18), and 20 / 23 between qp and qp_aa (-16 to +10). These unit sums cover questions with a row in both cells, so their net (+8, +5, -3) is not the pooled difference. Logging churn is of the same size as repeat churn, both intervals include zero, and lateness and epoch time match. The A/A bound of 2 comes from one repeat pair (other seeds' full-memory pairs 0 and 2, half-memory 13, 4 and 7). No logging effect is indicated and none is excluded. The robot count is 6 and 7 above the two references. The registered criterion is reported as failed, not relaxed.

### Results consistency check

1. Cross-check:

| quantity | this run | prior | source | ratio | agree |
|---|---|---|---|---|---|
| recall abs err median / p90 (gate) | 0.246 / 0.898 | 0.311 / 1.016 | A2 n32 s4 | 0.79 / 0.88 | agree |
| recall signed median; slower share | +0.198; 80% | +0.206; 79% | A2 n32 s4 | 0.96 | agree |
| recall p99 | 1.772 | 3.373 | A2 n32 s4 | 0.53 | agree (within 2x) |
| assistance abs err median / p90 / signed median | 0.110 / 0.468 / -0.007 | 0.111 / 0.529 / +0.000 | A2 n32 s4 | 0.99 / 0.88 | agree |
| recall belief median / p90 | 0.0062 / 0.0188 | 0.0063 / 0.0174 | A2 n32 s4 | 0.98 / 1.08 | agree |
| recall belief p99 | 0.303 | 0.116 (s4); 0.43 pooled, 0.86 s7 | A2 | 2.6 | **disagree with the same seed**: set by the three largest of 185 rows (0.43, 0.32 and 0.30, at 311.5, 283.9 and 299.2 s). qp has 3 rows above 0.1, qp_aa 2, this cell 7. Inside A2's seed range. Cause of those rows not traced |
| alert met fraction; admitted | .898; 6,070 | .901; 6,123 (A2 s4), .908 pooled | A2 | 1.00 | agree |
| alert measured first-token median | 0.420 | 0.421 | A2 s4 | 1.00 | agree |
| alerts refused | 6,604 | 6,442 (qp), 5,615 (qp_aa) | cells | 1.03 / 1.18 | agree |
| gain | +96 | +91, +93 | r3_prep.md | 1.05 / 1.03 | within 2x, **fails the registered bound of 2** |
| first-token mean abs error, alert | 0.119 | 0.059 (fit rows), 0.064 (held-out seed 5), warm | cost_model_gate_d162.json | 2.0 / 1.9 | **disagree** against the fit rows |
| same, recall / assistance (gate) | 0.376 / 0.212 | 0.059 | same | 6.4 / 3.6 | **disagree**, as A2 found |

Alerts have no prior per-request prediction error. The D162 figures come from earlier cells, other populations and mostly short warm requests; that this explains the gap is UNVERIFIED. The offline figure should not be quoted as online accuracy.

2. Plausibility: median (u + U) / measured time is 5.2k (alert), 4.4k (recall), 5.8k (assistance) tok/s against 5,600 tok/s cold prefill cited in d162_price.py. 1.9% of alerts and 8.1% of assistance exceed 11,200, as in A2, because U counts a request's whole uncached work until its first token. A request's own engine uncached count over its time never exceeds 11,200 tok/s in any type.
3. Distribution: quantiles and extremes above. Predictions vary (2,200 distinct alert values). Assistance belief is a constant zero by construction and touch belief is nearly constant (15 values, about 0.998). The recall and piece belief medians hide long tails, which are reported.
4. Definitions: as stated in (a) and (b). Types by log kind and device prefix; the log's `recall` kind holds both recall and assistance. The belief denominator is the logged p_prompt_tokens, which for recall equals est_tokens, so it matches A2's b.
5. Claim linkage: research/CLAIMS.md has no entry on prediction, belief or admission. Bears on paper sections 3.3 (Eq. 2), 4.3 and 4.5. It supports usable accuracy of the alert estimate and belief, shows that admitted alerts near the limit often miss, and qualifies sections 4.3 and 4.5: **the alert first-token estimate does not use the residency belief** (u is the newly appended frames).
6. Proxy: the belief is a shadow of the engine cache, compared directly with the engine's own report. booked u as predicted uncached work is checked against engine uncached above. mm_gate reads FAIL in this cell (multimodal cache hits; "SS timing column not usable"), as in other cells, so the assistance time rows carry that flag.
7. Control: the same script applied to the committed qp cell reproduces A2's n32 s4 numbers (recall 0.311 / 1.016 / 3.373, signed +0.206, 145 / 38; assistance 0.111 / 0.529 / 1.295; recall belief 0.0063 / 0.0174 / 0.116; alerts 5,519 of 6,123, median 0.421). la_decisions rows equal arm_stats la_arrival_evals (974), summed estimate within 1 ms, formula within 0.5 us. No null is claimed, so Rule 2 does not apply.

### Limits

- One cell, one seed, one fleet size, full memory, one host. No variance across seeds or conditions; n16 and half memory are not covered.
- Admitted requests only. Nothing shows whether a refused or deferred request would have missed.
- Recall has 185 rows; its p99 rests on two or three rows.
- The alert logged estimate is a recomputation of the re-check value (see above).
- Before-versus-after correction is still not measured.

### Paper-ready sentences (one instrumented run)

In one instrumented run with 32 devices, the predicted first-token time of admitted alert queries has a median absolute error of 0.07 s (90th percentile 0.25 s), and 89.8% return the first token before the deadline: 98.9% when the prediction used less than half of the remaining time and 57% when it used 90% or more. The residency belief logged for alerts differs from the cached fraction that the engine reports by a median of 0.007 (99th percentile 0.023); the alert admission estimate itself prices the newly appended frames and does not read this belief.

### Files

Scripts and data (scratch): r3.py, r3b.py (scores, flips, lateness), r3c.py (recall belief tail), r3d.py (W rebuild), r3_results.json. Commands: `python3 -I scripts/<name>.py` from the a2r3 folder after extracting the three cells (predlog, qp, qp_aa) with `git archive origin/main` into data/ (the extract was deleted after the run to save disk). block_score.py is research/d356_reports/block_score_v2.py from origin/main. The W-rebuild entry `W_reconstruction` inside r3_results.json is superseded by r3d.py (it left failed requests in the queue for ever).
