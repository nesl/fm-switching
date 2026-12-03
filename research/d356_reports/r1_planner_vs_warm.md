# R1 preparation (E41): PLAN-OFF and SIMPLE-WARM against full COVEX (cand-tl `_qp`). Nothing run on a GPU, no change in the repository.

Status updated 2026-12-02: E41 approved (provisional row on branch review-d356). The arms are now part of one integrated patch with E42 and E43: `build/deliver/e41_e43_integrated.patch` (applies with `git apply` to origin/main 7ea20c14, experiments trees identical to 04fe424b). E44 is cancelled by the user's ruling and removed from the tree and the lists.

## 1. Rulings and choices
1. PLAN-OFF = evidence action Keep always, literally: rule warming off too. Confirmed by the user (relayed by the main session, 2026-12-02).
2. Bar as in the E41 row. Signs are reported beside the verdict. No sign condition (user ruling). Note for the reader of a verdict: under this bar the existing loo-noplantl step would count as separating while its sign differs between seeds (-19, +8, +9).
3. SIMPLE-WARM as built: the horizon rule REPLACES the chunk and just-in-time triggers. Horizon = the planner's constant `HORIZON_WARM_CAP_S` = 120 s on (last question + gap EWMA - now), overdue inside, sessions without a gap estimate excluded. The committed planner records this cap but does not use it in its value (a6 report, flag 3).
4. Comparator: committed cand-tl `_qp` and `_qp_aa` cells, run on earlier commits. `git diff` from the seed-4 `_qp` run_meta commit to origin/main over `experiments/orchestration` showed no policy change; actual run trees UNVERIFIED. The E43 cell is one fresh cand-tl-equivalent run on the new tree at seed 4.

## 2. Candidate existing switches

| candidate | what it changes beyond the intended switch (derived flags and read sites; paths under live2/) | verdict |
|---|---|---|
| `covex-v6-fair-final-loo-noplantl` (`arms_v6loo.py`) | `plan_state=False` with `offload_controls`, `touch_requests`, `state_priced_costs`, `belief_apply` forced True. tl declared on but unreachable. Planner early return `arms_v6state.py:765`. Rule warm-ahead stays (`arms_v5rules2.py:503-551`). | Not PLAN-OFF (warms continue) and not SIMPLE-WARM (trigger is chunk/JIT, no horizon test). Base for both. |
| `covex-v6-fair-final-noplan` (`arms_v6ablate.py:200-211`) | same `plan_state` recipe but on rung 3: also removes P, engine resync, wire tokens, host engine model, 0b, B, tl. | No. |
| `make_rung3(plan_state=False)` alone, `-stateoff` (`arms_v6stateoff.py`) | `V6StateArm._d` (`arms_v6state.py:160-166`) turns four more flags False: `live2_offload_controls` (read `coordinator.py:296`), `live2_touch_requests` (`:300`), `live2_state_priced_costs` (`:308`, used in `_advance_build`), `live2_belief_apply` (`:443`). | No (removes five things). |
| `-notouch` (`arms_v6notouch.py`) | `touch_requests=False` with planner on: Hold and decision rows remain; on rung 3. | No. |
| `v5-rules-2-off`, `warm_ahead=False` (`arms_v5rules2.py:165,191,506`) | the kwarg passes `make_rung3(**kw)` to `V6StateArm(**rules_kw)` to `V5Rules2Arm`. `decide` returns before the guard and candidates, so also guard stats and chunk/JIT counters stop. No other reader of `warm_ahead` in the coordinator. | Reused as the second switch of PLAN-OFF (needs only registration of a name). |
| `warm-all-lru` (`arms_warmall.py`) | base is b7-edf-feasibility, not COVEX; warms every session. | No. |
| fair-final just-in-time warming (`arms_v5rules2.py:478-497`) | horizon is the device's own gap, so the test reduces to "after the last question", capped once per cycle; plus the 2,048-token chunk trigger that ignores the next query. | Not the specified rule. |
| `arms_v5rules.py` (`v5-rules`) | asks for every robot session every epoch, no horizon, no guard. | No. |
| hybrid arm configs (`hybrid/hybrid_arm.py` CONFIGS) | `HybridArm.decide` emits no session actions; no warming switch. | No. |

