# Leave-one-out ablation at n32 (D356 addendum): design, status and what is NOT separable

STATUS: design only; no leave-one-out cell has run. Results are added per seed.

## Question and hypotheses (as pre-registered by the user; conditions and metric are not changed after results)
H1: removing load-aware admission (B) or work booking (0b) at n32 moves COVEX substantially toward the baselines' collapse. H2: removing the residency belief (P) or the planner costs less at n32 than H1's components and more under memory pressure. Null: every single removal stays within the same-config noise band of full COVEX (the A/A repeat).

## What can be tested (Step 0, `research/d356_reports/loo_step0/`, 9bca5bde)
| removal | arm / tag | status |
|---|---|---|
| (e) -qp (question-first uplink) | `covex-v6-fair-final-cand-tl`, tag without `_qp` (`_loo-nq`) | clean, no new code |
| (d) -admission (load-aware admission B) | `covex-v6-fair-final-loo-noadm` + `_qp` | arm only, no harness change |
| (a) planner AND tl off | `covex-v6-fair-final-loo-noplantl` + `_qp` | arm only; labelled 'planner and tl off' because tl is reachable only from a planner touch (coordinator.py:1623, `_submit_touch`) and KEEP_GPU_WARM has one producer, the planner: the planner cannot be removed without tl |
| (b) -belief, (c) -booking | NOT RUN | not separable: admission requires belief and booking (see below) |
| (f) -shares | NOT AVAILABLE | typed shares are off by construction in cand-tl and rung 3 (`arms_final_ladder.py` docstring: 'No share admission ... ABSENT BY CONSTRUCTION'); the switch exists (`share_admission.py:275`, `coordinator.py:383`) but `arm_enables` is False |
| A/A | full `covex-v6-fair-final-cand-tl` `_qp` repeat, tag `_qp_aa` | noise band |

## (b) belief and (c) booking: NOT SEPARABLE (dependency evidence from Step 0)
- `coordinator.py:399-400` refuses load-aware admission B without the residency belief P and work booking 0b; `arms_final_ladder.py:606` refuses B without P + 0b.
- `coordinator.py:417-420` refuses 0b without P; `coordinator.py:491-495` refuses tl without P, resync and host engine.
- So removing P also removes resync, wire-token, host-engine, 0b and tl (7 flags), and B survives only on its own tier-belief fallback (la_rule_cold 753 + la_rule_warm 272 in the dry run); removing 0b alone changes B's INPUT (its queue term reads `in_flight_work.uncached_tokens`, which 0b books), so B stays on but prices a smaller queue. Neither is a single-component removal; a harness-core change (`la_standalone`) would be needed and was NOT approved.

## Existing ablation arms are not leave-one-out
The D354 ladder is cumulative: `noplan` is rung 3 with the planner off and has none of P, 0b, B, tl, qp; rung 3 `covex-v6-fair-final` has none of P, 0b, B, tl, qp and no planner removal; `p0b` is rung 3 + P + 0b (no B, tl, qp). Leave-one-out removes one component from the full policy.

## Matrix (per seed 4, 5, 7; n32 `_L3_epg_rq30`, 1,200 s, format B, FAIR v2, text log on, fix ON, `_d356` tag)
(e), (d), (a), A/A = 4 cells per seed; the full cand-tl n32 cell is the B3 cell of the seed. To be filled: arm x seed table (gain over the n32 device floor, dashcam, first-token p90 at minute 12, admit / defer / reject counts) and the mean difference vs full COVEX with a 95% CI over seeds (Student t, df 2 for three seeds; the A/A spread defines the per-seed noise band).

## Sanity checks required per live cell
(a): planner state_decisions 0, KEEP_GPU_WARM 0, planner deviations 0; (d): la_arrival_evals 0; (e): the harness argv carries no `--uplink-question-priority` and the uplink question wait follows the without-qp pattern (dry: median 0.0 to 0.014 s); plus the tl / resync / touch-guard counters for cand-tl and the A/A cell (not exercised in dry: touch_refused_no_confirmed_prefix, touch_guard_p_*, pb_resyncs).
