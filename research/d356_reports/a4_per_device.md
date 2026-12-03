# A4 (reviewer Q5): is every device served, or are some consistently underserved?

Register: full table over 24 committed cells (observed counts). Mechanism of any starvation: UNVERIFIED (not tested here).

## Answer

- No system serves every device to its target at 32 devices. COVEX leaves 3 of 96 device-seed units with no on-time cloud response (Mooncake 46, confidence cascade 48, LLF 66), and 37 of 96 units meet the target (0, 0, 0 for the baselines).
- At 32 devices COVEX is clearly uneven on alerts. 20 of 39 alert units meet rho 0.25 and 19 do not, 16 of them below 0.06 on-time fraction. The median (0.299) hides this split.
- Which alert devices are starved is mostly not a fixed property of the device. In the committed A/A replicate cells (`_qp_aa_d356`), of 39 alert units 9 are below 0.25 in both runs, 10 only in the main cell, 8 only in the replicate, 12 in neither. Within the main runs most starved devices sit near 0.04 in the first 300 s and near 0 afterwards (traced from outcomes, starve.py), i.e. starvation tends to persist within a run.
- One recall device with a usable count is unserved by COVEX in both replicates (seed 7 robo004, 18 opportunities, 3 distinct questions, 0 sent at n32; at n16 it is also the worst unit, 3 of 21 on time). Cause UNVERIFIED. The other two zero units are fragile (robo009 s5 has 1 opportunity and is zero in both runs, robo003 s4 has 4 and is served in the replicate).
- At 16 devices COVEX has no unit with zero on-time cloud responses, 43 of 48 meet the target, all 18 alert and all 9 assistance units meet it, and 16 of 21 recall units do. Mooncake 2 zero units and 24 of 48, cascade 8 and 1, LLF 13 and 18.
- Correctness is a weaker picture than timeliness for recall. COVEX has 5 of 21 (n16) and 8 of 39 (n32) recall units with zero on-time correct cloud answers.
- Relative to device-only (correct by deadline, recall and assistance units), COVEX at n32 is above on 41, equal on 13, below on 3 of 57 units (worst -9, best +13). At n16 above 23, equal 2, below 5 of 30. Baselines also have units below device-only.

## What was run

- origin/main b6a955f3f1c38cb4cfc6044faf4cbb3a664a0e29 (ORIGIN_SHA). The scorer code was mirrored with `git archive` / `git show` into `a4/mirror`. block_score.py and device_attainment.py were copied from the working tree (they are not on origin/main).
- `python3 -I fetch.py` (fetch and validity), `FM_BLOCKSCORE_ROOT=$PWD/mirror python3 -I a4_per_device.py` (main tables, a4_rows.json), `sens.py`, `sens_gain.py` (assistance definition), `starve.py`, `aa_rec.py`, `rb.py` (replicate and trace), `fig_a4.py` (panel). The "fatal: not a git repository" line on stderr comes from the mirrored canon sha lookup and is harmless.
- All 24 cells pass err null, run_valid true, digests_equal true, harness env OK. Nonzero n_errors occurs in some (up to 5, Mooncake n32 s7). The 6 A/A cells used pass the same check.

Cells (label | branch | cell | role):

```
COVEX n16 s4 | main | covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix | covex
Mooncake n16 s4 | main | mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30 | baseline
Confidence cascade n16 s4 | main | confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | baseline
LLF n16 s4 | main | llf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | baseline
COVEX n16 s5 | main | covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | covex
Mooncake n16 s5 | main | mooncake-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | baseline
Confidence cascade n16 s5 | main | confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | baseline
LLF n16 s5 | main | llf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | baseline
COVEX n16 s7 | main | covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | covex
Mooncake n16 s7 | main | mooncake-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | baseline
Confidence cascade n16 s7 | main | confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | baseline
LLF n16 s7 | main | llf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | baseline
COVEX n32 s4 | main | covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | covex
Mooncake n32 s4 | main | mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | baseline
Confidence cascade n32 s4 | main | confidence-cascade_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | baseline
LLF n32 s4 | main | llf_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | baseline
COVEX n32 s5 | main | covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | covex
Mooncake n32 s5 | main | mooncake-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | baseline
Confidence cascade n32 s5 | main | confidence-cascade_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | baseline
LLF n32 s5 | main | llf_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | baseline
COVEX n32 s7 | main | covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | covex
Mooncake n32 s7 | main | mooncake-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | baseline
Confidence cascade n32 s7 | main | confidence-cascade_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | baseline
LLF n32 s7 | main | llf_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | baseline
```

## Definitions

