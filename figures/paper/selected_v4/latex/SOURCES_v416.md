# Sources of the v4.16b panels

Layout and styling only. Branch figs-v416-appendix. Rebuilt panels read cells and scorer code with git from origin/main at 2b9d21e08587c8cbbe0080239b590e51d7cdb13d into a private mirror; no result cell is added to this branch. Rows or curve values of every rebuilt panel are compared with the committed panel it replaces and any difference raises. Copied panels are byte copies of the pgf, pdf and png.

Build: `FIGS_REPO=<checkout> FIGS_WORK=<empty dir> TEX_BIN=<TeX bin> FIGS_FONT_DIR=<Libertinus static/OTF> python3 -I experiments/analysis/figures/appendix_v416/build_v416b.py [--a4-rows <a4_rows.json>]`, then `python3 -I experiments/analysis/figures/appendix_v416/test_v416b.py figures/paper/selected_v4 <empty dir> --break-fig7`.

FIGURE_KEY_v416.md is the user's file, unchanged. legend.tex part 1 holds substitutes for the v4.15 key definitions that were not available (colours ccovex, cmoon, ccasc, cllf, cgrey, cgreyfull and macros lgfont, lgsep, lgline, lgsolid, lgdash, lgdot, lgbar, lghatch); part 2 is section A of the key. The test harness alone defines sys and replaces includegraphics by a placeholder box.

The A4 script and a4_rows.json of the A4 report are not committed on any branch; the 576 per-device rows were compared with the uncommitted a4_rows.json (0 differ).

## Panels

| panel | origin | size in | cells |
|---|---|---|---|
| Fig5_a | Fig05_a, rebuilt at row size | 1.576250 x 1.277479 | 4 |
| Fig5_b | data of AppDev_a, rebuilt at row size | 1.576250 x 1.277479 | 12 |
| Fig5_c | data of AppDev_b, rebuilt at row size | 1.576250 x 1.277479 | 12 |
| Fig5_d | Fig11_b, rebuilt at row size | 1.576250 x 1.277479 | 12 |
| Fig7_a | data of Fig08_d plus eager warming, Fig08_d size | 1.744352 x 1.138529 | 30 |
| Fig7_b | copy of Fig08_b | 1.542326 x 1.277479 | 24 |
| Fig7_c | copy of Fig08_c | 1.607708 x 1.277479 | 24 |
| Fig7_d | data of AppPred_a, rebuilt at row size | 1.576250 x 1.277479 | 4 |
| Fig8_a | Fig05_b, letter changed | 1.576250 x 1.277479 | 48 |
| Fig8_b | Fig05_c, rebuilt at row size | 1.576250 x 1.277479 | 48 |
| Fig8_c | Fig05_d, rebuilt at row size | 1.576250 x 1.277479 | 60 |
| Fig8_d | Fig08_a, rebuilt at row size, legend removed | 1.576250 x 1.277479 | 16 |
| AppX_belief | data of AppPred_b, column width | 3.330000 x 1.720000 | 4 |
| AppZ_memory | Fig06_d_memory, column width, letter removed | 3.330000 x 1.650000 | 24 |
| Fig01_teaser | copy of the v4.15 Fig01_teaser | 3.331764 x 2.267103 | 15 |

Cells read by this build have err null, run_valid true and digests_equal true (list of the build output below). The live and emulated cells of Fig5_d come from research/d356_reports/live_latency_sweep.csv; no per-cell cell.json for them was checked.

## Source cells

### Fig5_a

- confidence-cascade_n32_s4_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- llf_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 4)

### Fig5_b

- confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- llf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30 (n_errors 1)
- mooncake-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356

### Fig5_c

- confidence-cascade_n32_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- confidence-cascade_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- llf_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n32_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 4)
- mooncake-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- mooncake-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 5)

### Fig5_d

- covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_lat20ms_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_lat20ms_twin_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_lat250ms_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_lat250ms_twin_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_wifi44_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_L3_epg_rq30_qp_wifi44_twin_d356
- mooncake-v3_n16_s4_1200s_L3_epg_rq30_lat20ms_d356
- mooncake-v3_n16_s4_1200s_L3_epg_rq30_lat20ms_twin_d356
- mooncake-v3_n16_s4_1200s_L3_epg_rq30_lat250ms_d356
- mooncake-v3_n16_s4_1200s_L3_epg_rq30_lat250ms_twin_d356
- mooncake-v3_n16_s4_1200s_L3_epg_rq30_wifi44_d356
- mooncake-v3_n16_s4_1200s_L3_epg_rq30_wifi44_twin_d356

