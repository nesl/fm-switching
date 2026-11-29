# Effect-size table, seed 4 n16 dev cells (fixed harness) vs broken twin vs cand-tl

**Caption.** Every comparison here is NEAR A METASTABLE BOUNDARY. Seed 4 sits at about 92 to 110% of prefill capacity from minute 1 to 2 (loop log 2026-11-28 night: a prefix-cache thrash cliff, cached fraction 0.89 to 0.75, uncached tokens/min 300k to 650-880k at minute 3); whether a cell tips over depends on small differences in minute-2 load. eco-llm-slo sits just below the trigger; the cloud-first arms collapse. One run per cell, no seed repeats, no CIs: single-run differences of a few points are within noise (committed cand-tl cbd on this config: 84 committed, 85 A/A, 84, 85, 81 fix-on, 87 fix-off). Committed dev (broken-twin) cells are letter-format SS; fixed cells and the cand-tl twins are format B (load differs under 3%). The cbd column is DEVICE-CARRIED for collapsed arms: 49/132 = 0.3712 = device-only accuracy, so cbd 49 means "cloud contributed nothing on time".

cbd = `correct_answers_delivered_by_deadline` count of 132. rob_ot = robot cloud on-time /132. SS = assistive on-time /357. dash = dashcam within_L instants (of 11,764). FAIR share = (policy - floor)/(oracle - floor) over robot (132) + SS (357) rows under the v2 table (`fair_const.load_v2`, sha b7261dea, banner verified), per-cell, dashcam NOT included, computed by me with the per-question formula of the scratch `pooled.py` (cloud on-time recall credited A_RC_H if prompt_tokens >= 2000 else A_RC_N; device CR; SS A_SC/A_SD). FAIR credits cloud ON-TIME delivery by table accuracy, not the cell's actual correctness.

## Main table

| arm (fixed) | cbd fixed | cbd broken twin | d vs twin | cbd cand-tl 84 / 87 / 81 | d vs 84 / 87 / 81 | rob_ot fixed (twin) | SS fixed (twin) | dash fixed (twin) | FAIR share fixed (twin; cand-tl) | flag |
|---|---|---|---|---|---|---|---|---|---|---|
| mooncake-v2-dedup | 49 | 49 (mooncake) | +0 | 84 / 87 / 81 | -35 / -38 / -32 | 6 (5) | 27 (32) | 839 (806) | 0.059 (0.062; 0.962) | - |
| lmcache-v2-dedup | 49 | 49 (lmcache) | +0 | 84 / 87 / 81 | -35 / -38 / -32 | 5 (3) | 26 (22) | 800 (810) | 0.054 (0.041; 0.962) | - |
| attentionstore-prefetch-livefix | 49 | 49 (attentionstore-prefetch) | +0 | 84 / 87 / 81 | -35 / -38 / -32 | 6 (4) | 19 (22) | 823 (803) | 0.049 (0.045; 0.962) | - |
| kvflow-prefetch-livefix | 49 | 49 (kvflow-prefetch) | +0 | 84 / 87 / 81 | -35 / -38 / -32 | 6 (6) | 26 (30) | 810 (809) | 0.058 (0.063; 0.962) | - |
| eco-llm-slo | 27 | 49 (eco-llm) | -22 | 84 / 87 / 81 | -57 / -60 / -54 | 105 (6) | 251 (32) | 8798 (833) | 0.311 (0.061; 0.962) | MOVES >20 vs twin (-22) |
| streamscout-prompted | 37 | 18 (streamscout) | +19 | 84 / 87 / 81 | -47 / -50 / -44 | 29 (132) | 117 (357) | 3956 (9119) | 0.133 (0.379; 0.962) | near 20 vs twin (+19) |
| mooncake-v3 | 55 | 49 (mooncake) | +6 | 84 / 87 / 81 | -29 / -32 / -26 | 28 (5) | 237 (32) | 5838 (806) | 0.419 (0.062; 0.962) | WITHIN 30 of cand-tl 84/81 |
| mooncake-v2 | 49 | 49 (mooncake) | +0 | 84 / 87 / 81 | -35 / -38 / -32 | 5 (5) | 26 (32) | 838 (806) | 0.054 (0.062; 0.962) | - |
| covex-v6-fair-final-cand-tl (committed `_qp`, letter) | 84 | - | - | - | - | 124 | 353 | 8621 | 0.962 | reference |

cand-tl format-B twins (`_qp_actionfix_off` cbd 87, `_qp_actionfix` cbd 81, per loop log 2026-11-28 23:40): NOT ON ORIGIN (no `actionfix` run dir exists under `frozen_test/runs`; only `lmcache-v2_..cell.json.D355_preactionfix` matches), so their SS / dash / FAIR / rob_ot are NOT COMPUTED here; only cbd 87 and 81 are quoted from the loop log. Fix-on vs fix-off differ by 6 of 132 (limit 4) plus robot_cloud_ontime 0.0303 and 3 other metrics: noise-or-timing, not separable from two cells.

