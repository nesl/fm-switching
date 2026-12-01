# MISSING

- figM1 to figM7b: scripts in plots/motivation and data in figures/motivation were not used. The M-series stems were rebuilt from the committed sources named in their earlier captions. Whether each figM variant corresponds one to one is unverified.
- P2 oracle table: results/orchestration/live2/oracle/oracle_fair_table_v2.json carries the banner DRAFT v2 (D345). Its status was not independently verified. The build asserts sha256 b7261deaf9e8.
- F17 latency breakdown: live_latency_sweep.md holds it as a text table, no csv, so only the sweep is drawn.
- Mooncake per-query predictions (N4): not logged, only arm_stats pred_ttft_recall_sum_s and pred_ttft_recall_n.
- eco-llm-slo n32 seed 4: no result (coordinator crash twice), drawn as a label, never as zero.
- E4: the ten extra n16 B1 baseline cells live on overnight-results, not main, and are not used.
- M2: the 32B idle confirmation points (engine_actions_32b_confirmation_m2.json) are read but not drawn.