## 3. Patch (E41 part of the integrated patch)
Files: new `live2/arms_v6r1.py`, registration block in `live2/arms.py`. Both names resolve with a plain `import arms` (`build/deliver/arm_resolution.txt`).
- `covex-v6-fair-final-r1-planoff` = cand-tl flags + `plan_state=False` + the four derived flags True + `warm_ahead=False`.
- `covex-v6-fair-final-r1-simplewarm` = same with `warm_ahead=True` and `V5Rules2Arm._candidates` replaced on the instance by `horizon_candidates` (robot sessions, unbuilt tail > 0, predicted next query within 120 s). Unchanged: 1,024-token slices, one piece per session per epoch, saturation guard, deadline-work yield, pending-question exclusion, accelerator budget, booking.
- Unchanged on both: admission B, residency belief P with resync, wire tokens and host engine model, booking 0b, deficit feed ordering, release re-check, D162 pricing, offload controls, state-priced costs, belief apply. qp is the `_qp` cell tag (`study_frozen_grid_driver_v45.sh:179`).
- Dead by construction on both: tl, planner deficit weights, qcache key fix (all below the planner's early return).
- Neither arm can re-warm already built evidence that the engine evicted (MATERIALIZE builds only the unbuilt tail, `coordinator.py` `_advance_build`). Of the committed actions only Refresh keeps built evidence resident.
- Not done: new unit tests, H100 name resolution, gate hash.

## 4. CLAUDE.md Step 2b: dry decision-log diffs, seed 4, n32, 40:40:20, 1,200 s
Re-run on the final integrated tree with the committed cell environment (FM_SS_FORMAT=B, FAIR_TABLE=v2, LIVE2_SS_TEXT_LOG=1), Python 3.13: all differing-decision counts and digests of the qp and no-qp rows below reproduce (qp 20,870 and 27,285 and 21,105; no qp 20,457 and 27,059; control digest 1d280b38400bd80c). Full output `build/deliver/dry_proofs.txt`. With the switches off, cand-tl is identical between unpatched origin/main (08b7933efa1a6b92, and 52ecd30c3fcd850b with forced qp) and the patched tree. No accelerator budget refusal occurs in any of these dry cells (spent 258 to 461 of 1,200 priced GPU-seconds).
First-pass method copied from `scratchpad/ablation/step2b` into `a6/dry/` (dry_cell.py, dry_cell_qp.py). "qp" rows use the forced `uplink_question_priority=True` instrument, not the committed dry path. "Differing" = committed decision key (t, kind, opportunity ids, representation, defer_s), setwise. Full tables `dry/r1report_py313.txt` and `dry/r1report_py310.txt`.

Positive control: under the miniconda Python 3.13 interpreter the cand-tl dry digest reproduces the earlier STEP2B digest exactly (08b7933efa1a6b92, 18,025 rows). Under the repo `.venv` Python 3.10 the same tree (also the unpatched copy and the old STEP2B copy) gives d17502503916466b, 18,092 rows, first row difference at t = 244.0. So dry digests depend on the interpreter (cause UNVERIFIED). Primary numbers below are Python 3.13; each pair is compared within one interpreter. Repeats of cand-tl qp (3.10) and SIMPLE-WARM qp (3.13) were identical.

| pair (A vs B), qp, py3.13 | differing decisions | only A / only B | first differing decision | positional |
|---|---|---|---|---|
| PLAN-OFF vs cand-tl | 20,870 | 7,760 / 13,110 | t=0.1 release_piece, only in cand-tl (first positional: idx 0, PLAN-OFF release_recall opp0000000 at t=3.4) | 18,014 |
| SIMPLE-WARM vs cand-tl | 27,285 | 13,884 / 13,401 | t=0.1 release_piece, only in cand-tl | 18,499 |
| SIMPLE-WARM vs PLAN-OFF | 21,105 | 13,469 / 7,636 | t=35.0 release_piece, only in SIMPLE-WARM | 18,233 |
| PLAN-OFF vs loo-noplantl | 16,150 | 7,714 / 8,436 | t=0.1 release_piece, only in loo-noplantl | 13,386 |
| SIMPLE-WARM vs loo-noplantl | 22,775 | 13,943 / 8,832 | t=0.1 release_piece, only in loo-noplantl | 18,501 |
| loo-noplantl vs cand-tl | 8,504 | 1,938 / 6,566 | t=279.3 release_piece, only in loo-noplantl | 15,150 |

Without qp (py3.13): PLAN-OFF vs cand-tl 20,457; SIMPLE-WARM vs cand-tl 27,059; both first at t=0.1. With qp under py3.10: PLAN-OFF vs cand-tl 20,897 and SIMPLE-WARM vs cand-tl 27,285, both first at t=0.1 (full detail in the 3.10 report file).

| counter (qp, py3.13) | cand-tl | PLAN-OFF | SIMPLE-WARM | loo-noplantl |
|---|---|---|---|---|
| warm actions sent (session_MATERIALIZE = release_piece) | 275 | 0 | 3,936 | 279 |
| warm tokens sent | 256,316 | 0 | 1,014,243 | 260,412 |
| pieces completed | 275 | 0 | 3,899 | 279 |
| KEEP_GPU_WARM asked | 4,650 | 0 | 0 | 0 |
| state decisions | 124,534 | 0 | 0 | 0 |
| guard-shed epochs | 52 | none | 3,217 | 52 |
| load-aware admission changed decisions | 181 | 126 | 301 | 183 |
| recall admit / defer / reject | 786 / 52 / 168 | 820 / 44 / 134 | 729 / 86 / 222 | 786 / 54 / 168 |
| booking: pieces / recalls | 275 / 118 | 0 / 129 | 3,936 / 86 | 279 / 117 |

SIMPLE-WARM issues 3,936 warm actions (3,919 without qp), so its characteristic decision occurs. Horizon test: 92,745 session-epochs inside, 3,296 beyond (3.4 percent), 30,982 without an estimate. The horizon rarely binds, so in practice the rule prepares every robot's new history as it arrives once a gap estimate exists, limited by the guard.

What the dry run cannot exercise: Refresh (all 4,650 dry touches are refused `touch_refused_no_confirmed_prefix`, so the planner's main live lever has no engine effect dry; live cells show 1,442 to 5,457 submitted), tl, engine resync, engine eviction and half memory, qp except through the forced instrument, and correct-by-deadline outcomes were not scored. The 8,504-row loo-noplantl vs cand-tl difference therefore reflects logged state rows and 4 Holds with their downstream effects only.

## 5. Mechanism verification draft for R1 (Steps 0 to 5)

### Step 0: what would invalidate the run
| risk | state |
|---|---|
| PLAN-OFF meaning | ruled: literal (no warming) |
| comparator cells from older trees | policy diff check in section 1; actual run trees UNVERIFIED |
| patch not on the run tree, name not resolving on the H100, pins, gate | needs commit by the user, new supervisor pins (hashes in the hand-back), V6_GATE_OK hashes of the lists and CELLS lines |
| a default restored: warm_ahead or the four derived flags | constructor reads all back and raises |
| half memory flags | use the conf2 grammar; confirm `max_seq_len=31472` in the engine log (prefix caching ENABLED in all reference cells; same required here) |
| seed-5 full A/A is 0 | the bar is degenerate there |
| half-memory bars of 39, 12, 21 | differences of the size seen so far cannot separate at seed 4 half |
| mm_gate FAIL, assistance timing | same caveat as all D356 cells |

### Step 1: causal chain
Preparing a device's history before its next query (FORMULATION.md Decisions, provision to ready and refresh) removes rebuild prefill from the deadline path of that query, and every preparation is charged to the shared accelerator budget (FORMULATION.md Constraints), which delays other requests. If preparation matters, removing every evidence action (PLAN-OFF) makes more recall queries pay the rebuild, so admission or the deadline rejects them. If selecting which preparation to issue matters, replacing the selection by an unvalued horizon rule (SIMPLE-WARM) issues more prefill, lengthens the booked queue, makes load-aware admission defer or reject more, and lowers gain relative to COVEX. Link-by-link anchoring to numbered FORMULATION claims is UNVERIFIED (section names only, as in E40).

### Step 2: links
| link | implementing quantity | dry value (cand-tl / PLAN-OFF / SIMPLE-WARM) | varies | read that changes a decision |
|---|---|---|---|---|
| rule warm issued | session_MATERIALIZE | 275 / 0 / 3,936 | yes | coordinator `_enact` MATERIALIZE to `_advance_build` |
| horizon rule | r1_horizon_candidates / r1_beyond_horizon | n/a / n/a / 92,745 / 3,296 | yes, binds on 3.4 percent | `arms_v6r1.horizon_candidates` read by `arms_v5rules2.py:521` |
| counterfactual layer | state_decisions, Holds | 124,534 and 4 / 0 / 0 | yes | `arms_v6state.py:765, 901-906` |
| Refresh keeps evidence resident | touch requests | 0 submitted dry (all refused) | ABSENT dry; present live in cand-tl | `coordinator.py` `_submit_touch` |
| preparation enters the queue term | booking 0b pieces | 275 / 0 / 3,936 | yes | `coordinator.py` `_advance_build` booking, read by `hybrid/hybrid_arm.py:426-427` |
| admission responds | la_decision_changed_vs_isolated; reject | 181 and 168 / 126 and 134 / 301 and 222 | yes | `hybrid/hybrid_arm.py:426-427` |
| accelerator budget binds | budget_refusal_build | absent in all dry arms | ABSENT dry | `coordinator.py` `_advance_build` `can_spend` |
| memory pressure evicts prepared evidence | engine cached_tokens | not modelled dry | ABSENT dry | engine; live only |
| saturation guard | guard-shed epochs | 52 / none / 3,217 | yes | `arms_v5rules2.py:511-520` |

Per CLAUDE.md the ABSENT entries are a stopping condition for claims that rest on them. Refresh, budget and eviction must be shown from the first live cells (submitted_touch > 0 in the cand-tl reference, 0 in both new arms, budget refusals and engine cached_tokens read) before any conclusion.

### Step 3: one traced unit (dry, py3.13, qp; one unit, not a table)
Assistance query opp0002728 (device asst002, representation D2 when released).
- PLAN-OFF: released at t=139.3 s with 0 warm pieces in flight.
- SIMPLE-WARM: defer 0.5 s at 139.3 (10 pieces in the traffic mix), defer at 139.8 (10), defer at 140.3 (6), decline at 140.8 (5).
- Between 130 and 141 s SIMPLE-WARM sent 42 pieces, 42,300 tokens, from 2 sessions. `d162_price` charges 0.187 GPU-s for a 1,024-token piece (computed by calling the function), so the 42 pieces are about 7.7 GPU-s (constructed estimate; booked charges with cold-prefix additions were not logged in the row).
- KV: not modelled. Budget: no refusal. What bound the decision: inferred to be the admission queue term with pieces in flight; the per-query load-aware estimate was not dumped (UNVERIFIED). TTFT and correctness: not produced by the dry log. A live trace with context length, TTFT and outcome is still required.

### Step 4: negative control
SIMPLE-WARM with its candidate list forced empty (`dry/dry_cell_qp_nocand.py`) gives digest 1d280b38400bd80c, 12,668 rows, identical to PLAN-OFF. Disabling the rule collapses the arm exactly. Done on this one cell (seed 4, n32, dry).

### Step 5: alternative explanations
- PLAN-OFF below COVEX could come from losing rule warming alone, not the planner. loo-noplantl (rule warm, no counterfactual layer) separates the two; existing at n32 full, missing at half (3 optional cells `covex-v6-fair-final-loo-noplantl 32 {4,5,7} _kv0.5r_h0.5_L3_epg_rq30_qp_d356 --num-gpu-blocks-override 1968 --max-model-len 31472`).
- SIMPLE-WARM below COVEX could come from the missing Refresh and Hold rather than from the missing valuation of warms. SIMPLE-WARM against loo-noplantl differs only in the warm trigger.
- SIMPLE-WARM's result could be set by the saturation guard shedding the rule (3,217 epochs against 52).
- Run-to-run noise: the A/A bar.
- Whatever the outcome, SIMPLE-WARM against COVEX is not "valuation versus no valuation of warming", because COVEX's warms are not valued either (a6 report, structural finding).

## 6. Pre-registered bar
Gain over the device-only floor, figdata.cell_core, valid cells only. For each new arm and each memory condition the step (gain(cand-tl `_qp`) minus gain(arm)) separates only if |difference| > 3 x that seed's and condition's A/A difference |gain(`_qp`) - gain(`_qp_aa`)|, on all three seeds. The three signs are reported beside the verdict; there is no sign condition. Also required: the arm's counters show the intended switch (PLAN-OFF: 0 MATERIALIZE, 0 KEEP_GPU_WARM, state_decisions 0; SIMPLE-WARM: MATERIALIZE > 0, state_decisions 0). Non-separating steps are classified under Rule 2. Secondary, descriptive only: SIMPLE-WARM minus PLAN-OFF; recall and assistance split; alert attainment.

| n32 | floor | cand-tl `_qp` | `_qp_aa` | A/A | bar 3 x A/A |
|---|---|---|---|---|---|
| full s4 | 441 | +91 | +93 | 2 | 6 |
| full s5 | 424 | +93 | +93 | 0 | 0 |
| full s7 | 423 | +69 | +67 | 2 | 6 |
| half s4 | 441 | +62 | +75 | 13 | 39 |
| half s5 | 424 | +52 | +48 | 4 | 12 |
| half s7 | 423 | +47 | +40 | 7 | 21 |

## 7. Cell lists (queue order: R1 full, R2, R1 half, R3; 17 cells on GPUs 2 and 3)
`build/deliver/lists/1_e41_n32_full.txt` (sha256 9c7dad25984e077db8c9bbdbfa661da5ae4820e19d3a4f0a470c62cded745fa1)
```
covex-v6-fair-final-r1-planoff 32 4 _L3_epg_rq30_qp_d356
covex-v6-fair-final-r1-simplewarm 32 4 _L3_epg_rq30_qp_d356
covex-v6-fair-final-r1-planoff 32 5 _L3_epg_rq30_qp_d356
covex-v6-fair-final-r1-simplewarm 32 5 _L3_epg_rq30_qp_d356
covex-v6-fair-final-r1-planoff 32 7 _L3_epg_rq30_qp_d356
covex-v6-fair-final-r1-simplewarm 32 7 _L3_epg_rq30_qp_d356
```
`build/deliver/lists/3_e41_n32_half.txt` (sha256 e6439f75b69ef328f67764ad8ad6efc41712344fa3a7114dd5fe7049cceee9cd)
```
covex-v6-fair-final-r1-planoff 32 4 _kv0.5r_h0.5_L3_epg_rq30_qp_d356 --num-gpu-blocks-override 1968 --max-model-len 31472
covex-v6-fair-final-r1-simplewarm 32 4 _kv0.5r_h0.5_L3_epg_rq30_qp_d356 --num-gpu-blocks-override 1968 --max-model-len 31472
covex-v6-fair-final-r1-planoff 32 5 _kv0.5r_h0.5_L3_epg_rq30_qp_d356 --num-gpu-blocks-override 1968 --max-model-len 31472
covex-v6-fair-final-r1-simplewarm 32 5 _kv0.5r_h0.5_L3_epg_rq30_qp_d356 --num-gpu-blocks-override 1968 --max-model-len 31472
covex-v6-fair-final-r1-planoff 32 7 _kv0.5r_h0.5_L3_epg_rq30_qp_d356 --num-gpu-blocks-override 1968 --max-model-len 31472
covex-v6-fair-final-r1-simplewarm 32 7 _kv0.5r_h0.5_L3_epg_rq30_qp_d356 --num-gpu-blocks-override 1968 --max-model-len 31472
```
About 21.5 minutes per cell (confirmation reports); 17 cells are about 3 h 15 min on two queues (9 on the longer one).

## Results consistency check for the dry runs
1. Cross-check: cand-tl py3.13 digest equals the earlier STEP2B digest (pass); py3.10 differs (flagged above).
2. Plausibility: no latency claims. The 0.187 GPU-s per 1,024 tokens is the D162 charge model, about 5,500 tok/s, not a measurement.
3. Distribution: SIMPLE-WARM piece counts 3,936 (qp) and 3,919 (no qp); one seed only.
4. Definitions: warm action = decision kind release_piece / session_MATERIALIZE; the paper's "Warm" is that, its "Refresh" is KEEP_GPU_WARM.
5. Claim linkage: prepares reviewer Q1; no claim is tested by the dry runs.
6. Proxy: dry decisions are not live behaviour; magnitudes of dry differences are not effects.
7. Control: Step 4 collapse exact; reference arms (cand-tl, loo-noplantl) run alongside.

## Paper-ready summary (preparation only, no result)
We isolate evidence preparation with two variants of COVEX that keep admission, the residency belief, booking, deficit weights and the query-first uplink unchanged. The first never prepares evidence and the second prepares the history of every recall device whose next query is expected within the planning horizon without weighing its value. Their results are not yet available.


---

# Results (E41), appended 2026-12-02. Everything above is the pre-registration and preparation text as committed, unchanged

Its status lines ("Nothing run on a GPU", "results are not yet available") describe the state before the sweep.

Register: full table of observed counts, one run per cell, n32, 40:40:20, 1,200 s, h100nvl, seeds 4, 5, 7. Cells read from origin/main a3f9d0f4 and rescored independently with figdata.cell_core. All 12 R1 cells and all 12 cand-tl comparators have err null, run_valid true, digests_equal true.

## R.1 Scores and the pre-registered bar

Gain is pooled recall plus assistance correct by deadline minus the same seed's device-only floor (441, 424, 423). Alert attainment in brackets (not part of the bar).

| memory, seed | cand-tl `_qp` | `_qp_aa` | PLAN-OFF | SIMPLE-WARM | bar 3 x A/A | PLAN-OFF minus cand-tl | SIMPLE-WARM minus cand-tl |
|---|---|---|---|---|---|---|---|
| full s4 | +91 (.212) | +93 (.234) | +102 (.299) | +74 (.140) | 6 | +11 above | -17 above |
| full s5 | +93 (.246) | +93 (.244) | +90 (.321) | +81 (.178) | 0 (degenerate) | -3 above | -12 above |
| full s7 | +69 (.241) | +67 (.218) | +75 (.322) | +53 (.158) | 6 | +6 equal, not above | -16 above |
| half s4 | +62 (.139) | +75 (.149) | +78 (.272) | +17 (.056) | 39 | +16 below | -45 above |
| half s5 | +52 (.159) | +48 (.159) | +90 (.272) | +8 (.055) | 12 | +38 above | -44 above |
| half s7 | +47 (.160) | +40 (.178) | +58 (.257) | +28 (.069) | 21 | +11 below | -19 below by 2 |

Mismatch against the E41 entries of research/AUTONOMOUS_LOOP_2026-11-26.md (19:07, 19:10, 20:16, 20:37, 20:59): none in any gain, floor, bar or alert value.

| verdict under the registered bar (all three seeds) | full memory | half memory |
|---|---|---|
| PLAN-OFF against cand-tl | does not separate (signs +, -, +) | does not separate (all three positive, above the bar at s5 only) |
| SIMPLE-WARM against cand-tl | separates, below cand-tl | does not separate (all three negative, s7 misses by 2) |

Switch counters required by the bar: PLAN-OFF has 0 MATERIALIZE, 0 KEEP_GPU_WARM, 0 state decisions in 6 of 6 cells. SIMPLE-WARM has MATERIALIZE above 0 and 0 state decisions in 6 of 6. Both met.

Secondary, descriptive only.

| three-seed means | cand-tl | `_qp_aa` | PLAN-OFF | SIMPLE-WARM |
|---|---|---|---|---|
| full pooled gain | 84.3 | 84.3 | 89.0 | 69.3 |
| full recall gain | 40.3 | 40.0 | 45.0 | 33.3 |
| full assistance gain | 44.0 | 44.3 | 44.0 | 36.0 |
| full alert attainment | .233 | .232 | .314 | .158 |
| half pooled gain | 53.7 | 54.3 | 75.3 | 17.7 |
| half recall gain | 19.7 | 23.3 | 34.3 | 9.7 |
| half assistance gain | 34.0 | 31.0 | 41.0 | 8.0 |
| half alert attainment | .153 | .162 | .267 | .060 |

- SIMPLE-WARM minus PLAN-OFF: full -28, -9, -22; half -61, -82, -30.
- Against the A/A twin instead of the registered comparator: PLAN-OFF minus `_qp_aa` full +9, -3, +8, half +3, +42, +18. SIMPLE-WARM minus `_qp_aa` full -19, -12, -14, half -58, -40, -12. The half-memory s4 PLAN-OFF difference depends strongly on which repeat is the comparator.
- Alert attainment, PLAN-OFF minus cand-tl: full +.087, +.075, +.081, half +.133, +.113, +.097. Absolute A/A differences: full .022, .002, .023, half .011, .000, .018.
- Per-type and token breakdown at full memory is in research/d356_reports/a5_r1_breakdown.md. The recall gain means above agree with it.

## R.2 Mechanism verification, Steps 0 to 5, as actually done

| step | before the sweep | after the sweep | not done |
|---|---|---|---|
| 0 invalidation list | section 5 above | outcomes in R.3 checks 4 and 7 | |
| 1 causal chain | section 5 above | | link-by-link anchoring to numbered FORMULATION claims |
| 2 links | dry table, with Refresh, budget and eviction ABSENT dry | live table below | |
| 2b switch reaches decisions | dry diffs, seed 4 (PLAN-OFF 20,870, SIMPLE-WARM 27,285 differing decisions), section 4 above | live counters differ in all 12 cells | a live decision-log diff (live logs differ by timing even between repeats, so none was scored) |
| 3 traced unit | one dry unit without TTFT or outcome | one live unit below, selected after the results | a pre-sweep unit with TTFT and outcome |
| 4 negative control | dry only: SIMPLE-WARM with the rule forced empty collapses to PLAN-OFF (digest 1d280b38400bd80c) | none | any live control. No kv-infinite or budget control |
| 5 alternatives | section 5 above | read against existing cells below | loo-noplantl at half memory |

DEVIATION: CLAUDE.md makes an ABSENT link a stopping condition. The sweep was launched with three links ABSENT in the dry table, on the stated condition that they be shown live before any conclusion.

### Step 2, live values (6 cells per arm, ranges over seeds)

| link | quantity | cand-tl full / half | PLAN-OFF | SIMPLE-WARM full / half | status live |
|---|---|---|---|---|---|
| rule warm pieces | submitted_piece | 275-287 / 294-299 | 0 | 3,548-4,196 / 1,102-1,628 | present |
| horizon rule | candidates, beyond horizon | none | none | 88,129-114,344, 2,952-6,052 / 16,701-33,518, 279-1,150 | present, rarely binds |
| planner | state decisions, enacted holds | 108,118-119,766, 7-12 / 93,563-104,872, 5-13 | 0 | 0 | present |
| Refresh | touches issued | 1,442-5,457 / 2,069-4,354 | 0 | 0 | present (ABSENT dry) |
| preparation enters booking | 0b pieces | equals submitted pieces | none | equals submitted pieces | present |
| admission | recall REJECT | 59-121 / 237-296 | 49-78 / 86-131 | 211-292 / 485-575 | present, varies |
| accelerator budget binds | refusals of 1,200 GPU-s | 0 (spent 941-954 / 924-973) | 0 (953-963 / 876-910) | 0 (867-1,145 / 552-703) | ABSENT in all 27 cells read |
| memory pressure | coordinator evictions; engine cached fraction on recall requests | 4-8 / 20-27; .68-.70 / .48-.53 | 0; about .64-.73 / .56-.60 | 20-22 / 26-27; .71-.76 / .51-.57 | present |
| saturation guard | shed epochs of about 11,995 | 66-500 / 1,015-2,593 | none | 2,897-4,615 / 8,540-9,509 | present |

No claim here may rest on the accelerator budget. Preparation competes with queries through the booked queue and the engine, not through a budget refusal.

### Does preparation reach the query path (live, descriptive)

Robot recall requests answered HTTP 200 in both cells of a pair, matched by opportunity id. The common set is selected by each arm's admission, so this is not an unbiased effect.

| mem | seed | pair (A minus B) | robot recall sent A / B / both | mean uncached tok A / B on common | share of common with A<B / A>B | median TTFT A / B (s) |
|---|---|---|---|---|---|---|
| full | 4 | planoff - cand-tl | 204 / 183 / 163 | 2257 / 2208 | 0.10 / 0.26 | 1.11 / 1.07 |
| full | 4 | simplewarm - cand-tl | 158 / 183 / 127 | 1617 / 1980 | 0.59 / 0.20 | 1.19 / 0.99 |
| full | 4 | cand-tl A/A - cand-tl | 186 / 183 / 164 | 2213 / 2413 | 0.13 / 0.09 | 1.06 / 1.09 |
| full | 5 | planoff - cand-tl | 127 / 149 / 120 | 2401 / 1783 | 0.07 / 0.29 | 1.11 / 0.91 |
| full | 5 | simplewarm - cand-tl | 132 / 149 / 109 | 1706 / 1779 | 0.68 / 0.17 | 1.20 / 0.91 |
| full | 5 | cand-tl A/A - cand-tl | 151 / 149 / 148 | 2063 / 2038 | 0.05 / 0.06 | 1.02 / 0.93 |
| full | 7 | planoff - cand-tl | 142 / 154 / 125 | 2374 / 2354 | 0.10 / 0.30 | 1.09 / 0.93 |
| full | 7 | simplewarm - cand-tl | 120 / 154 / 107 | 1726 / 2313 | 0.64 / 0.19 | 1.35 / 0.93 |
| full | 7 | cand-tl A/A - cand-tl | 161 / 154 / 139 | 2488 / 2299 | 0.10 / 0.16 | 0.97 / 0.93 |
| half | 4 | planoff - cand-tl | 130 / 119 / 94 | 3205 / 4579 | 0.33 / 0.26 | 1.39 / 1.71 |
| half | 4 | simplewarm - cand-tl | 84 / 119 / 52 | 3929 / 4482 | 0.44 / 0.33 | 2.33 / 1.64 |
| half | 4 | cand-tl A/A - cand-tl | 132 / 119 / 93 | 3901 / 4419 | 0.19 / 0.18 | 1.85 / 1.74 |
| half | 5 | planoff - cand-tl | 124 / 93 / 81 | 3214 / 3870 | 0.25 / 0.42 | 1.44 / 1.41 |
| half | 5 | simplewarm - cand-tl | 66 / 93 / 36 | 5224 / 3407 | 0.25 / 0.53 | 2.10 / 1.37 |
| half | 5 | cand-tl A/A - cand-tl | 86 / 93 / 69 | 3172 / 3876 | 0.16 / 0.12 | 1.38 / 1.41 |
| half | 7 | planoff - cand-tl | 127 / 86 / 69 | 3738 / 4293 | 0.26 / 0.39 | 1.49 / 1.44 |
| half | 7 | simplewarm - cand-tl | 75 / 86 / 42 | 3175 / 4123 | 0.62 / 0.29 | 1.84 / 1.46 |
| half | 7 | cand-tl A/A - cand-tl | 94 / 86 / 77 | 4189 / 4092 | 0.14 / 0.14 | 1.61 / 1.45 |

At full memory more common queries have more uncached tokens without preparation than less (.26 to .30 against .07 to .10), while the A/A pairs are closer to balanced (first arm lower .05 to .13, higher .06 to .16). The mean difference is clear only at s5. At half memory PLAN-OFF does not have more uncached tokens than cand-tl in the mean on any seed. So the benefit link (prepared state lowers query-path prefill) is visible on a minority of queries at full memory and is not shown at half memory.

### Step 3, one live unit (one unit, not a table)

opp0006521, device robo006, seed 4 full memory. Selected as the only robot recall answered in all three arms where PLAN-OFF had over 5,000 more uncached tokens than cand-tl, so it is not representative. Deadline 3.0 s, context 16,592 prompt tokens, representation D2.

| | cand-tl | PLAN-OFF | SIMPLE-WARM |
|---|---|---|---|
| prior pieces / recalls of the session in request log | 7 / 3 | 0 / 3 | 49 / 0 |
| engine cached tokens (uncached) | 16,016 (576) | 7,072 (9,520) | 16,288 (304) |
| booked uncached tokens | 453 | 8,725 | 5,093 |
| booked queue ahead, tokens | 0 | 0 | 11,656 |
| requests in flight at submit (pieces) | 0 (0) | 0 (0) | 19 (15) |
| load-aware estimate, s (decision) | 0.15 (CLOUD) | 1.66 (CLOUD) | 2.79 (CLOUD) |
| submit to first token, s | 0.70 | 2.64 | 3.27 |
| delivered (deadline 311.19) | 309.00, on time | 310.96, on time | 311.61, late |
| scored (device wrong, cloud right) | correct | correct | not correct by deadline |
| booked GPU-s up to this submit (constructed, tokens x 0.18243 ms), of 1,200 | 243 | 247 | 242 |
| what bound | nothing | rebuild prefill, within deadline | queueing behind pieces in flight (inferred), although its prefix was cached. No budget or KV refusal |

### Step 5, alternatives against existing cells

- PLAN-OFF removes rule warming and the planner together. loo-noplantl (rule warm, no planner), full memory only: gain +110, +85, +60. Minus cand-tl: +19, -8, -9. PLAN-OFF minus loo-noplantl: -8, +5, +15. Neither step has a consistent sign. Half memory not run.
- SIMPLE-WARM against loo-noplantl (both without planner, trigger differs), full memory: -36, -4, -7. Descriptive.
- Queueing and engine behaviour rather than choice of what to warm: not separable here (see check 2).
- Tree and GPU differences: all PLAN-OFF cells ran on queue B and all SIMPLE-WARM cells on queue A, comparators on both. Arm is confounded with GPU for the arm-against-arm secondary.
- PLAN-OFF's higher alert attainment is consistent with preparation prefill displacing alerts: alerts sent full 6,123-7,001 (cand-tl) against 8,431-8,822, half 4,124-4,724 against 7,395-7,690; alerts skipped at release 4,863-6,442 against 3,402-4,202 (full) and 7,222-8,919 against 4,278-4,478 (half). Not tested by a control.

### Rule 2 classification

| step | class | qualification |
|---|---|---|
| PLAN-OFF, full | fired and did not help, on pooled gain | preparation operated in the comparator and was removed. Not equivalence and not a settled negative: no live Step 4, s5 bar is 0, s4 and s5 exceed their bars with opposite signs |
| PLAN-OFF, half | fired and did not help, on pooled gain | not settled. The benefit link is not shown at half memory, all three differences favour no preparation, s5 exceeds its bar |
| SIMPLE-WARM, full | not a null: separates below cand-tl | attribution to "no valuation" is not available (COVEX warms are not valued either, and the planner is also removed) |
| SIMPLE-WARM, half | null only under the all-three rule: fired, gain lower on all seeds | s7 misses by 2. Not equivalence. Entangled with the slow piece requests below |

## R.3 Results consistency check (seven)

### 1. Cross-check against committed measurements

| quantity | this reading | prior | source | ratio | verdict |
|---|---|---|---|---|---|
| cand-tl `_qp` and `_qp_aa` gains, 12 cells | rescored | section 6 pre-registration table | this file | 1.00 | agree exactly |
| R1 gains and alert attainment, 12 cells | rescored | E41 loop entries | AUTONOMOUS_LOOP | 1.00 | agree exactly |
| cand-tl pieces, s4 full | 275 | 275 dry | section 4 | 1.0 | agree |
| SIMPLE-WARM pieces, s4 full | 3,548 | 3,936 dry | section 4 | 0.90 | agree |
| guard-shed epochs s4, cand-tl / SIMPLE-WARM | 402 / 4,615 | 52 / 3,217 dry | section 4 | 7.7 / 1.4 | cand-tl disagrees |
| recall REJECT s4, cand-tl / PLAN-OFF / SIMPLE-WARM | 121 / 49 / 292 | 168 / 134 / 222 dry | section 4 | 0.72 / 0.37 / 1.3 | PLAN-OFF disagrees by 2.7 x |
| touches submitted s4 cand-tl | 4,580 | 0 dry (all refused) | section 4 | n/a | expected |

The two disagreements above 2 x are dry against live. The dry runner models neither engine completion times nor the engine cache, and both quantities depend on the in-flight queue. That explanation is not separately tested. Dry magnitudes were declared not to be effects.

### 2. Physical plausibility

- Highest per-request uncached tokens over submit-to-first-token time, requests with at least 4,000 uncached tokens, over the 27 cells read: about 5,790 tok/s, against the committed H100 saturated prefill rate of 5,600 tok/s (costs.PREFILL_TOK_S). Ratio 1.03, no flag. results/cost/cost_matrix.csv has no H100 row.
- Caching: engine prefix caching enabled in all cells (cached tokens reported, engine log lines in the loop entries). Warm and cold requests are mixed by design. Engine counters at the first snapshot show 0 to 15 completed requests, consistent with a fresh server per cell (inferred).
- Engine context limit honoured: the 400 messages state 32,768 (full) and 31,472 (half). GPU KV 62,944 and about 31,488 tokens.
- SIMPLE-WARM at half memory is SLOW and LOW VOLUME:

| s4 / s5 / s7 | SIMPLE-WARM half | cand-tl half | SIMPLE-WARM full |
|---|---|---|---|
| requests (cand-tl without touches) | 3,193 / 3,371 / 4,161 | 5,076 / 5,655 / 5,671 | 8,293 / 9,963 / 9,344 |
| alerts sent | 1,712 / 1,680 / 2,093 | 4,124 / 4,688 / 4,724 | 4,083 / 5,073 / 4,699 |
| piece first token, median s | 13.9 / 9.1 / 6.7 | 2.2 / 1.5 / 1.8 | 1.8 / 1.5 / 1.4 |
| piece first token, p75 s | 29.6 / 32.1 / 13.7 | 3.7 / 2.7 / 3.4 | 4.8 / 3.7 / 3.4 |
| recall first token, p90 s | 13.8 / 13.8 / 9.3 | 2.4 / 1.9 / 1.8 | 3.0 / 1.9 / 1.9 |
| mean total latency with a piece in the mix, s | 19.1 / 21.3 / 10.8 | 2.4 / 1.6 / 1.8 | 3.6 / 2.1 / 2.1 |
| time-average requests in flight | 24.0 / 27.0 / 19.9 | 7.8 / 8.0 / 5.9 | 17.4 / 12.9 / 12.2 |
| longest interval with no submission, s | 111.6 / 117.5 / 117.8 | 13.9 / 6.7 / 22.5 | 44.0 / 10.6 / 15.9 |
| requests without HTTP status | 29 / 84 / 47 | 4 / 7 / 4 | 4 / 28 / 11 |

  Alert first-token median stays about 0.39 to 0.40 s. Median uncached tokens of a half-memory piece are only 643, 199 and 109, so the long waits are not prefill of the piece itself. In s4 half, during the interval from about 953 to 1065 s with no submission, about 70 requests were in flight (72 at 955 s), the engine's prompt token counter advanced by about 0.72 M and GPU KV use moved between 0.26 and 0.78, so the engine was working. Waiting for KV blocks in a halved pool is a candidate cause. It is NOT traced (running and waiting request counts are not logged). The last submission of s4 half is at 1118 s. Cells are valid and coordinator lateness p99 is about 0.2 ms.

- HTTP 400 warm pieces, both SIMPLE-WARM s7 cells:

| | full | half |
|---|---|---|
| rows with HTTP 400 (n_errors of the cell) | 121 (122) | 58 (58) |
| device, kind | robo004, all warm pieces, no opportunity id | same |
| time of submission, s | 515 to 919 | 519 to 748 |
| image parts | 374 to 588 | 352 to 503 |
| uncached tokens booked for them (share of all piece booking) | 595,153 (21 percent of 2.82 M) | 297,191 (14 percent of 2.08 M) |
| GPU-s at 0.18243 ms per token, constructed | about 109 | about 54 |
| robo004 recall queries, on-time cloud / correct, in cand-tl, PLAN-OFF, SIMPLE-WARM | 0 / 0 of 18 in all three | 0 / 0 of 18 in all three |

  SIMPLE-WARM as built applies no context limit to warm pieces. No scored robo004 query differs. Indirect effects through the booked queue, budget charge and admission are UNVERIFIED. No budget refusal occurred. Both cells are kept (error share about 1.3 and 1.4 percent, under the 5 percent line).

### 3. Distribution sanity

Per-seed values are given everywhere. The A/A absolute differences range from 0 to 13, so the bar ranges from 0 to 39 across seeds and conditions, and one repeat per seed is a weak noise estimate. Equal pooled totals occur (cand-tl s5 full and its twin 517, PLAN-OFF s5 full and half 514) with different recall and assistance components. Touch counts vary widely (1,442 to 5,457).

### 4. Definitions

- cand-tl means covex-v6-fair-final-cand-tl with the `_qp` tag. PLAN-OFF is covex-v6-fair-final-r1-planoff (no planner and no rule warming). SIMPLE-WARM is covex-v6-fair-final-r1-simplewarm.
- Half memory is `kv0.5r_h0.5` with the block override 1968 and max model length 31,472.
- A warm piece is a submitted request (decision release_piece). In live cells session_MATERIALIZE counts asks and differs strongly from pieces in SIMPLE-WARM (32,805 asks, 3,548 pieces at s4 full). The dry table above equates the two, which holds dry only.
- Alert attainment is figdata dash_attain_per_episode. Assistance timing carries the known mm_gate FAIL (all 27 cells read).

### 5. Claim linkage

- research/CLAIMS.md C5 (joint representation, placement and timing under a quality SLO) is untested and stays untested. These arms do not compare joint and decomposed policies.
- FORMULATION.md Decisions (provision, refresh policy) and Constraints (ready capacity, serving feasibility) are the objects varied. C4 is not retested.
- Reviewer Q1. The numbers do not show that COVEX's evidence preparation raises pooled gain over no preparation at 32 devices, at either memory size, and they show lower alert attainment with preparation. They show that the unvalued horizon rule is below COVEX at full memory. They do not show the value of the planner's valuation of warms.

### 6. Proxy validity

Gain is correctness by deadline on recall and assistance only, with emulated device answers (D87) as the floor, and omits alerts. Alert attainment measures timely cloud coverage of episodes, not alert correctness. Engine cached tokens are a proxy for retained evidence. Booked tokens are the coordinator's charge model, not engine work.

### 7. Control validation

- All 12 comparators valid. Fairness digest identical across all arms within each seed (89ad411c, 47bf7695, 2ab8a883) and device-only floors identical. Harness environment identical in all 27 cells read.
- TREE CAVEAT: the R1 arms ran on orchestration 9330db12 / live2 cbaad4f8. Comparators ran on earlier trees:

| comparator | orchestration / live2 |
|---|---|
| full s4 `_qp` | b9a0fbf4 / 70188991 |
| full s4 `_qp_aa`, s5 and s7 both repeats, loo-noplantl | 617f1799 / 4b9d6a93 |
| half, all six cand-tl cells | fde3879a / 0800009a |

  So the half-memory A/A pairs and the full s5 and s7 pairs are same-tree pairs, full s4 is not, and no comparator shares a tree with the R1 arms. The pre-sweep switches-off dry identity covered n32 seed 4 only, unpatched against patched. A later n16 dry check found identical cand-tl decisions on trees b9a0fbf4 and 617f1799 against cbaad4f8. It did not cover fde3879a, half memory or n32, and dry identity says nothing about engine behaviour. The E43 prediction-log cell (cand-tl on the new tree, n32 s4 full) was not in the fetched refs when this was written. No cand-tl cell on cbaad4f8 has been scored here.

## R.4 Summary (claims limited to the numbers)

At 32 devices and three seeds, removing all evidence preparation did not separate from COVEX on pooled recall and assistance gain under the registered bar at either memory size (differences +11, -3, +6 at full and +16, +38, +11 at half memory) and had higher alert attainment in all six cells. Replacing COVEX's preparation with a horizon rule that warms without valuation separated below COVEX at full memory (-17, -12, -16) and was lower in all three half-memory seeds without meeting the bar (-45, -44, -19). These results do not establish equivalence, compare against comparators from earlier code trees and rest on one repeat per seed as the noise measure.
