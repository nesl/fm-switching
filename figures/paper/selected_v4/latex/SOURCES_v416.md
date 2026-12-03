# Sources of the v4.16 figures

Built from branch figs-selected-v4 (0e138ed35). Cells and scorer code were read with `git show` / `git archive` from origin/main at 2b9d21e08587c8cbbe0080239b590e51d7cdb13d into a private mirror outside the branch. No result cell is added to this branch. The E41 (SIMPLE-WARM) and E43 (predlog) cells and the reports r1_planner_vs_warm.md, a2_prediction_accuracy.md (with its R3 section) and a4_per_device.md exist on main only; to rebuild, fetch origin/main and run the command below.

Command: `FIGS_REPO=<checkout> FIGS_WORK=<empty dir> TEX_BIN=<TeX bin> FIGS_FONT_DIR=<Libertinus static/OTF> python3 -I experiments/analysis/figures/appendix_v416/build_v416.py [--a4-rows <a4_rows.json>]`

Scripts a4_per_device.py and a4_rows.json named by the A4 report are not committed on any branch. build_v416.py restates the A4 definitions, and its 576 per-device rows were compared with the uncommitted a4_rows.json of the A4 run (0 units differ in query count, on-time count or target flag).

No legend.tex was found on any branch, so latex/legend.tex was written for v4.16 (all definitions use \provide, an earlier loaded legend.tex wins).

Every cell listed has err null, run_valid true and digests_equal true. n_errors is given where above zero.

## Figure 1, ablation with eager warming (main-text panel Fig7_ablation, 1.744352 x 1.138529 in, the v4.15 Fig08_d size; extras Fig7_ablation_full and Fig7_ablation_half, not in the main snippet)

Fig7_ablation replaces the earlier alternate Fig08_d_eager_alt. Its left edge, plot box bottom and top, y range, y label and panel letter positions are those of the v4.15 Fig08_d pgf; the plot box is widened to 1.300 in. The label Eager sits inside the axes above its group, because four horizontal tick labels at 9.5 pt do not fit the width.

30 cells under results/orchestration/live2/frozen_test/runs/.

| cell | n_errors |
|---|---|
| covex-v6-base_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| covex-v6-base_n32_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 | 0 |
| covex-v6-base_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| covex-v6-base_n32_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 | 2 |
| covex-v6-base_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| covex-v6-base_n32_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 | 1 |
| covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | 2 |
| covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356 | 1 |
| covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | 0 |
| covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356 | 1 |
| covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | 1 |
| covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356 | 0 |
| covex-v6-fair-final-r1-simplewarm_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | 0 |
| covex-v6-fair-final-r1-simplewarm_n32_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356 | 0 |
| covex-v6-fair-final-r1-simplewarm_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | 1 |
| covex-v6-fair-final-r1-simplewarm_n32_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356 | 0 |
| covex-v6-fair-final-r1-simplewarm_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | 122 |
| covex-v6-fair-final-r1-simplewarm_n32_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_qp_d356 | 58 |
| covex-v6-fair-final_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| covex-v6-fair-final_n32_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 | 0 |
| covex-v6-fair-final_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| covex-v6-fair-final_n32_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 | 0 |
| covex-v6-fair-final_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 2 |
| covex-v6-fair-final_n32_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 | 0 |
| mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 4 |
| mooncake-v3_n32_s4_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 | 4 |
| mooncake-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 3 |
| mooncake-v3_n32_s5_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 | 2 |
| mooncake-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 5 |
| mooncake-v3_n32_s7_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356 | 4 |

## Figure 2, prediction accuracy (AppPred_a, AppPred_b)

4 cells under results/orchestration/live2/frozen_test/runs/.

| cell | n_errors |
|---|---|
| covex-v6-fair-final-cand-tl-predlog_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | 1 |
| covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | 2 |
| covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | 0 |
| covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | 1 |