### Fig7_a

- covex-v6-base_n32_s4_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-base_n32_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- covex-v6-base_n32_s5_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-base_n32_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 (n_errors 2)
- covex-v6-base_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-base_n32_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356
- covex-v6-fair-final-r1-simplewarm_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-r1-simplewarm_n32_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356
- covex-v6-fair-final-r1-simplewarm_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- covex-v6-fair-final-r1-simplewarm_n32_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356
- covex-v6-fair-final-r1-simplewarm_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 122)
- covex-v6-fair-final-r1-simplewarm_n32_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356 (n_errors 58)
- covex-v6-fair-final_n32_s4_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-fair-final_n32_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- covex-v6-fair-final_n32_s5_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-fair-final_n32_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- covex-v6-fair-final_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 2)
- covex-v6-fair-final_n32_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 4)
- mooncake-v3_n32_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 (n_errors 4)
- mooncake-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- mooncake-v3_n32_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 (n_errors 2)
- mooncake-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 5)
- mooncake-v3_n32_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 (n_errors 4)

### Fig7_b

- confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n32_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- confidence-cascade_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- llf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- llf_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n32_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30 (n_errors 1)
- mooncake-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 4)
- mooncake-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- mooncake-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 5)

### Fig7_c

- confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n32_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- confidence-cascade_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- llf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- llf_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n32_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30 (n_errors 1)
- mooncake-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 4)
- mooncake-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- mooncake-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 5)

### Fig7_d

- covex-v6-fair-final-cand-tl-predlog_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)

### Fig8_a

- confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n20_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n20_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n20_s7_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n24_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- confidence-cascade_n24_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n24_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- confidence-cascade_n32_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- confidence-cascade_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n20_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n20_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n24_s4_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n24_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n24_s7_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- llf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- llf_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n20_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n20_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n24_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- llf_n24_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n24_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- llf_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n32_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30 (n_errors 1)
- mooncake-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n20_s4_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n20_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n20_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n24_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 2)
- mooncake-v3_n24_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- mooncake-v3_n24_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 2)
- mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 4)
- mooncake-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- mooncake-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 5)

### Fig8_b

- confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n20_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n20_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n20_s7_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n24_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- confidence-cascade_n24_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n24_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- confidence-cascade_n32_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- confidence-cascade_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n20_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n20_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n24_s4_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n24_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n24_s7_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- llf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- llf_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n20_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n20_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n24_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- llf_n24_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n24_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- llf_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n32_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n32_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30 (n_errors 1)
- mooncake-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n20_s4_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n20_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n20_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n24_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 2)
- mooncake-v3_n24_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- mooncake-v3_n24_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 2)
- mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 4)
- mooncake-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 3)
- mooncake-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 5)

### Fig8_c

- confidence-cascade_n16_s4_1200s_h27_3t_L1.5_epg_rq30_d356
- confidence-cascade_n16_s4_1200s_h27_3t_L2.5_epg_rq30_d356
- confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s4_1200s_h27_3t_L4_epg_rq30_d356
- confidence-cascade_n16_s4_1200s_h27_3t_L5_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L1.5_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L2.5_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L4_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L5_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L1.5_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L2.5_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L4_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L5_epg_rq30_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L1.5_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L2.5_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L4_epg_rq30_qp_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L5_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L1.5_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L2.5_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L4_epg_rq30_qp_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L5_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L1.5_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L2.5_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L4_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L5_epg_rq30_qp_d356
- llf_n16_s4_1200s_h27_3t_L1.5_epg_rq30_d356
- llf_n16_s4_1200s_h27_3t_L2.5_epg_rq30_d356 (n_errors 1)
- llf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s4_1200s_h27_3t_L4_epg_rq30_d356
- llf_n16_s4_1200s_h27_3t_L5_epg_rq30_d356 (n_errors 1)
- llf_n16_s5_1200s_h27_3t_L1.5_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_L2.5_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_L4_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_L5_epg_rq30_d356 (n_errors 1)
- llf_n16_s7_1200s_h27_3t_L1.5_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_L2.5_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_L4_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_L5_epg_rq30_d356
- mooncake-v3_n16_s4_1200s_h27_3t_L1.5_epg_rq30_d356
- mooncake-v3_n16_s4_1200s_h27_3t_L2.5_epg_rq30_d356
- mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30 (n_errors 1)
- mooncake-v3_n16_s4_1200s_h27_3t_L4_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s4_1200s_h27_3t_L5_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s5_1200s_h27_3t_L1.5_epg_rq30_d356
- mooncake-v3_n16_s5_1200s_h27_3t_L2.5_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s5_1200s_h27_3t_L4_epg_rq30_d356 (n_errors 2)
- mooncake-v3_n16_s5_1200s_h27_3t_L5_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s7_1200s_h27_3t_L1.5_epg_rq30_d356
- mooncake-v3_n16_s7_1200s_h27_3t_L2.5_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n16_s7_1200s_h27_3t_L4_epg_rq30_d356 (n_errors 2)
- mooncake-v3_n16_s7_1200s_h27_3t_L5_epg_rq30_d356

