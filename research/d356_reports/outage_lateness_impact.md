# Seed-5 outage block: does the tick lateness change any outcome? (impact check, cells 50 and 52)

**Summary.** All four runs (cell 50 original and rerun, cell 52 original and rerun) stay **NOT SCOREABLE** and `run_valid` stays false. Bound: at most +2 to +4 dashcam alerts of 7,862 per run could have been on time (cell 50: +4 and +4, cell 52: +3 and +2); no robot or SS outcome is within the lateness of its deadline (closest 116 ms robot and 147 ms SS against a maximum lateness of at most 88 ms); decision-order effects are NOT bounded by this check.

User ruling 2026-11-30 10:25 (Part 2) and amendment 10:5x: the 50 ms tick-lateness bar stays; no re-score under a relaxed bar; no cell.json edited (`run_valid` stays false for all four runs); no harness change. This is a separate record. Data: the run directories on origin (cell 50 original and rerun on origin/overnight-results-b @cbc1b493; cell 52 original and rerun @9f63c10a), files `lateness_detail.jsonl.gz`, `outcomes.jsonl`, `link_events.json`, `host_load.jsonl.gz`. Scripts in the flash scratchpad (`scratchpad/outage/impact.py`, `summ.py`, `hl.py`). Per-query rows: `research/d356_reports/outage_lateness_impact_queries.csv` (2858 rows).

## 1. Is the H100's diagnosis right? (item 1 of the ruling)

**VERIFIED in part, NOT VERIFIED in part.**

| run | p99 ms | max ms | events >50 ms | due time of those events (s) | kinds |
|---|---|---|---|---|---|
| cell 50 original | 84.34 | 86.17 | 1121 | 701.000 to 701.000 | history_batch 1049, question_arrived 54, connectivity 14, history_arrived 3, frame_arrived 1 |
| cell 50 rerun | 78.98 | 80.74 | 1104 | 701.000 to 701.000 | history_batch 1035, question_arrived 54, connectivity 14, frame_arrived 1 |
| cell 52 original | 85.74 | 87.90 | 1136 | 701.000 to 701.000 | history_batch 1062, question_arrived 54, connectivity 14, history_arrived 5, frame_arrived 1 |
| cell 52 rerun | 85.01 | 86.84 | 879 | 701.000 to 701.000 | history_batch 807, question_arrived 54, connectivity 14, history_arrived 3, frame_arrived 1 |

- **VERIFIED:** in all four runs every event above 50 ms is due at the reconnect instant (t = 701.000 to 701.038 s; the outage window is 401 to 701 s, 14 robots) and the large majority are `history_batch` events (50 original 1049; 50 rerun 1035; 52 original 1062; 52 rerun 807); the other late kinds are `question_arrived` (54, the questions asked while the robots were down), `connectivity` (14) and one `frame_arrived`. Maximum lateness per run: 86.2, 80.7, 87.9, 86.8 ms. No event above 50 ms occurs anywhere else in these four runs.
- **NOT VERIFIED (contradicted):** that the burst size depends on the arm. The reconnect releases the same deferred batches in every outage cell, valid or invalid: 2,095 deferred batches and 2,101 `history_batch` events due within 0.5 s of the reconnect in cand-tl, confidence-cascade, mooncake-v3 (seed 5) and 2,098 deferred in the seed-4 mooncake-v3 and llf outage cells. What differs is how late the scheduler ran on that burst: late `history_batch` events (>50 ms): mooncake-v3 1,049 and 1,035, llf 1,062 and 807, cand-tl 3, confidence-cascade 0, seed-4 mooncake-v3 0 and seed-4 llf 0. The earlier 'about 1,050 against 120 batches' compared late events, not released ones.

## 2. Impact check (item 2)

