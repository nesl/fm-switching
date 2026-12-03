# Ablation screen inventory, seed 4 (read-only, CPU only)

Register: everything below was read from `origin/main` at 634018ba (git fetch -q origin first; git show / ls-tree only; the working tree was not read for results). Nothing was run: no python against live data, no GPU, no queue, no ssh. "Verified" means read in committed code or committed JSON at that sha. "UNVERIFIED" means inferred or not executed.

## Summary

The ladder is fully registered with no new arm code needed for the core ladder: noplan (arms_v6ablate.py:205, registered arms.py:845-849) < covex-v6-fair-final (arms_final_ladder.py:475, registered arms_v6cfr3.py:914) < p0b (arms_v6ablate.py:220) < cand-tl (arms_v6cfr3.py:832) differ by exactly the switch-table diffs the committed D354 record shows (research/ablation_d354/out_switch_table.txt); the rung-3-to-p0b and p0b-to-cand-tl steps are each bundles (P+0b; B+tl). qp is NOT an arm: it is the cell tag `_qp` (driver v50q :274, harness flag `--uplink-question-priority`), and in the D354 convention steps 1-3 run without it and cand-tl with it, so the last step is B + tl + qp confounded unless the one-factor cells (cand, loo-noadm, cand-tl `_loo-nq`) are added. Lowest base: a planner-free arm exists (noplan, and stateoff which is the same on the dry digest), but both still emit rung-1 JIT warming (session_MATERIALIZE 150-170, submitted_piece 147-156); the only registered arm with no warm/touch/materialize actions at all is `covex-v6-base` (rung 0, alias of hybrid-F-lhreq-noc3, arm_names_v6.py:164-165), and it differs from noplan by several components, not one. Reuse: only cand-tl (_qp, _d356) exists at the standard mix at n20, n24, n32 full memory (all valid), plus an existing n32 A/A (`_qp_aa_d356`), loo-noadm and loo-noplantl at n32, and cand-tl `_loo-nq` at n32; NO half-memory cell exists above n16 and NO noplan, fair-final or p0b cell exists at the standard mix at n20/24/32. Core cost: 26 cells (3,4,5,5,4,5 by condition c1..c6) = 286 min on two queues, finish 04:01 on 2026-12-02 if started 23:15; core plus extension (stateoff, cand, loo-noadm, cand-tl-nq) = 48 cells = 528 min, finish 08:03, so nothing needs dropping for a 09:00 deadline, but the margin on the extended set is 57 min. STOP items: (1) no E-id for this screen found on origin/main research/EXPERIMENTS.md (CLAUDE.md "Before any task" requires one; the working-tree EXPERIMENTS.md was not read); (2) tl (touch latch) is almost unexercised in committed standard-mix cells: `touch_guard_p_consulted` is ABSENT (zero) in cand-tl n20, n24, n32 `_qp` cells and the n32 qp_aa cell and loo-noadm n32, present at only 30 (n32 `_loo-nq`) and 6 (n16 half), so the p0b-to-cand-tl step may be B plus a nearly dead tl; (3) half memory at n20/24/32 has never been run (only n16): the engine flags are asserted fixed in the driver but the regime is untested; (4) the lists must be recorded in V6_GATE_OK with sha256 before the driver reads them, and lines must also be in the queue's own CELLS file (Q_CELLS filter), operator actions; (5) reused cells come from 7 different git commits (header git_commit differs), same-tree identity not verified; (6) no new arm code is required, so no STOP-ask for code, unless the owner wants a registered arm with literally no warm actions that differs by ONE component from noplan (none exists).

## 1. Ladder arm table

Switch names are the ones `arms_v6ablate.read_switches` reads back (arms_v6ablate.py:129-167); the matrix for noplan, rung3, p0b and cand-tl is the committed read-back table (research/ablation_d354/out_switch_table.txt), the other columns are derived from the constructors named in the "built at" column (derived, not executed).

