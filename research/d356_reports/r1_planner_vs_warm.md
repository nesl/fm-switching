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