- Device unit = one device in one seed (device ids are reused across seeds with different traces, so units are not merged across seeds). n16 has 48 units (21 recall, 18 alert, 9 assistance), n32 has 96 (39, 39, 18).
- Recall query = one row of the committed `robot_rows` (an opportunity, so re-asks count separately; 1 to 5 distinct questions per device). On time = `source_by_deadline == cloud` (3 s, completion based). On-time correct = that and `cloud_correct`.
- Assistance query = one asst outcome with an SS2 key. On time = (cloud_payload.on_time or within_L) and delivery_status 'delivered' (episodic_lib.ss_correct_in_time, the rule behind the paper's gain). On-time correct = that and the SS2 cloud answer is correct.
- Alert query = one decision instant. Alerts have no per-query correctness, so they are scored by attainment. On time = delivered cloud answer within 1.0 s under d179 `_committed_delivery` and `_within`. Reported as the pooled instant fraction (the paper's A), the mean per-episode attainment (scorer, D232 denominator) and the fraction of episodes at or above 0.25.
- Attainment against target = on-time cloud fraction A (not correct fraction, since the paper defines A as on-time) divided by rho. "Meet rho" means A >= rho.
- Jain = (sum x)^2 / (n sum x^2). Per type on the raw fraction. Across types on min(A/rho, 1), which is my choice (departure, flagged) so that types with different targets can be combined.
- Fragile units: n32 recall has 9 of 39 units with fewer than 10 opportunities (min 1) and 10 with at most 2 distinct questions (computed on all 39). n16 has 3 of 21 with fewer than 10 (min 3). The threshold of 10 is mine. Alert units have 1930 to 1985 instants (117 to 121 episodes), assistance units 118 to 120. Restricted to recall units with n >= 10 at n32 (30 units), zero on-time units are COVEX 1, Mooncake 25, cascade 28, LLF 29, and COVEX median on-time fraction 0.769.

## rho: paper against code (FLAG)

- The paper (sec 3.4, Eq 3, Eq 5, App A) defines rho_tau symbolically. I found no numeric value of rho or kappa in the paper text (text search of paper.txt, figures not inspected for it).
- Code (live2/deficit_feed.py TARGETS, D178 (1)): alert 0.25, recall 0.90, assistance 0.90, gain 2.0. All six COVEX cells log these in coordinator_result.json arm_stats.deficit_feed.
- The code's ledger differs from Eq 5 for alerts. It averages the clipped shortfall max(0.25 - on_time/19, 0) over closed episodes (fixed 19, open episode excluded), not max(0, rho - A) of the cumulative fraction. The scorer divides by each episode's actual instant count.
- Recall and assistance in the ledger use offered opportunities as denominator (re-asks included) and `done_s <= deadline` from completions as on time. The assistance scorer behind the gain uses the first-token flag.
- cf_objective.py also holds an old 0.90-for-all table marked SUPERSEDED with no live path.
- Offline recompute of the ledger's alert shortfall over rho (all episodes, median unit / worst unit): n16 COVEX 0.089/0.128, Mooncake 0.122/0.357, cascade 0.639/0.765, LLF 0.145/0.231. n32 COVEX 0.511/0.992, Mooncake 0.995/1.0, cascade 0.991/1.0, LLF 0.998/1.0. This is an offline approximation, not the logged online state.

## STOP and paper-consistency items (not applied)

1. Section 5.2 says baseline alert attainment is "at most 0.005". From the committed cells the confidence cascade three-seed mean at n32 is 0.0057 (seeds 4, 5, 7 = 0.0094, 0.0015, 0.0062). research/d356_reports/n32_main_3seed.md prints 0.005, which matches the mean of the rounded per-seed values (0.009, 0.001, 0.006). Only the three baselines here were recomputed. "At most 0.006" would be correct for these. The same passage says COVEX is the only policy that still delivers on-time cloud alert responses, but the three baselines have small nonzero on-time fractions (medians 0.001 to 0.003, maxima up to 0.028).
2. Two committed on-time rules disagree for assistance. canon/figdata (paper gain) accepts the first-token flag. scorer/score.py assistive_rows and sweep ss_pool_fraction use completion within 2 s (checked on two cells, 574 of 712 against 683 for COVEX n32 s5). Mean gain over seeds under the completion rule (device-only unchanged) is below. The paper numbers were not changed and this report keeps the canon rule.

| fleet | system | gain canon (paper) | gain completion rule |
|---|---|---|---|
| 16 | COVEX | 43.3 | 41.3 |
| 16 | Mooncake | 23.7 | 15.7 |
| 16 | Confidence cascade | 10.3 | 9.7 |
| 16 | LLF | 13.3 | 9.0 |
| 32 | COVEX | 84.3 | 78.0 |
| 32 | Mooncake | 5.7 | 6.3 |
| 32 | Confidence cascade | 2.3 | 1.7 |
| 32 | LLF | -0.3 | 0.3 |

Assistance on-time fraction per unit under the completion rule (min/median, units meeting 0.9). n16 COVEX 0.847/0.967, 7 of 9 (canon 0.966/0.992, 9). Mooncake 0.303/0.850, 4 (6). n32 COVEX 0.280/0.877, 6 of 18 (canon 0.857/0.920, 11). Cascade and LLF meet none under either. So the COVEX n32 meet count of 37 of 96 would be 32 of 96.

## Results consistency check (CLAUDE.md, seven)

1. Cross-check. Pooled gain of all 24 cells equals the Fig05 means table notes (COVEX n16 54/33/43, n32 91/93/69; Mooncake 25/21/25, 7/1/9; cascade 17/-1/15, 3/-1/5; LLF 9/13/18, 0/-1/0). COVEX n32 alert attainment mean 0.233 equals n32_main_3seed.md. Cascade alert mean disagrees in the third decimal (item 1, ratio 1.14, explained by rounding).
2. Physical plausibility. No new latency, rate or size measurement. Not applicable.
3. Distribution. min/median/max and ties reported. The n32 COVEX alert distribution is bimodal, so the median and Jain alone understate it. Zero-valued ties for baselines are real floor values (on-time count 0).
4. Definition audit. Three on-time rules exist (items above). Recall robot_rows agrees with d179 delivery on every row of all 24 cells (0 mismatches). "Query" includes re-asks.
5. Claim linkage. Bears on the sec 3.4 constraint A >= rho and the underservice motivation. It supports that COVEX serves more devices than the three baselines. It does not support that the deficit weighting meets the targets or prevents persistent underservice at 32 devices (App A already says deficits record shortfalls rather than guarantee attainment). The effect of the deficit weighting itself is not tested here (no ablation, no causal claim).
6. Proxy validity. On-time cloud fraction is service, not correctness. Correct fraction is given beside it for recall and assistance. Alert attainment says nothing about alert correctness. Unit = device-seed, three seeds, one run per cell.
7. Control validation. Per-device sums reproduce cell_core robot, SS and both device-only counts in all 24 cells. Per-device alert on-time and instant counts equal the committed scorer's sweep.dashcam_per_device (0 mismatched devices). Mean episode attainment equals cell_core. The original device_attainment.py run on COVEX and Mooncake n32 s5 gives the same alert attainment (0.246, 0.004); its assistance column uses the completion rule, hence 0.280 for asst000.

Mechanism verification: not a causal sweep, so Steps 1 to 4 do not apply. No null is claimed.

## Candidate panel

`fig/A4_per_device_attainment.{pdf,pgf,png,rows.json,caption.txt}`. ECDF over the 96 device-seed units at n32 of A/rho, COVEX against the three baselines, dashed line at 1. 9.5 pt, v4 row colours, no error bars. Not run through the v4 legend-overlap checker or a TeX compile test of the .pgf (UNVERIFIED).

## Paper-ready summary

With 16 devices every device receives on-time cloud responses under COVEX and 43 of 48 device and seed combinations meet their service target, compared with at most 24 under any of Mooncake, LLF and the confidence cascade. With 32 devices COVEX leaves 3 of 96 without any on-time cloud response while these baselines leave between 46 and 66. Targets are not met uniformly under this overload, since only 20 of 39 alert cases reach the alert target and most of the others receive almost no on-time cloud response. The service deficits therefore record shortfalls under overload and do not guarantee that every device attains its target.

(The sentence assumes the targets 0.25 for alerts and 0.90 for recall and assistance are stated in the paper, which they currently are not.)

## Full tables

## Fleet n16, seeds 4, 5, 7 pooled as device-seed units

### recall (rho 0.9); device-seed units 21; queries per device min/median/max 3/16/32; distinct questions per device min/median/max 1/3/5

**on-time cloud fraction**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.143 / 1.000 / 1.000 | robo004 s7 0.143 (n=21; 1 tied) | 0 | 0.946 | 16/21 | 1.111 |
| Mooncake | 0.000 / 0.158 / 0.333 | robo000 s7 0.000 (n=8; 2 tied) | 2 | 0.781 | 0/21 | 0.175 |
| Confidence cascade | 0.000 / 0.062 / 0.733 | robo000 s5 0.000 (n=22; 8 tied) | 8 | 0.379 | 0/21 | 0.069 |
| LLF | 0.000 / 0.000 / 0.200 | robo002 s7 0.000 (n=32; 13 tied) | 13 | 0.294 | 0/21 | 0.000 |

**on-time CORRECT cloud fraction**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.000 / 0.519 / 0.900 | robo001 s4 0.000 (n=21; 5 tied) | 5 | 0.659 |  |  |
| Mooncake | 0.000 / 0.074 / 0.300 | robo005 s5 0.000 (n=23; 7 tied) | 7 | 0.516 |  |  |
| Confidence cascade | 0.000 / 0.000 / 0.733 | robo002 s7 0.000 (n=32; 12 tied) | 12 | 0.211 |  |  |
| LLF | 0.000 / 0.000 / 0.188 | robo002 s7 0.000 (n=32; 15 tied) | 15 | 0.230 |  |  |

per seed

| system | seed | devices | on-time frac min/med/max | zero on-time | meet rho | on-time correct frac min/med/max | devices below device-only |
|---|---|---|---|---|---|---|---|
| COVEX | 4 | 7 | 0.667 / 0.952 / 1.000 | 0 | 6 | 0.000 / 0.667 / 0.875 | 1 |
| COVEX | 5 | 7 | 0.667 / 1.000 / 1.000 | 0 | 6 | 0.000 / 0.364 / 0.900 | 3 |
| COVEX | 7 | 7 | 0.143 / 1.000 / 1.000 | 0 | 4 | 0.000 / 0.438 / 0.867 | 1 |
| Mooncake | 4 | 7 | 0.125 / 0.150 / 0.308 | 0 | 0 | 0.000 / 0.133 / 0.250 | 0 |
| Mooncake | 5 | 7 | 0.000 / 0.200 / 0.318 | 1 | 0 | 0.000 / 0.045 / 0.300 | 2 |
| Mooncake | 7 | 7 | 0.000 / 0.156 / 0.333 | 1 | 0 | 0.000 / 0.067 / 0.125 | 1 |
| Confidence cascade | 4 | 7 | 0.000 / 0.062 / 0.600 | 3 | 0 | 0.000 / 0.062 / 0.600 | 0 |
| Confidence cascade | 5 | 7 | 0.000 / 0.000 / 0.400 | 4 | 0 | 0.000 / 0.000 / 0.043 | 2 |
| Confidence cascade | 7 | 7 | 0.000 / 0.143 / 0.733 | 1 | 0 | 0.000 / 0.062 / 0.733 | 1 |
| LLF | 4 | 7 | 0.000 / 0.000 / 0.150 | 4 | 0 | 0.000 / 0.000 / 0.150 | 0 |
| LLF | 5 | 7 | 0.000 / 0.000 / 0.182 | 5 | 0 | 0.000 / 0.000 / 0.000 | 1 |
| LLF | 7 | 7 | 0.000 / 0.000 / 0.200 | 4 | 0 | 0.000 / 0.000 / 0.188 | 0 |

### alert (rho 0.25); device-seed units 18; queries per device min/median/max 1934/1961.0/1984; episodes per device 118/119.0/120

**on-time cloud fraction**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.699 / 0.756 / 0.815 | dash003 s7 0.699 (n=1975; 1 tied) | 0 | 0.999 | 18/18 | 3.022 |
| Mooncake | 0.485 / 0.741 / 0.820 | dash003 s4 0.485 (n=1965; 1 tied) | 0 | 0.962 | 18/18 | 2.964 |
| Confidence cascade | 0.120 / 0.195 / 0.256 | dash004 s5 0.120 (n=1948; 1 tied) | 0 | 0.965 | 1/18 | 0.779 |
| LLF | 0.580 / 0.748 / 0.783 | dash005 s4 0.580 (n=1952; 1 tied) | 0 | 0.989 | 18/18 | 2.992 |

**mean per-episode attainment (scorer)**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.697 / 0.751 / 0.809 | dash003 s7 0.697 (n=1975; 1 tied) | 0 | 0.999 | 18/18 | 3.004 |
| Mooncake | 0.490 / 0.738 / 0.811 | dash005 s4 0.490 (n=1952; 1 tied) | 0 | 0.964 | 18/18 | 2.952 |
| Confidence cascade | 0.127 / 0.198 / 0.256 | dash004 s5 0.127 (n=1948; 1 tied) | 0 | 0.964 | 2/18 | 0.792 |
| LLF | 0.580 / 0.745 / 0.778 | dash005 s4 0.580 (n=1952; 1 tied) | 0 | 0.989 | 18/18 | 2.979 |

**fraction of episodes >= 0.25**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.858 / 0.903 / 0.924 | dash003 s7 0.858 (n=1975; 1 tied) | 0 | 1.000 |  |  |
| Mooncake | 0.592 / 0.857 / 0.916 | dash004 s4 0.592 (n=1983; 1 tied) | 0 | 0.977 |  |  |
| Confidence cascade | 0.178 / 0.298 / 0.400 | dash004 s5 0.178 (n=1948; 1 tied) | 0 | 0.958 |  |  |
| LLF | 0.695 / 0.831 / 0.917 | dash005 s4 0.695 (n=1952; 1 tied) | 0 | 0.994 |  |  |

per seed

| system | seed | devices | on-time frac min/med/max | zero on-time | meet rho | on-time correct frac min/med/max | devices below device-only |
|---|---|---|---|---|---|---|---|
| COVEX | 4 | 6 | 0.704 / 0.753 / 0.763 | 0 | 6 |  |  |
| COVEX | 5 | 6 | 0.722 / 0.754 / 0.764 | 0 | 6 |  |  |
| COVEX | 7 | 6 | 0.699 / 0.775 / 0.815 | 0 | 6 |  |  |
| Mooncake | 4 | 6 | 0.485 / 0.495 / 0.511 | 0 | 6 |  |  |
| Mooncake | 5 | 6 | 0.727 / 0.741 / 0.746 | 0 | 6 |  |  |
| Mooncake | 7 | 6 | 0.807 / 0.815 / 0.820 | 0 | 6 |  |  |
| Confidence cascade | 4 | 6 | 0.152 / 0.196 / 0.222 | 0 | 0 |  |  |
| Confidence cascade | 5 | 6 | 0.120 / 0.212 / 0.256 | 0 | 1 |  |  |
| Confidence cascade | 7 | 6 | 0.139 / 0.183 / 0.240 | 0 | 0 |  |  |
| LLF | 4 | 6 | 0.580 / 0.602 / 0.620 | 0 | 6 |  |  |
| LLF | 5 | 6 | 0.747 / 0.760 / 0.783 | 0 | 6 |  |  |
| LLF | 7 | 6 | 0.732 / 0.753 / 0.764 | 0 | 6 |  |  |

### assistance (rho 0.9); device-seed units 9; queries per device min/median/max 118/119/120; distinct questions per device min/median/max 118/119/120

**on-time cloud fraction**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.966 / 0.992 / 1.000 | asst002 s5 0.966 (n=118; 1 tied) | 0 | 1.000 | 9/9 | 1.102 |
| Mooncake | 0.858 / 0.949 / 0.983 | asst001 s4 0.858 (n=120; 1 tied) | 0 | 0.998 | 6/9 | 1.055 |
| Confidence cascade | 0.400 / 0.449 / 0.492 | asst001 s4 0.400 (n=120; 1 tied) | 0 | 0.995 | 0/9 | 0.499 |
| LLF | 0.381 / 0.664 / 0.746 | asst002 s4 0.381 (n=118; 1 tied) | 0 | 0.963 | 0/9 | 0.738 |

**on-time CORRECT cloud fraction**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.437 / 0.658 / 0.683 | asst000 s4 0.437 (n=119; 1 tied) | 0 | 0.969 |  |  |
| Mooncake | 0.395 / 0.592 / 0.658 | asst000 s4 0.395 (n=119; 1 tied) | 0 | 0.969 |  |  |
| Confidence cascade | 0.151 / 0.195 / 0.220 | asst000 s7 0.151 (n=119; 1 tied) | 0 | 0.987 |  |  |
| LLF | 0.210 / 0.333 / 0.500 | asst000 s4 0.210 (n=119; 1 tied) | 0 | 0.931 |  |  |

per seed

| system | seed | devices | on-time frac min/med/max | zero on-time | meet rho | on-time correct frac min/med/max | devices below device-only |
|---|---|---|---|---|---|---|---|
| COVEX | 4 | 3 | 0.967 / 0.983 / 0.992 | 0 | 3 | 0.437 / 0.658 / 0.669 | 0 |
| COVEX | 5 | 3 | 0.966 / 0.983 / 0.992 | 0 | 3 | 0.449 / 0.636 / 0.667 | 0 |
| COVEX | 7 | 3 | 0.992 / 0.992 / 1.000 | 0 | 3 | 0.445 / 0.675 / 0.683 | 0 |
| Mooncake | 4 | 3 | 0.858 / 0.866 / 0.890 | 0 | 0 | 0.395 / 0.585 / 0.592 | 0 |
| Mooncake | 5 | 3 | 0.933 / 0.949 / 0.983 | 0 | 3 | 0.441 / 0.633 / 0.636 | 0 |
| Mooncake | 7 | 3 | 0.950 / 0.950 / 0.967 | 0 | 3 | 0.420 / 0.642 / 0.658 | 0 |
| Confidence cascade | 4 | 3 | 0.400 / 0.449 / 0.487 | 0 | 0 | 0.167 / 0.185 / 0.220 | 0 |
| Confidence cascade | 5 | 3 | 0.417 / 0.458 / 0.492 | 0 | 0 | 0.192 / 0.195 / 0.220 | 2 |
| Confidence cascade | 7 | 3 | 0.417 / 0.433 / 0.471 | 0 | 0 | 0.151 / 0.200 / 0.208 | 0 |
| LLF | 4 | 3 | 0.381 / 0.513 / 0.592 | 0 | 0 | 0.210 / 0.263 / 0.425 | 0 |
| LLF | 5 | 3 | 0.492 / 0.729 / 0.746 | 0 | 0 | 0.322 / 0.333 / 0.500 | 0 |
| LLF | 7 | 3 | 0.664 / 0.700 / 0.717 | 0 | 0 | 0.294 / 0.467 / 0.492 | 0 |

### n16 all types together

| system | units | A/rho min / median / max | worst unit | units with zero on-time cloud | Jain of min(A/rho,1) | same, alert A = episode mean | meet rho | recall+assist devices above/equal/below device-only |
|---|---|---|---|---|---|---|---|---|
| COVEX | 48 | 0.159 / 1.111 / 3.259 | robo004 s7 0.159 (n=21; 1 tied) | 0 (none) | 0.980 | 0.980 | 43/48 | 23/2/5 (worst -9, best +13) |
| Mooncake | 48 | 0.000 / 1.013 / 3.281 | robo000 s7 0.000 (n=8; 2 tied) | 2 (recall 2) | 0.729 | 0.729 | 24/48 | 20/7/3 (worst -4, best +12) |
| Confidence cascade | 48 | 0.000 / 0.504 / 1.025 | robo000 s5 0.000 (n=22; 8 tied) | 8 (recall 8) | 0.679 | 0.678 | 1/48 | 9/16/5 (worst -2, best +11) |
| LLF | 48 | 0.000 / 0.613 / 3.134 | robo002 s7 0.000 (n=32; 13 tied) | 13 (recall 13) | 0.587 | 0.587 | 18/48 | 12/17/1 (worst -1, best +8) |

## Fleet n32, seeds 4, 5, 7 pooled as device-seed units

### recall (rho 0.9); device-seed units 39; queries per device min/median/max 1/15/44; distinct questions per device min/median/max 1/3/5

**on-time cloud fraction**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.000 / 0.700 / 1.000 | robo004 s7 0.000 (n=18; 3 tied) | 3 | 0.844 | 6/39 | 0.778 |
| Mooncake | 0.000 / 0.000 / 0.071 | robo010 s4 0.000 (n=44; 34 tied) | 34 | 0.124 | 0/39 | 0.000 |
| Confidence cascade | 0.000 / 0.000 / 0.161 | robo010 s4 0.000 (n=44; 37 tied) | 37 | 0.043 | 0/39 | 0.000 |
| LLF | 0.000 / 0.000 / 0.032 | robo010 s4 0.000 (n=44; 38 tied) | 38 | 0.026 | 0/39 | 0.000 |

**on-time CORRECT cloud fraction**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.000 / 0.452 / 0.929 | robo012 s7 0.000 (n=21; 8 tied) | 8 | 0.661 |  |  |
| Mooncake | 0.000 / 0.000 / 0.071 | robo010 s4 0.000 (n=44; 36 tied) | 36 | 0.077 |  |  |
| Confidence cascade | 0.000 / 0.000 / 0.161 | robo010 s4 0.000 (n=44; 37 tied) | 37 | 0.043 |  |  |
| LLF | 0.000 / 0.000 / 0.032 | robo010 s4 0.000 (n=44; 38 tied) | 38 | 0.026 |  |  |

per seed

| system | seed | devices | on-time frac min/med/max | zero on-time | meet rho | on-time correct frac min/med/max | devices below device-only |
|---|---|---|---|---|---|---|---|
| COVEX | 4 | 13 | 0.000 / 0.700 / 0.962 | 1 | 2 | 0.000 / 0.500 / 0.857 | 1 |
| COVEX | 5 | 13 | 0.000 / 0.800 / 1.000 | 1 | 3 | 0.000 / 0.474 / 0.929 | 1 |
| COVEX | 7 | 13 | 0.000 / 0.650 / 0.935 | 1 | 1 | 0.000 / 0.429 / 0.667 | 1 |
| Mooncake | 4 | 13 | 0.000 / 0.000 / 0.067 | 11 | 0 | 0.000 / 0.000 / 0.000 | 0 |
| Mooncake | 5 | 13 | 0.000 / 0.000 / 0.071 | 12 | 0 | 0.000 / 0.000 / 0.071 | 0 |
| Mooncake | 7 | 13 | 0.000 / 0.000 / 0.067 | 11 | 0 | 0.000 / 0.000 / 0.067 | 0 |
| Confidence cascade | 4 | 13 | 0.000 / 0.000 / 0.061 | 12 | 0 | 0.000 / 0.000 / 0.061 | 0 |
| Confidence cascade | 5 | 13 | 0.000 / 0.000 / 0.000 | 13 | 0 | 0.000 / 0.000 / 0.000 | 0 |
| Confidence cascade | 7 | 13 | 0.000 / 0.000 / 0.161 | 12 | 0 | 0.000 / 0.000 / 0.161 | 0 |
| LLF | 4 | 13 | 0.000 / 0.000 / 0.000 | 13 | 0 | 0.000 / 0.000 / 0.000 | 0 |
| LLF | 5 | 13 | 0.000 / 0.000 / 0.000 | 13 | 0 | 0.000 / 0.000 / 0.000 | 0 |
| LLF | 7 | 13 | 0.000 / 0.000 / 0.032 | 12 | 0 | 0.000 / 0.000 / 0.032 | 0 |

### alert (rho 0.25); device-seed units 39; queries per device min/median/max 1930/1963/1985; episodes per device 117/119/121

**on-time cloud fraction**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.008 / 0.299 / 0.567 | dash011 s4 0.008 (n=1953; 1 tied) | 0 | 0.571 | 20/39 | 1.194 |
| Mooncake | 0.000 / 0.002 / 0.014 | dash005 s7 0.000 (n=1971; 12 tied) | 12 | 0.453 | 0/39 | 0.006 |
| Confidence cascade | 0.000 / 0.003 / 0.028 | dash010 s4 0.000 (n=1985; 10 tied) | 10 | 0.427 | 0/39 | 0.012 |
| LLF | 0.000 / 0.001 / 0.014 | dash006 s7 0.000 (n=1963; 17 tied) | 17 | 0.401 | 0/39 | 0.002 |

**mean per-episode attainment (scorer)**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.007 / 0.301 / 0.550 | dash011 s4 0.007 (n=1953; 2 tied) | 0 | 0.572 | 20/39 | 1.203 |
| Mooncake | 0.000 / 0.002 / 0.012 | dash005 s7 0.000 (n=1971; 12 tied) | 12 | 0.474 | 0/39 | 0.007 |
| Confidence cascade | 0.000 / 0.003 / 0.027 | dash010 s4 0.000 (n=1985; 10 tied) | 10 | 0.403 | 0/39 | 0.011 |
| LLF | 0.000 / 0.000 / 0.012 | dash006 s7 0.000 (n=1963; 17 tied) | 17 | 0.402 | 0/39 | 0.002 |

**fraction of episodes >= 0.25**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.008 / 0.454 / 0.723 | dash000 s5 0.008 (n=1967; 1 tied) | 0 | 0.575 |  |  |
| Mooncake | 0.000 / 0.000 / 0.017 | dash007 s7 0.000 (n=1973; 23 tied) | 23 | 0.378 |  |  |
| Confidence cascade | 0.000 / 0.000 / 0.042 | dash010 s4 0.000 (n=1985; 20 tied) | 20 | 0.342 |  |  |
| LLF | 0.000 / 0.000 / 0.017 | dash007 s7 0.000 (n=1973; 23 tied) | 23 | 0.371 |  |  |

per seed

| system | seed | devices | on-time frac min/med/max | zero on-time | meet rho | on-time correct frac min/med/max | devices below device-only |
|---|---|---|---|---|---|---|---|
| COVEX | 4 | 13 | 0.008 / 0.299 / 0.437 | 0 | 7 |  |  |
| COVEX | 5 | 13 | 0.009 / 0.354 / 0.509 | 0 | 7 |  |  |
| COVEX | 7 | 13 | 0.009 / 0.200 / 0.567 | 0 | 6 |  |  |
| Mooncake | 4 | 13 | 0.000 / 0.003 / 0.011 | 4 | 0 |  |  |
| Mooncake | 5 | 13 | 0.000 / 0.003 / 0.014 | 1 | 0 |  |  |
| Mooncake | 7 | 13 | 0.000 / 0.000 / 0.010 | 7 | 0 |  |  |
| Confidence cascade | 4 | 13 | 0.000 / 0.008 / 0.028 | 2 | 0 |  |  |
| Confidence cascade | 5 | 13 | 0.000 / 0.001 / 0.009 | 6 | 0 |  |  |
| Confidence cascade | 7 | 13 | 0.000 / 0.005 / 0.016 | 2 | 0 |  |  |
| LLF | 4 | 13 | 0.000 / 0.002 / 0.013 | 4 | 0 |  |  |
| LLF | 5 | 13 | 0.000 / 0.003 / 0.014 | 5 | 0 |  |  |
| LLF | 7 | 13 | 0.000 / 0.000 / 0.009 | 8 | 0 |  |  |

### assistance (rho 0.9); device-seed units 18; queries per device min/median/max 118/119.0/120; distinct questions per device min/median/max 118/119.0/120

**on-time cloud fraction**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.857 / 0.920 / 0.983 | asst005 s4 0.857 (n=119; 1 tied) | 0 | 0.998 | 11/18 | 1.022 |
| Mooncake | 0.051 / 0.096 / 0.193 | asst002 s4 0.051 (n=118; 2 tied) | 0 | 0.865 | 0/18 | 0.107 |
| Confidence cascade | 0.000 / 0.025 / 0.100 | asst001 s5 0.000 (n=118; 1 tied) | 1 | 0.635 | 0/18 | 0.028 |
| LLF | 0.000 / 0.000 / 0.008 | asst002 s5 0.000 (n=120; 11 tied) | 11 | 0.389 | 0/18 | 0.000 |

**on-time CORRECT cloud fraction**

| system | min / median / max | worst device | devices at 0 | Jain | meet rho | median A/rho |
|---|---|---|---|---|---|---|
| COVEX | 0.250 / 0.622 / 0.689 | asst003 s4 0.250 (n=120; 1 tied) | 0 | 0.926 |  |  |
| Mooncake | 0.025 / 0.050 / 0.136 | asst003 s7 0.025 (n=119; 1 tied) | 0 | 0.798 |  |  |
| Confidence cascade | 0.000 / 0.013 / 0.050 | asst004 s5 0.000 (n=119; 4 tied) | 4 | 0.571 |  |  |
| LLF | 0.000 / 0.000 / 0.008 | asst003 s4 0.000 (n=120; 16 tied) | 16 | 0.111 |  |  |

per seed

| system | seed | devices | on-time frac min/med/max | zero on-time | meet rho | on-time correct frac min/med/max | devices below device-only |
|---|---|---|---|---|---|---|---|
| COVEX | 4 | 6 | 0.857 / 0.890 / 0.924 | 0 | 2 | 0.250 / 0.599 / 0.661 | 0 |
| COVEX | 5 | 6 | 0.949 / 0.954 / 0.983 | 0 | 6 | 0.252 / 0.647 / 0.689 | 0 |
| COVEX | 7 | 6 | 0.866 / 0.900 / 0.924 | 0 | 3 | 0.261 / 0.598 / 0.661 | 0 |
| Mooncake | 4 | 6 | 0.051 / 0.130 / 0.161 | 0 | 0 | 0.033 / 0.034 / 0.136 | 2 |
| Mooncake | 5 | 6 | 0.051 / 0.089 / 0.176 | 0 | 0 | 0.034 / 0.050 / 0.076 | 1 |
| Mooncake | 7 | 6 | 0.067 / 0.092 / 0.193 | 0 | 0 | 0.025 / 0.055 / 0.084 | 1 |
| Confidence cascade | 4 | 6 | 0.025 / 0.042 / 0.100 | 0 | 0 | 0.008 / 0.021 / 0.050 | 2 |
| Confidence cascade | 5 | 6 | 0.000 / 0.008 / 0.017 | 1 | 0 | 0.000 / 0.004 / 0.017 | 2 |
| Confidence cascade | 7 | 6 | 0.025 / 0.025 / 0.067 | 0 | 0 | 0.000 / 0.017 / 0.025 | 2 |
| LLF | 4 | 6 | 0.000 / 0.000 / 0.008 | 4 | 0 | 0.000 / 0.000 / 0.000 | 0 |
| LLF | 5 | 6 | 0.000 / 0.000 / 0.008 | 5 | 0 | 0.000 / 0.000 / 0.000 | 1 |
| LLF | 7 | 6 | 0.000 / 0.008 / 0.008 | 2 | 0 | 0.000 / 0.000 / 0.008 | 1 |

### n32 all types together

| system | units | A/rho min / median / max | worst unit | units with zero on-time cloud | Jain of min(A/rho,1) | same, alert A = episode mean | meet rho | recall+assist devices above/equal/below device-only |
|---|---|---|---|---|---|---|---|---|
| COVEX | 96 | 0.000 / 0.946 / 2.269 | robo004 s7 0.000 (n=18; 3 tied) | 3 (recall 3) | 0.780 | 0.780 | 37/96 | 41/13/3 (worst -9, best +13) |
| Mooncake | 96 | 0.000 / 0.003 / 0.215 | dash005 s7 0.000 (n=1971; 46 tied) | 46 (alert 12, recall 34) | 0.293 | 0.285 | 0/96 | 11/42/4 (worst -2, best +4) |
| Confidence cascade | 96 | 0.000 / 0.001 / 0.179 | dash010 s4 0.000 (n=1985; 48 tied) | 48 (alert 10, assistance 1, recall 37) | 0.275 | 0.267 | 0/96 | 6/45/6 (worst -1, best +5) |
| LLF | 96 | 0.000 / 0.000 / 0.054 | dash006 s7 0.000 (n=1963; 66 tied) | 66 (alert 17, assistance 11, recall 38) | 0.207 | 0.212 | 0/96 | 1/54/2 (worst -1, best +1) |

