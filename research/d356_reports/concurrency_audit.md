# D356 concurrency audit (existing logs only; no runs; no cell status changed)

Requested by the user 2026-11-30 (addition to the 10:25 rulings). Written 10:33 host time. Scope: every D356 cell whose server started on or after 2026-11-29 14:51 (queue B start) and that is committed on origin/main or origin/overnight-results-b: **106 cells (54 queue A, 52 queue B), 2 invalid**. Cells still running or not yet pushed (queue B cell 52 and its rerun, queue A cells 76 onward, queue B cell 53 onward) are NOT in this audit; they will be added when pushed.

## Definitions and how each quantity was obtained

- **Lateness** = `lateness_detail.jsonl.gz`, one row per scheduled emulator event, `lateness_ms` = actual minus due time. p50, p99 and max are over all events of the cell (n 37,000 to 130,000 per cell). The validity bar (50 ms) is on the p99 (`cell.json` `run_valid`); this audit never edits it.
- **Cell timing** = the cell's `.stdout` lines `[HH:MM:SS] starting vLLM server` (date from the server log name), `server up`, and `server stopped`. The first tick of the cell (run t = 0) is NOT in any file: it is taken as `server up` + 3.5 s (the committed stopped-minus-up-minus-wall_s is 6.7 s median, range about 6 to 9 s, so the first tick is known to about +-4 s). `host_load.jsonl.gz` starts at the server start, not at the first tick: an earlier note in the loop log used it as the 'cell start' and so placed the seed-5 outage reconnects 30 to 60 s after the other queue's cell start; the corrected placement is in section 4.
- **Other-queue start window** (the user's definition): from the other queue's server start to its first tick (about 65 to 70 s). A cell is **overlapping** if any such window intersects its own run [first tick, first tick + wall_s]; the overlap window is given in seconds of this cell's own t. Cells of the same queue never overlap by construction.
- Registers: all numbers are observed per-cell values; the group statistics are medians over cells with the 90th percentile and the maximum; each group is a handful to a few dozen cells, **single runs, no confidence intervals**.

## 1. Headline comparison, overlapping against non-overlapping (outage cells excluded: their p99 is set by the reconnect burst, section 4)

| group | cells | p99 median (ms) | p99 q90 | p99 max | max-lateness median (ms) | max q90 | max max |
|---|---|---|---|---|---|---|---|
| overlapping (other queue's start window inside the run) | 83 | 0.17 | 0.19 | 0.21 | 58.9 | 128.5 | 1254.9 |
| non-overlapping | 15 | 0.18 | 0.25 | 0.25 | 54.3 | 324.8 | 766.1 |

Reading: the p99 is the same to two decimals in both groups (about 0.17 to 0.20 ms): the other queue's server start and first tick do not move the p99 of any non-outage cell. The max lateness (tens of ms) is a few events per cell and is dominated by other causes (section 3). The non-overlapping group is 15 cells, almost all queue A cells run while queue B was idle or offset (the early seed-4 fleet and composition cells), so the two groups also differ in condition (fleet size, arm mix).

## 2. Within condition (conditions that have both overlapping and non-overlapping cells)

| condition (arm removed) | overlapping: n, p99 med, max-lat med | non-overlapping: n, p99 med, max-lat med |
|---|---|---|
| n16_s4_1200s_h27_3t_L4_epg_rq30_d356 | 1, 0.18, 45.3 | 2, 0.19, 44.8 |
| n20_s4_1200s_h27_3t_L3_epg_rq30_d356 | 3, 0.17, 43.5 | 1, 0.16, 324.8 |
| n20_s5_1200s_h27_3t_c3-11-2_L3_epg_rq30_d356 | 2, 0.13, 20.7 | 1, 0.13, 51.9 |
| n24_s4_1200s_h27_3t_L3_epg_rq30_d356 | 3, 0.18, 61.6 | 1, 0.18, 766.1 |

4 of 37 conditions have both kinds of cell, mostly with n = 1 to 3 per side: at most a descriptive check. The overlapping and non-overlapping p99 agree within 0.1 ms in every row. Max-lateness differences go in both directions (the larger values are the simplestream and fleet cells, whose max is set by saturation, not by the other queue).

## 3. Valid cells whose max lateness exceeds 25 ms (93 of 104 valid cells)

Events above 25 ms in these cells: 486 outside the outage reconnect bucket (due 700 to 800 s of the outage cells); **22 (4.5%) of them fall inside the other queue's server-start-to-first-tick window, against 3.6% of run time covered by those windows**; widening the window to the other queue's first 120 s after its first tick: 59 events (12.1%) against 8.5% of run time. So outside the reconnect burst the late events are not concentrated in the other queue's start window; the large majority (2,571 of 2,939) of all events above 25 ms in the 700 to 800 s bucket are the outage reconnects of section 4.

Per cell (event kinds above 25 ms with counts; first and last event time in the cell's own t; the three worst events as kind@t = ms; overlap windows of the other queue in the cell's own t):

| queue | cell | max ms | n>25 | kinds | t first-last (s) | worst three | other-queue start window (s) |
|---|---|---|---|---|---|---|---|
| A | simplestream_n32_s4_L3_epg_rq30_d356 | 1254.9 | 21 | answer_delivered 14, history_arrived 2, history_batch 2, frame_arrived 2, question_arrived 1 | 516-649 | answer_delivered@559=1255; answer_delivered@516=1094; history_arrived@649=92 | 1200-1203 |
| B | simplestream_n24_s5_L3_epg_rq30_d356 | 864.5 | 8 | frame_arrived 4, history_batch 2, answer_delivered 1, history_arrived 1 | 161-975 | answer_delivered@484=864; frame_arrived@161=84; history_batch@975=79 | 574-642 |
| A | simplestream_n24_s4_L3_epg_rq30_d356 | 766.1 | 12 | answer_delivered 7, frame_arrived 4, history_arrived 1 | 163-969 | answer_delivered@446=766; answer_delivered@333=519; frame_arrived@163=73 | - |
| B | simplestream_n20_s5_L3_epg_rq30_d356 | 615.5 | 4 | history_arrived 1, monitor_opportunity 1, history_batch 1, answer_delivered 1 | 335-499 | answer_delivered@499=616; history_arrived@335=57; monitor_opportunity@335=53 | 260-328 |
| B | lmcache-v3_n16_s5_L3_epg_rq30_d356 | 545.7 | 3 | answer_delivered 3 | 653-1021 | answer_delivered@1021=546; answer_delivered@653=405; answer_delivered@722=330 | 120-184 |
| B | always-cloud-fcfs_n16_s5_L3_epg_rq30_d356 | 439.3 | 26 | answer_delivered 24, frame_arrived 2 | 80-741 | answer_delivered@741=439; answer_delivered@80=38; answer_delivered@660=38 | 112-180 |
| B | confidence-cascade_n32_s5_L3_epg_rq30_d356 | 422.5 | 6 | answer_delivered 3, frame_arrived 3 | 512-838 | answer_delivered@838=422; answer_delivered@566=212; answer_delivered@512=166 | 0-20 |
| B | mooncake-v2-dedup_n16_s5_L3_epg_rq30_d356 | 354.5 | 5 | answer_delivered 4, monitor_opportunity 1 | 422-924 | answer_delivered@924=354; answer_delivered@562=84; monitor_opportunity@640=55 | 68-136 |
| A | simplestream_n20_s4_L3_epg_rq30_d356 | 324.8 | 3 | monitor_opportunity 2, answer_delivered 1 | 300-338 | answer_delivered@300=325; monitor_opportunity@338=44; monitor_opportunity@338=34 | - |
| B | simplestream_n32_s5_L3_epg_rq30_d356 | 237.7 | 14 | answer_delivered 6, monitor_opportunity 3, frame_arrived 3, history_batch 1, history_arrived 1 | 93-670 | answer_delivered@155=238; answer_delivered@93=103; monitor_opportunity@670=99 | 566-634 |
| B | covex-v6-fair-final-cand-tl_n20_s5_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t4010_link_qp_d356 | 175.4 | 149 | history_arrived 143, history_batch 4, question_arrived 1, monitor_opportunity 1 | 701-1040 | history_arrived@701=175; history_arrived@701=175; history_arrived@701=167 | 590-657 |
| B | covex-v6-fair-final-cand-tl_n32_s5_L3_epg_rq30_qp_d356 | 128.5 | 13 | monitor_opportunity 4, frame_arrived 3, history_batch 2, history_arrived 2, answer_delivered 2 | 744-744 | history_batch@744=128; monitor_opportunity@744=111; monitor_opportunity@744=110 | 0-62 |
| B | attentionstore-prefetch-livefix_n16_s5_L3_epg_rq30_d356 | 127.3 | 3 | answer_delivered 2, history_arrived 1 | 280-656 | answer_delivered@406=127; history_arrived@656=43; answer_delivered@280=42 | 118-185 |
| A | llf_n16_s4_c1-0-0_L3_epg_rq30_d356 | 111.6 | 11 | monitor_opportunity 4, frame_arrived 4, answer_delivered 3 | 99-842 | monitor_opportunity@99=112; frame_arrived@99=97; answer_delivered@842=84 | - |
| A | covex-v6-fair-final-cand-tl_n32_s4_L3_epg_rq30_loo-nq_d356 | 105.9 | 11 | history_batch 3, answer_delivered 2, history_arrived 2, frame_arrived 1, monitor_opportunity 1, session_start 1, recall_question 1 | 1-773 | frame_arrived@773=106; answer_delivered@773=100; answer_delivered@773=99 | - |
| A | covex-v6-fair-final-cand-tl_n16_s4_c1-0-0_L3_epg_rq30_qp_d356 | 104.4 | 12 | frame_arrived 5, answer_delivered 5, monitor_opportunity 2 | 105-1150 | frame_arrived@783=104; frame_arrived@105=90; answer_delivered@783=87 | - |
| A | covex-v6-fair-final-cand-tl_n32_s4_L3_epg_rq30_qp_d356 | 103.5 | 11 | frame_arrived 4, answer_delivered 3, monitor_opportunity 3, history_arrived 1 | 727-750 | history_arrived@750=104; monitor_opportunity@750=102; frame_arrived@750=84 | 1056-1124 |
| B | covex-v6-fair-final-cand-tl_n24_s5_L3_epg_rq30_qp_d356 | 103.2 | 9 | frame_arrived 4, monitor_opportunity 3, history_arrived 1, answer_delivered 1 | 226-1143 | monitor_opportunity@1100=103; frame_arrived@1100=82; frame_arrived@226=78 | 0-16 |
| B | covex-v6-fair-final-cand-tl_n32_s5_L3_epg_rq30_loo-nq_d356 | 102.8 | 7 | frame_arrived 2, answer_delivered 2, history_arrived 1, history_batch 1, monitor_opportunity 1 | 775-1180 | frame_arrived@775=103; history_arrived@775=78; history_batch@775=50 | 0-53 |
| B | covex-v6-fair-final-loo-noplantl_n32_s5_L3_epg_rq30_qp_d356 | 101.3 | 8 | answer_delivered 4, frame_arrived 2, history_batch 1, history_arrived 1 | 772-866 | frame_arrived@772=101; history_batch@772=100; frame_arrived@772=75 | 0-34 |
| A | llf_n32_s4_L3_epg_rq30_d356 | 100.8 | 10 | monitor_opportunity 3, frame_arrived 3, answer_delivered 1, history_batch 1, session_end 1, history_arrived 1 | 778-815 | history_batch@815=101; monitor_opportunity@815=81; frame_arrived@815=80 | 1040-1108 |
| B | confidence-cascade_n24_s5_L3_epg_rq30_d356 | 94.2 | 5 | answer_delivered 2, frame_arrived 1, history_arrived 1, session_end 1 | 105-1082 | history_arrived@1059=94; session_end@1059=57; frame_arrived@212=56 | 0-16 |
| A | confidence-cascade_n24_s4_L3_epg_rq30_d356 | 92.2 | 7 | frame_arrived 4, monitor_opportunity 1, history_batch 1, answer_delivered 1 | 213-1070 | frame_arrived@1070=92; frame_arrived@1070=89; frame_arrived@1070=58 | 1068-1135 |
| B | mooncake-v3_n32_s5_L3_epg_rq30_d356 | 90.3 | 3 | frame_arrived 2, history_arrived 1 | 6-819 | history_arrived@6=90; frame_arrived@819=57; frame_arrived@819=30 | 0-14 |
| A | covex-v6-fair-final-cand-tl_n32_s4_L3_epg_rq30_qp_aa_d356 | 89.1 | 8 | answer_delivered 3, frame_arrived 3, monitor_opportunity 2 | 513-1027 | frame_arrived@764=89; frame_arrived@764=75; frame_arrived@764=68 | 1166-1203 |
| A | mooncake-v3_n16_s4_L2.5_epg_rq30_d356 | 87.9 | 5 | answer_delivered 4, history_arrived 1 | 640-1164 | answer_delivered@917=88; answer_delivered@1164=46; answer_delivered@972=41 | 572-637 |
| B | simplestream_n16_s5_L3_epg_rq30_d356 | 87.2 | 4 | answer_delivered 3, history_batch 1 | 550-1127 | answer_delivered@1076=87; answer_delivered@1127=39; history_batch@550=38 | 78-146 |
| B | mooncake_n16_s5_L3_epg_rq30_d356 | 86.8 | 5 | answer_delivered 4, frame_arrived 1 | 620-1143 | answer_delivered@1038=87; answer_delivered@1143=50; frame_arrived@620=47 | 66-133 |
| A | covex-v6-fair-final-loo-noplantl_n32_s4_L3_epg_rq30_qp_d356 | 84.4 | 10 | monitor_opportunity 3, history_batch 2, frame_arrived 2, history_arrived 2, answer_delivered 1 | 773-870 | history_batch@773=84; frame_arrived@773=83; monitor_opportunity@773=76 | 1170-1202 |
| A | covex-v6-fair-final-loo-noadm_n32_s4_L3_epg_rq30_qp_d356 | 83.8 | 10 | answer_delivered 7, monitor_opportunity 2, history_batch 1 | 0-780 | monitor_opportunity@780=84; answer_delivered@780=68; answer_delivered@780=66 | 1198-1203 |
| B | covex-v6-fair-final-cand-tl_n32_s5_L3_epg_rq30_qp_aa_d356 | 83.6 | 6 | monitor_opportunity 2, history_arrived 1, history_batch 1, frame_arrived 1, answer_delivered 1 | 767-767 | history_arrived@767=84; answer_delivered@767=58; history_batch@767=55 | 0-33 |
| A | confidence-cascade_n32_s4_L3_epg_rq30_d356 | 83.1 | 7 | history_arrived 2, answer_delivered 2, frame_arrived 2, monitor_opportunity 1 | 0-789 | monitor_opportunity@789=83; history_arrived@789=80; frame_arrived@789=73 | 1042-1109 |
| A | confidence-cascade_n16_s4_c1-0-0_L3_epg_rq30_d356 | 83.1 | 18 | answer_delivered 12, monitor_opportunity 4, frame_arrived 2 | 87-811 | monitor_opportunity@811=83; frame_arrived@811=75; answer_delivered@87=74 | - |
| A | mooncake-v3_n16_s4_c1-0-0_L3_epg_rq30_d356 | 82.5 | 4 | monitor_opportunity 2, frame_arrived 2 | 100-853 | frame_arrived@853=82; monitor_opportunity@100=68; frame_arrived@853=52 | - |
| B | llf_n32_s5_L3_epg_rq30_d356 | 78.1 | 14 | frame_arrived 4, history_arrived 4, monitor_opportunity 3, answer_delivered 1, history_batch 1, question_arrived 1 | 6-806 | history_batch@806=78; history_arrived@806=72; frame_arrived@806=72 | 0-15 |
| B | mooncake-v3_n16_s5_kv0.5r_h0.5_L3_epg_rq30_d356 | 73.2 | 9 | answer_delivered 7, history_arrived 1, frame_arrived 1 | 636-1104 | history_arrived@636=73; answer_delivered@636=54; answer_delivered@636=54 | 566-634 |
| B | b7-edf-feasibility_n16_s5_L3_epg_rq30_d356 | 73.1 | 4 | answer_delivered 3, history_arrived 1 | 622-1030 | answer_delivered@944=73; history_arrived@622=44; answer_delivered@1030=41 | 108-176 |
| B | llf_n24_s5_L3_epg_rq30_d356 | 70.2 | 5 | answer_delivered 2, history_batch 1, monitor_opportunity 1, frame_arrived 1 | 227-1150 | monitor_opportunity@1100=70; answer_delivered@893=61; answer_delivered@1150=58 | 0-17 |
| B | covex-v6-fair-final_n16_s5_L3_epg_rq30_d356 | 64.2 | 3 | answer_delivered 2, frame_arrived 1 | 185-1193 | answer_delivered@185=64; frame_arrived@646=61; answer_delivered@1193=50 | 116-183 |
| B | covex-v6-fair-final-loo-noadm_n32_s5_L3_epg_rq30_qp_d356 | 64.1 | 6 | answer_delivered 3, history_batch 2, history_arrived 1 | 780-1159 | history_batch@780=64; answer_delivered@1159=60; history_batch@780=57 | 0-44 |
| A | covex-v6-fair-final-cand-tl_n24_s4_L3_epg_rq30_qp_d356 | 63.4 | 5 | frame_arrived 2, history_arrived 2, answer_delivered 1 | 208-1018 | history_arrived@1018=63; frame_arrived@208=56; history_arrived@208=51 | 1080-1148 |
| B | llf_n16_s5_L3_epg_rq30_d356 | 63.4 | 3 | monitor_opportunity 2, answer_delivered 1 | 632-812 | monitor_opportunity@632=63; answer_delivered@812=32; monitor_opportunity@632=29 | 96-164 |
| B | covex-v6-fair-final-cand-tl_n20_s5_c3-11-2_L3_epg_rq30_qp_d356 | 63.2 | 2 | frame_arrived 2 | 1184-1184 | frame_arrived@1184=63; frame_arrived@1184=45 | 112-179 |
| A | covex-v6-fair-final-cand-tl_n20_s4_L3_epg_rq30_qp_d356 | 62.8 | 6 | answer_delivered 2, frame_arrived 2, monitor_opportunity 1, history_batch 1 | 386-496 | monitor_opportunity@386=63; answer_delivered@386=59; history_batch@386=59 | 1094-1161 |
| A | llf_n16_s4_kv0.5r_h0.5_L3_epg_rq30_d356 | 62.5 | 6 | frame_arrived 2, history_arrived 1, history_batch 1, monitor_opportunity 1, answer_delivered 1 | 669-1104 | history_arrived@669=62; history_batch@669=46; monitor_opportunity@669=44 | 1044-1111 |
| A | llf_n24_s4_L3_epg_rq30_d356 | 61.6 | 1 | monitor_opportunity 1 | 226-226 | monitor_opportunity@226=62 | 1064-1131 |
| B | mooncake-v3_n16_s5_L3_epg_rq30_d356 | 61.0 | 6 | answer_delivered 3, frame_arrived 1, monitor_opportunity 1, history_arrived 1 | 635-1176 | frame_arrived@635=61; answer_delivered@1176=40; monitor_opportunity@635=38 | 70-137 |
| B | mooncake-v3_n24_s5_L3_epg_rq30_d356 | 59.9 | 4 | monitor_opportunity 2, history_batch 1, frame_arrived 1 | 230-1122 | monitor_opportunity@230=60; monitor_opportunity@230=52; history_batch@1122=50 | 0-14 |
| A | llf_n16_s4_L1.5_epg_rq30_d356 | 59.8 | 7 | answer_delivered 6, history_arrived 1 | 280-1185 | answer_delivered@623=60; history_arrived@623=47; answer_delivered@280=43 | 594-659 |
| A | mooncake-v3_n16_s4_L1.5_epg_rq30_d356 | 58.9 | 12 | answer_delivered 9, frame_arrived 2, history_batch 1 | 336-1180 | answer_delivered@624=59; answer_delivered@624=58; answer_delivered@624=58 | 584-652 |
| B | covex-v6-fair-final-cand-tl_n16_s5_L3_epg_rq30_qp_d356 | 58.2 | 7 | answer_delivered 3, frame_arrived 3, monitor_opportunity 1 | 909-914 | frame_arrived@914=58; monitor_opportunity@914=41; answer_delivered@914=36 | 64-132 |
| B | covex-v6-fair-final-p0b_n16_s5_L3_epg_rq30_d356 | 58.0 | 4 | answer_delivered 3, monitor_opportunity 1 | 644-1033 | monitor_opportunity@644=58; answer_delivered@1033=42; answer_delivered@936=37 | 118-185 |
| A | confidence-cascade_n20_s4_L3_epg_rq30_d356 | 56.8 | 1 | monitor_opportunity 1 | 413-413 | monitor_opportunity@413=57 | 1086-1154 |
| A | confidence-cascade_n16_s4_L4_epg_rq30_d356 | 54.3 | 2 | monitor_opportunity 1, frame_arrived 1 | 724-724 | monitor_opportunity@724=54; frame_arrived@724=36 | - |
| A | mooncake-v3_n24_s4_L3_epg_rq30_d356 | 53.3 | 3 | monitor_opportunity 2, frame_arrived 1 | 231-1126 | frame_arrived@231=53; monitor_opportunity@1126=27; monitor_opportunity@1126=27 | 1074-1142 |
| A | covex-v6-fair-final-cand-tl_n16_s4_L2.5_epg_rq30_qp_d356 | 53.1 | 3 | answer_delivered 2, frame_arrived 1 | 634-634 | answer_delivered@634=53; answer_delivered@634=52; frame_arrived@634=44 | 586-651 |
| B | edf_n16_s5_L3_epg_rq30_d356 | 52.6 | 4 | answer_delivered 3, history_arrived 1 | 313-994 | answer_delivered@313=53; history_arrived@672=40; answer_delivered@966=30 | 88-156 |
| A | mooncake-v3_n20_s4_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_d356 | 51.9 | 1 | answer_delivered 1 | 688-688 | answer_delivered@688=52 | 1038-1106 |
| B | covex-v6-fair-final-noplan_n20_s5_c3-11-2_L3_epg_rq30_d356 | 51.9 | 2 | answer_delivered 1, frame_arrived 1 | 756-756 | answer_delivered@756=52; frame_arrived@756=49 | - |
| B | llf_n20_s5_L3_epg_rq30_d356 | 51.3 | 4 | answer_delivered 3, history_batch 1 | 408-1171 | history_batch@408=51; answer_delivered@1171=50; answer_delivered@1030=49 | 0-21 |
| A | llf_n20_s4_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_d356 | 50.9 | 1 | answer_delivered 1 | 698-698 | answer_delivered@698=51 | - |
| A | confidence-cascade_n20_s4_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_d356 | 49.1 | 1 | frame_arrived 1 | 775-775 | frame_arrived@775=49 | 1038-1109 |
| A | covex-v6-fair-final-cand-tl_n16_s4_L4_epg_rq30_qp_d356 | 49.0 | 3 | answer_delivered 2, monitor_opportunity 1 | 641-1103 | monitor_opportunity@641=49; answer_delivered@1103=45; answer_delivered@773=27 | 550-617 |
| B | confidence-cascade_n20_s5_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t4010_link_d356 | 47.4 | 28 | history_arrived 28 | 702-702 | history_arrived@702=47; history_arrived@702=47; history_arrived@702=47 | 616-683 |
| B | confidence-cascade_n16_s5_L3_epg_rq30_d356 | 46.8 | 1 | history_batch 1 | 719-719 | history_batch@719=47 | 82-150 |
| A | mooncake-v3_n16_s4_c3-11-2_L3_epg_rq30_d356 | 46.4 | 2 | frame_arrived 1, history_arrived 1 | 1135-1135 | frame_arrived@1135=46; history_arrived@1135=42 | 1176-1201 |
| A | covex-v6-fair-final-cand-tl_n16_s4_L1.5_epg_rq30_qp_d356 | 46.4 | 4 | answer_delivered 3, monitor_opportunity 1 | 640-1194 | answer_delivered@640=46; monitor_opportunity@640=46; answer_delivered@640=45 | - |
| A | covex-v6-fair-final-cand-tl_n20_s4_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_qp_d356 | 46.1 | 3 | monitor_opportunity 1, question_arrived 1, history_arrived 1 | 698-698 | monitor_opportunity@698=46; question_arrived@698=45; history_arrived@698=31 | 1042-1109 |
| A | mooncake-v3_n16_s4_L4_epg_rq30_d356 | 45.3 | 1 | history_arrived 1 | 655-655 | history_arrived@655=45 | 542-610 |
| A | llf_n16_s4_c3-11-2_L3_epg_rq30_d356 | 44.8 | 2 | history_arrived 1, answer_delivered 1 | 1129-1129 | history_arrived@1129=45; answer_delivered@1129=38 | 1190-1201 |
| A | confidence-cascade_n16_s4_L1.5_epg_rq30_d356 | 43.9 | 2 | history_arrived 1, frame_arrived 1 | 724-724 | history_arrived@724=44; frame_arrived@724=36 | 588-656 |
| B | eco-llm-slo_n16_s5_L3_epg_rq30_d356 | 43.7 | 5 | answer_delivered 3, history_batch 1, frame_arrived 1 | 621-1074 | history_batch@621=44; frame_arrived@621=36; answer_delivered@1059=34 | 74-141 |
| A | llf_n20_s4_L3_epg_rq30_d356 | 43.5 | 4 | monitor_opportunity 2, answer_delivered 2 | 412-678 | monitor_opportunity@412=44; monitor_opportunity@412=33; answer_delivered@678=31 | 1084-1151 |
| B | covex-v6-fair-final-noplan_n16_s5_L3_epg_rq30_d356 | 43.4 | 3 | answer_delivered 2, history_arrived 1 | 643-781 | answer_delivered@643=43; history_arrived@643=40; answer_delivered@781=26 | 112-179 |
| B | covex-v6-fair-final-noplan_n16_s5_kv0.5r_h0.5_L3_epg_rq30_d356 | 43.1 | 3 | answer_delivered 2, history_batch 1 | 669-1002 | history_batch@669=43; answer_delivered@702=33; answer_delivered@1002=26 | 0-20 |
| B | covex-v6-fair-final-cand-tl_n16_s5_kv0.5r_h0.5_L3_epg_rq30_qp_d356 | 41.9 | 3 | session_end 1, frame_arrived 1, answer_delivered 1 | 663-768 | session_end@663=42; frame_arrived@663=36; answer_delivered@768=30 | 0-3 |
| B | covex-v6-fair-final-cand-tl_n20_s5_L3_epg_rq30_qp_d356 | 41.6 | 1 | answer_delivered 1 | 1136-1136 | answer_delivered@1136=42 | 0-33 |
| A | llf_n16_s4_L2.5_epg_rq30_d356 | 41.1 | 3 | monitor_opportunity 1, frame_arrived 1, answer_delivered 1 | 652-982 | answer_delivered@982=41; monitor_opportunity@652=32; frame_arrived@652=28 | 566-633 |
| B | covex-v6-fair-final-p0b_n16_s5_kv0.5r_h0.5_L3_epg_rq30_d356 | 40.3 | 3 | monitor_opportunity 2, answer_delivered 1 | 678-1024 | monitor_opportunity@678=40; answer_delivered@1024=30; monitor_opportunity@678=25 | 0-57 |
| B | mooncake-v3_n20_s5_L3_epg_rq30_d356 | 39.0 | 2 | monitor_opportunity 1, answer_delivered 1 | 413-722 | monitor_opportunity@413=39; answer_delivered@722=26 | 0-26 |
| B | streamscout-prompted-uni25_n16_s5_L3_epg_rq30_d356 | 38.8 | 4 | monitor_opportunity 2, frame_arrived 1, answer_delivered 1 | 620-796 | answer_delivered@796=39; monitor_opportunity@620=37; monitor_opportunity@620=36 | 114-177 |
| B | llf_n16_s5_kv0.5r_h0.5_L3_epg_rq30_d356 | 38.6 | 2 | answer_delivered 2 | 1040-1091 | answer_delivered@1091=39; answer_delivered@1040=37 | 588-656 |
| B | covex-v6-fair-final-p0b_n20_s5_c3-11-2_L3_epg_rq30_d356 | 38.1 | 2 | frame_arrived 1, history_batch 1 | 748-748 | frame_arrived@748=38; history_batch@748=36 | 0-23 |
| A | covex-v6-fair-final-cand-tl_n16_s4_c3-11-2_L3_epg_rq30_qp_d356 | 37.2 | 2 | history_arrived 1, frame_arrived 1 | 1115-1115 | history_arrived@1115=37; frame_arrived@1115=36 | 1168-1202 |
| A | mooncake-v3_n20_s4_L3_epg_rq30_d356 | 36.0 | 2 | monitor_opportunity 1, answer_delivered 1 | 415-1031 | monitor_opportunity@415=36; answer_delivered@1031=33 | 1088-1155 |
| A | llf_n16_s4_L4_epg_rq30_d356 | 35.3 | 3 | answer_delivered 2, frame_arrived 1 | 656-1039 | frame_arrived@656=35; answer_delivered@1039=34; answer_delivered@774=29 | - |
| A | confidence-cascade_n16_s4_kv0.5r_h0.5_L3_epg_rq30_d356 | 34.6 | 1 | history_batch 1 | 724-724 | history_batch@724=35 | 1040-1107 |
| A | covex-v6-fair-final-cand-tl_n16_s4_c0-0-1_L3_epg_rq30_qp_d356 | 33.1 | 1 | history_arrived 1 | 121-121 | history_arrived@121=33 | - |
| A | confidence-cascade_n16_s4_L2.5_epg_rq30_d356 | 33.1 | 2 | history_arrived 1, question_arrived 1 | 724-724 | history_arrived@724=33; question_arrived@724=32 | 566-633 |
| A | mooncake-v3_n16_s4_kv0.5r_h0.5_L3_epg_rq30_d356 | 31.5 | 1 | frame_arrived 1 | 655-655 | frame_arrived@655=32 | 1038-1105 |
| B | confidence-cascade_n16_s5_kv0.5r_h0.5_L3_epg_rq30_d356 | 30.1 | 1 | frame_arrived 1 | 720-720 | frame_arrived@720=30 | 576-645 |
| B | covex-v6-fair-final_n16_s5_kv0.5r_h0.5_L3_epg_rq30_d356 | 28.0 | 1 | history_batch 1 | 671-671 | history_batch@671=28 | 0-50 |
| B | confidence-cascade_n20_s5_L3_epg_rq30_d356 | 26.3 | 1 | answer_delivered 1 | 909-909 | answer_delivered@909=26 | 0-21 |

## 4. The eight outage cells: where the reconnect falls against the other queue (corrected placement)

Reconnect = first tick + 701 s (seed 5, t0 401 s) or + 922 s (seed 4, t0 622 s). 'Other srv' and 'other tick' are the other queue's most recent server start and first tick before the reconnect.

| queue | arm | seed | valid | p99 ms | max ms | events >50 ms | reconnect (host time) | reconnect minus other server start (s) | reconnect minus other first tick (s) |
|---|---|---|---|---|---|---|---|---|---|
| A | covex-v6-fair-final-cand-tl | 4 | yes | 20.52 | 46.1 | 0 | 20:32:45 | +1168 | +1101 |
| A | mooncake-v3 | 4 | yes | 20.16 | 51.9 | 1 | 20:54:17 | +1172 | +1105 |
| A | confidence-cascade | 4 | yes | 19.58 | 49.1 | 0 | 21:15:48 | +1174 | +1107 |
| A | llf | 4 | yes | 12.51 | 50.9 | 1 | 21:37:16 | +1172 | +1101 |
| B | covex-v6-fair-final-cand-tl | 5 | yes | 20.13 | 175.4 | 125 | 08:38:28 | +112 | +44 |
| B | mooncake-v3 | 5 | **NO** | 84.34 | 86.2 | 1121 | 08:59:58 | +108 | +41 |
| B | mooncake-v3  (rerun) | 5 | **NO** | 78.98 | 80.7 | 1104 | 09:21:15 | +90 | +23 |
| B | confidence-cascade | 5 | yes | 19.33 | 47.4 | 0 | 09:42:43 | +86 | +18 |

Reading (descriptive; no cell status changed): the four seed-5 outage cells all reconnect **18 to 44 s after the other queue's first tick** (86 to 112 s after its server start), i.e. in the first minute of the other queue's run; the four seed-4 outage cells reconnect about 1,100 s after the other queue's last first tick (the other queue's next start is about 2 minutes later), outside both windows. Seed-5 results: mooncake-v3 invalid twice (+41 s and +23 s), cand-tl valid but with 125 late events and max 175 ms (+44 s), confidence-cascade valid with 0 late events (+18 s, the closest to the other queue's start). The placement is consistent with the cross-queue hypothesis, and the host-load record at the reconnect instant does NOT separate the invalid from the valid runs (the other queue's startup CPU spike ends 10 to 130 s before the reconnect in every seed-5 cell; see `outage_lateness_impact.md` section 3), and it does not separate it from an arm effect: confidence-cascade sits closest to the other queue's start and shows no lateness. llf (cell 52) is not yet in the audit.

## 5. What this audit does and does not show

**UPDATE 13:20 (user ruling): the cross-queue interference hypothesis tested in section 4 is REJECTED.** Two `mooncake-v3` seed-5 outage runs on queue B alone (queue A stopped, host idle) were invalid with the same lateness (p99 78.73 and 77.30 ms against 84.34 and 78.99 ms with queue A running). The placement of the seed-5 reconnects after the other queue's first tick (section 4) is therefore a coincidence of the 10 to 11 minute offset, not the cause. Cause as ruled: harness event-loop lateness on the reconnect burst, arm-dependent, mechanism unverified. See `outage_lateness_impact.md`.

- Shows: for non-outage cells the other queue's start window has no visible effect on p99 (identical to two decimals) and does not concentrate the late events; for outage cells the seed-5 reconnects all fall in the other queue's first minute while the seed-4 ones do not.
- Does not show: that the other queue causes the seed-5 outage lateness (the arms differ in sensitivity at the same offset); the two `_solo` reruns on queue B alone are the designed test.
- Limits: first-tick time is inferred (+-4 s); `host_load` is a host-wide sample, not attributed per queue beyond the `other_top` field; cells not yet on origin are missing.
