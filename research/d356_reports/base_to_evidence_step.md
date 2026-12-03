# Section 5.4 ablation step "Base -> + Evidence"

Compared arms are `covex-v6-base` (Base) and `covex-v6-fair-final` (+ Evidence), n32, seeds 4, 5, 7, full and half memory, the 12 committed `_d356` cells, all valid. Code line numbers are in the origin/main `experiments/orchestration` tree 9330db12. The committed cells ran on older trees, so line numbers locate the read, they do not certify the cell's code line by line.

## Verification of the arm

- `covex-v6-fair-final` resolves to `FL.make_rung3(FL.RUNG3)` (arms_v6cfr3.py:722, arms_final_ladder.py). It is rung 3.
- Switches read back from the constructed object. On: plan_state, offload_controls, touch_requests, state_priced_costs, belief_apply, deficit_feed, ordering, split, release_recheck (types: alert only), planner_reads_feed, qcache_key_fix, d162_pricing.
- Off: predictive_belief (P), book_belief (0b booking), la_arrival (predictive admission), engine_resync, pb_wire_tokens, pb_host_engine_model, pb_touch_guard, catchup_prefill, share admission.
- So neither the residency belief P nor 0b booking is in `covex-v6-fair-final`. Both enter at p0b.
- Floor is the plain HybridArm. Fair-final wraps the same core in the warm-ahead rule and the state planner.

## (a) Evidence preparation

| mechanism | paper term | read site | fired in the committed cells (observed counts, range over 12 cells) |
|---|---|---|---|
| Rule warm-ahead (MATERIALIZE of unbuilt evidence in slices) | State objects and Decisions (materialize) | arms_v5rules2.py:521 candidates, :533 plan_warm_ahead | LIVE. MATERIALIZE 289 to 348, pieces submitted 283 to 332 |
| Chunk-size trigger and just-in-time trigger | chunked warming (section 4.4 rule beside the planner) | arms_v5rules2.py:475 size, :479 JIT | LIVE. size 240 to 271, horizon 178 to 243 |
| Saturation guard shedding warm-ahead and planner work | none in FORMULATION.md | arms_v5rules2.py:511-519, arms_v6state.py:772 | LIVE. shed epochs 1272 to 1884 full, 5591 to 5862 half |
| Counterfactual evidence planner, refresh (TOUCH) | planner, Decisions | arms_v6state.py:856 plan_state, :902 emits KEEP_GPU_WARM | LIVE. chosen 894 to 4071 |
| Planner hold of a pending rebuild (HOLD_BACK or SLICE) | planner, Decisions | arms_v6state.py:904-906 | LIVE but rare. enacted 6 to 12 per cell. RELOAD never chosen |
| Real touch request for KEEP_GPU_WARM | refresh | coordinator.py:301 switch, :1276 submit | LIVE. issued 392 to 3261, refused by guard 502 to 2003 |
| Deficit weights inside the planner's valuation | deficit weights, Eq. (5) | planner_deficit_weights.py:107, v5/cf_planner.py:479, :670, :837 | Feed LIVE (completions 5097 to 10191, non-unit weights). Effect on planner choices not isolated (UNVERIFIED) |
| Planner question-cache key fix | none (implementation fix) | arms_v6state.py:620 | On. No counter, firing UNVERIFIED |

The planner never originates a warm. The rule issues every MATERIALIZE, and the planner only adds a refresh or removes a rule warm. WARM is "chosen" 2 to 10 times but creates no warm of its own.

## (b) Not evidence preparation