| arm (registered name) | built at (file:line) | registered at |
|---|---|---|
| covex-v6-base (rung 0) | alias of `hybrid-F-lhreq-noc3`: arm_names_v6.py:164-165 (`HA.HybridArm(over_limit_infeasible=True)`), ladder row :35-37 | arms.py:877-890 `_register_v6_aliases`, inside try/except pass (a silent failure is possible; UNVERIFIED that it resolves on the H100) |
| covex-v6-rules (rung 1) | alias of `v5-rules-2`: arm_names_v6.py:167-171 | same |
| covex-v6-state-final (rung 2) | arms_final_ladder.py:171 `make_rung2` (class V6StateFinal :148 over arms_v6c5.V6StateUoC5AttrArm :47) | arms_v6cfr3.py:914 |
| covex-v6-fair-final-stateoff | arms_v6stateoff.py:81 `make_stateoff` = make_rung3(plan_state=False) | arms_v6state.py:1031-1040 (lazy) |
| covex-v6-fair-final-noplan | arms_v6ablate.py:205 `make_noplan` = make_rung3(plan_state=False, offload_controls=True, touch_requests=True, state_priced_costs=True, belief_apply=True) | arms.py:845-849 via V6ABLATE_ARMS arms_v6ablate.py:249 |
| covex-v6-fair-final (rung 3) | arms_final_ladder.py:475 `make_rung3` defaults; class V6FairFinalWired :217-222 | arms_v6cfr3.py:914; FINAL_LADDER_ARMS arms_final_ladder.py:724 |
| covex-v6-fair-final-p0b | arms_v6ablate.py:220 `make_p0b` = make_rung3(predictive_belief, book_belief, engine_resync, pb_wire_tokens, pb_host_engine_model) | arms.py:845-849 |
| covex-v6-fair-final-cand | arms_v6cfr3.py:822-830 `r3cand` = p0b + la_arrival (no tl) | arms_v6cfr3.py:934 |
| covex-v6-fair-final-loo-noadm | arms_v6loo.py:90 `make_loo_noadm` = cand-tl with la_arrival=False (= p0b + tl) | arms.py:851-856 via LOO_ARMS arms_v6loo.py:124 |
| covex-v6-fair-final-loo-noplantl | arms_v6loo.py:100 `make_loo_noplantl` = cand-tl with plan_state=False (tl declared, unreachable) | arms.py:851-856 |
| covex-v6-fair-final-cand-tl | arms_v6cfr3.py:832-838 `r3candtl` = cand + pb_touch_guard | arms_v6cfr3.py:935 |
| cand-tl + `_qp` tag (deployed full COVEX) | same arm; `_qp` is a CELL TAG, not an arm | driver study_frozen_grid_driver_v50q.sh:274 |

Component matrix (1 = on, 0 = off). "plan_state" = state planner; "d4" = the four flags derived from plan_state (offload_controls = host retention per type, touch_requests, state_priced_costs, belief_apply). Evidence: the committed read-back for noplan/rung3/p0b/cand-tl; others from constructor code.

| component (switch) | base (r0) | rules (r1) | state-final (r2) | stateoff | noplan | fair-final (r3) | p0b | cand | loo-noadm | cand-tl | cand-tl + qp |
|---|---|---|---|---|---|---|---|---|---|---|---|
| plan_state (planner) | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 |
| d4 (host retention, touch req [dead if planner off], state-priced costs, belief apply) | 0 | 0 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| deficit_feed + ordering + split (feed) | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| planner_reads_feed (D206 (2)) | 0 | 0 | 0 | declared 1, unread | declared 1, unread | 1 | 1 | 1 | 1 | 1 | 1 |
| release_recheck (alert, -rr) | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| qcache_key_fix (D188 (2)) | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| d162_pricing | derived, UNVERIFIED | derived, UNVERIFIED | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| JIT chunked warming + saturation guard (rules layer) | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| predictive_belief P (+engine_resync, pb_wire_tokens, pb_host_engine_model) | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 |
| book_belief 0b | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 |
| la_arrival (B) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 1 |
| pb_touch_guard (tl) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| catchup_prefill | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| qp (uplink question priority) | tag | tag | tag | tag | tag | tag | tag | `_qp` in existing cells | `_qp` | `_qp` or none | `_qp` |

Rows r0, r1 for feed/recheck/qcache are derived from the arm names and ladder row text (arm_names_v6.py:35-61) and are UNVERIFIED by read-back. The "stateoff" feed and recheck = 1 is from its docstring (rung 3 with plan_state=False, arms_v6stateoff.py:4).

Immediate lower neighbour and the step difference (as the committed `consecutive diffs` and constructors give them):