### Fig8_d

- confidence-cascade_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_d356
- confidence-cascade_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_d356
- confidence-cascade_n20_s7_1200s_h27_3t_c3-11-2_L3_epg_rq30_d356
- confidence-cascade_n20_s7_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t7410_link_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_qp_d356
- covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n20_s7_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t7410_link_qp_d356
- covex-v6-fair-final-cand-tl_n20_s7_1200s_h27_3t_c3-11-2_L3_epg_rq30_qp_d356
- llf_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_d356
- llf_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_d356
- llf_n20_s7_1200s_h27_3t_c3-11-2_L3_epg_rq30_d356
- llf_n20_s7_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t7410_link_d356
- mooncake-v3_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_d356
- mooncake-v3_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_d356
- mooncake-v3_n20_s7_1200s_h27_3t_c3-11-2_L3_epg_rq30_d356
- mooncake-v3_n20_s7_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t7410_link_d356

### AppX_belief

- covex-v6-fair-final-cand-tl-predlog_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 1)

### AppZ_memory

- confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- confidence-cascade_n16_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix
- covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 (n_errors 2)
- covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp
- llf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- llf_n16_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30 (n_errors 1)
- mooncake-v3_n16_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- mooncake-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- mooncake-v3_n16_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356
- mooncake-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356
- mooncake-v3_n16_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 (n_errors 1)

### Fig01_teaser

- always-cloud-fcfs_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 530)
- attentionstore-prefetch-livefix_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 5)
- b7-edf-feasibility_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1180)
- confidence-cascade_n20_s4_1200s_h27_3t_L3_epg_rq30_d356
- covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_L3_epg_rq30_qp_d356
- eco-llm-slo_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 8)
- edf_n20_s4_1200s_h27_3t_L3_epg_rq30_d356
- kvflow-prefetch-livefix-v3_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- llf_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)
- lmcache-v3_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 805)
- mooncake-v2-dedup_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1296)
- mooncake-v3_n20_s4_1200s_h27_3t_L3_epg_rq30_d356
- mooncake_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 889)
- simplestream_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 260)
- streamscout-prompted-uni25_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (n_errors 1)

## Caveats

- E41 (eager warming) and E43 (predlog, alert values) rows in research/EXPERIMENTS.md are provisional. E43 records that its registered score match was not met as written.
- The eager warming arm ran on a later code tree than the comparator cells. Under the registered bar it separates below COVEX at full memory and not at half memory.
- The two seed-7 eager warming cells hold HTTP 400 warm pieces (n_errors 122 and 58).
- The targets 0.25 and 0.90 of Fig5_b and Fig5_c are those of the code (live2/deficit_feed.py).
- Assistance timing carries the known mm_gate FAIL.

## v4.16c: two panel fixes

Fig7_a. Eager is now the fourth x tick label, same font and height as the other three; the floating label is gone. Panel size and bar heights are unchanged. To fit four labels on one line: tick marks sit at the bar group centres, now 0.525, 0.815, 1.205, 1.600 in from the file left (were 0.540, 0.890, 1.290, 1.660); label centres are 0.4433, 0.7565, 1.1770, 1.5895 in (offsets -0.082, -0.059, -0.028, -0.011 in). Bar width and axis limits are unchanged; the Mooncake lines follow the groups. Ink widths on a 2400 dpi render: Base 0.240, +Evid. 0.326, COVEX 0.455, Eager 0.303 in. Ink gaps between neighbouring labels: 2.31, 2.31, 2.25 pt (font box gaps 1.26, 1.30, 1.99 pt). Base reaches into the left margin under the y tick label 0; the vertical ink clearance there is 0.27 pt. Keeping Base clear of the 0 horizontally would leave about 0.6 pt per label gap.