Query = one row of `outcomes.jsonl` (robot recall, assistance (SS) recall, dashcam alert). 'In the window' = any of its opportunity, cloud-done or delivery time falls in 700 to 800 s of the run. Margin = deadline_s - (t_delivered - t_opportunity) (positive = on time; this reproduces `within_L` exactly on the rows checked). A query is **close** if |margin| <= the run's own max lateness L_max. The scores below are the `within_L` counts of `outcomes.jsonl` (on-time deliveries), NOT the figdata `cell_core` numbers used in the block reports.

| run | L_max (ms) | queries in window (robot / SS / dashcam) | close queries | closest margin: robot / SS / dashcam (ms) | dashcam on-time, all (of 7,862) | dashcam on-time without the close queries | robot on-time | SS on-time |
|---|---|---|---|---|---|---|---|---|
| cell 50 original | 86.2 | 22 / 20 / 672 | **8** (all dashcam; 4 on time, 4 missed) | 731 / 925 / 26 | 6953 | 6949 of 7854 | 56 of 222 | 224 of 240 |
| cell 50 rerun | 80.7 | 22 / 20 / 672 | **6** (all dashcam; 2 on time, 4 missed) | 651 / 910 / 22 | 6989 | 6987 of 7856 | 56 of 222 | 226 of 240 |
| cell 52 original | 87.9 | 23 / 20 / 672 | **11** (all dashcam; 8 on time, 3 missed) | 116 / 147 / 7 | 7053 | 7045 of 7851 | 43 of 222 | 212 of 240 |
| cell 52 rerun | 86.8 | 23 / 20 / 672 | **9** (all dashcam; 7 on time, 2 missed) | 122 / 346 / 12 | 7030 | 7023 of 7853 | 45 of 222 | 216 of 240 |

**Result by the ruling's rule: the criterion 'a query within L_max of its deadline' IS met in all four runs (6 to 11 dashcam alerts each), so all four runs are marked NOT SCOREABLE**, with the numbers above reported with and without those queries. The size of what could have changed is small and one-directional: a late event only delays a completion, so only a dashcam alert that missed by less than L_max could have been on time without the lateness. That bound is **at most +4 dashcam alerts (original and rerun of cell 50: +4, +4; cell 52: +3, +2) out of 7,862**; no robot or SS outcome is within L_max of its deadline (closest 116 ms robot and 147 ms SS in cell 52, 651 ms and 910 ms in cell 50, against L_max <= 88 ms), so those could not have flipped through a timing delay. The robot and SS recall scores are therefore unaffected by the lateness on this criterion.

**Limit stated up front.** The check bounds *timing* flips only. It cannot bound a change in the *order or choice* of the coordinator's decisions caused by the late events (the burst is processed in a different order or at a different instant than it would be on time); such a change could move any query, including ones with a large margin. The impact check therefore shows that the timing effect on the scores is small, not that the decisions are identical.

Per-query rows (type, device, t_opportunity, t_cloud_done, t_delivered, deadline_s, margin_s, within_L, presented) are in the CSV; 'no-margin' queries (30 to 34 per run, undelivered at the end or during the outage: 19 to 21 robot recalls, 9 to 15 dashcam alerts) are misses in every run and cannot be turned into hits by a delay.

## 3. Why seed 4's mooncake-v3 and llf outage cells stayed under the bar and seed 5's did not (item 3)

