# selected_v2 inventory (seed 4, D356)

Built by experiments/analysis/figures/selected_v2/build_v2.py (--seeds 4 default, 4,5,7 wired for the aggregate figures). Font Libertinus Serif. Data pinned per figure in rows.json (origin_main_sha). Nothing in figures/paper/final/ was changed. F10 in final already carries the label "Recall deadline (s)" so no edit was needed.

| stem | section | data | notes |
|---|---|---|---|
| Fig1_teaser (+ .pgf) | 1 | n20 seed 4, s4_B3 cells | four arms exist (COVEX, Mooncake, Confidence cascade, LLF). The nine other baselines of the teaser (LMCache, KVFlow, AttentionStore, ECO-LLM, SimpleStream, StreamScout, EDF, EDF with feasibility, Always-cloud FCFS) are not run at n20 and are named in the caption, not drawn |
| S6_2_e2e | 6.2 | n32 seed 4 | ECO-LLM n32 seed 4 has no result (two coordinator crashes) and is not part of this four-arm figure |
| S6_3_fleet | 6.3 | B1 n16, B3 n20 n24 n32 | LLF negative gains drawn at zero, true values in rows.json |
| S6_4_deadline | 6.4 | B1 and B7 | recall deadline only (see final/DATA_CHECKS.md) |
| S6_5_outage | 6.5 | s4_B5 n20 outage cells | OUTAGE_CHECKS.md |
| N5_wasted_accelerator | 6.6 | n16, n32 cells | panel (a) only, GPU-seconds estimated from budget spend |
| S6_7_live | 6.7 | live_latency_sweep.csv | panel (a) blank for the testbed diagram |
| A1_half_memory | appendix | B1 and B4 | |
| A2_policy_timeline | appendix | n32 seed 4 COVEX, window 700 to 880 s | single column (COVEX only), the optional Mooncake column was not built |
| BG1_accuracy_by_type | background | committed M1, M7, M8 sources | alert is the one-frame condition of the SH-EP study |
| BG2_ttft_by_residency | background | committed ENG1 A to D | host series exists only at about 11k tokens (ENG1 Part D state field) |
| BG3_blocking_and_eviction | background | committed ENG1d (a), seed-4 n16 cells (b) | cold = engine cached_tokens / prompt_tokens < 0.8 |
| M4, M3, F15 | appendix | committed ENG1c, ORIN-REC and ACC2, EARLY1 | restyled |

Not in selected_v2: F11 composition, the ablation figure, F13, F16, P2, N6 and every other stem.
