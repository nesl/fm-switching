# StudyREAL-NET live study code build: report (flash, 2026-11-29)

No GPU, no H100, no device contact, no push, nothing added or committed in /home/pragya/Desktop/FM-switching. All work in the scratch repo `$P/repo` (P = /tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/live_prep). Nothing deleted. No em dashes.

## 1. The branch

- `live-experiment-d356` = 940429bf (origin/live-experiment, the Mac agent's rebase onto main) + two commits. The earlier branch is kept as `live-experiment-d356-old-cd9deb84`.
- e4384ad0 `slice_trace.py::frame_refs_of` (use `episode_frames` only when list/tuple) and `smoke_loopback.py`. 940429bf does NOT have the slicer fix (the recipe trace crashes it with TypeError). Newer origin/live-experiment ac5280ea (not the base you named; 2 commits ahead, 134 checks) fixes the same line differently (ignores `episode_frames`; refs are in `frame_refs`) and adds D356 declaration checks to `cell_config.py`; expect a trivial conflict in `slice_trace.py` and `tests/test_realnet.py` if the two are merged. Equivalent for EP-G traces.
- d6ca7ff3 real-coordinator mode and fixes (below).
- `git diff --stat 940429bf`: 8 files, +799 -8, all under experiments/realnet/ (device_agent.py, net_fleet_server.py, real_cell.py new, slice_trace.py, smoke_loopback.py new, tests/pinned_blobs.json new, tests/test_realnet.py, wire.py). Patch: `$P/diff_vs_940429bf.patch` (978 lines). Files outside experiments/realnet: 0. Under experiments/orchestration: 0.
- Tests: `tests/test_realnet.py` 126/126 on the un-suffixed seed4 n16 trace (`$P/test_final_trace1.log`) and 126/126 on the regenerated recipe trace `_L3_epg_perframe_rq30` (`$P/test_final_trace2.log`). 101 pre-existing + 25 new. Negative controls run: removing the `settimeout(None)` fix fails the device-timeout check (TimeoutError); disabling the buffer drain fails the burst check (four of five stamps 0.6 s late).
- Invariant: new test `test_real_cell` compares the git blob sha1 of coordinator.py, bridge.py, fleet/links.py, all 29 arms_*.py and arms.py (33 files) against `tests/pinned_blobs.json` (pinned from main dc7dbdb7, equal to HEAD). A one-byte change is shown detected (positive control).
- Push (NOT RUN; the scratch repo has no remote). From a main checkout: `git fetch $P/repo live-experiment-d356 && git push origin FETCH_HEAD:refs/heads/live-experiment-d356`. Alternative: `$P/live_experiment_d356_v2.bundle` (16.9 KB, prerequisite 940429bf; `git fetch <bundle> live-experiment-d356`). Tip sha d6ca7ff3689c094ca19a9127a1e5d3022742fa7c.

## 2. Real-coordinator mode

`python3 experiments/realnet/net_fleet_server.py --coordinator real --expect-devices 16 --port P <run_live2_real flags> --out <cell>_d356` (implementation `experiments/realnet/real_cell.py`).

- Construction is not re-implemented. `real_cell.main` calls `run_live2_real.run(a)` itself, so make_arm, header.json, cfg, `procsplit.SplitRun` child/parent, the budget/outage/ss-format wiring, request-log reconcile, ss_text rejoin, scorer and cell.json are the committed paths. The single substitution is the module function `run_live2_real._emulator`, which returns `NetEmulator` (`.lateness`, `.run(rdir)`). `NetEmulator.run` drives `NetFleetServer` with the PARENT-side object `br` (RemoteCoordinator), then writes outcomes.jsonl and run_meta.json in FleetEmulator's schema (uses `emulator.Outcome`, `ss_text_join`, `_resolve_opportunity`, `TR.fairness_digest` as is).
- Close path: `br.close()` via the server's `_finish` and `sr.__exit__`; SIGINT/SIGTERM set `stop_requested`; no SIGKILL. Tested: SIGINT at 70 s gave `result_status=received`, decision.jsonl rows 553 == n_decisions 553, cell.json written with `err` set and digests_equal False (an interrupted cell is flagged, not silently valid). Device acks are lost on an interrupt, so n_served is 0 there.
- D356 enforcement (`check_d356`, runs before anything starts; `--check-only` exits after it): FM_SS_FORMAT=B, FAIR_TABLE=v2, LIVE2_SS_TEXT_LOG=1, LIVE2_BELIEF_MEMO not 0, LIVE2_DECISION_BUF unset or >= 65,536, FM_HELDOUT unset, seed 4, n16, run dir containing `_L3_epg_rq30` and ending `_d356`. 13 refusals and 2 acceptances are unit-tested; recorded in `harness.json` (same keys as the committed one plus a `realnet` block; trees are `git rev-parse HEAD:<path>` for orchestration, live2, baselines, analysis/fixcheck).
- Files written, vs the committed `mooncake_..._d356` cell (`dry_proof/keydiff.txt`): all present except `host_counters_d211.log`, `metrics_snapshots.log`, `mm_gate.json`, `mm_uuid_check.json` (the driver's, GPU-side); extras `arrivals.jsonl`, `server_meta.json`. Top-level keys of cell.json, header.json, coordinator_result.json identical to the emulated dry cell; run_meta.json identical plus `realnet` and `uplink_note`. cell.json differs from the committed live cell only by `proof_load_d209` (a later step); coordinator_result by `backend` (no engine in a dry cell). decision/request jsonl are not gzipped (the driver does that).
- Ordering: the registration barrier runs BEFORE the coordinator child starts (`NetFleetServer.barrier()`), because the child self-ticks on its own clock and would otherwise be ahead of t=0 by the barrier wait.
- Changed in shared files: `net_fleet_server.py` hooks (`on_arrival`, `on_reply`, `on_done`), `barrier()`, `stop_requested`, buffered-message drain, `--coordinator real`; `device_agent.py` stamps `_t_offer/_t_start` on each outgoing message and sends `recv` {opportunity: receive time} in `device_done`; `wire.py` `buffered_ready()`.

### Two real defects the dry run found (both in code the Mac agent's 101 tests passed)
1. `W.connect` leaves a 10 s timeout on the device socket; the receive loop swallowed the resulting `socket.timeout` (an OSError). the fleet received 325 of the 1,884 replies sent and 14 of 16 devices received none (the cloud answer to a dashcam device first comes more than 10 s after registering). The barrier wait would also have crashed any device waiting more than 10 s for `run_start`. Fixed (`settimeout(None)`, OSError now recorded in `agent.err`), tested with a 0.3 s connect timeout and a 0.9 s barrier. Evidence: `dry_proof/compare_run1_deaf_clients.json`.
2. The server read one message per `select()` event but `Wire` buffers: a recall question sent 2 ms after a history batch was stamped 2.000 s late (exactly its deadline), so the coordinator got it after the deadline. Fixed by draining `buffered_ready()`; tested. Evidence: `dry_proof/compare_run2_burst_bug.json` (release_recall 35 vs 93).

### What is unverified
Live backend (`--server`, `--start-server`, frames), the 1,200 s duration (dry proof is 240 s), real Orins and real JPEG bytes (dry uses synthetic payloads of the trace's frame sizes; frames_root on the Orins is untested), `--cell` shaping into `_link_for` (code path exercised only by pre-existing unit tests), upload mode B (refused), `tc` actually delivering RTT 44 ms (Step 0 item 7 of the pre-registration: netem delays egress only), the `device_done` recv map size at 1,200 s (about 1,000 entries per device, expected under 100 KB, MAX_LINE is 1 MB), and idle Orin connections surviving a long engine start before `run_start`.
Known bias: `t_delivered` and `uplink_queue_s` are device-clock values, early by about the one-way delay of `run_start` (about 0.5 ms unshaped, about 22 ms with the 5G profile). Recorded in run_meta.realnet.clock_note.

## 3. Dry proof (`dry_proof/README.md`)

Arm `covex-v6-fair-final`, seed 4, n16, `_L3_epg_rq30_d356`, dry backend, REAL TIME, run_s SHORTENED to 240 s (+20 s drain; the trace truncated to t <= 240 s, digest recomputed a354bc6d...). 16 emulated clients on flash loopback vs the unmodified `run_live2_real` in-process emulator on the same trace.

| | emulated (in-process) | network (real coordinator) |
|---|---|---|
| decisions (decision.jsonl rows = n_decisions) | 2,236 | 2,239 |
| decisions identical as a multiset | 2,202 of 2,236 (98.5 percent) | |
| per-opportunity decision-kind agreement | 98.0 percent over 2,240 opportunities | |
| index-aligned rows that differ | 710 of 2,236 (tie order inside one 0.1 s epoch) | |
| requests | 1,922 | 1,922 |
| fairness digest | a354bc6d...0a4a = trace digest | identical |
| digests_equal / run_valid / n_errors | true / true / 0 | true / true / 0 |
| served / within_L / events to coordinator | 1,892 / 1,877 / 3,396 | 1,892 / 1,875 / 3,396 |
| within_L flips | 40 of 2,319 | |
| tick lateness p99 | 0.30 ms | 0.31 ms |

First differences: positions 67 to 71 are order swaps at the same instant (recall opp0000062 vs monitor opp0000064 at t=21.01); first real difference per opportunity `opp0000189`: `release_infeasible` (emulated) vs `release_monitor` (network). Cause is timing: the emulator charges 59.6 ms from capture to arrival (66 KB at 13.6 Mbit/s plus RTT/2, p50 0.0596 s), loopback charges 4.5 ms (p50 0.0041 s); the answer is delivered 22.2 ms after `t_cloud_done` in the emulator (constant D75) and 4.2 ms on loopback (p99 13.7 ms). All differences seen are of this kind. `figdata.cell_core` read both cells unchanged and returned identical values (robot 14 of 27, SS 39 of 69, pooled 53 of 96: placeholder cloud answers, so these only show the file reading works, not accuracy).

## 4. Gate 7 bands (sources)

From committed cells on main (scored with `figdata.cell_core`, A/A from `research/diag_coordrx_2026-11-28/d346_aacheck/`):

| config | robot cbd of 132 | SS (assistive) on-time | pooled correct of 489 |
|---|---|---|---|
| cand-tl s4 n16 `_qp` committed (letter, pre-fix) | 84 | 0.9888 | 298 |
| `_qp_actionfix` (fix ON, format B = D356) | 81 | 0.9384 | 295 |
| `_qp_actionfix_off` | 87 | 0.9496 | 300 |
| `d346_aacheck` (A/A, unfixed worktree) | 85 | 0.9804 | not scorable (no outcomes committed) |
| earlier same-config, documented only | 84, 85 | | |
| covex-v6-fair-final s4 n16 `_L3_epg_rq30` | 83 | 0.9832 | 296 |
| covex-v6-fair-final `_rep2` (the A/A pair `fixcheck_compare.py` calibrates on) | 85 | 0.9832 | 298 |

Band values: robot cbd +/-4 (yours; same-config range 81 to 87, covex pair delta 2 = fixcheck BAND cbd 0.01515 x 1.10); SS on-time BAND `ontime` 0.008 (x 1.10 = 0.0088; observed deltas 0.0000 covex pair, 0.0084 cand-tl committed vs A/A, 0.0112 fix-on vs fix-off); pooled: covex pair delta 2 (0.41 pp), cand-tl range 5 (1.02 pp). Sources: `experiments/analysis/fixcheck/fixcheck_compare.py:12-13`, `research/effect_table_2026-11-29.md` (caption), `research/format_b_reference_cand_tl_s4.md`, `research/study_d346_cellA_analysis.md`. Two caveats: no committed D356-configuration (fix ON, format B) repeat pair exists, so the bands are borrowed from pre-fix repeats; and "pooled gain" is not a named quantity in the repo, I read it as pooled correct-by-deadline (robot + SS), please confirm.

## 5. Pre-registration and plan

- `preregistration_row.md`: the registry row (E-id left as `E??`, no id or D-number minted) and the Steps 0 to 5 body (Step 2 table filled with the dry-proof values, Step 3 traced unit `opp0000008`, controls, alternatives, pass rule, consistency plan).
- Run order unchanged (smoke on the real coordinator, Gate 7 twin vs real UNSHAPED, main cell with 5G via `tc` on the Orins; no Mininet-WiFi, no Wi-Fi 6). Statement of what is replayed (device answers, StudyORIN1) vs real (network, timing, fallback) is in the row and `run_plan.md`.
- Cores (appended to `run_plan.md`): live server on a second GPU = core set B entirely (17-19,21-31,81-83,85-95, FM_QUEUE=B); the 6-thread set (8,72,16,80,20,84) only for the fallback slot on GPU 2; `lscpu -e` and `taskset -cp` confirmation commands written, none run on the H100.

## 6. Blockers and decisions for you

1. Choose the base: 940429bf (as asked) or ac5280ea (the slicer fix, 134 checks, D356 cell-config checks). My branch applies cleanly on 940429bf only.
2. E-id and a D-number for the row; confirm the "pooled gain" definition and the borrowed band (or approve a second twin run, 1,200 s, to get a D356 same-config A/A on the network path).
3. Step 0 item 7: RTT under `tc` on the Orins only (netem halves the added delay on the assumption that the peer shapes the reply). Measure before cell 4.
4. The recipe trace is regenerated on flash by `gen_trace.py` with digest 96c1a0b4 (equals the committed comparator), so only the JPEG bytes are missing here; real frame bytes need `frames_root` on every Orin.
5. Live smoke cell on the real engine is the first thing that can fail in a way flash cannot see; it should be run, and its Step 2 live columns filled, before Gate 7.