## Figure 3, per-device service (AppDev_a, AppDev_b)

24 cells under results/orchestration/live2/frozen_test/runs/.

| cell | n_errors |
|---|---|
| confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| confidence-cascade_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| confidence-cascade_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 1 |
| confidence-cascade_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix | 0 |
| covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | 0 |
| covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | 2 |
| covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | 2 |
| covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | 0 |
| covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | 1 |
| llf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| llf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| llf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| llf_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 1 |
| llf_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| llf_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30 | 1 |
| mooncake-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 1 |
| mooncake-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 |
| mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 4 |
| mooncake-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 3 |
| mooncake-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 5 |

## Caveats carried from the source reports

- E41 and E43 rows in research/EXPERIMENTS.md are provisional (owner review pending). E43 records that its registered score match was not met as written.
- The E41 eager warming arm ran on a later code tree than the cand-tl comparator cells (r1_planner_vs_warm.md R.3 check 7). Under the registered bar it separates below COVEX at full memory and not at half memory.
- The two seed-7 eager warming cells hold HTTP 400 warm pieces (n_errors 122 and 58); the E41 report keeps them.
- The Mooncake line in Figure 1 is the mean of the mooncake-v3 n32 cells, as in the v4.15 panel.
- The targets 0.25 and 0.90 of Figure 3 are those of the code (live2/deficit_feed.py); the A4 report found no numeric value in the paper text.
- Assistance timing carries the known mm_gate FAIL.
- The alert first-token estimate of Figure 2(a) is the logged recomputation of the release re-check, measured from wire time. Recall and assistance use the admission estimate of la_decisions (highest eval_seq with t <= t_submit; the A2 code allows 1 ms and no request differs under the strict rule).

## Teaser (Fig01_teaser), check only, no teaser file changed

The committed v4.15 teaser (seed 4, 20 devices) already draws COVEX and twelve baselines with mooncake-v3 (label Mooncake) as the only Mooncake bar. mooncake and mooncake-v2-dedup are in its rows.json as extra rows and are not drawn. build_v416.py re-scores the 15 cells of that rows.json at the pinned sha.

## Reproduction output

