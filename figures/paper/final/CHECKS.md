# Checks

## Check 1: spot-check against block reports (15 or more values)

| figure | value | block report value | source | result |
|---|---|---|---|---|
| Fig1_teaser {'series': 'covex'} | 91 | 91 | n32_main_s4.md COVEX gain | PASS |
| Fig1_teaser {'series': 'mooncake-v3'} | 7 | 7 | n32_main_s4.md mooncake-v3 gain | PASS |
| Fig1_teaser {'series': 'confidence-cascade'} | 3 | 3 | n32_main_s4.md confidence-cascade gain | PASS |
| Fig1_teaser {'series': 'simplestream'} | -2 | -2 | n32_main_s4.md simplestream gain | PASS |
| S6_3_fleet {'panel': 'a', 'series': 'covex', 'x': 20} | 67 | 67 | s4_B3.md n20 COVEX | PASS |
| S6_3_fleet {'panel': 'a', 'series': 'mooncake-v3', 'x': 24} | 6 | 6 | s4_B3.md n24 mooncake-v3 | PASS |
| S6_3_fleet {'panel': 'a', 'series': 'confidence-cascade', 'x': 24} | 12 | 12 | s4_B3.md n24 confidence-cascade | PASS |
| S6_4_deadline {'series': 'covex', 'x': 1.5} | 45 | 45 | s4_B7.md L1.5 COVEX | PASS |
| S6_4_deadline {'series': 'mooncake-v3', 'x': 5} | 31 | 31 | s4_B7.md L5 mooncake-v3 | PASS |
| A1_half_memory {'series': 'covex', 'x': '1x'} | 54 | 54 | s4_B4.md full-memory COVEX (B1) | PASS |
| S6_5_outage {'panel': 'b', 'series': 'mooncake-v3'} | 32 | 32 | s4_B5.md outage mooncake-v3 | PASS |
| S6_6_ablation {'series': 'Without predictive admission'} | 101 | 101 | loo_n32.md seed 4 -admission | PASS |
| S6_6_ablation {'series': 'Without the planner and touch guard'} | 110 | 110 | loo_n32.md seed 4 -planner and tl | PASS |
| E2_ablation_ladder {'panel': 'a', 'series': 'No planner', 'x': '20 devices 14 recall, 4 alert, 2 assistance'} | 44 | 44 | s4_B2.md n20 noplan | PASS |
| S6_7_live {'panel': '(b)', 'series': 'COVEX live', 'x': 20.0} | 56.0 | 56 | live_latency_sweep.csv pooled_gain COVEX live 20 ms | PASS |
| M4_imposed_delay_by_rebuild_shape {'series': 'Delay imposed on other jobs', 'x': 'mono'} | 13.561675000000001 | 13.6 | committed ENG1c via old M4 caption 13.6 s | PASS |
| M4_imposed_delay_by_rebuild_shape {'series': 'Delay imposed on other jobs', 'x': 'piece1024'} | 2.9723350000000006 | 3.0 | committed ENG1c via old M4 caption 3.0 s | PASS |
| F11_composition {'panel': 'a', 'series': 'confidence-cascade', 'x': 'Recall only'} | 50 | 50 | s4_B6.md c0-1-0 confidence-cascade | PASS |

Check 1: PASS

## Check 2: inputs per figure (all must be D356 cells in the committed cell lists or committed report files)