**Partly explained, hypothesis only.** What is NOT the reason: the burst size (identical, section 1) and the outage length (300 s in both seeds). What differs is the placement and the position of the reconnect against the other queue (`concurrency_audit.md`, section 4): the four seed-5 outage cells (t0 401 s) reconnect 18 to 44 s after the other queue's first tick (63 to 112 s after its server start); the four seed-4 outage cells (t0 622 s, reconnect at 922 s) reconnect about 1,100 s after the other queue's last first tick, outside every start window. Cell 52 fits the pattern (reconnect about 82 s after queue A's cell 75 server start in the original and about 63 s after queue A's cell 76 server start in the rerun, A's first tick being about 65 s after its server start: both inferred, +-4 s).

**Host load does not corroborate contention AT the reconnect instant.** `host_load.jsonl.gz` (about 1 s samples; `this-user` / all other-user cores, maximum in the window):

| run | reconnect-130 to -70 s | -70 to -10 s | -10 to +10 s | +10 to +60 s |
|---|---|---|---|---|
| s5 mooncake-v3 original | 6.9 / 9.1 | 1.4 / 3.6 | 1.7 / 4.8 | 2.2 / 4.4 |
| s5 mooncake-v3 rerun | 7.4 / 9.6 | 1.5 / 3.6 | 1.6 / 3.7 | 2.0 / 4.1 |
| s5 llf original | 3.5 / 5.7 | 6.6 / 8.7 | 1.1 / 3.3 | 1.6 / 4.4 |
| s5 llf rerun | 2.0 / 4.2 | 4.0 / 6.1 | 2.7 / 4.9 | 1.9 / 4.0 |
| s5 cand-tl (valid) | 7.4 / 9.6 | 1.6 / 3.7 | 1.5 / 3.7 | 1.8 / 4.0 |
| s5 confidence-cascade (valid) | 4.2 / 6.3 | 3.7 / 5.9 | 1.2 / 3.3 | 1.7 / 3.9 |
| s4 mooncake-v3 (valid) | 1.7 / 2.8 | 1.7 / 2.9 | 1.7 / 2.8 | 1.8 / 2.9 |
| s4 llf (valid) | 2.5 / 3.6 | 2.6 / 3.8 | 2.9 / 4.0 | 2.7 / 3.9 |

The other queue's vLLM start shows as a CPU spike (4 to 7.4 cores of this user) 10 to 130 s BEFORE the reconnect in every seed-5 cell, valid or invalid; in the +-10 s around the reconnect the load is back to 1.1 to 2.7 cores in every cell, invalid and valid alike; seed 4 has no spike at all. So the **placement matches the hypothesis (seed 5 has the other queue's startup shortly before the reconnect, seed 4 does not), but the host-load record at the reconnect instant does not separate the invalid runs from the valid ones**: the earlier note that cited 6.9 against 1.7 cores compared a window 80 to 130 s before the reconnect, not the reconnect. Whether a startup-induced effect that ended 10+ s before the burst (page cache, memory bandwidth, GPU copy contention, CPU frequency) could still delay the burst is not testable from these logs. Only the `_solo` reruns on queue B alone (user ruling 10:5x) can test it.

**UPDATE 13:20 (user ruling): the cross-queue interference hypothesis is REJECTED.** The two `mooncake-v3` `_solo` runs on queue B alone (queue A stopped, GPU 2 free, host busy fraction 0.03 to 0.04, own-process load at the reconnect 0.1 to 0.2 cores against 1.2 to 2.2 with queue A) were invalid again: lateness p99 78.73 ms (12:21:25 to 12:42:42, reconnect 12:34:12) and 77.30 ms (rerun 12:42:43 to 13:04:00, reconnect 12:55:30), against 84.34 and 78.99 ms with queue A running; the late events are the same reconnect burst (1,024 and 1,054 late `history_batch` events at 700 to 800 s). The cause stands as **harness event-loop lateness on the reconnect burst, arm-dependent; the mechanism is unverified** (the policy decision ticks near the reconnect are 2.0 ms at most for mooncake-v3 and 1.6 ms for llf, so decision time is not the cause; per-arm event handling in the ingest path is a hypothesis, not tested). No profiling and no harness change (user ruling 13:20). The `llf` `_solo` cell (13:04:11, reconnect about 13:16:58) is reported when it ends.

## 4. Status of the four runs (no status changed by this report)

`run_valid` = false and the driver's 'INVALID TWICE: skipped and recorded' stand for cells 50 and 52. By the impact-check rule all four runs are NOT SCOREABLE (dashcam alerts within L_max of their deadline; bound +2 to +4 of 7,862; robot and SS not affected through timing; decision-order effects not bounded). Nothing from them is cited in a result table. The seed-5 outage block therefore has two scoreable arms (cand-tl, confidence-cascade) until the `_solo` runs report.
