# Step 2b ablation ladder, dry decision-log diffs (CPU only, seed 4, n32, 40:40:20)

Register: observed counts from dry runs of origin/main dcad6936 (private export, read-only git; no GPU, no server, no ssh). One traced setup, full tables in step2b/out/report_n32.txt, report_n16.txt, report_g_n32.txt. Not a live result; dry cannot exercise engine telemetry, half memory, or qp (qp only via a forced proof instrument, see (g)).

## Method
- Runner: my own wrapper step2b/dry_cell.py around `hybrid/test_hybrid.py:dry()` (same call as c5attr_one_cell.py and cf_pd_one_cell.py: posted knobs ratio 40:40:20, lh_req, ss2, epg, per-frame, reask 30 s, 1200 s, planner wall-clock abandonment patched off, one cell per process). It also dumps the arm chain stats (HybridArm / V5Rules2Arm / V6FairFinalWired) and `coordinator.counts`.
- Inputs: the dry trace generator needs committed result files (dashcam d14b trace, orin1 dense scores, ss2, lh_req, sember, oracle/profile tables); all were taken from origin/main by `git archive` of the exact paths named in the errors. The seed-4 n32 trace is generated on CPU by the dry runner (no H100 file needed). Wall time about 2 to 3 min per n32 cell, 8 arms in parallel.
- Determinism: all 8 arms re-run in a second set of processes at n32: all 8 digests identical to the first set.
- Row key for "differing decisions": the committed `_decision_key` = (t, kind, opportunity_ids, representation, defer_s), multiset (setwise) difference, as in d209_step2b_rowdiff.py (I used d209's definition in my own code; I also ran d209_step2b_rowdiff.py itself on noplan vs fair-final n32: setwise 4601 (whole-row), committed-key 4429, positional 14558: same numbers as my report, so the two agree). Whole-row setwise and positional counts are in the full reports. "First" = earliest t in the setwise difference (the positional first row is also in the reports).

## 1. Resolution test (plain `import arms`, CPU)
All resolve by name in `arms.ARMS` (293 arms) with no error, including covex-v6-base: covex-v6-base, -fair-final-noplan, -fair-final, -p0b, -cand, -cand-tl, -loo-noadm, -loo-noplantl, -stateoff, covex-v6-rules. The try/except-pass around `_register_v6_aliases` did not swallow anything here (explicit `arm_names_v6.register()` afterwards also ran clean). `_loo-nq` is NOT an arm and NOT an arm flag: grep finds no `loo-nq` in live2 code. It is a cell tag meaning "cand-tl without the qp harness flag", i.e. the plain cand-tl arm; the qp flag is `FleetEmulator(uplink_question_priority=...)`, which `test_hybrid.dry()` does not pass (default False). Only resolution on the H100 host is unverified (not touched).

## 2. Dry runs (n32 seed 4, rows and digests)
| arm | rows | digest |
|---|---|---|
| covex-v6-base | 22589 | 4a67f21ea0c4377c |
| noplan | 13021 | 6924fda119aa08da |
| stateoff | 13021 | 6924fda119aa08da |
| fair-final | 17422 | b3eda8f4090a0d4c |
| p0b | 17342 | 40d53fba453674d2 |
| loo-noadm | 17342 | 40d53fba453674d2 |
| cand | 18025 | 08b7933efa1a6b92 |
| cand-tl | 18025 | 08b7933efa1a6b92 |
n16 also run for all arms (reports/n16). n32 ran without a size limit.

## 3. Step 2b diffs at n32 (differing decisions = committed-key setwise)
| pair | differing decisions | FIRST differing decision | component counters (A | B) | dry can show? | verdict |
|---|---|---|---|---|---|---|
| (a) base vs noplan | 33026 (21297 only in base, 11729 only in noplan) | t=0.1 release_piece (JIT warm piece) present only in noplan | state_decisions ABSENT|0; session_MATERIALIZE ABSENT|292; submitted_piece ABSENT|292; deficit_feed_completions ABSENT|9280; state_priced_build ABSENT|292 | yes, but a many-component bundle (rules JIT warming + guard, c5attr, qcache fix, feed, recheck, d162; see section 4) | differs |
| (b) noplan vs fair-final (planner) | 4429 (14 only in noplan, 4415 only in fair-final; 4405 are state_action rows) | t=279.3 release_piece present only in noplan (other side at that t: release_infeasible and release_recall). The first planner row itself: positional first at idx 2862 area; at n16 the first is state_action t=780.6 | state_decisions 0|116802; state_touch_emitted 0|4405; session_KEEP_GPU_WARM ABSENT|4405; touch_considered ABSENT|4405; MATERIALIZE 292|288 | yes (planner is reachable dry) | differs |
| (c) fair-final vs p0b (P + 0b) | 11982 (6031 | 5951), all release_monitor / release_infeasible swaps, none planner | t=25.9 release_infeasible (opp0000227) only in fair-final; p0b has release_monitor at that t | book0b_pieces ABSENT|288; book0b_recalls ABSENT|165; pb_predictions ABSENT|10491; pb_sends_observed ABSENT|10038; pb_resyncs ABSENT|0; deficit_feed_completions 9274|10033 | partly: the 0b booking path (book0b_*) yes; P's engine-resync path NOT (pb_resyncs 0, no engine telemetry). P alone has no read site; the difference is 0b acting on P's belief | differs (attributable to 0b; P's resync part not testable dry) |
| (d) p0b vs cand-tl (B + tl [+ qp tag in live]) | 13139 (6228 | 6911) | t=141.3 decline (opp0002783) only in cand-tl; p0b has release_recall (D2) at that t | la_arrival_evals 0|1003; la_decision_changed_vs_isolated 0|173; recall_DEFER 11|49; recall_REJECT 77|166; recall_CLOUD 877|788; touch_guard_p_consulted ABSENT|ABSENT | B yes; tl and qp NOT (see (e), (f), (g)) | differs, entirely via B in dry (see (x2)) |
| (e) cand vs cand-tl (tl alone, no qp) | 0 | none (rows identical, digest identical, all counters identical, including la_arrival_evals 1003|1003) | touch_guard_p_consulted ABSENT in both | NO: tl is gated on engine telemetry the dry run does not provide | **not testable dry** (identical log is NOT a pass and NOT an ABSENT LINK verdict on tl) |
| (f) loo-noadm vs cand-tl (B alone, tl on both) | 13139 (6228 | 6911), same numbers as (d) | t=141.3 decline, same as (d) | la_arrival_evals 0|1003; la_changed 0|173; touch_guard ABSENT both | yes | differs |
| (g) cand-tl vs cand-tl `_loo-nq` | `_loo-nq` is the same arm; dry never turns qp on, so the two cells are one dry cell: 0 by construction | n/a | n/a | NO (qp is a harness flag not forwarded by dry()) | **not testable dry** as shipped. Proof instrument only: I forced `uplink_question_priority=True` in the dry FleetEmulator (a patch, not the committed path): n32 9633 differing decisions, first t=19.4 release_recall; n16 49 differing, first t=315.9 decline. This shows the flag reaches decisions in the dry emulator; it is not the live qp result |
Extra (not requested): (x1) p0b vs cand (B alone) = 13139, identical to (d); (x2) p0b vs loo-noadm (tl alone) = 0, identical digest, touch_guard ABSENT (tl not exercised dry); (x3) stateoff vs noplan = 0, identical digest (two arms the dry log cannot tell apart, as the inventory said).

Reading of (d): since tl contributes 0 differing decisions in dry ((e), (x2)), all 13139 of (d) in dry is B (la_arrival). The tl step in the live ladder is untested by this method; the owner's rule for such a component is "not testable dry", not a pass.

## 4. Floor arm covex-v6-base (rung 0)
- Resolves: yes (section 1).
- Decision log vs noplan at n32: 33026 differing decisions (n16: 6642), first at t=0.1.
- Action kinds, base vs noplan (n32): base {release_monitor 21614, release_recall 793, decline 161, defer 21}; noplan {release_monitor 8116, release_recall 877, release_piece 292, release_infeasible 3648, decline 77, defer 11}. Base has NO release_piece (the warm/materialize path), NO state_action, NO release_infeasible rows; counters session_MATERIALIZE, submitted_piece, warm_ahead_emitted, session_KEEP_GPU_WARM, touch_*, state_priced_build, deficit_feed, belief ... all ABSENT for base, versus session_MATERIALIZE 292, submitted_piece 292, warm_ahead_emitted 292, state_priced_build 292, deficit_feed_completions 9280 for noplan. So the inventory claim "no warm, touch or materialize actions at all" holds in the dry log: confirmed (observed). It is not a one-step neighbour: base to noplan changes the rules layer (JIT warming + guard), feed, recheck, qcache fix and the d4 flags together, so any base-vs-X gap is a bundle.

## 5. Positive control (CLAUDE.md check 7): committed D354 diff reproduction
Committed record: research/ablation_d354/out_diffs.txt (shapes S1 to S4; the script that produced the shapes is not in the repo and the shapes' seed/n/knobs are not stated, so I could only compare n16 s4 posted-knob dry cells). Reproduced from my setup (n16 seed 4):
| quantity | committed S1 | mine n16 s4 | agree |
|---|---|---|---|
| noplan rows | 11522 | 11585 | 0.5 percent off |
| noplan release_recall / defer / decline | 460 / 4 / 29 | 460 / 4 / 29 | exact |
| noplan release_piece / monitor / infeasible | 152 / 8407 / 2470 | 163 / 9051 / 1878 | NOT equal |
| noplan to rung3: non-planner differing rows | 0, only state_action rows | 0, only state_action rows | exact structure |
| noplan to rung3: state_action rows | 1955 | 2954 | NOT equal (1.5x) |
| noplan to rung3: first differing (t, kind) | 780.6 state_action | 780.6 state_action | exact |
| stateoff vs noplan digest | equal | equal | exact |
| rung3 to p0b: non-planner differing rows | 10784 of 12290 | (c) n16 setwise 5077, all non-planner | same direction, magnitude differs |
| p0b to cand-tl differing | 13971 | 7222 (setwise) | magnitude differs |
| p0b vs p0b+qp differing | 40 | cand-tl vs +qp n16: 49 (different arm) | same order |
Checked: running the same wrapper on the tree at the commit that wrote the record (a90f9210) gives the identical digest 78c11f88cf1822b9 and 11585 rows, so the gap is not code drift since D354; not the planner cutoff patch (same digest with it on); not the dashcam_format, robot_upload or reask knobs (three variants tried, none gives 11522); not the seed (seeds 0, 5, 6, 7 give 11681, 11601, 11731, 12009). Verdict: the structural facts of the committed record (planner is the only difference noplan to rung3; stateoff and noplan are indistinguishable; first planner row at t=780.6; recall/defer/decline trace identical) are reproduced exactly, but the exact row counts are NOT reproduced, and I could not find the committed shape's configuration. My absolute magnitudes at n16 are therefore not comparable to the committed numbers, and the exact-count part of the positive control is UNRESOLVED. I judge the method sound for a yes/no "does a switch move a decision" (all exact structural facts hold) but not for quoting committed magnitudes. Flag to owner.

## 6. Summary table (n32, seed 4)
| pair | differing decisions | first difference | testable dry | verdict |
|---|---|---|---|---|
| (a) base vs noplan | 33026 | t=0.1 release_piece, noplan only | yes (bundle) | differs |
| (b) noplan vs fair-final | 4429 | t=279.3 release_piece (noplan only); planner state_action rows 4405 | yes | differs |
| (c) fair-final vs p0b | 11982 | t=25.9 release_infeasible vs release_monitor (opp0000227) | partly (0b yes; P resync no) | differs (0b); P resync not testable dry |
| (d) p0b vs cand-tl | 13139 | t=141.3 decline vs release_recall D2 (opp0002783) | B yes; tl, qp no | differs (all via B in dry) |
| (e) cand vs cand-tl | 0 | none | no (tl needs engine telemetry; touch_guard_p_consulted absent) | not testable dry |
| (f) loo-noadm vs cand-tl | 13139 | t=141.3 decline | yes (B) | differs |
| (g) cand-tl vs `_loo-nq` | 0 by construction (same arm) | n/a | no (qp not forwarded by dry()); forced-qp instrument: 9633, first t=19.4 | not testable dry as shipped |
Floor: covex-v6-base resolves; differs from noplan by 33026; emits only release_monitor / release_recall / defer / decline (no piece/warm/touch/materialize/state_action).

No ABSENT LINK verdict was reached for any pair that the dry run can test: every dry-testable pair differs. The two identical logs ((e), (x2)) are the tl component, which dry cannot exercise.

## Not verified
- Live behaviour of any step; half memory; the H100 resolution of covex-v6-base; whether tl fires in any live cell (inventory says the counter is absent in 7 committed cells).
- Exact reproduction of committed D354 row counts (section 5).
- The `_loo-nq` tag semantics beyond "qp off" (read from code absence plus the inventory).
- My counter list was read from arm chain stats and coordinator.counts; "deficit-feed reads" is the deficit_feed_completions counter, not a per-decision planner read count (the planner-side read count has no counter I found).
- Pair (a)'s component attribution (not a one-step pair).
- Files: all work under /tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/ablation/step2b/ (repo/ export, out/, dry_cell.py, report.py).