- noplan -> fair-final: `plan_state` only (out_switch_table.txt "differs in ['plan_state'] PASS").
- stateoff -> noplan: the four d4 flags (touch_requests is dead under a planner-off arm: its only producer arms_v6state.py:902 sits below the early return :765; out_keepwarm.txt). On the committed dry digest stateoff and noplan are IDENTICAL (out_diffs.txt "POSITIVE CONTROL ... digest equal True", 11522 rows each).
- fair-final -> p0b: P (predictive_belief, engine_resync, pb_wire_tokens, pb_host_engine_model) + book_belief together (5 switches). Per coordinator.py:2112 "Records the send; no decision reads the result" P alone changes nothing; the decision channel is 0b (below).
- p0b -> cand: la_arrival only (plus the qp tag, since cand cells carry `_qp` and p0b cells do not).
- cand -> cand-tl: pb_touch_guard only.
- p0b -> loo-noadm: pb_touch_guard (+ qp tag); loo-noadm -> cand-tl: la_arrival.
- p0b -> cand-tl: la_arrival + pb_touch_guard (+ qp tag), out_switch_table.txt line "p0b -> cand-tl differs in ['la_arrival','pb_touch_guard']".
- cand-tl `_loo-nq` -> cand-tl `_qp`: the uplink question priority harness flag only.
- Not a ladder neighbour: loo-noplantl = cand-tl minus planner (tl unreachable), included in the n32 reuse only.

Which arms are one step apart cleanly: noplan/fair-final (1 switch), cand/p0b (1), cand-tl/cand (1), cand-tl/loo-noadm (1). Bundles: fair-final/p0b (5 switches, 2 components P and 0b), p0b/cand-tl (2 components + qp).

## 2. Lowest base

Two different answers, depending on what "no evidence-state actions" means.

- No PLANNER actions (no TOUCH, WARM, HOLD_BACK; no KEEP_GPU_WARM): `covex-v6-fair-final-noplan` and `covex-v6-fair-final-stateoff`. Proven in code: KEEP_GPU_WARM has one producer, arms_v6state.py:902, below `if not self.plan_state: return act` at :765 (research/ablation_d354/out_keepwarm.txt). Observed in committed cells (n16): noplan `state_decisions` 0, `submitted_touch` 0 (cell ..._noplan_n16_s4_..._kv0.5r_h0.5_L3_epg_rq30_d356 and the s4 n16 full one). BUT both still show rung-1 JIT warming: noplan n16 `session_MATERIALIZE` 150, `submitted_piece` 147, `warm_ahead_emitted` 150; stateoff n16 170, 156, 170. So they have no planner warm/touch actions but do have rules-layer warm pieces.
- No warm, touch or materialize action of any kind: `covex-v6-base` (rung 0, alias of hybrid-F-lhreq-noc3). Observed in the committed pre-d356 cell covex-v6-base_n20_s4_1200s_h27_3t_L3_epg_rq30: counts has no `session_*` keys and arm_stats no `submitted_piece`/`warm_ahead_emitted`. It differs from noplan by many components (JIT warming and guard, c5attr rule, qcache fix, feed, recheck, d162 pricing; exact set UNVERIFIED), so it is not a one-step neighbour of anything. `covex-v6-rules` (rung 1) is the next rung (adds JIT warming + saturation guard).
- The pre-existing committed cells of base and rules at n20 s4 standard mix (`covex-v6-base_n20_s4_1200s_h27_3t_L3_epg_rq30`, `covex-v6-rules_n20_...`) have NO `_d356` tag and predate it; they are not counted as reusable.

No new arm code is needed for either. A registered arm that is noplan with the rules-layer warming also off does not exist; creating one would be new arm code: STOP AND ASK (not written).

## 3. Step 2b feasibility (dry run, decision logs, counters)

DRY exists and needs no GPU, no server, no H100 environment. It is CPU only but was NOT executed by me; run time for a 1200 s n32 dry cell is UNVERIFIED.