| mechanism | paper term | read site | fired in the committed cells |
|---|---|---|---|
| Deficit-weighted ordering of recall and alert items | deficit weights, Eq. (5), D249 draft currency | hybrid/hybrid_arm.py:374 hook, :414 and :505-510 sorts, override arms_v6fairfeed.py:155-191 | LIVE. order key resolved about 152k to 156k per cell (six cells read: s4, s5, s7 at both budgets). How many orders changed is not measured |
| Alert feasibility re-check at release | Constraints (deadline feasibility) | coordinator.py:331 switch, :1473 alert path, arms_v6rr.py:80 types | LIVE and large. alerts not sent 5446 to 6418 full, 8281 to 9387 half. Base has none |
| Telemetry correction of the cache belief applied | regime uncertainty (loose match) | coordinator.py:2418 | LIVE. applied changes 111 to 147. Base computes 13 to 37 corrections and discards all of them |
| D162 pricing of every request by uncached tokens (alert, touch, build, recall) | costs per object | coordinator.py:315, :318 switch and mode, :1434 alert, :1666 touch, :1747 build, :1868 recall | LIVE by construction on every charge. See budget note |
| State-priced build cost | costs per object | coordinator.py:1728 | LIVE. 283 to 332 builds priced (gpu 68 to 175, cold 120 to 264). Only acts on warm builds, so it is inert without (a) |
| No host retention for alert (dashcam) and assistance prefixes | none in FORMULATION.md. Section 4.4 lists host memory reserved for recall evidence | coordinator.py:297 switch, :2093, offload_policy.py RULE (max_offload_tokens 0, robot unchanged) | On for every dashcam and assistive request by construction. No counter, engine effect UNVERIFIED in these cells |
| Attribution of slow alerts to own prefill (no cap halving) | none | hybrid/hybrid_arm.py:664 record, :808 suppress | LIVE and large. suppressed decreases 1541 to 3528. Cap decreases fall from about 1100 per cell in Base to 3 to 6 |

The feed's split consumer is switched on but has no consumer here because share admission is off. It is ABSENT in this step.

Two rows are judgement calls. Host retention changes where KV lives, so it could be read as evidence management. Belief correction feeds the planner and warm pricing. Both prepare no evidence, so they are listed in (b).

## Things the paper text should not claim

- The current Figure ablation caption says evidence management adds "warm-ahead materialization, deficit-weighted valuation and the counterfactual evidence planner". That omits every (b) row except deficit weighting.
- Observed gain (pooled recall and assistance correct by deadline minus device-only floor). Full memory, seeds 4, 5, 7, Base +39, +54, +37 and + Evidence +89, +73, +64 (means 43 and 75). Half memory, Base +34, +40, +45 and + Evidence +49, +42, +35 (means 40 and 42). The step shows no clear mean gain at half memory.
- Budget differs across the step. Base spends all 1200 GPU-s at full memory and is refused in all three seeds (872, 427, 25 refusals, mostly alerts, first refusal at 1180.8, 1189.6, 1199.2 s). + Evidence spends 875 to 919 and is never refused. At half memory neither arm is refused. The share of the full-memory gain due to repricing is not isolated.
- I found no committed one-factor cell that separates (a) from (b) inside this step at n32. Attribution of the step's gain to either group is UNVERIFIED. The alert counts also move a lot (alerts submitted 2491 to 2730 in Base against 5427 to 6137 in + Evidence at full memory), which no (a) mechanism does directly.

## Suggested description (paper register)

The second variant adds evidence management to the base scheduler by building evidence ahead of questions in bounded chunks that are shed under saturation and by letting a counterfactual planner refresh a resident prefix or hold a pending rebuild. The same step also introduces deficit-weighted ordering and valuation, prefill charges based on uncached tokens, a feasibility check on alerts at release, correction of the cache belief from engine telemetry, removal of host retention for alert and assistance prefixes and an alert limit that no longer shrinks for delay caused by the system's own prefill. The residency belief with booking and predictive admission appear only in the complete system.

## Consistency checks (limited to what applies to a code and counter audit)

- Cross-check: gains are the figdata `cell_core` values used earlier in this review.
- Definitions: "+ Evidence" in the figure is `covex-v6-fair-final`, verified above.
- Control: the Base counters show zero MATERIALIZE and zero touches, as a floor without evidence preparation should.
- Claim linkage: bears on the section 5.4 ablation wording. It does not support attributing the step to evidence preparation alone.
- Plausibility, distribution and proxy checks: no new latency measurements were made.

Counter table: `/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/review/a6/ff_counter_table.md`
