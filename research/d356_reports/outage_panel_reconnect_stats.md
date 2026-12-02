# Outage recall statistics (8 cells, read from origin/main via git show)

Script: outage_stats.py (python3 -I outage_stats.py). Extra: variants.py (delivery variants), spec.py, dev.py.
All 8 cells: cell.json err=null, run_valid=true, digests_equal=true.

## Task 1: outage specification (header.json "outage", link_events.json "outage", cell.json trace_dir)
| item | seed 4 (evid-t6220) | seed 7 (evid-t7410) |
|---|---|---|
| tag number | 6220 = t0 622.0 s with the decimal dropped (header label "placement-evidence-t0-622.0"; trace token "evidencet622") | 7410 = t0 741.0 s (label "t0-741.0", trace token "evidencet741") |
| k disconnected | 14 (outage_robots_k=14) | 14 |
| devices | robo000..robo013 (all 14 robots; n_robots_total=14) | robo000..robo013 (same set) |
| disconnect start | 622.0 s | 741.0 s |
| duration | 300.0 s (outage_duration_s) | 300.0 s |
| reconnect (t_end) | 922.0 s | 1041.0 s |
| t0 derivation | 't0_explicit' 622.0, 'ruleA_e2_window_rule_a', placement 'evidence' | 741.0, same rule |
| semantics | 'buffered' (in-window history offers re-timed to reconnect; questions keep ask time, reach cloud after reconnect) | same |
| n devices / mix | n=20, ratio "3:11:2"; devices present in outcomes: dash000-003 (4), robo000-013 (14), asst000-001 (2) | same |
| link | token "link"/label "link-events uplink-question-priority"; link_events.json link_log is [] (n_link_events 28); covex cells add `_qp` (uplink question priority); baselines do not | same |
| trace | seed4_n20_1200s_A_r3-11-2_lh_req_ss2_L3_epg_perframe_rq30_outk14d300pevidencet622_lnk | seed7_..._outk14d300pevidencet741_lnk |
| deferred history | 2098 frames / 188975 est tokens; device_only_questions 65 | 2093 frames / 188711 est tokens; device_only_questions 56 |

Differences seed 4 vs seed 7: outage start 741.0 vs 622.0 (+119.0 s); reconnect 1041.0 vs 922.0 (+119.0 s); duration identical (300 s); k and victim id set identical (all 14 robots), victim ORDER in victim_permutation differs (irrelevant at k=14); same n, ratio, link. Note: the mix string c3-11-2 is 3:11:2 scaled to n=20 as 4 dashcam : 14 robot : 2 assistive device ids (counted from outcomes device_id; the 4:14:2 split is my count, the cell metadata only says ratio "3:11:2" and n_devices 20). Seed also changes the trace (different sessions/questions), so recall counts differ (47 vs 32).

## Task 2 definitions
- Recall query = outcomes.jsonl row with kind=="recall" (device ids all robo*; the only outcome kinds are recall and monitor). Population: device_id in the 14 outage robots (all robots), t_opportunity in [t_end, t_end+120] CLOSED both ends. t_opportunity = ask time (deadline anchor; run time s). Using request-row t_submit instead (rows with opportunity_id, same device filter and window) gives a different n (shown in col "n by t_submit", not the headline).
- (b) SENT TO CLOUD = the outcome's opportunity_id has a request.jsonl.gz row (field opportunity_id) with http_status == 200. Cross-checks, identical in all 8 cells: outcome cloud_payload not null count, and the count of those opportunity_ids listed in decision.jsonl.gz opportunity_ids on release_* decisions (kinds release_recall/whole/question/recall; a looser match than I could audit, UNVERIFIED which kind names occur, but counts matched the other two).
- (c) DELIVERED ON TIME, headline (reproduces your known values): outcome field t_delivered (first-token delivery as written by the run) minus t_opportunity <= 3.0 s (+1e-9); identical counts to cloud_payload.on_time and to within_L. 
- (c') DELIVERED, committed completion rule: d179_rung2_verdict.py `_committed_delivery` (transcribed; failed-request nulling, then recall t_delivered rebased to request t_done) then `_within(o, 3.0)` = (t_delivered - t_opportunity) <= 3.0 + 1e-9. cell.json says delivery_rule "completion" (D146 default). My transcription omits the D226 rowless step (nulls nothing when request log complete; cell.json d226_rowless is 0 for the covex cell, not checked for others).
- (d) FIRST-TOKEN TIME = request row t_first_token - t_submit (seconds, run clock), over the sent set (n = sent). Includes queueing before submit? No: t_submit is the submit instant, so this excludes device-side uplink wait before t_submit; t_opportunity-based latency (ask to first token) is not what is reported here.

## Results (window [t_end, t_end+120], 14 outage robots, recall)
| seed | system | count | n by t_submit | sent | delivered (first-token, headline) | delivered (committed completion) | ttft median s | ttft p90 s | n |
|---|---|---|---|---|---|---|---|---|---|
| 4 | COVEX (cand-tl _qp) | 47 | 19 | 18 | 11 | 11 | 2.145 | 4.067 | 18 |
| 4 | Mooncake-v3 | 47 | 8 | 7 | 7 | 6 | 1.756 | 2.526 | 7 |
| 4 | Confidence cascade | 47 | 25 | 25 | 5 | 3 | 4.438 | 12.539 | 25 |
| 4 | LLF | 47 | 4 | 4 | 4 | 3 | 0.527 | 2.174 | 4 |
| 7 | COVEX (cand-tl _qp) | 32 | 27 | 28 | 24 | 23 | 0.976 | 3.718 | 28 |
| 7 | Mooncake-v3 | 32 | 6 | 6 | 5 | 5 | 2.627 | 2.876 | 6 |
| 7 | Confidence cascade | 32 | 23 | 24 | 14 | 14 | 1.367 | 5.565 | 24 |
| 7 | LLF | 32 | 0 | 1 | 1 | 1 | 0.662 | 0.662 | 1 |

p90 is linear interpolation (numpy default). Medians over n=1 to 7 are fragile.

## Reproduction of known seed-4 values (count / sent / delivered)
COVEX 47/18/11 reproduced. Mooncake 47/7/7, Cascade 47/25/5, LLF 47/4/4 reproduced with the first-token delivery (t_delivered as stored in outcomes.jsonl, equal to cloud_payload.on_time and within_L). Under the committed completion rule (`_committed_delivery` + `_within`) the delivered numbers are 11/6/3/3, i.e. they do NOT reproduce for Mooncake, Cascade, LLF. Counts and sent reproduce under every definition tried. The known values therefore correspond to first-token delivery, not the committed completion rule that cell.json names; flagged, I did not adjust anything to match. Seed 7: first-token delivered 24/5/14/1 vs completion 23/5/14/1.
Cell has "d226_rowless" and request_log_complete true for the covex cell; other cells' request-log completeness UNVERIFIED.