- Instrument: `hybrid/test_hybrid.py:29` `dry(arm_name, seed, n, run_s, ratio, ..., robot_question_set, ss_question_set, dashcam_format, robot_upload, robot_reask_mean_s, ...)`. It builds the coordinator with `dry_run=True` (:87-91), `EmulatorBridge` with kind "stub" and `FleetEmulator(realtime=False)` (:92-97), and returns the stripped `decision.jsonl` rows (STRIP = arm, decision_latency_ms, decision_id, :26) and the arm stats. Deterministic simulated clock (d223_dry_digest_identity.py docstring explains why the realtime `run_live2_real.py` path without `--server` is NOT usable for identity: two runs of one tree differed in 169 rows).
- CLI wrapper, one cell per process: `experiments/orchestration/live2/c5attr_one_cell.py` (lines 40-58): `python -I c5attr_one_cell.py --arm <name> --seed 4 --n 32 --run-s 1200 --cutoff-off --rows-out <rows.json>` (default workload = POSTED knobs: ratio 40:40:20, lh_req, ss2, epg, per-frame, reask 30 s, :36-37 and :129-137). `--cutoff-off` removes the planner wall-clock abandonment so a digest is a property of the arm (:65-70). It prints a JSON summary with the row digest, row count and selected stats (:149-170+).
- Row diff: `d209_step2b_rowdiff.py --before A.json --after B.json --label L --out O.json` reports setwise and positional differing decisions and the FIRST differing row (lines 36-70). The committed D354 record already did this for the ladder pairs on a dry n16 cell: research/ablation_d354/out_diffs.txt (noplan->rung3: 1955 differing rows, all planner state_action, first at t=780.6; rung3->p0b: 12290 differing rows, 10784 not planner rows; p0b vs p0b+qp: 40 differing rows; p0b->cand-tl: 13971 differing, 11310 not planner; positive control stateoff vs noplan: digest equal), plus out_identity.txt (12 identity pairs all identical) and out_keepwarm.txt.
- What the dry path CANNOT do (all read from code): (a) half memory is not expressible: `dry()` fixes GPU_KV=62,944, HOST_TOK=48,000 imported from tests/test_live2_coord.py:42-44 (the live host tier is 110,630 tokens at 27 GiB, header.json), so a dry cell is always full-memory; (b) `_qp` is not forwarded: `dry()` does not pass `uplink_question_priority` to FleetEmulator (the live path does: run_live2_real.py:535, :873-874), so qp cannot be Step-2b-diffed on dry except via the committed out_diffs (p0b vs p0b+qp used a separate harness invocation, UNVERIFIED how); (c) no engine telemetry: in the committed dry shapes `pb_resyncs` 0, `pb_resync_changed` 0 and `touch_guard_p_*` null even for cand-tl, so P's engine-resync path and the tl guard are NOT exercised on dry (Rule 2 "unexercised"); (d) n32 and n24 dry cells were not in the committed D354 record (S1/S2 shapes are n16 and n20-class; UNVERIFIED which).
- `DRY=1 run_queue.sh B` (README_start_queue_B.md section 3) only prints the launch line; it is not a decision-log dry run.
- Step 2b for the new matrix conditions: dry can diff noplan/fair-final/p0b/cand/cand-tl/loo-noadm/stateoff decision logs at n24/n32 full memory (and n20); it cannot cover the half-memory conditions or qp. New arms relative to the D354 record: cand, loo-noadm, loo-noplantl (loo-noadm and loo-noplantl have dry-free live cells at n32; test_v6loo.py covers switch read-back only), stateoff beyond the positive control.

Counters present in committed live cells (read from covex-v6-fair-final-cand-tl n32 s4 `_L3_epg_rq30_qp_d356`; file `coordinator_result.json`, plus cell.json and others):

| component | counter (location) | cand-tl n32 value | notes |
|---|---|---|---|
| planner | arm_stats.state_decisions, state_deviations, state_chosen_{KEEP,TOUCH,WARM,HOLD_BACK}, state_touch_emitted, state_hold_back_enacted, gain_*_n, cf_planner_decisions | 119766, 4596, 115170/4580/7/9, 4580, 9 | noplan/loo-noplantl publish seeded 0s (arms_v6ablate.py:84-86, arms_v6loo.py:55); noplan live n16: 0 |
| touch channel | counts.session_KEEP_GPU_WARM, touch_considered, touch_issued, touch_issued_gpu, submitted_touch (mirrored into arm_stats), touch_refused_* | 4580 each | |
| tl | counts.touch_guard_p_consulted/_allowed/_kept_cold (coordinator.py:1627-1632) | ABSENT | present only when the guard fires: n32 `_loo-nq` 30/30/0, n16 half cand-tl 6/6/0; absent in n32/n24/n20 `_qp`, qp_aa, loo-noadm n32 |
| deficit feed | arm_stats.deficit_feed (dict: gain 2.0, n_offers 26279, n_completions 6896, per_device ...), deficit_feed_completions 11806, counts completed_* | present | planner reads the feed through PlannerDeficitWeights (planner_deficit_weights.py:107); the planner-side read count is not a separate key (UNVERIFIED) |
| release re-check | counts.release_recheck_out_of_scope_{assistance,recall}, release_infeasible_alert (arm_stats 6442) | 649/183, 6442 | the alert re-check itself has no dedicated fired-counter I found (UNVERIFIED); `release_infeasible_alert` counts alert instants |
| P | arm_stats.pb_predictions 333979, pb_resyncs 10244, pb_resync_changed 10185, pb_sends_observed 11810, pb_evictions_shadow, pb_host_evictions, pb_chain_resets | present | |
| 0b | arm_stats.book0b_pieces 275, book0b_recalls 183, book0b_extra_tokens_sum 445762, book0b_extra_gpu_s_milli 81321; file booking.jsonl.gz | present | coordinator.py:1727-1749, 1839 |
| B (la_arrival) | arm_stats.la_arrival_evals 993, la_decision_changed_vs_isolated 161, la_changed_CLOUD_to_DEFER 36 / CLOUD_to_REJECT 114 / ..., la_est_*; counts.recall_DEFER 40, recall_REJECT 121, recall_CLOUD 832; file la_decisions.jsonl.gz (per-decision rows with decision, isolated_decision, changed, est_isolated_s, est_loadaware_s) | present | p0b publishes seeded 0 (arms_v6ablate.py:87-90) |
| budget | budget_log.spent_by_path / refusals_by_path | present | admit/defer/reject: recall_CLOUD/DEFER/REJECT in counts; monitor release in decision.jsonl `kind` (release_monitor, release_piece, release_recall, release_infeasible, defer, decline, state_action per out_diffs.txt) |
| memory pressure | memory_pressure.pressure.epochs_over_cap, peak_tokens | 6, 63916 | n32 full is already at the cap (62,944) in the committed cell |

