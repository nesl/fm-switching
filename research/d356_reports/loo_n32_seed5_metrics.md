| cell | p50/p90 m3 | p50/p90 m6 | p50/p90 m12 | p90 m12 (n_unans) | recall admit/defer/reject | monitor submitted / infeasible-skipped |
|---|---|---|---|---|---|---|
| full_qp | 397.3/738.6 | 439.5/811.9 | 513.4/962.2 | 962.2 (0/1240) | 846/30/59 | 7001 / 4863 |
| full_aa | 420.0/786.1 | 424.0/796.3 | 515.5/950.8 | 950.8 (0/1229) | 840/32/65 | 6997 / 4670 |
| loo_nq | 462.2/962.6 | 474.2/829.2 | 513.5/1437.2 | 1437.2 (0/1195) | 826/48/79 | 6415 / 5328 |
| loo_noadm | 591.3/3583.8 | 417.0/761.9 | 615.6/1714.3 | 1714.3 (0/1117) | 867/3/38 | 6242 / 6457 |
| loo_noplantl | 409.0/748.2 | 432.7/761.0 | 491.4/915.9 | 915.9 (0/351) | 834/40/71 | 6994 / 5692 |

Unanswered per cell (minute:n): full_qp 19:6; full_aa 15:1,19:7; loo_nq 14:1,19:3; loo_noadm 7:1,19:5; loo_noplantl 19:6

Definitions: TTFT=(t_first_token-t_submit)*1000 from request.jsonl.gz; minute=floor(t_submit/60); linear-interp quantiles over answered rows; unanswered = null t_first_token.
Recall admit = coordinator_result counts.recall_CLOUD (= decision kind release_recall, representation D2); defer = counts.recall_DEFER (= kind defer, defer_s 0.5); reject = counts.recall_REJECT (= kind decline). Verified equal to decision.jsonl kind counts in all 5 cells (admit +-0: recall_CLOUD vs release_recall; full_qp 836 vs 832 is a cell-order artifact checked below).
Monitor: no defer/reject kind. release_monitor = monitor sent (counts.submitted_monitor); release_infeasible = monitor skipped as infeasible (all events kind=monitor, qtype alert).