Fig5_a. The 1 s label is above its dashed line, between the two reference lines; no curve or limit changed. Ink clearance: 1.17 pt to the dashed line, 1.4 pt to the dotted line, at least 4.3 pt to every curve. Its entry in label_clearance_pt is computed on the ink box. The other label_clearance_pt entries use the font box, which does not show the true ink distance: the unchanged 3 s label of Fig5_a sits 0.12 pt above its dotted line.

Fig8_b keeps its 1 s label under the dashed line (not changed); its 1 s and 3 s labels are about 0.2 pt from their lines in ink.

## Build output

```
Fig5_a
  Fig5_a: rows differing from Fig05_a (of 73): 0 (expected 0) ok
  Fig5_a: label clearances pt {'(a)': 7.22, '1 s': 1.3, '3 s': 1.36}
  wrote Fig5_a 1.576 x 1.277 in
Fig5_bc
  positive control, units differing from a4_rows.json (of 576): 0 (expected 0) ok
  Fig5_b (n16) units meeting target COVEX / Mooncake / cascade / LLF: (43, 24, 1, 18) (expected (43, 24, 1, 18)) ok
  Fig5_b (n16) units with zero on-time cloud responses COVEX / Mooncake / cascade / LLF: (0, 2, 8, 13) (expected (0, 2, 8, 13)) ok
  Fig5_b: long x label is 1.628 in wide, used 'Attainment / target'
  Fig5_b: label clearances pt {'(b)': 2.38, '16 devices': 4.16}
  wrote Fig5_b 1.576 x 1.277 in
  Fig5_c (n32) units meeting target COVEX / Mooncake / cascade / LLF: (37, 0, 0, 0) (expected (37, 0, 0, 0)) ok
  Fig5_c (n32) units with zero on-time cloud responses COVEX / Mooncake / cascade / LLF: (3, 46, 48, 66) (expected (3, 46, 48, 66)) ok
  Fig5_c: long x label is 1.628 in wide, used 'Attainment / target'
  Fig5_c: label clearances pt {'(c)': 2.78, '32 devices': 14.47}
  wrote Fig5_c 1.576 x 1.277 in
Fig5_d
  Fig5_d: rows differing from Fig11_b (of 12): 0 (expected 0) ok
  Fig5_d: label clearances pt {'(d)': 4.95}
  wrote Fig5_d 1.576 x 1.277 in
Fig7_a
  existing panel COVEX cells equal the E41 comparator cells (cand-tl _qp_d356): ok
  main panel full memory bar heights Base / + Evidence / COVEX / eager: ['43.3', '75.3', '84.3', '69.3'] (expected ['43.3', '75.3', '84.3', '69.3']) ok
  main panel half memory bar heights Base / + Evidence / COVEX / eager: ['39.7', '42.0', '53.7', '17.7'] (expected ['39.7', '42.0', '53.7', '17.7']) ok
  main panel Mooncake lines full / half: ('5.67', '6.00') (expected ('5.67', '6.00')) ok
  tick label box gaps pt (Base, +Evid., COVEX, Eager): [np.float64(1.26), np.float64(1.3), np.float64(1.99)]; widths in [np.float64(0.2483), np.float64(0.3432), np.float64(0.4618), np.float64(0.3078)]
  main panel size in: (1.744352, 1.138529) (expected (1.744352, 1.138529)) ok
  wrote Fig7_a 1.744 x 1.139 in
Fig7_bc
  Fig7_b: copied unchanged from panels/Fig08_b, 1.542326 x 1.277479 in
  Fig7_c: copied unchanged from panels/Fig08_c, 1.607708 x 1.277479 in
Fig7_d_AppX
  Fig7_d alert median / p90 s (n 6065): ('0.071', '0.247') (expected ('0.071', '0.247')) ok
  Fig7_d assistance median / p90 s (n 2006): ('0.115', '0.441') (expected ('0.115', '0.441')) ok
  Fig7_d recall median / p90 s (n 486): ('0.266', '0.945') (expected ('0.266', '0.945')) ok
  AppX_belief recall median: 0.006 (expected 0.006) ok
  AppX_belief alert median: 0.0067 (expected 0.0067) ok
  AppX_belief alert zeros: 637 of 6065 = 10.50 percent; recall n 486
  Fig7_d: sorted values identical to AppPred_a; at or below the left edge Alert 0.0246 (zeros 0 of 6065), Assistance 0.015 (zeros 0 of 2006), Recall 0.0021 (zeros 0 of 486)
  Fig7_d: label clearances pt {'(d)': 19.8}
  wrote Fig7_d 1.576 x 1.277 in
  AppX_belief: sorted values identical to AppPred_b; at or below the left edge Alert 0.105 (zeros 637 of 6065), Recall 0.0185 (zeros 5 of 486)
  AppX_belief: label clearances pt {}
  wrote AppX_belief 3.330 x 1.720 in
Fig8_a
  Fig8_a: rows differing from Fig05_b (of 48): 0 (expected 0) ok
  Fig8_a: label clearances pt {'(a)': 17.56}
  wrote Fig8_a 1.576 x 1.277 in
Fig8_b
  Fig8_b: rows differing from Fig05_c (of 48): 0 (expected 0) ok
  Fig8_b: label clearances pt {'(b)': 20.81, '1 s': 5.09, '3 s': 5.09}
  wrote Fig8_b 1.576 x 1.277 in
Fig8_c
  Fig8_c: rows differing from Fig05_d (of 60): 0 (expected 0) ok
  Fig8_c: label clearances pt {'(c)': 5.76}
  wrote Fig8_c 1.576 x 1.277 in
Fig8_d
  Fig8_d: rows differing from Fig08_a (of 24): 0 (expected 0) ok
  Fig8_d bar heights, no outage / outage for COVEX, Mooncake, cascade, LLF: ['51.0', '43.0', '31.0', '29.5', '19.0', '19.5', '18.0', '21.5']
  Fig8_d: label clearances pt {'(d)': 6.5}
  wrote Fig8_d 1.576 x 1.277 in
AppZ
  AppZ_memory: rows differing from Fig06_d_memory (of 32): 0 (expected 0) ok
  AppZ_memory: label clearances pt {}
  wrote AppZ_memory 3.330 x 1.650 in
teaser
Teaser check
  bars drawn: COVEX (ours) +67, Mooncake +25, Confidence cascade +17, AttentionStore -1, EDF -2, EDF + feasibility -2, SimpleStream -2, StreamScout -2, ECO-LLM -2, LMCache -2, KVFlow -2, Always-cloud FCFS -2, LLF -3
  in rows.json, not drawn: mooncake -2, mooncake-v2-dedup -2
  teaser baselines drawn: 12 (expected 12) ok
  teaser Mooncake bars / superseded ports drawn: (1, 0) (expected (1, 0)) ok
  teaser COVEX / best baseline / ratio: (67, 'Mooncake', 25, '2.7') (expected (67, 'Mooncake', 25, '2.7')) ok
  teaser pgf Mooncake labels / 2.7 annotation: (1, True) (expected (1, True)) ok
  Fig01_teaser: copied unchanged from Fig01_teaser, 3.331764 x 2.267103 in
claims
  outage cell covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_qp_d356: 20 devices with outcomes {'dash': 4, 'robo': 14, 'asst': 2}
  outage cell covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_qp_d356: 20 devices with outcomes {'dash': 4, 'robo': 14, 'asst': 2}
  outage cell covex-v6-fair-final-cand-tl_n20_s7_1200s_h27_3t_c3-11-2_L3_epg_rq30_qp_d356: 20 devices with outcomes {'dash': 4, 'robo': 14, 'asst': 2}
  outage cell covex-v6-fair-final-cand-tl_n20_s7_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t7410_link_qp_d356: 20 devices with outcomes {'dash': 4, 'robo': 14, 'asst': 2}
  n32 mean gain COVEX / Mooncake: {'covex-v6-fair-final-cand-tl': 84.33333333333333, 'mooncake-v3': 5.666666666666667}
panel sizes in:
  AppX_belief: 3.330000 x 1.720000
  AppZ_memory: 3.330000 x 1.650000
  Fig01_teaser: 3.331764 x 2.267103
  Fig5_a: 1.576250 x 1.277479
  Fig5_b: 1.576250 x 1.277479
  Fig5_c: 1.576250 x 1.277479
  Fig5_d: 1.576250 x 1.277479
  Fig7_a: 1.744352 x 1.138529
  Fig7_b: 1.542326 x 1.277479
  Fig7_c: 1.607708 x 1.277479
  Fig7_d: 1.576250 x 1.277479
  Fig8_a: 1.576250 x 1.277479
  Fig8_b: 1.576250 x 1.277479
  Fig8_c: 1.576250 x 1.277479
  Fig8_d: 1.576250 x 1.277479
validity checked: 160 cells, all err null, run_valid true, digests_equal true
failed: {}
```