decision.jsonl row keys (first row read): H, arm, arm_version, belief, decision_id, kind, mu, note, opportunity_ids, piece_tokens, predicted, representation, t, traffic_mix, defer_s, desired_tier, cost_model_id. Also in each cell dir: header.json (gpu_kv_tokens, host_tier_gib, ratio, git_commit, fairness_digest, switches via cell.json `switches`), cell.json (err, run_valid, digests_equal, n_errors, wall_s).

## 4. Existing valid seed-4 cells (reuse)

Key = arm, n, memory flags, mix (no `_c` token = 40:40:20, confirmed in header.json `ratio`, driver :284-288), `_L3_epg_rq30`, tag, `_d356`. Listed with `git ls-tree` on origin/main; cell.json read only for the matches. All matches below: err null, run_valid true, digests_equal true, result_status received.

Valid existing cells (all `results/orchestration/live2/frozen_test/runs/<name>`):
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (git 9f288366, n_errors 2)
- covex-v6-fair-final-cand-tl_n24_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (git 1ef7d894, n_errors 0)
- covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (git d431c120, n_errors 0)
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_aa_d356 (git 920c90e1, n_errors 1): an existing A/A for c1
- covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_loo-nq_d356 (git 8c9c774a, n_errors 0): cand-tl without qp
- covex-v6-fair-final-loo-noadm_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (git 6e98846c, n_errors 2)
- covex-v6-fair-final-loo-noplantl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (git a161913d, n_errors 0)

Not reusable although similarly named: every `_c3-11-2` cell (14:4:2 mix), every n16 cell, every `_out-` / `_link` / `_up2.219` cell, all `preD249` cells, and the untagged pre-d356 covex-v6-base/rules n20 cells. Searched names for covex-v6-fair-final-{noplan,p0b,stateoff,cand,"" (rung 3)}, covex-v6-state-final: at n20/n24/n32 s4 they exist only with `_c3-11-2` or at n16 or `preD249`; none at the standard mix. No cell marked INVALID/ABORTED was found among matches (research/EXPERIMENTS.md on origin has no d356 row at all, see STOP 1; invalidity was judged from cell.json only).

Table (R = reuse the cell above, run = new cell needed). Core arms noplan, fair-final, p0b, cand-tl, plus A/A:

| condition | noplan | fair-final | p0b | cand-tl | cand-tl A/A (`_qp_aa`) |
|---|---|---|---|---|---|
| c1 n32 full | run | run | run | R (qp_d356) | R (qp_aa_d356 exists) |
| c2 n24 full | run | run | run | R | run |
| c3 n32 half | run | run | run | run | run |
| c4 n24 half | run | run | run | run | run |
| c5 n20 full | run | run | run | R | run |
| c6 n20 half | run | run | run | run | run |

Extension arms (optional): stateoff run in all six; cand run in all six; loo-noadm R at c1 (qp_d356), run elsewhere; cand-tl `_loo-nq` R at c1, run elsewhere; loo-noplantl R at c1 only (not proposed elsewhere).

Reuse caveat: the seven reusable cells were produced at seven different git commits (header.json git_commit above). Code identity across them is UNVERIFIED (cell.json has source_agreement and tree-hash fields; not compared). The A/A at c1 therefore is also a cross-commit comparison unless the sha is checked.

## 5. Cell count and time