- A1_half_memory: 8 cells (PASS)
- E1_headline_by_workload: 14 cells (PASS)
- E2_ablation_ladder: 16 cells (PASS)
- E3_mechanism_over_time: 1 cells (PASS)
- E4_capacity_knee: 26 cells (PASS)
- E5_memory_sweep: 8 cells (PASS)
- E6_deadline_sweep: 20 cells (PASS)
- E7_per_device_attainment: 4 cells (PASS)
- E8_decision_latency: 8 cells, report files read (cell names listed inside them, not opened) ['research/d356_reports/a3_overhead.csv'] (PASS)
- F10_robot_deadline: 20 cells (PASS)
- F11_composition: 20 cells (PASS)
- F12_network: 4 cells (PASS)
- F13_gpu_efficiency: 8 cells (PASS)
- F14_decision_latency: 8 cells, report files read (cell names listed inside them, not opened) ['research/d356_reports/a3_overhead.csv'] (PASS)
- F15_ap_vs_time_to_event: 0 cells, report files read (cell names listed inside them, not opened) ['reports/figures/early1_results.json'] (PASS)
- F16_history_and_warm: 0 cells (PASS)
- F17_real_deployment: 12 cells, report files read (cell names listed inside them, not opened) ['research/d356_reports/live_latency_sweep.csv'] (PASS)
- F1_headline: 14 cells (PASS)
- F2_ontime_vs_correct: 14 cells (PASS)
- F3_latency_cdf: 4 cells (PASS)
- F4_per_device: 4 cells (PASS)
- F5_ablation_ladder: 16 cells (PASS)
- F6_timeline: 1 cells (PASS)
- F7_planner_decisions: 3 cells (PASS)
- F8_memory: 8 cells (PASS)
- F9_fleet_load: 16 cells (PASS)
- F_collapse_timeline: 4 cells (PASS)
- Fig1_teaser: 14 cells, report files read (cell names listed inside them, not opened) ['research/d356_reports/n32_main_s4.md:'] (PASS)
- M1_lhreq_accuracy_by_tier_rep: 0 cells (PASS)
- M2_ttft_vs_history_cold_warm: 0 cells (PASS)
- M3_accuracy_vs_latency: 0 cells (PASS)
- M4_imposed_delay_by_rebuild_shape: 0 cells (PASS)
- M7_shep_detection_and_cost: 0 cells (PASS)
- M8_ss2_accuracy_gap_by_dataset: 0 cells (PASS)
- N1_day_in_the_life: 2 cells (PASS)
- N2_fleet_heatmap: 2 cells (PASS)
- N3_decision_flow: 2 cells (PASS)
- N4_prediction_accuracy: 6 cells (PASS)
- N5_wasted_accelerator: 8 cells, report files read (cell names listed inside them, not opened) ['research/d356_reports/s4_B6_wasted_cloud.csv'] (PASS)
- N6_belief_accuracy: 2 cells (PASS)
- N7_tradeoff: 44 cells (PASS)
- P1_teaser: 14 cells, report files read (cell names listed inside them, not opened) ['research/d356_reports/n32_main_s4.md:'] (PASS)
- P2_motivation: 0 cells, report files read (cell names listed inside them, not opened) ['reports/figures/early1_results.json', 'research/d355_gap/reduced_history_table.md'] (PASS)
- P4_normal_operation: 4 cells (PASS)
- S6_2_e2e: 4 cells (PASS)
- S6_3_fleet: 16 cells (PASS)
- S6_4_deadline: 20 cells (PASS)
- S6_5_outage: 4 cells (PASS)
- S6_6_ablation: 5 cells (PASS)
- S6_7_live: 12 cells, report files read (cell names listed inside them, not opened) ['research/d356_reports/live_latency_sweep.csv'] (PASS)

Check 2: PASS (origin/main 01c9eb47; no path under figures/archive, selected/legacy or pre_d356 was opened)

## Check 3: forbidden wording in labels, legends, captions


Check 3: PASS (50 figures; every text object of each figure, every caption)

## Check 4: fonts and widths

```
Fig1_teaser
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
GRSTZR+LibertinusSerif-Bold          CID Type 0C (OT)  Identity-H       yes yes yes     15  0
MLSYEE+LibertinusSerif-Italic        CID Type 0C (OT)  Identity-H       yes yes yes     22  0
HENFRZ+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     29  0
GMWJKG+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     36  0
```
```
S6_5_outage
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
EPGTOK+LibertinusSerif-Bold          CID Type 0C (OT)  Identity-H       yes yes yes     19  0
FBXDWD+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     26  0
GMWJKG+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     33  0
```
```
N3_decision_flow
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
BEZVHL+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     15  0
```
Widths: all figures 3.33 or 7.0 in: PASS. Font used: Libertinus Serif.

Check 4: PASS (widths 3.33 or 7.0 in, Libertinus Serif embedded: True)

## Check 5: figures sharing data show identical values

- E5_memory_sweep vs F8_memory: identical
- E5_memory_sweep vs A1_half_memory: identical
- E6_deadline_sweep vs F10_robot_deadline: identical
- E6_deadline_sweep vs S6_4_deadline: identical
- E2_ablation_ladder vs F5_ablation_ladder: identical
- E3_mechanism_over_time vs F6_timeline: identical
- F12_network vs S6_5_outage: identical
- P1_teaser vs Fig1_teaser: identical
- E1_headline_by_workload vs F1_headline: identical
- E7_per_device_attainment vs F4_per_device: identical
- E8_decision_latency vs F14_decision_latency: identical
- M1 vs F16 panel a: identical
- M2 vs F16 panel b: identical

Check 5: PASS

