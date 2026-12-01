# Leave-one-out ablation at n32 (D356 addendum): design, status and what is NOT separable

STATUS: seeds 4 and 5 complete (5 cells each, scored with figdata.cell_core); seed 7 pending (queued after seeds 4 and 5, about Tuesday). Results are added per seed.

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


## RESULTS, seed 5 (n32 `_L3_epg_rq30`; 905 units = 193 robot + 712 SS; device floor 424; queue B, GPU 3, 00:15 to 02:03 host time; all cells valid)
Units: 193 robot + 712 SS = 905; device floor 424 (pooled minus gain: 517 - 93); figdata.cell_core.
| cell | removed | robot | SS | pooled | gain over device | dashcam | n_err |
|---|---|---|---|---|---|---|---|
| full cand-tl `_qp` (the B3 cell) | none | 102/193 | 415/712 | 517 | +93 | 0.246 | 0 |
| cand-tl `_qp` A/A repeat | none | 101/193 | 416/712 | 517 | +93 | 0.244 | 1 |
| -qp (`_loo-nq`) | question-first uplink | 101/193 | 411/712 | 512 | +88 | 0.218 | 1 |
| -admission (`loo-noadm`) | load-aware admission B | 79/193 | 411/712 | 490 | +66 | 0.222 | 1 |
| -planner and tl (`loo-noplantl`) | planner AND tl | 101/193 | 408/712 | 509 | +85 | 0.254 | 0 |
A/A noise band at seed 5: 0 pooled points (517 vs 517; robot 102 vs 101; SS 415 vs 416; dashcam 0.246 vs 0.244). The seed-4 A/A band was 2 pooled points; with only one repeat pair per seed the band is a weak estimate. At seed 5: -qp (-5), -admission (-27) and -planner and tl (-8) all fall BELOW the full cell (outside a band of 0 to 2 points); -admission is the large one, in the DEGRADING direction: robot 79 vs 101 to 102, 23 fewer correct-by-deadline robot answers.
First-token latency and recall admission (`research/d356_reports/loo_n32_seed5_metrics.md`): minute-12 p90 (ms): full 962, A/A 951, -qp 1,437, -admission 1,714, -planner and tl 916; minute-3 p90: full 739, A/A 786, -qp 963, -admission 3,584 (a standing queue early), -planner and tl 748; recall admit / defer / reject: full 846 / 30 / 59, A/A 840 / 32 / 65, -qp 826 / 48 / 79, -admission 867 / 3 / 38, -planner and tl 834 / 40 / 71. Without admission at seed 5 the cell admitted more recalls to the cloud (867 vs 840 to 846), rejected fewer (38 vs 59 to 65) and its first-token latency rose (p90 3.6 s at minute 3, 1.7 s at minute 12): the pre-registered H1 direction (removing admission moves COVEX toward queueing) at this seed. Sanity checks (H100 counters): -admission la_arrival_evals = 0; -planner and tl state_decisions 0, state_deviations 0, state_touch_emitted 0, submitted_touch 0, KEEP_GPU_WARM and touch_* absent; -qp: no flag in the harness argv; live tl counters in full and A/A cells: touch_issued 5,457 and 5,359, touch_guard consulted / allowed 8 / 8 and 15 / 15, pb_resyncs 11,824 and 11,845.

## TWO SEEDS SIDE BY SIDE (gain over device, pooled): full cand-tl (A/A): seed 4 +91 (+93), seed 5 +93 (+93); -qp +95, +88; -admission +101, +66; -planner and tl +110, +85.
Differences vs full COVEX (mean of the two full cells per seed): -qp seed 4 +3, seed 5 -5; -admission seed 4 +9, seed 5 -27; -planner and tl seed 4 +18, seed 5 -8. THE SIGN OF EVERY REMOVAL'S EFFECT DIFFERS BETWEEN SEEDS 4 AND 5: no removal has a consistent direction across the two seeds, and the seed-4 improvement of removing the planner and tl (and admission) did not replicate at seed 5. Seed 7 (queued last) is the third seed; the per-seed mean difference with a 95% Student-t interval over three seeds (df 2, t = 4.303) is computed when it lands; with two seeds the interval is not informative (df 1, t = 12.7) and is not reported.


## First-token p90 by minute and the A/A spread per seed (user ruling 2026-11-30; full tables and CSV: `research/d356_reports/loo_n32_p90_by_minute.md`, `loo_n32_p90_by_minute.csv`)
## Task 2: first-token p90 (ms) by minute, leave-one-out cells (n32)

