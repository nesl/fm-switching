# R2 preparation (E42): mooncake-v3 admission slack. Nothing run on a GPU.

E42 approved (provisional row on branch review-d356). Patch: the E42 part of `build/deliver/e41_e43_integrated.patch` (`live2/arms_mooncake_v3.py` only; taken unchanged from the A1 patch). Constructor argument `slack_scale`, default 1.0; new names `mooncake-v3-slk050` and `mooncake-v3-slk150`. At 1.0 the name, the description and both comparisons are the committed ones.

## Cells (queue position 2)
`build/deliver/lists/2_e42_n32_s4.txt` (sha256 ebb11ee89288795519e71e75e1145cad2454ac579c81366b3b2143dd379f0ba0)
```
mooncake-v3-slk050 32 4 _L3_epg_rq30_d356
mooncake-v3 32 4 _L3_epg_rq30_rep_d356
mooncake-v3-slk150 32 4 _L3_epg_rq30_d356
mooncake-v3 32 4 _L3_epg_rq30_aa_d356
```
`_rep` is the live default repeat and `_aa` its A/A repeat (free tag tokens; the plain name already exists as a committed cell, which the driver would skip).

## Proof that the default arm is unchanged
Dry: `mooncake-v3` has digest 2b12bf1b749cff68 (26,464 rows) on unpatched origin/main and on the patched tree, rows identical (seed 4, n32, observed). A live cell cannot reproduce an identical decision digest against a committed cell because of timing. The proof "default arm identical to committed mooncake-v3" is therefore the dry digest identity plus a live default cell compared by score with the committed cell (user ruling).
Committed reference: `mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356`, valid, robot 71/242, assistance 377/712, pooled 448, floor 441, gain +7, alert attainment 0.004 (re-scored). Seeds 5 and 7 committed: +1, +9. No A/A of mooncake-v3 exists before this run.

## Mechanism verification draft
**Step 0 (invalidators).** New tree and pins required. The committed reference ran on an earlier commit (diff to origin/main over experiments/orchestration shows only arm registrations, the leave-one-out module, a test, a proof script and the `WTracker.items` retry). Gains of this arm are single digits, so one or two correct responses are the whole scale. Budget: the committed cell spent 1,103 of 1,200 priced GPU-seconds with no refusal; a looser slack that forwards more could exhaust it, so `budget_log.refusals_by_path` must be read in every cell. Prefix caching stays ON as in every reference cell.
**Step 1 (chain).** mooncake-v3 rejects a query or alert window when predicted first-token time (queued uncached tokens / 5,600 tok/s plus own cost) exceeds slack_scale x slack. If its predictor is too optimistic or too pessimistic at 1.0, changing the scale changes which work is admitted, hence the queue, hence the on-time cloud answers (FORMULATION.md Constraints, serving feasibility; link-level anchoring UNVERIFIED).
**Step 2 (links).**
| link | quantity | dry value 0.5 / 1.0 / 1.5 | varies | read that changes a decision |
|---|---|---|---|---|
| recall gate | recall_REJECT (isolated, load) | 217 (209, 8) / 152 (106, 46) / 155 (52, 103) | yes | `arms_mooncake_v3.py:133-134` |
| alert gate | monitor_REJECT | 4,836 / 16,484 / 28,041 | yes | `arms_mooncake_v3.py:151` |
| queue | sum over epochs of tokens ahead | 6.8M / 18.9M / 38.4M | yes | same two sites, `ahead_tok` |
| forwarded work | submitted alert / recall | 25,192 / 737, 23,728 / 802, 22,243 / 799 | yes | coordinator release |
| budget | spent priced GPU-s | 364.8 / 474.2 / 575.4, no refusal | ABSENT as a binding constraint dry | `coordinator.py` can_spend |
| on-time outcome | live first token | not produced dry | UNVERIFIED | scorer |
The direction is a closed loop. In the dry cells the stricter gate forwards MORE alerts and rejects fewer, because it keeps the queue short. On one fixed state the gate is monotone (A1 unit check). Do not read the scale as "share of work admitted".
**Step 2b (dry, seed 4, n32, observed).** slk050 vs mooncake-v3: 4,622 differing decisions (2,920 / 1,702), first t=6.9 decline opp0000008 only in slk050. slk150 vs mooncake-v3: 5,509 (1,947 / 3,562), first t=7.1 release_monitor opp0000009 only in slk150. Both settings arrive at the object as floats 0.5 and 1.5 (`arm_resolution.txt`).
**Step 3 (traced unit).** UNVERIFIED. The dry decision row carries no predicted value. The first live cells must trace one rejected and one admitted alert with slack, tokens ahead, predicted time and measured first token.
**Step 4 (negative control).** slack_scale 1.0 reproduces the unpatched arm exactly (digest above). The `_rep` and `_aa` cells are the live noise control.
**Step 5 (alternatives).** A score change could come from run-to-run noise, from the closed-loop change of the alert load seen by query types, or from budget exhaustion in the looser setting.

## Bar
E42 row: a setting that beats the default by more than the A/A noise is run on seeds 5 and 7. Proposed reading, to be confirmed before scoring: noise = |gain(`_rep`) - gain(`_aa`)|, and a setting qualifies if gain(setting) - gain(`_rep`) exceeds it. The committed +7 is shown beside both. If the two default cells tie, the noise is 0 and any positive difference qualifies; say so if it happens.

## Results consistency check (dry only)
1 re-scored reference equals n32_main_3seed (+7). 2 no latency or rate claimed. 3 one seed, counts differ across settings. 4 slack = 1 s for alerts or the remaining slack. 5 bears on reviewer Q2 only. 6 dry decisions are not live outcomes. 7 default identity is the control (pass).
