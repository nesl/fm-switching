# E40 ablation screen (seed 4): mechanism verification, recorded BEFORE the sweep (CLAUDE.md Steps 0 to 5)

Provisional experiment row E40 (research/EXPERIMENTS.md). Exploratory single-seed screen; no paper claim is tested here and no conclusion is drawn from the screen alone. Drafted by the main session on 2026-12-01 evening from two read-only subagent inventories (`INVENTORY.md`, `STEP2B.md`, kept in the main session's scratchpad and copied into research/d356_reports/ablation_screen_s4_inputs/ with this file); statements not re-verified by the main session are marked UNVERIFIED.

## Step 0: what would make the run uninterpretable (checked before starting)
| risk | state |
|---|---|
| comparator or tree changes mid-run | the screen runs on tree c6fdb88403b1 (after the `WTracker.items` retry fix, no policy change); the reused seed-4 cells (cand-tl n20/n24/n32 `_qp`, the n32 A/A, loo-noadm n32, `_loo-nq` n32) ran on tree 0acf14d44fc3 and came from seven different commits; tree identity of the reused cells was NOT checked (UNVERIFIED), so a comparison of a new cell with a reused cell mixes code states |
| half-memory regime | half memory above n16 has never run (the conditions n32 half, n24 half, n20 half are untested); the driver asserts the same flags `--num-gpu-blocks-override 1968 --max-model-len 31472` for every fleet size (driver lines 325 to 330) and full-memory headers show the same pool at n20, n24 and n32, but a half-memory cell may be invalid or behave unexpectedly: the first one is the test |
| gate | the lists must have their sha256 in V6_GATE_OK and lines in the queue CELLS file, otherwise `_kv0.5r` cells are refused at launch (operator action by the H100) |
| arm resolution on the H100 | `covex-v6-base` resolves in a plain `import arms` on flash (CPU, origin/main code); its resolution on the H100's own clone is to be checked by the H100 before launching the two floor cells |
| defaults restored or comparator changed | none known; the A/A repeat of full COVEX per condition is the noise estimate |
| harness lateness | the validity bar is p99 50 ms; outage-type reconnect bursts do not occur in these standard-mix cells |

## Step 1: causal chain (section-level anchors in research/FORMULATION.md; link-level mapping not done: UNVERIFIED)
If COVEX's evidence-state components each change what the system does under load, then removing them one at a time (planner, residency belief with booking, load-aware admission, touch-latch fix, question priority) lowers the gain over device-only, the alert attainment or the worst-device attainment in the regime where the component binds, and raises the share of prefill work spent on late or unused requests; a component separates only where its own counter fires. Anchors: planner (Decisions; D249 draft), booking 0b (Constraints, accelerator budget), admission B (Constraints and Objective), tl (State objects, residency belief), qp (Constraints, uplink), claim C5 (research/CLAIMS.md :93, joint representation x placement x timing under a quality SLO).

## Step 2: each link, its implementing quantity and read site (from INVENTORY.md section 7; read sites not re-read by the main session except where marked)
| link | implementing quantity | read site that changes a decision | evidence status |
|---|---|---|---|
| planner (plan_state) | state_decisions, KEEP_GPU_WARM | arms_v6state.py:765, consumed coordinator.py:1260 | fires in cand-tl cells (state actions in the dry log: 4,405 rows noplan vs fair-final) |
| 0b booking | booking.jsonl rows, book0b_* | coordinator.py:1727, 1749, 1839 | fires (dry: book0b_pieces 288, book0b_recalls 165) |
| P (predictive belief) | pb_predictions, pb_resyncs | NO read site of its own (coordinator.py:2112 'no decision reads the result'); acts only through 0b, B, tl | write-only alone: the fair-final to p0b step is P plus 0b and can be attributed to 0b at most |
| B (la_arrival) | la_arrival_evals, la_decision_changed_vs_isolated | hybrid/hybrid_arm.py:426-427 | fires (dry: 1,003 evals, 173 changed; live cand-tl n32: 993 evals, 161 changed) |
| tl (touch latch) | touch_guard_p_consulted | coordinator.py:1623-1632 (reached only from the KEEP_GPU_WARM handler :1260) | NEARLY UNEXERCISED at full memory: the counter is absent in cand-tl n20, n24, n32 `_qp`, the n32 qp_aa and loo-noadm cells; 30 in the n32 `_loo-nq` cell and 6 in n16 half |
| qp (question priority) | harness flag, uplink queue order | fleet/links.py:158 via emulator.py:287-288 | acts in the emulator when forced (dry instrument: 9,633 differing decisions at n32); not a live qp result |
| qcache key fix, planner reads feed, d4 host retention | see INVENTORY.md section 7 | UNVERIFIED read sites |

## Step 2b: do the switches reach a decision? (dry decision diffs at n32 seed 4, CPU; STEP2B.md)
| pair | differing decisions | first difference | verdict |
|---|---|---|---|
| covex-v6-base (floor) vs noplan | 33,026 (n32); 6,642 (n16) | t=0.1 release_piece, noplan only | differs (a bundle of components; the floor emits only release_monitor, release_recall, decline, defer: no warm, touch or materialize actions); floor condition 'non-zero diff against noplan' MET |
| noplan vs fair-final | 4,429 (4,405 planner state_action rows) | t=279.3 release_piece | differs |
| fair-final vs p0b | 11,982 | t=25.9 release_infeasible vs release_monitor | differs, attributable to 0b (P has no read site) |
| p0b vs cand-tl | 13,139 | t=141.3 decline vs release_recall | differs entirely via B in the dry run (tl and qp cannot be exercised dry) |
| loo-noadm vs cand-tl | 13,139 | t=141.3 | differs: B is the factor |
| cand (no qp) vs cand-tl | 0 | none | NOT TESTABLE DRY (differ by qp and tl; neither is exercised in the dry run): NOT a pass |
| cand-tl vs cand-tl `_loo-nq` | 0 by construction (same arm, qp is a cell tag) | none | NOT TESTABLE DRY |
| stateoff vs noplan | 0 (identical digests) | none | ABSENT LINK at decision level: stateoff is DROPPED from the screen (the owner's rule) |
POSITIVE CONTROL (CLAUDE.md check 7): the method reproduced the committed D354 structure (noplan vs rung 3 differs only by planner state_action rows, first at t=780.6; stateoff equals noplan) but NOT its exact row counts (noplan 11,585 rows against 11,522 committed; state_action rows 2,954 against 1,955; p0b vs cand-tl at n16 7,222 differing against 13,971 committed); the script that produced the committed counts is not in the repo and the cause was not found (not code drift, not the cutoff patch, not the dashcam/upload/reask knobs, not the seed). The dry method is therefore sound for 'does a switch move a decision' and its magnitudes must not be quoted against the committed D354 numbers.

## Step 3: one traced unit (from the committed cand-tl n32 seed-4 `_qp` cell, all values read from its logs)
Request opp0004681, recall device robo008, submitted t = 225.71 s: prompt 14,431 tokens in the admission record (14,494 in the engine request row), the arm's residency belief P = 13,136 cached tokens (0.910), so uncached_u = 1,295; tokens queued ahead 380; the isolated estimate 3.207 s exceeds the slack 2.974 s, so the isolated decision is DEFER; the load-aware estimate (B) is 0.362 s, so B changes the decision to CLOUD; the request was sent at t_submit 225.752 s and the first token came at 226.268 s (0.52 s), before the deadline (228.684 s); the engine's cached_tokens was 13,136, equal to the belief. The session robo008|s000 also has 13 booking rows (0b), for example a recall at t=25.81 with est_tokens 5,521 of which 4,529 uncached were booked against the accelerator budget. Binding constraint on this request: neither KV nor the accelerator budget bound it; B's load-aware estimate decided. This is one request, not a table; the per-cell counters (la_arrival_evals 993, changed 161) are in la_decisions.jsonl.gz.

## Step 4: negative controls
The ladder arms are the controls: planner off = noplan; B off = loo-noadm; planner and tl off = loo-noplantl; qp off = cand-tl `_loo-nq`; P and 0b off = fair-final; the A/A repeat of full COVEX gives the noise per condition. A separate pre-run negative control cannot run before the GPUs are free (the approved teaser queue ends about 23:15); the first screen cells (condition 1) serve as the first reading, and the report states which steps 'separate' (difference above 3 times that condition's A/A difference AND the component fired) and classifies every other step per Rule 2.

## Step 5: alternative explanations
(1) The p0b to cand-tl step is B, tl and qp together; with tl nearly unexercised at full memory, a difference there is most likely B (loo-noadm vs cand-tl isolates it at n32) or qp (cand vs cand-tl isolates it), not tl. (2) The fair-final to p0b step is 0b only (P has no read site), so a difference there cannot be assigned to the residency belief. (3) A difference between a new cell and a reused cell could come from the tree change (c6fdb884 vs 0acf14d44fc3) rather than from the arm. (4) The floor arm differs from noplan by several components at once and is reported as the floor, not a component.