Assumption (given by the owner): 22 min per cell including start-up, two queues in parallel, so minutes = cells x 22 / 2 = cells x 11. Start 23:15 on 2026-12-01.

| set | c1 | c2 | c3 | c4 | c5 | c6 | total cells | minutes | finish |
|---|---|---|---|---|---|---|---|---|---|
| CORE (noplan, fair-final, p0b, cand-tl where missing, A/A where missing) | 3 | 4 | 5 | 5 | 4 | 5 | 26 | 286 | 04:01 |
| CORE + stateoff | 4 | 5 | 6 | 6 | 5 | 6 | 32 | 352 | 05:07 |
| CORE + stateoff + cand + loo-noadm + cand-tl `_loo-nq` | 5 | 8 | 9 | 9 | 8 | 9 | 48 | 528 | 08:03 |

Cumulative finish by condition for the extended set (c1..c6): 5, 13, 22, 31, 39, 48 cells = 55, 143, 242, 341, 429, 528 min = 00:10, 01:38, 03:17, 04:56, 06:24, 08:03. Cumulative for core: 3, 7, 12, 17, 21, 26 cells = 33, 77, 132, 187, 231, 286 min = 23:48, 00:32, 01:27, 02:22, 03:06, 04:01.

Dropping for 09:00: nothing is required for any of the three sets (extended ends 08:03, 57 min margin; one over-run cell or a startup retry of ~22 min still fits, a second does not). If cells run at the observed wall (about 1203 s of workload plus startup) the 22 min assumption is the owner's number; I did not verify startup time. Drop order from the bottom if needed: c6 n20 half, then c5 n20 full (the priority order given).

Odd counts: 26 and 48 split evenly across two queues (13/13, 24/24); 32 splits 16/16. The condition files are ordered so a queue can take alternate lines, but a per-queue split is the owner's choice.