Definitions. TTFT = (t_first_token - t_submit) x 1000 from request.jsonl.gz, all request kinds; minute = floor(t_submit/60); p90 by linear interpolation over answered requests (m5.py / m.py). Every cell has n_answered >= 20 in all 20 minutes, so minutes 0-19 are shown. A/A diff = |full p90 - A/A p90| at that minute. Bold = removal p90 more than 3x max(full, A/A) p90 at that minute.


### Seed 4: first-token p90 (ms) by minute (minutes 0-19; all cells n_answered>=20 in every minute shown)
| min | full | A/A | -qp | -adm | -plan+tl | A/A diff |
|---|---|---|---|---|---|---|
| 0 | 825 | 724 | 809 | 743 | 787 | 101 |
| 1 | 711 | 781 | 767 | 658 | 711 | 70 |
| 2 | 770 | 800 | 868 | 854 | 752 | 30 |
| 3 | 1102 | 1082 | 1126 | 910 | 1103 | 21 |
| 4 | 798 | 890 | 886 | 1128 | 1009 | 92 |
| 5 | 906 | 803 | 789 | **3425** | 931 | 104 |
| 6 | 789 | 811 | 830 | 1163 | 710 | 22 |
| 7 | 2117 | 786 | 759 | 4988 | 754 | 1330 |
| 8 | 764 | 718 | 837 | 793 | 701 | 46 |
| 9 | 896 | 824 | 798 | 735 | 796 | 72 |
| 10 | 796 | 796 | 793 | 750 | 819 | 1 |
| 11 | 822 | 842 | 851 | 824 | 855 | 20 |
| 12 | 1028 | 960 | 1005 | 804 | 1030 | 68 |
| 13 | 2991 | 3524 | 3756 | 3242 | 2017 | 533 |
| 14 | 2020 | 1470 | 2401 | 1077 | 819 | 550 |
| 15 | 945 | 1183 | 2098 | 1608 | 1094 | 238 |
| 16 | 1151 | 815 | 2226 | **4607** | 1726 | 336 |
| 17 | 1719 | 1026 | 998 | 2650 | 1017 | 692 |
| 18 | 1110 | 828 | 1133 | 1319 | 912 | 282 |
| 19 | 742 | 974 | 917 | 1095 | 1408 | 232 |

Seed 4 A/A per-minute |full-A/A| p90 over minutes 0-19: max 1330 ms, median 97 ms. Pooled-score A/A: 532 vs 534 (diff 2).
Flagged (bold, removal p90 > 3x max(full, A/A) same minute): [('-adm', 5, 3425.4), ('-adm', 16, 4606.8)]
Stricter-in-spread check (|removal-full| > 3 x A/A max spread 3990 ms): []

### Seed 5: first-token p90 (ms) by minute (minutes 0-19; all cells n_answered>=20 in every minute shown)
| min | full | A/A | -qp | -adm | -plan+tl | A/A diff |
|---|---|---|---|---|---|---|
| 0 | 800 | 796 | 816 | 778 | 794 | 4 |
| 1 | 807 | 824 | 797 | 823 | 834 | 17 |
| 2 | 808 | 849 | 765 | 833 | 696 | 41 |
| 3 | 739 | 786 | 963 | **3584** | 748 | 48 |
| 4 | 793 | 772 | 1066 | 928 | 749 | 21 |
| 5 | 747 | 737 | 800 | 838 | 699 | 10 |
| 6 | 812 | 796 | 829 | 762 | 761 | 16 |
| 7 | 766 | 824 | 860 | 808 | 851 | 58 |
| 8 | 873 | 845 | 872 | 848 | 837 | 28 |
| 9 | 795 | 799 | 893 | 802 | 842 | 4 |
| 10 | 860 | 832 | 863 | 854 | 835 | 28 |
| 11 | 1011 | 898 | 1001 | 1012 | 890 | 113 |
| 12 | 962 | 951 | 1437 | 1714 | 916 | 11 |
| 13 | 917 | 1579 | 3770 | **8144** | 845 | 662 |
| 14 | 1000 | 1318 | 1456 | 2207 | 989 | 318 |
| 15 | 2081 | 1757 | 1864 | 2082 | 1126 | 324 |
| 16 | 940 | 951 | 986 | 807 | 752 | 11 |
| 17 | 1001 | 1310 | 970 | 747 | 943 | 309 |
| 18 | 925 | 1040 | 916 | 798 | 822 | 114 |
| 19 | 823 | 815 | 805 | 784 | 783 | 8 |