INVALID, not cited: pre-fix crashed `mooncake-v2_n16_s4` (stub; the committed origin dir `mooncake-v2_n16_s4_...` is the later fix-ON rerun and is valid, listed above), `lmcache-v2_n16_s4` (result_status child_never_sent_result, no cell.json, no counters; request rows 9554 only). Old mooncake / lmcache dev cells are STUB_EVIDENCE_LOST (no counters; scores from request/outcomes intact).

## Counters, budget, validity, saturation

| arm | characteristic counters | budget spent GPU-s / first refusal | valid (status, err) | submit lag p50/p99 ms | wire_extra p99 ms | TTFT med s min 3/6/12 | child CPU s | wall s | decision rows | raw decision.jsonl GB |
|---|---|---|---|---|---|---|---|---|---|---|
| mooncake-v2-dedup | KEEP 1182, OFFLOAD 664, residency_registered 303, to_gpu 256, recall_REJECT 76 | 1089.8 / none | received, err 1 | 5.3 / 19.5 | 33 | 26.7 / 133.3 / 267.2 | 265 | 1199 | 14099 | 0.078 |
| lmcache-v2-dedup | KEEP 1180, OFFLOAD 662, residency_registered 332, to_gpu 249, recall_REJECT 0 | 1200.0 / monitor 995s, recall 999s | received, err 3 | 5.0 / 18.0 | 29 | 38.4 / 132.6 / 302.6 | 249 | 1199 | 11980 | n/r |
| attentionstore-prefetch-livefix | prefetch_wanted 42125, ahead_emitted 42125, unexpressible 0, submitted_whole 1103, MATERIALIZE 42518 | 1200.0 / build 668s, monitor 669s, recall 669s | received, err 0 | 4.3 / 21.1 | 31 | 33.8 / 190.1 / 254.3 | 281 | 1198 | 55838 | 0.289 |
| kvflow-prefetch-livefix | prefetch_wanted 9683, ahead_emitted 9683, unexpressible 0, submitted_whole 157, MATERIALIZE 9687 | 1200.0 / build 761s, monitor 763s, recall 764s | received, err 0 | 3.8 / 16.8 | 33 | 32.9 / 161.1 / 314.7 | 260 | 1198 | 34984 | 0.197 |
| eco-llm-slo | device_picks 31, cloud_picks 458 | 1023.4 / none | received, err 0 | 4.4 / 13.4 | 13 | 1.3 / 0.4 / 0.5 | 210 | 1198 | 12253 | 0.063 |
| streamscout-prompted | markers 66, late 50, reasks 16, reask on-time 1 (loop log) | 991.1 / none | received, err 0 | 4.3 / 13.5 | 19 | 1.5 / 0.9 / 0.8 | 221 | 1198 | 12269 | 0.064 |
| mooncake-v3 | recall_REJECT 90, monitor_REJECT 29208 stream-epochs, submitted_monitor 9716 (vs 11,764) | 974.2 / none | received, err 1 | 5.7 / 24.2 | 15 | 0.8 / 0.9 / 0.5 | 200 | 1198 | 12327 | 0.066 |
| mooncake-v2 | KEEP 45365, OFFLOAD 1232039 (1.23M), residency_registered 312, recall_REJECT 77 | 1086.9 / none | received, err 3 | 5.3 / 31.3 | 62 | 17.9 / 119.2 / 283.7 | 424 | 1199 | 1289657 | 9.212 |
| mooncake | lost (STUB) | lost / n/a | stub (STUB_EVIDENCE_LOST), err n/a | n/a / n/a | n/a | 16.9 / 111.8 / 225.6 | n/a | n/a | n/a | n/a |
| lmcache | lost (STUB) | lost / n/a | stub (STUB_EVIDENCE_LOST), err n/a | n/a / n/a | n/a | 38.4 / 203.6 / 451.5 | n/a | n/a | n/a | n/a |
| attentionstore-prefetch | unexpressible 34,336 of 47,426 wanted; emitted 13,090 | 1200.0 / n/a | not recorded (older format), err 7 | 5.7 / 62.7 | 47881 | 44.5 / 218.8 / 401.2 | 888 | 1198 | 1075068 | n/a |
| kvflow-prefetch | unexpressible 17,954 of 19,582 wanted; emitted 1,628 | 1200.0 / n/a | not recorded (older format), err 23 | 7.2 / 228.1 | 42302 | 23.5 / 127.6 / 283.9 | 837 | 1198 | 36064 | n/a |
| eco-llm | cloud 489 / device 0 | 1097.8 / n/a | not recorded (older format), err 29 | 8.1 / 176.7 | 41613 | 27.9 / 97.9 / 269.9 | 867 | 1212 | 12253 | n/a |
| streamscout | placeholder answers (no markers) | 930.2 / n/a | not recorded (older format), err 0 | 8.4 / 23.3 | 23 | 0.5 / 0.5 / 0.4 | 527 | 1197 | 12252 | n/a |
| covex-v6-fair-final-cand-tl | touch_issued 2,671, recall_REJECT 5, DEFER 1, pieces 146 | 914.6 / n/a | received, err 0 | 9.8 / 24.7 | 26 | 0.4 / 0.4 / 0.3 | 538 | 1198 | 16870 | n/a |

