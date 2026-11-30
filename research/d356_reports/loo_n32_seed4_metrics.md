| cell | p50/p90 m3 | p50/p90 m6 | p50/p90 m12 | p90 m12 (n_unans) | recall admit/defer/reject | monitor submitted / infeasible-skipped |
|---|---|---|---|---|---|---|
| full_qp | 468.0/1102.1 | 416.9/788.7 | 567.0/1028.4 | 1028.4 (0/885) | 832/40/121 | 6123 / 6442 |
| full_aa | 446.1/1081.5 | 438.2/811.0 | 508.4/960.4 | 960.4 (0/976) | 857/24/97 | 6644 / 5615 |
| loo_nq | 525.4/1126.1 | 460.1/830.4 | 510.4/1005.4 | 1005.4 (0/947) | 836/40/118 | 6100 / 5932 |
| loo_noadm | 492.9/910.4 | 499.7/1162.7 | 397.5/803.9 | 803.9 (0/841) | 897/4/57 | 5739 / 6994 |
| loo_noplantl | 454.3/1102.7 | 391.0/709.7 | 498.3/1030.2 | 1030.2 (0/388) | 838/33/116 | 6220 / 6420 |

Unanswered per cell (minute:n): full_qp 13:1,16:1,19:3; full_aa 14:1,19:9; loo_nq 19:3; loo_noadm 1:1,16:1,19:3; loo_noplantl 19:4

Definitions: TTFT=(t_first_token-t_submit)*1000 from request.jsonl.gz; minute=floor(t_submit/60); linear-interp quantiles over answered rows; unanswered = null t_first_token.
Recall admit = coordinator_result counts.recall_CLOUD (= decision kind release_recall, representation D2); defer = counts.recall_DEFER (= kind defer, defer_s 0.5); reject = counts.recall_REJECT (= kind decline). Verified equal to decision.jsonl kind counts in all 5 cells (admit counts match release_recall in each cell).
Monitor: no defer/reject kind. release_monitor = monitor sent (counts.submitted_monitor); release_infeasible = monitor skipped as infeasible (all events kind=monitor, qtype alert).
Note: n_requests includes touch/state rows; loo_noplantl has none (planner/state off), hence ~7.3k rows vs ~11.5k and n=388 at minute 12. Minute 19 unanswered are end-of-run censoring (survivor bias).