Seed 5 A/A per-minute |full-A/A| p90 over minutes 0-19: max 662 ms, median 28 ms. Pooled-score A/A: 517 vs 517 (diff 0).
Flagged (bold, removal p90 > 3x max(full, A/A) same minute): [('-adm', 3, 3583.8), ('-adm', 13, 8144.5)]
Stricter-in-spread check (|removal-full| > 3 x A/A max spread 1987 ms): [('-adm', 3, 3583.8), ('-qp', 13, 3769.9), ('-adm', 13, 8144.5)]

Pooled-score A/A (loo_n32.md): seed 4 532 vs 534 (diff 2); seed 5 517 vs 517 (diff 0).

Caveats.
- The per-minute A/A p90 spread is far larger than the pooled-score spread: seed 4 max 1,330 ms (median 97), seed 5 max 662 ms (median 28). Single A/A pair per seed, so the band is a weak estimate; a minute with a few hundred requests gives a noisy p90.
- Under the stricter test (|removal - full| > 3 x A/A max spread) nothing is flagged at seed 4, and at seed 5 only -admission m3 (3,584) and m13 (8,144) and -qp m13 (3,770) are flagged. The seed-4 -admission flags (m5 3,425; m16 4,607) clear 3x the same-minute p90 but not 3x the seed-4 max A/A spread.
- Minutes are submit-time buckets; unanswered requests (null first token) are excluded from p90 and counts are in task2_p90_by_minute.csv.


## RESULTS, seed 7 (n32 `_L3_epg_rq30`; 925 units = 211 robot + 714 SS; device-only floor 423; figdata.cell_core; all five cells valid; queues A and B ran concurrently (loo-nq and the control rerun on queue A, loo-noadm on queue B, loo-noplantl on queue A), 22:39 to 23:44 host time, 2026-11-30)
| cell | removed | robot | SS | pooled | gain over device | dashcam | n_err |
|---|---|---|---|---|---|---|---|
| full cand-tl `_qp` (the B3 cell) | none | 76/211 | 416/714 | 492 | +69 | 0.241 | 1 |
| cand-tl `_qp` A/A repeat (`_qp_aa`) | none | 77/211 | 413/714 | 490 | +67 | 0.218 | 0 |
| -qp (`_loo-nq`) | question-first uplink | 77/211 | 417/714 | 494 | +71 | 0.202 | 0 |
| -admission (`loo-noadm`) | load-aware admission B | 69/211 | 418/714 | 487 | +64 | 0.214 | 0 |
| -planner and tl (`loo-noplantl`) | planner AND tl | 75/211 | 408/714 | 483 | +60 | 0.223 | 1 |
A/A noise band at seed 7: 2 pooled points (492 vs 490; robot 76 vs 77; SS 416 vs 413; dashcam 0.241 vs 0.218). Against the mean of the two full cells (+68): -qp +3, -admission -4, -planner and tl -8: all inside or at the edge of about 4 times the A/A band; no removal moves the cell toward collapse at seed 7 (the lowest, -planner and tl, is +60 against the device floor). The first-token p90 by minute and the admission counts for seed 7 are NOT yet computed (pending; the seed-4 and seed-5 tables were built with flash's m.py / m5.py from request.jsonl.gz).

## THREE SEEDS (4, 5, 7): difference of each removal's gain from the mean of the two full cells of its seed (pooled correct points over the n32 device-only floor), and the mean over seeds with a 95 percent t interval (df 2, t = 4.303, per-seed values as the three observations; one removal cell per seed, so the interval is over seeds only and the within-seed run-to-run spread is not separate)
| removal | seed 4 | seed 5 | seed 7 | mean | 95 % interval | sign pattern |
|---|---|---|---|---|---|---|
| -qp (question-first uplink) | +3 | -5 | +3 | +0.3 | [-11.2, +11.8] | + - + |
| -admission (load-aware admission B) | +9 | -27 | -4 | -7.3 | [-52.5, +37.9] | + - - |
| -planner and tl | +18 | -8 | -8 | +0.7 | [-36.6, +38.0] | + - - |
Full COVEX (mean of the two full cells): seed 4 +92, seed 5 +93, seed 7 +68 (the gain over the device-only floor falls with the seed-7 load: 925 units, floor 423).
READING (no claim beyond the data): every interval contains zero; no removal has a consistent sign across the three seeds (the largest seed-5 drop, -27 for admission, is the only one clearly outside a few A/A bands (0 to 2 points), and the seed-4 and seed-7 values for the same removal are +9 and -4); with n = 3 seeds and one repeat pair per seed, the data cannot rank the components; the three-seed mean differences are small relative to COVEX's gain over the baselines (+60 to +110 against +0 to +30 for the best baselines at n32). The per-minute first-token p90 and admission tables for seed 7 are pending.
