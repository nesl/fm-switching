27c27
< | `confidence-cascade_n16_s6_1200s_h27_3t_L3_epg_rq30` | robot_headline.correct_answers_delivered_by_deadline | 0.0579 | 0.0579 | 1.0000 | 7 of 121 | 7 of 121 | 0.0579 | 0.0579 | 0 | 0 | yes |  [OLD DATA: harness unfixed (D346)]
---
> | `confidence-cascade_n16_s6_1200s_h27_3t_L3_epg_rq30` | robot_headline.correct_answers_delivered_by_deadline | 0.0579 | 0.0579 | 1.0000 | 7 of 121 | 7 of 121 | 0.0579 | 0.0579 | 0 | 0 | yes |  [OLD DATA: harness unfixed (D346)] [OLD CODE: predates 8986f593; reader positive control only, not a table row]
49c49
< Of those 70 cells, **21 sit exactly ON their seed's floor**, 44 are above it and 5 are below it (below is flagged in its own section). **5 have ZERO cloud standing**: `attentionstore-prefetch_n16_s7_1200s_h27_3t_L3_epg_rq30`, `confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30`, `confidence-cascade_n16_s6_1200s_h27_3t_L3_epg_rq30`, `confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30`, `querystream-proactive_n16_s7_1200s_h27_3t_L3_epg_rq30`. These cells score the DEVICE FLOOR whatever their mechanism did: no cloud answer stands, so the headline cannot differ from the arm-independent floor. That is not by itself a port-rule failure (an arm may have escalated and had every answer arrive late, which is `confidence-cascade`'s case and is a RERUN item under D154 (5)), but it IS the signature that a number carries no information about the arm.  [OLD DATA: harness unfixed (D346)]
---
> Of those 70 cells, **18 sit exactly ON their seed's floor**, 46 are above it and 6 are below it (below is flagged in its own section). **2 have ZERO cloud standing**: `attentionstore-prefetch_n16_s7_1200s_h27_3t_L3_epg_rq30`, `querystream-proactive_n16_s7_1200s_h27_3t_L3_epg_rq30`. These cells score the DEVICE FLOOR whatever their mechanism did: no cloud answer stands, so the headline cannot differ from the arm-independent floor. That is not by itself a port-rule failure (an arm may have escalated and had every answer arrive late, which is `confidence-cascade`'s case and is a RERUN item under D154 (5)), but it IS the signature that a number carries no information about the arm.  [OLD DATA: harness unfixed (D346)]
64,67c64,67
< | `confidence-cascade` | 4 | 0.3939 | 52 of 132 | 0.3712 | 49 of 132 | +0.0227 | above | 3 | 3 of 132 (0.0227) | 55 of 357 (0.1541) | MEETS | not met | True | `1d3571f6` |
< | `confidence-cascade` | 5 | 0.2992 | 38 of 127 | 0.2992 | 38 of 127 | +0.0000 | at | 0 | 0 of 127 (0.0000) | 36 of 356 (0.1011) | FAIL | not met | True | `c80562c9` |
< | `confidence-cascade` | 6 | 0.0579 | 7 of 121 | 0.0579 | 7 of 121 | +0.0000 | at | 0 | 0 of 121 (0.0000) | 27 of 357 (0.0756) | FAIL | not met | True | `622bd591` |
< | `confidence-cascade` | 7 | 0.2952 | 31 of 105 | 0.2952 | 31 of 105 | +0.0000 | at | 0 | 0 of 105 (0.0000) | 14 of 359 (0.0390) | FAIL | not met | True | `2a7039c4` |
---
> | `confidence-cascade` | 4 | 0.4773 | 63 of 132 | 0.3712 | 49 of 132 | +0.1061 | above | 23 | 23 of 132 (0.1742) | 159 of 357 (0.4454) | FAIL | not met | True | `4b01d9d0` |
> | `confidence-cascade` | 5 | 0.2835 | 36 of 127 | 0.2992 | 38 of 127 | -0.0157 | below | 14 | 14 of 127 (0.1102) | 163 of 356 (0.4579) | FAIL | not met | True | `9ce4d074` |
> | `confidence-cascade` | 6 | 0.1983 | 24 of 121 | 0.0579 | 7 of 121 | +0.1405 | above | 26 | 26 of 121 (0.2149) | 151 of 357 (0.4230) | FAIL | not met | True | `40bd9009` |
> | `confidence-cascade` | 7 | 0.4000 | 42 of 105 | 0.2952 | 31 of 105 | +0.1048 | above | 23 | 23 of 105 (0.2190) | 162 of 359 (0.4513) | FAIL | not met | True | `8067c655` |
178c178
< | 4 | 0.3712 | 49 of 132 | 19 | 0.1364 | 0.6136 | `covex-v6-state-uo` | 6 of 19 | 2 of 19 |
---
> | 4 | 0.3712 | 49 of 132 | 19 | 0.1364 | 0.6136 | `covex-v6-state-uo` | 5 of 19 | 2 of 19 |
213c213
< - `confidence-cascade`: PASSES the port rule: 57 / 44 / 35 escalations at seeds 6 / 4 / 5, counted from the decision log and independently reconstructed offline from the committed StudyE7 confidence table plus the DEV-fitted floor. Its separate problem, that none of the 57 was delivered inside the 3 s deadline at seed 6 or seed 5, is a live-timing matter already queued by D154 (5) as a RERUN item, not a re-score and not an exclusion.
---
> - `confidence-cascade`: PASSES the port rule: 57 / 44 / 35 escalations at seeds 6 / 4 / 5, counted from the decision log and independently reconstructed offline from the committed StudyE7 confidence table plus the DEV-fitted floor. Its separate problem, that none of the 57 was delivered inside the 3 s deadline at seed 6 or seed 5, is a live-timing matter already queued by D154 (5) as a RERUN item, not a re-score and not an exclusion. [OLD CODE: these counts and the 'none delivered in 3 s' statement describe the plain cells, superseded by the `_rerun` cells (escalation rate 0.9165 -> 0.284 at 8986f593)]
214a215,227
> 
> ## SUPERSEDED: confidence-cascade plain cells, OLD CODE (kept for provenance, not in the matrix above)
> 
> USER RULING 2026-11-28: confidence-cascade's code after commit 8986f593 (D205 step 2, cbd 165 pooled) is the cascade everywhere. The matrix above reads the four `_rerun` cells (`confidence-cascade_n16_s{4,5,6,7}_1200s_h27_3t_L3_epg_rq30_rerun`, clean by the D346 list, committed after 8986f593, read at `e588eb9c`). The plain cells below ran on the code BEFORE 8986f593 (the arm read the cloud-score placeholder instead of the device score; escalation rate 0.9165) and are tagged OLD CODE; the D346 tag applies in addition where the list flags them. Nothing is deleted. Pooled correct-by-deadline: plain 128 (52+38+7+31), `_rerun` 165 (63+36+24+42).
> 
> | cell | seed | by_deadline | hits/n | cloud std | dashcam | sha | tags |
> |---|---|---|---|---|---|---|---|
> | `confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30` | 4 | 0.3939 | 52 of 132 | 3 | MEETS | `1d3571f6` | [OLD CODE] [OLD DATA: harness unfixed (D346), MARGINAL] |
> | `confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30` | 5 | 0.2992 | 38 of 127 | 0 | FAIL | `c80562c9` | [OLD CODE] [OLD DATA: harness unfixed (D346), SATURATED] |
> | `confidence-cascade_n16_s6_1200s_h27_3t_L3_epg_rq30` | 6 | 0.0579 | 7 of 121 | 0 | FAIL | `622bd591` | [OLD CODE] [OLD DATA: harness unfixed (D346), SATURATED] |
> | `confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30` | 7 | 0.2952 | 31 of 105 | 0 | FAIL | `2a7039c4` | [OLD CODE] [OLD DATA: harness unfixed (D346), SATURATED] |
> 
> Note: the `_rerun` seed-5 cell (0.2835, 36 of 127) sits BELOW its floor (0.2992) with cloud standing 14; it is a new member of the below-floor class and is NOT in the FLAGGED section below, whose census was taken before the rerun cells were read. The `n_cloud_standing` sentence above ("5 have ZERO cloud standing") now reads 2.