TTFT = median (t_first_token - t_submit) of HTTP 200 rows by booked minute of t_submit, all request types, survivors only (collapsed cells' request logs omit unfinished rows: later minutes UNDERCOUNT the queue). Raw decision GB from the loop log, not recomputed (lmcache-v2-dedup not recorded: n/r; old cells: n/a; plain old attentionstore s1 8.66 GB). Submit lag = coordinator `submit_delay_ms`. Old broken cells: wire_extra p99 of 41,600 to 47,900 ms (attentionstore, kvflow, eco-llm) and child CPU 837 to 888 s mean the HARNESS ITSELF was saturated there; the fixed cells show 13 to 33 ms and 200 to 281 s, so the broken twins are confounded by harness load, not only by the arm defect. Pending kvflow-livefix: 72.6% of its actions go to already-ended sessions (loop log awk over decision.jsonl; NOT recomputed).
## Held-out cells so far (seed 1, fix-OFF harness; read from origin cell.json)

Columns: robot cloud on-time / robot rows | cbd | SS on-time / SS rows | dashcam within_L. Verified against `origin/main` run dirs (origin tip 8c4bc322). Cells with `harness.json` record FM_SS_FORMAT=B, LIVE2_DECISION_BUF=1, LIVE2_BELIEF_MEMO=0 (the fix is OFF: buffered writer on, belief memo off).

| cell | origin (robot ot/n, cbd, SS, dash) | your numbers | match | harness / written_at |
|---|---|---|---|---|
| confidence-cascade n16 L3 | 20/129 57 149/356 2384 | 12/129 58 139/356 2257 | **NO** | no harness.json (evening cell, pre-D355, letter format assumed: NOT verified) |
| llf n16 L3 | 10/129 56 146/356 8326 | 2/129 58 153/356 8147 | **NO** | no harness.json (evening cell, pre-D355, letter format assumed: NOT verified) |
| simplestream n16 L3 | 128/129 53 322/356 11575 | 128/129 52 325/356 11493 | **NO** | no harness.json (evening cell, pre-D355, letter format assumed: NOT verified) |
| cand-tl n20 c3-11-2 qp | 138/269 118 182/237 5236 | 138/269 118 182/237 5236 | YES | B / buf 1 / memo 0 / 2026-11-29 01:34:27 |
| rung 3 n20 c3-11-2 | 151/269 127 180/237 4912 | 151/269 127 180/237 4912 | YES | B / buf 1 / memo 0 / 2026-11-29 01:56:02 |
| cand-tl n20 link qp | 95/269 123 213/237 6451 | 95/269 123 213/237 6451 | YES | B / buf 1 / memo 0 / 2026-11-29 02:17:36 |
| cand-tl-sync n20 link | 89/269 126 193/237 5697 | 89/269 126 193/237 5697 | YES | B / buf 1 / memo 0 / 2026-11-29 02:39:10 |
| rung 3 n20 link | 83/269 115 184/237 5600 | 83/269 115 184/237 5600 | YES | B / buf 1 / memo 0 / 2026-11-29 03:00:45 |
| cand-tl n20 L3 qp | 107/135 60 424/474 8227 | 107/135 60 424/474 8227 | YES | B / buf 1 / memo 0 / 2026-11-29 03:22:19 |
| cand-tl n24 L3 | 124/167 79 495/594 7651 | 124/167 79 495/594 7651 | YES | B / buf 1 / memo 0 / 2026-11-29 03:43:53 |
| cand-tl n32 L3 | 148/247 131 576/714 6071 | 148/247 131 576/714 6071 | YES | B / buf 1 / memo 0 / 2026-11-29 04:05:27 |
| cand-tl n16 L1.5 | 40/129 62 339/356 9784 | 40/129 62 339/356 9784 | YES | B / buf 1 / memo 0 / 2026-11-29 04:27:01 |
| cand-tl n16 L2.5 | 86/129 63 336/356 9235 | 86/129 63 336/356 9235 | YES | B / buf 1 / memo 0 / 2026-11-29 04:48:35 |
| cand-tl n16 L4 | 109/129 65 335/356 8995 | 109/129 65 335/356 8995 | YES | B / buf 1 / memo 0 / 2026-11-29 05:10:09 |
| cand-tl n16 L5 | 111/129 67 336/356 9017 | 111/129 67 336/356 9017 | YES | B / buf 1 / memo 0 / 2026-11-29 05:31:43 |
| cand-tl n16 c3-11-2 | 151/202 91 223/236 5196 | 151/202 91 223/236 5196 | YES | B / buf 1 / memo 0 / 2026-11-29 05:53:46 |
## What the table says

- Four fixed arms do NOT change the picture: mooncake-v2-dedup, lmcache-v2-dedup, attentionstore-prefetch-livefix, kvflow-prefetch-livefix (and plain mooncake-v2 fix-ON) all sit at cbd 49 (the device-only floor, 0.3712 x 132), robot cloud on-time 5 to 6 of 132, SS 19 to 27 of 357, dashcam 800 to 840: each equal to its broken twin within single-run noise (cbd 0, SS -5 to +4, dash -4 to +33). Their TTFT median reaches 133 to 190 s by minute 6 and 254 to 315 s by minute 12: the seed-4 prefix-cache cliff. The fix removed harness failures (crash, 1.29M-action log, wire_extra 42 to 48 s down to 29 to 33 ms), not the collapse. Two of them also hit the shared 1,200 GPU-s budget (attentionstore-livefix at 668 s, kvflow-livefix at 761 s, lmcache-v2-dedup at 995 s).
- Three fixed arms do change the numbers, but not toward cand-tl on the headline: eco-llm-slo (rob_ot 105, SS 251, dash 8,798 vs twin 6 / 32 / 833; FAIR share 0.311 vs 0.061) and mooncake-v3 (28 / 237 / 5,838; FAIR 0.419) leave the collapse; streamscout-prompted (cbd 37) is partial (rob_ot 29, SS 117, dash 3,956, TTFT rises from minute 15).
- cbd is the wrong summary for those: eco-llm-slo cbd 27 is BELOW the collapsed arms' 49 and below the device floor, because 105 on-time cloud answers carry mostly RECENT-window context (cloud recall accuracy without history about 0.21 vs device 0.26 to 0.37) and displace the device answer. It scores -22 vs its twin (flag) while SS, dashcam and FAIR rise 8x. cand-tl stays far ahead on robot cbd (84 vs 27 to 55) and on FAIR share (0.962 vs 0.05 to 0.42); eco-llm-slo (8,798) exceeds cand-tl's committed dashcam 8,621.
- mooncake-v3 cbd 55 is within 30 of cand-tl 84 (-29) and of fix-ON 81 (-26) but NOT of fix-OFF 87 (-32): the flag depends on which reference is used. Its gain over twin is dashcam and SS bought by shedding 17.4% of monitor windows (submitted_monitor 9,716 vs 11,764).
- Old streamscout twin (cbd 18, rob_ot 132, SS 357, dash 9,119, FAIR 0.379) was a placeholder-answer arm (on-time but wrong): its FAIR share is an artefact of crediting on-time cloud delivery, so the fixed-vs-twin FAIR drop (0.133 vs 0.379) is not a regression; cbd +19 is the honest delta (just under the 20 flag).
- All comparisons are single runs at a metastable boundary: eco-llm-slo and mooncake-v3 survive because of about 15% less minute-2 load; cell-to-cell cand-tl cbd spans 81 to 87 on the same config.

## Gaps (not computed)

- cand-tl format-B twins `_qp_actionfix_off` (87) and `_qp_actionfix` (81): not on origin; only cbd from the loop log. SS, dash, rob_ot, FAIR for them NOT COMPUTED. Fix-off 87 / fix-on 81 are used only as reference numbers.
- FAIR share is my per-cell recomputation (robot + SS only, v2 table, no dashcam term, no bootstrap CI), not an official scorer output; dashcam FAIR term not included. Oracle terms per cell: robot_rows 132, ss_rows 357, oracle_abs = 75.783 (v2).
- Raw decision.jsonl size for lmcache-v2-dedup and all broken twins: not computed (not on origin; log has it only for the other fixed cells). 72.6% ended-session figure (kvflow) and `reask on-time 1` quoted from the loop log, not recomputed. Per-arm TTFT is survivor-only. Broken-twin counters for old mooncake and lmcache: STUB_EVIDENCE_LOST (not recoverable). `lmcache-v2` pre-fix crashed cell and the pre-fix `mooncake-v2` crash: INVALID, not cited.
- No seed repeats: no CI on any delta.
- Held-out: 13 of 16 cells match the user's numbers exactly; the first three do not (confidence-cascade, llf, simplestream n16 s1 L3): origin has the 18:23 / 14:54 / 15:39 evening cells (they match the loop log, no harness.json), so the 00:30 catch-up versions of those three are either not pushed or differ.