```
Figure 1
  existing panel COVEX cells equal the E41 comparator cells (cand-tl _qp_d356): ok
  full memory bar heights Base / + Evidence / COVEX / eager: ['43.3', '75.3', '84.3', '69.3'] (expected ['43.3', '75.3', '84.3', '69.3']) ok
  full memory Mooncake line: 5.67
  wrote Fig7_ablation_full 1.090 x 1.190 in
  half memory bar heights Base / + Evidence / COVEX / eager: ['39.7', '42.0', '53.7', '17.7'] (expected ['39.7', '42.0', '53.7', '17.7']) ok
  half memory Mooncake line: 6.00
  wrote Fig7_ablation_half 0.650 x 1.190 in
  main panel full memory bar heights Base / + Evidence / COVEX / eager: ['43.3', '75.3', '84.3', '69.3'] (expected ['43.3', '75.3', '84.3', '69.3']) ok
  main panel half memory bar heights Base / + Evidence / COVEX / eager: ['39.7', '42.0', '53.7', '17.7'] (expected ['39.7', '42.0', '53.7', '17.7']) ok
  main panel Mooncake lines full / half: ('5.67', '6.00') (expected ('5.67', '6.00')) ok
  tick label gaps pt (Base to +Evid., +Evid. to COVEX): [np.float64(2.47), np.float64(2.7)]; y tick 0 overlaps Base: False
  main panel size in: (1.744352, 1.138529) (expected (1.744352, 1.138529)) ok
  wrote Fig7_ablation 1.744 x 1.139 in
Figure 2
  admission join: requests whose row differs under strict t <= t_submit (A2 code allows 1 ms): 0
  per cell with a first token: [('covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356', {'recall': 183, 'assistance': 649}), ('covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356', {'recall': 149, 'assistance': 696}), ('covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356', {'recall': 154, 'assistance': 661})]
  counts: alerts admitted 6070, with first token 6065, belief 6065; recall 486, assistance 2006, recall belief 486
  alerts admitted / with a first token: (6070, 6065) (expected (6070, 6065)) ok
  recall / assistance admitted pooled n32: (486, 2007) (expected (486, 2007)) ok
  recall / assistance with a first token pooled n32: (486, 2006) (expected (486, 2006)) ok
  alert latency error median / p90 s: ('0.071', '0.247') (expected ('0.071', '0.247')) ok
  assistance latency error median / p90 s: ('0.115', '0.441') (expected ('0.115', '0.441')) ok
  recall latency error median / p90 s: ('0.266', '0.945') (expected ('0.266', '0.945')) ok
  recall belief error median 0.0061 p90 0.0147 p99 0.4282
  recall belief error median: 0.006 (expected 0.006) ok
  alert belief error median 0.0067 p90 0.0185 p99 0.0230
  alert belief error median: 0.0067 (expected 0.0067) ok
  AppPred_a Alert: n 6065, min 1.6e-05, max 6.64, zeros 0, at or below left edge 0.0246, above right edge 0.0
  AppPred_a Assistance: n 2006, min 1.6e-05, max 5.78, zeros 0, at or below left edge 0.015, above right edge 0.0
  AppPred_a Recall: n 486, min 0.0014, max 5.74, zeros 0, at or below left edge 0.0021, above right edge 0.0
  wrote AppPred_a 1.920 x 1.830 in
  AppPred_b Alert: n 6065, min 0, max 0.463, zeros 637, at or below left edge 0.105, above right edge 0.0
  AppPred_b Recall: n 486, min 0, max 0.965, zeros 5, at or below left edge 0.0185, above right edge 0.0
  wrote AppPred_b 1.370 x 1.830 in
Figure 3
  positive control, units differing from a4_rows.json (of 576): 0 (expected 0) ok
  n16 units meeting target COVEX / Mooncake / cascade / LLF: (43, 24, 1, 18) (expected (43, 24, 1, 18)) ok
  n16 units with zero on-time cloud responses COVEX / Mooncake / cascade / LLF: (0, 2, 8, 13) (expected (0, 2, 8, 13)) ok
  AppDev_a label (a) at (0.245, 1.16) in from the axes lower left, smallest distance to a curve edge 1.24 pt
  wrote AppDev_a 1.920 x 1.520 in
  n32 units meeting target COVEX / Mooncake / cascade / LLF: (37, 0, 0, 0) (expected (37, 0, 0, 0)) ok
  n32 units with zero on-time cloud responses COVEX / Mooncake / cascade / LLF: (3, 46, 48, 66) (expected (3, 46, 48, 66)) ok
  AppDev_b label (b) at (0.245, 1.16) in from the axes lower left, smallest distance to a curve edge 2.60 pt
  wrote AppDev_b 1.370 x 1.520 in
Teaser check
  bars drawn: COVEX (ours) +67, Mooncake +25, Confidence cascade +17, AttentionStore -1, EDF -2, EDF + feasibility -2, SimpleStream -2, StreamScout -2, ECO-LLM -2, LMCache -2, KVFlow -2, Always-cloud FCFS -2, LLF -3
  in rows.json, not drawn: mooncake -2, mooncake-v2-dedup -2
  teaser baselines drawn: 12 (expected 12) ok
  teaser Mooncake bars / superseded ports drawn: (1, 0) (expected (1, 0)) ok
  teaser COVEX / best baseline / ratio: (67, 'Mooncake', 25, '2.7') (expected (67, 'Mooncake', 25, '2.7')) ok
  teaser pgf Mooncake labels / 2.7 annotation: (1, True) (expected (1, True)) ok
validity checked: 64 cells, all err null, run_valid true, digests_equal true
failed: {}
```
