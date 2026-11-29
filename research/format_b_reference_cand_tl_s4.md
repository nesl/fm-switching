# Format-B reference cell, cand-tl n16 seed 4 (2026-11-28 / 29, H100, GPU 2)

Two cells of `covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp`, identical config (FM_SS_FORMAT=B, FAIR_TABLE=v2, LIVE2_SS_TEXT_LOG=1, core set A), differing only in the per-action fix:

| cell | env | robot cbd (of 132) | cloud on-time | robot acc on served | assistive on-time |
|---|---|---|---|---|---|
| `_qp_actionfix` | fix ON (default) | 81 | 0.939 | 0.667 | 0.938 |
| `_qp_actionfix_off` (twin) | LIVE2_DECISION_BUF=1, LIVE2_BELIEF_MEMO=0 | 87 | 0.909 | 0.645 | 0.950 |

Earlier same-config cbd (pre-fix harness, letter format): 84, 85, 84, 85. Twin vs fix-on differs by 6 of 132 in cbd (limit 4) and fails 5 metrics against the A/A same-code band (robot_cbd, robot_cloud_ontime, robot_acc_on_served, assistive_ontime, ap@1.5).
Both cells clean: result received, decision log complete (twin 17,020 rows = n_decisions; fix-on 17,028), lag_med_max 0.032 / 0.034 s, wall_s 1,200.

**Reading:** two cells cannot separate the fix from run-to-run noise (cbd 81, 87 against 84, 85, 84, 85). Per the pre-approved rule the held-out seed-1 remainder ran with the fix OFF (flagged in each cell's harness.json); D356 then restored fix ON for the seed-4 queue.
Files: `results/orchestration/live2/frozen_test/runs/<cell>_actionfix{,_off}/` (files over 5 MB gzipped, D166; harness.json written from the check scripts).