Disk: about 0.15 GB per cell (owner's estimate, UNVERIFIED): core 3.9 GB, core+stateoff 4.8 GB, extended 7.2 GB.

Memory regime risk (not time): n32 half memory (31,472 GPU tokens) has never been run; at n32 full memory the committed cand-tl cell already has `epochs_over_cap` 6 and peak 63,916 vs cap 62,944. Half memory at n24/n32 may produce pervasive eviction; this is a regime question, UNVERIFIED.

## 6. List files

Written to `/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/ablation/lists/`: `abl_s4_c1_n32_full.txt` ... `abl_s4_c6_n20_half.txt` (core, cells to RUN only) and `*_EXT.txt` (extension, same naming). Grammar copied from research/d356_lists/ (`arm n seed tag [server flags]`; driver reads fields 1-4 as the key and fields 5+ as server flags only from a gated list, driver v50q :310-314, `_lines` :679).

Choices made, each flagged for the owner:

- qp convention. Followed D354's own draft (research/ablation_d354/ablation_cells_v2.txt header: "no _qp on steps 1-3 ... qp rides with step 4 only") and the existing B2 list (d356_s4_B2_ablation_arms.txt): noplan, fair-final, p0b WITHOUT `_qp`; cand-tl WITH `_qp` (matches the reusable cells). This makes p0b->cand-tl a B + tl + qp step; the EXT cells `cand` (`_qp`), `loo-noadm` (`_qp`) and cand-tl `_loo-nq` (no qp) separate them. If the owner prefers `_qp` on every arm, rewrite the tags `..._d356` to `..._qp_d356` for the three lower arms (stateoff too); that changes nothing about reuse (cand-tl cells already have `_qp`).
- Order: top of the ladder first (cand-tl where needed, p0b, fair-final, noplan), the A/A repeat LAST per condition. If a condition is cut short the A/A is lost first; moving it to second is an owner preference.
- A/A mechanism copied from research/d356_lists/d356_s4_loo_n32.txt line 4: `covex-v6-fair-final-cand-tl 32 4 _L3_epg_rq30_qp_aa_d356`. The key differs by an inert token `_aa` placed after `_qp`: the driver's `_qp` check (v50q :373-375) requires exactly one token starting with `qp` and the flag `--uplink-question-priority`, `_qp_aa` satisfies it (loo list ran it, cell exists and is valid). For half memory the same token is used before `_d356`: `..._kv0.5r_h0.5_L3_epg_rq30_qp_aa_d356 --num-gpu-blocks-override 1968 --max-model-len 31472` (n16 half precedent for the tag shape: cand-tl `..._kv0.5r_h0.5_L3_epg_rq30_qp_d356`; the `_aa` plus half combination itself has never run, UNVERIFIED).
- Half-memory flags. Driver v50q :325-330 asserts, for ANY `_kv0.5r` tag regardless of n, that the server flags contain exactly `--num-gpu-blocks-override 1968` and `--max-model-len 31472`, else the cell is skipped as ENGINE ARGS MISMATCH. The full engine pool is 62,944 tokens at n20, n24 and n32 (header.json gpu_kv_tokens of the existing cells), and the half cells at n16 show 31,472 and host 13.5 GiB (`_h0.5`, driver :282-283), so the override does not depend on fleet size by code and by those headers. NOT tested live at n20/24/32.
- Gate and queue mechanics (operator actions, not done): the driver only reads server flags from a list whose sha256 is recorded in `$OUT/V6_GATE_OK` (:310-312, :678-684), and with `FM_QUEUE` set also requires the exact `arm n seed tag` line in the queue's own CELLS file (:790). A list not gated gives no flags and the half-memory cells would be refused. Duplicate keys (a finished valid cell with the same name) are skipped by the driver (:788).
- `_aa` wording: loo-nq tag `_L3_epg_rq30_loo-nq_d356` (existing) is reused as the qp-off key for the EXT cells.

## 7. Mechanism verification inputs (for CLAUDE.md Steps 1-5, to be written by the main session)

Formulation sections used: research/FORMULATION.md headings "State objects: fidelity x materialization", "Decisions", "Constraints", "Objective", "D249 DRAFT: QUEUE AND HARM VISIBILITY IN THE STATE PLANNER", "Ablations", "Scoping"; claim C5 (research/CLAIMS.md :93, joint representation x placement x timing under a quality SLO). The mapping of each component to a specific sentence was not done at link level (the owner said headings only); marked as "section-level" below.

| step | formulation anchor (section-level) | implementing quantity | read site (file:line) that changes a decision |
|---|---|---|---|
| planner (plan_state) | Decisions; D249 draft (state planner prices TOUCH/WARM/HOLD_BACK) | arm_stats.state_decisions, state_touch_emitted, state_chosen_*; SessionAction KEEP_GPU_WARM | arms_v6state.py:765 (`if not self.plan_state`), producer :902; consumed coordinator.py:1260 (`if self._touch_requests: self._submit_touch`) |
| d4: host retention | State objects (materialization tier); Constraints | live2_offload_controls | coordinator.py:2017 `kv_transfer_params=OP.params_for(d.type, self._offload_controls)` (from out_keepwarm.txt, line numbers in that older tree 2017; current origin line not re-read: UNVERIFIED) |
| d4: state-priced costs | Constraints (accelerator budget) | counts.state_priced_build (cand-tl n32 275) | coordinator.py:1712 `if self._state_priced_costs:` (budget charge) |
| d4: belief apply | State objects, Regime uncertainty | counts.belief_corrections(_changed), belief_to_* | coordinator.py:2385 `if not self._belief_apply:` |
| d4: touch requests | Decisions | counts.touch_issued | coordinator.py:1260 |
| feed ordering | Objective (deficit-weighted on-time) | arm_stats.deficit_feed, deficit_feed_completions | arms_v6fairfeed.py:174 `if not (self._feed_on and self._feed_ordering)` (ordering consumer); flexible split consumer (arms_v6fairfeed.py:225) is ABSENT BY CONSTRUCTION on this base per arms_final_ladder.py:45-49 |
| planner reads feed | D249 draft / Objective | planner weight source `_planner_w_source` | planner_deficit_weights.py:107 `wire_planner` swaps the engine's counters; the per-decision weight read inside the planner engine (cf_objective) not located in this pass: UNVERIFIED read site |
| release re-check | Constraints (alert latency SLO) | counts.release_recheck_out_of_scope_*, release_infeasible_alert | coordinator.py:1457 (alert) and :1867 (recall branch) |
| qcache key fix | not a formulation component (D188 (2) bug fix) | none | arms_v6state.py QCACHE_KEY_FIX_SWITCH read via `qcache_key_fix_enabled`; read site line not re-read: UNVERIFIED |
| P (predictive belief) | Regime uncertainty / State objects (where the prefix lives) | arm_stats.pb_predictions, pb_resyncs, pb_sends_observed | coordinator.py:2112 docstring: "Records the send; no decision reads the result". Consumers: 0b (:1729, :1843), B (:1211), tl (:1625). With 0b off, B off and tl off, P has NO read site that changes a decision. **P alone is write-only; in p0b it acts only through 0b.** |
| 0b (book_belief) | Constraints (accelerator budget: uncached tokens charged to the budget) | booking.jsonl rows, arm_stats.book0b_extra_tokens_sum, book0b_extra_gpu_s_milli | coordinator.py:1727 `if self._book_belief_uncached:` (piece), :1749, :1839 (recall) |
| B (la_arrival) | Constraints + Objective (admission under queue load) | arm_stats.la_arrival_evals, la_decision_changed_vs_isolated; la_decisions.jsonl | hybrid/hybrid_arm.py:426-427 `if LA.arm_enables(self): est_gate = self._la_gate_est(...)`, gate then uses est_gate; coordinator.py:1204-1211 publishes P's cached estimate |
| tl (touch latch fix) | State objects (residency belief) | counts.touch_guard_p_consulted/_allowed/_kept_cold | coordinator.py:1623-1632 (inside `_submit_touch`, reached only from the KEEP_GPU_WARM handler :1260). Fires only when D150 flag says "cold" and prefix_tokens > 0: counter absent in 7 committed standard-mix cells |
| qp | Constraints (uplink) | harness flag, links.UplinkQueue ordering | run_live2_real.py:535 and :873-874 -> fleet/emulator.py:287-288, :359-362 -> fleet/links.py:158 (`if self.question_priority and kind in QUESTION_KINDS`) |

Components for which a read site was NOT found or not re-verified in this pass: qcache key fix (line), planner-reads-feed (per-decision weight read inside the engine), d4 host retention (current-tree line), P standalone (none, by design: write-only unless 0b/B/tl on), tl in the matrix (read site exists but the branch was not entered in 7 of 9 committed cells).

Step 4 control candidates visible from committed arms: planner off = noplan; B off = loo-noadm; planner + tl off = loo-noplantl; qp off = cand-tl `_loo-nq`; P+0b off = fair-final. A control for tl alone does not exist as an arm (cand = cand-tl minus tl exists and is the control).

## 8. STOP items

1. No E-id found for this screen. `research/EXPERIMENTS.md` on origin/main (352 lines) has no row mentioning d356, noplan, loo-noadm or a seed-4 ablation screen. CLAUDE.md "Before any task" 2: find or request an E-id, else stop and ask. (The working tree, which has uncommitted EXPERIMENTS.md edits, was not read.)
2. tl is nearly unexercised in the matrix: `touch_guard_p_consulted` absent in cand-tl n20/n24/n32 `_qp`, n32 qp_aa and n32 loo-noadm cells; 30 in n32 `_loo-nq`, 6 in n16 half. A p0b -> cand-tl difference would be B + qp + a near-dead tl: Rule 2 "unexercised" for tl unless a cell shows it firing. Only B (la_arrival_evals 792-994, changed decisions 31-163) clearly fires. loo-noadm vs cand-tl (the only one-factor view of B) exists at n32 only.
3. stateoff cannot be told apart from noplan on the dry decision digest (out_diffs.txt positive control: equal; 11522 rows each). They differ live (noplan counts.state_priced_build 147 vs stateoff none; belief_corrections_changed 11 vs 127) but a Step 2b decision-log diff at row level will show 0 differing decisions for that pair. Either skip stateoff or accept that its step is counter-visible only.
4. rung-3 -> p0b is a 5-switch, 2-component bundle (P + 0b), and P has no standalone read site (coordinator.py:2112). The step is attributable to 0b booking at most.
5. Half memory at n20/n24/n32 has never run (only n16 half exists; 30 half keys in ALL_keys list, all n16). Engine flags are code-asserted constant (driver :325-330) but the regime is untested.
6. Gating: lists need sha256 in V6_GATE_OK and lines in the queue CELLS file; otherwise `_kv0.5r` cells are refused at launch. Operator action, not done.
7. Reuse provenance: the seven reusable cells carry seven different git commits. A c1 A/A pair and any cand-tl-vs-new-arm comparison mixes code states unless tree identity is checked (UNVERIFIED).
8. Unregistered arms: none in the proposed ladder (every arm named above resolves in the registry by static reading). `covex-v6-base` / `covex-v6-rules` registration goes through a try/except-pass block (arms.py:885-890), so its resolution in the harness process is UNVERIFIED; not in the proposed lists.
9. New arm code would be required only for: an arm that is noplan with the rules-layer JIT warming also off (a clean "no warm actions at all, one step from noplan"). None exists; not written. STOP AND ASK if wanted.
10. Dry Step 2b cannot cover half memory or qp (section 3), so Step 2b for the three half-memory conditions and for the qp step rests on the n16 committed diffs plus live counters.
