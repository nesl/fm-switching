# INVENTORY of final paper figures (seed 4, D356)

Built from origin/main pinned per figure in rows.json (origin_main_sha). Tags: A paper-order, B regenerated stem, NEW new figure. Font Liberation Serif (Linux Libertine and TeX are not installed on flash, so there is no .pgf).

| stem | tag | section | data source | notes / aliases |
|---|---|---|---|---|
| Fig1_teaser | A | 1 / 6.2 | n32_main_s4.md cells (15 arms, one hole: eco-llm-slo has no result), figdata.cell_core gain | P1_teaser same data |
| S6_2_e2e | A | 6.2 | n32 request.jsonl (first-token per minute), cell_core per type, device-only floor |  |
| S6_3_fleet | A | 6.3 | B1 n16 (COVEX actionfix cell), B3 n20 n24 n32; cell_core gain; request.jsonl median first-token |  |
| S6_4_deadline | A | 6.4 | B1 (L=3), B7 L1.5 2.5 4 5; deadline is applied to recall and assistance queries (s4_B7.md) | E6, F10 same data |
| S6_5_outage | A | 6.5 | s4_B5 n20 outage cells (14 recall, 4 alert, 2 assistance devices); windows from outcomes.jsonl units | F12 same data; the three window lines are in the caption and in rows.json notes |
| S6_6_ablation | A | 6.6 | loo_n32 seed 4 cells (A/A repeat as dashed line) | 'evidence planner' is the arm that removes planner AND transfer (tl); see caption |
| S6_7_live | A | 6.7 | research/d356_reports/live_latency_sweep.csv; panel (a) left blank for the testbed diagram | F17 same data (latency breakdown not added, see MISSING.md) |
| A1_half_memory | A | appendix | B1 n16 and B4 half memory, 4 arms | E5, F8 same data |
| E1_headline_by_workload | B | 6.1 | n32 15 arms, per type and pooled | old E1; F1_headline same data |
| E2_ablation_ladder | B | 6.6 | s4_B2 ladder at n16, n20 (14:4:2), n16 half memory, plus loo_n32 panel | old E2; F5 same data |
| E3_mechanism_over_time | B | 6.x | COVEX n32 decision.jsonl, residency.jsonl, request.jsonl. KV pool occupancy is not logged per window (metrics never scraped), residency belief is shown instead | old E3; F6 adds late alerts |
| E4_capacity_knee | B | 6.x | all s4 n16, n20, n24, n32 cells of the four-arm set; x offered uncached prefill tokens/s from request.jsonl | old E4; the 10 extra n16 B1 arms are not included (cells live on overnight-results, not main) |
| E5_memory_sweep | B | appendix | = A1 data | old E5 |
| E6_deadline_sweep | B | 6.4 | = S6_4 data | old E6 |
| E7_per_device_attainment | B | 6.x | n32 per device, share of queries answered on time by the cloud, 4 arms | old E7; F4 same data |
| E8_decision_latency | B | 6.x | a3_overhead.csv | old E8; F14 same data with CPU panel |
| F1_headline | B | 6.1 | = E1 | old F1 |
| F2_ontime_vs_correct | B | 6.x | n32 14 scored arms: on-time cloud share vs correct share | old F2 |
| F3_latency_cdf | B | 6.x | n32 outcomes.jsonl cloud response time per query type, 4 arms | old F3 |
| F4_per_device | B | 6.x | = E7 | old F4 |
| F5_ablation_ladder | B | 6.6 | = E2 | old F5 |
| F6_timeline | B | 6.x | = E3 plus late alerts | old F6 |
| F7_planner_decisions | B | 6.x | coordinator_result.json counts and arm_stats of COVEX n16, n16 half memory, n32. No REFRESH or RELOAD action exists in these cells, only Hold, Keep warm, Warm, Hold back, Rebuild | old F7 |
| F8_memory | B | appendix | = A1 | old F8 |
| F9_fleet_load | B | 6.3 | B1+B3 4 arms; load index is offered uncached prefill tokens/s (the prefill-capacity constant behind the old load index was not found, see MISSING.md) | old F9 |
| F10_robot_deadline | B | 6.4 | = S6_4 (labelled as the response deadline for recall and assistance) | old F10 |
| F11_composition | B | 6.x | s4_B6: default mix 7:6:3 (B1), mixed 11:3:2, recall-only, assistance-only, alert-only | old F11. The mixed fleet is 11 recall, 3 alert, 2 assistance at n16, not 14:4:2 (that is the n20 outage fleet) |
| F12_network | B | 6.5 | = S6_5 | old F12 |
| F13_gpu_efficiency | B | 6.x | coordinator_result.json budget_spent_gpu_s, request.jsonl, cell_core; n16 and n32 | old F13 (same definitions as figdata F13) |
| F14_decision_latency | B | 6.x | a3_overhead.csv by fleet size | old F14 |
| F15_ap_vs_time_to_event | B | motivation | committed reports/figures/early1_results.json (StudyEARLY1), model-level not a system run | old F15 |
| F17_real_deployment | B | 6.7 | = S6_7 (live sweep only) | old F17; live latency breakdown not built |
| P1_teaser | B | 1 | = Fig1 | old P1 |
| P4_normal_operation | B | 6.1 | n32 per type, 4 arms | old P4 |
| F_collapse_timeline | B | 6.2 | = S6_2(a) | old F_collapse_timeline |
| N1_day_in_the_life | NEW | 6.x | n32 seed 4: robo008 (15 recall queries, closest to the fleet median 15), COVEX and Mooncake cells, residency.jsonl, decision.jsonl |  |
| N2_fleet_heatmap | NEW | 6.x | n32 COVEX and Mooncake per device per 30 s on-time cloud share | Mooncake is already below 0.1 in the first five minutes, so the heatmap shows a low level from the start rather than a collapse that spreads |
| N3_decision_flow | NEW | 6.x | n32 opp tables, decision.jsonl defer and decline rows, canon units (totals match 532 and 448) |  |
| N4_prediction_accuracy | NEW | 6.4 | COVEX la_decisions.jsonl est_loadaware_s vs request first-token time at n16 L1.5, n16 L3, n32. Mooncake per-query predictions are not logged (only a mean in arm_stats) | est_loadaware_s is the admission estimate, treated as predicted first-token time |
| N5_wasted_accelerator | NEW | 6.x | request.jsonl and outcomes.jsonl late responses, GPU-seconds apportioned from budget_spent_gpu_s by uncached tokens (proxy); s4_B6_wasted_cloud.csv | GPU-seconds are an apportionment, not a measurement |
| N6_belief_accuracy | NEW | 6.x | residency.jsonl belief vs request cached_fraction, n16 and n16 half memory | correlation 0.10 and -0.25: the belief does not track the engine value in this proxy; proxy unvalidated |
| N7_tradeoff | NEW | 6.x | all s4 four-arm conditions: recall correct vs alert attainment | baselines lead alerts under outage, half memory and L1.5 |

## Old stem to new file

Every regenerated stem keeps its name (E1-E8, F1-F15, F17, P1, P4, F_collapse_timeline). F5=E2, F6=E3 (+late alerts), F8=E5=A1, F10=E6=S6_4, F12=S6_5, F1=E1, F4=E7, P1=Fig1, F14=E8 (+CPU panel).

## Stems with no D356 or committed source built (see MISSING.md)

F16_history_and_warm, M1 to M8, figM1 to figM7b, P2_motivation: not built. Reason in MISSING.md.

## Not run

Seeds 5 and 7: build_all.py --seeds 4,5,7 is wired for the aggregate figures but was not run (cells incomplete).
