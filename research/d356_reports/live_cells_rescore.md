# Fig. 7(b) live cells: addresses stripped and re-scored (flash, 2026-12-02)

12 cells (n16, seed 4; COVEX cand-tl _qp and mooncake-v3, live and emulated twin, at 20, 44.8 and 250 ms) from branch live-fig7b-cells (68b9526a), added to main as sanitized copies: every private 172.16/12 address (180 occurrences, in run_meta.json and server_meta.json of the 12 cells) replaced by 172.x.x.x; no other byte changed. The original branch still holds the addresses and was NOT merged into main. Re-scored with figdata.cell_core through experiments/analysis/ablation_screen/block_score.py (seed 4): robot recall, single-shot, pooled correct, pooled gain over device-only (241 of 489) and alert attainment of all 12 cells equal research/d356_reports/live_latency_sweep.csv exactly (0 differences). All 12 cell.json: err null, run_valid true, digests_equal true. No per-cell stall report files exist for these n16 cells; stall counts are columns of the CSV.

| arm | role | robot | SS | pooled | gain over device | dashcam | valid (err/run_valid/digests/n_err) | harness env (B/v2/log/fixON) | alerts |
|---|---|---|---|---|---|---|---|---|---|
| covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_lat20ms_d356 | covex | 83/132 | 214/357 | 297 | +56 | 0.739 | OK (None/True/True/0) | OK | n/a |
| covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_lat20ms_twin_d356 | covex | 83/132 | 215/357 | 298 | +57 | 0.737 | OK (None/True/True/0) | no harness.json env (pre-D356 cell){} | n/a |
| mooncake-v3_n16_s4_1200s_L3_epg_rq30_lat20ms_d356 | baseline | 57/132 | 213/357 | 270 | +29 | 0.633 | OK (None/True/True/0) | OK | n/a |
| mooncake-v3_n16_s4_1200s_L3_epg_rq30_lat20ms_twin_d356 | baseline | 57/132 | 213/357 | 270 | +29 | 0.685 | OK (None/True/True/1) | no harness.json env (pre-D356 cell){} | n/a |
| covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_wifi44_d356 | covex | 87/132 | 214/357 | 301 | +60 | 0.736 | OK (None/True/True/0) | OK | n/a |
| covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_wifi44_twin_d356 | covex | 83/132 | 213/357 | 296 | +55 | 0.726 | OK (None/True/True/0) | no harness.json env (pre-D356 cell){} | n/a |
| mooncake-v3_n16_s4_1200s_L3_epg_rq30_wifi44_d356 | baseline | 56/132 | 208/357 | 264 | +23 | 0.529 | OK (None/True/True/1) | OK | n/a |
| mooncake-v3_n16_s4_1200s_L3_epg_rq30_wifi44_twin_d356 | baseline | 60/132 | 210/357 | 270 | +29 | 0.647 | OK (None/True/True/0) | no harness.json env (pre-D356 cell){} | n/a |
| covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_lat250ms_d356 | covex | 85/132 | 214/357 | 299 | +58 | 0.719 | OK (None/True/True/0) | OK | n/a |
| covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_lat250ms_twin_d356 | covex | 84/132 | 213/357 | 297 | +56 | 0.667 | OK (None/True/True/0) | no harness.json env (pre-D356 cell){} | n/a |
| mooncake-v3_n16_s4_1200s_L3_epg_rq30_lat250ms_d356 | baseline | 60/132 | 211/357 | 271 | +30 | 0.558 | OK (None/True/True/0) | OK | n/a |
| mooncake-v3_n16_s4_1200s_L3_epg_rq30_lat250ms_twin_d356 | baseline | 54/132 | 209/357 | 263 | +22 | 0.483 | OK (None/True/True/2) | no harness.json env (pre-D356 cell){} | n/a |
