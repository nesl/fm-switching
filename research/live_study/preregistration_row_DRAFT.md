# StudyREAL-NET: pre-registration DRAFT (not committed; the E-id is a placeholder)

Nothing here has been run on hardware. E-id is `E??`: no id has been issued, none is invented here, and no D-number is minted. Per CLAUDE.md "Before any task", the row must be given an E-id by the user before any cell runs. Part A is the row for `research/EXPERIMENTS.md` (its 13-column format: E-id, purpose, claim, script, inputs, outputs, hosts, n / sweep, verdict, status, consistency_check, mechanism_verification, and the trailing column, written `-` here because the registry uses an em dash there). Part B is the pre-registration body it points to (to be saved as `research/prereg_realnet_<date>.md`, the way `prereg_d300_pilot_2026-11-28.md` sits beside its row).

Plain statement of what a cell may claim (DECISIONS.md section 7, restated): device answers are REPLAYED from the StudyORIN1 profiled set; network, timing, uplink queueing, deadline misses and the fallback are real. Nothing here claims device-side inference. A real-fleet cell is a NEW measurement class (D209 parity) and is not comparable to a committed emulated cell except through the Gate 7 twin.

---

## Part A. The registry row

| E?? (StudyREAL-NET) | orchestration | **PRE-REGISTERED, awaiting an E-id and the user's go.** Real-network live study, replayed device answers. Gate 7: the same COVEX arm and the same D356 recipe cell (`covex-v6-fair-final`, seed 4, n16, `_L3_epg_rq30_d356`, 1x memory, 1,200 s, trace digest 96c1a0b486381709) run twice through the network front end, once with 16 emulated clients (the twin) and once with 4 real Jetson Orins plus 12 emulated clients, both UNSHAPED; PASS iff real minus twin is inside the same-config spread (robot correct-by-deadline within +/-4 of 132; assistive on-time and pooled correct-by-deadline inside the A/A band, values in Part B section 8). Then, only on a Gate 7 PASS, the main cell: the same 4 real + 12 emulated with the 5G profile (13.6 Mbit/s, 44 ms) applied by `tc` on the Orins. Reports correct-by-deadline per type, on-time, fallback rate, uplink queue wait and arrival lateness against the twin. The live coordinator is the committed one, unmodified (coordinator.py, bridge.py, fleet/links.py and every arms_*.py byte-identical to main, enforced by a blob-hash test). No Mininet-WiFi, no Wi-Fi 6 cell. | `experiments/realnet/net_fleet_server.py --coordinator real` (`real_cell.py`), `device_agent.py`, `emulated_fleet_client.py`, `slice_trace.py`, `cell_config.py` (declaration-time D356 checks); scorer `experiments/analysis/figdata/figdata.py::cell_core` and `scorer/score.py` unchanged | recipe trace `seed4_n16_1200s_A_r40-40-20_lh_req_ss2_L3_epg_perframe_rq30` (digest 96c1a0b4..., regenerated on the H100 from the JPEG manifest), StudyORIN1 device answers, the committed calibration `results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json`, committed same-config cells for the band (`covex-v6-fair-final-cand-tl_..._qp`, `_actionfix`, `_actionfix_off`, `covex-v6-fair-final_..._rq30` and `_rep2`, `d346_aacheck`) | `results/orchestration/realnet/<cell>_d356/` (a new directory; same file set as a committed cell plus `arrivals.jsonl`, `server_meta.json`, a `realnet` block in `harness.json` and `run_meta.json`) | h100nvl second GPU (or the 2 h slot on GPU 2), 4 Jetson Orins, flash (12 emulated clients) | 3 cells x 1,200 s (twin, real unshaped, real 5G), seed 4, n16, one run each; no seed repeats | PENDING | pre-registered, not started | pending | pending (Part B: Steps 0 to 5; Step 2 quantity table filled from the dry proof, the live columns to be filled from the smoke cell BEFORE the twin runs) | - |

---

## Part B. Pre-registration body

### 1. Cells and order

| # | cell | what | GPU | gate |
|---|---|---|---|---|
| 1 | smoke | real coordinator, 16 emulated clients on loopback, truncated run (the dry proof's configuration, with the live backend) | minutes | all of sections 3 to 5 pass first |
| 2 | Gate 7 twin | 16 emulated clients through the network front end, unshaped, 1,200 s | 1,200 s | none |
| 3 | Gate 7 real | 4 real Orins + 12 emulated, unshaped, same slices and config, 1,200 s | 1,200 s | cell 2 clean (run_valid, digests_equal) |
| 4 | MAIN | 4 real + 12 emulated, 5G via `tc` on the Orins (13.6 Mbit/s, 44 ms), 1,200 s | 1,200 s | Gate 7 PASS, and the RTT check in Step 0 item 7 |

Do not run cell 4 if Gate 7 fails. Cell 4 is a descriptive measurement of a new class; it carries no pass/fail claim about policy superiority.

### 2. Step 0: what would make a cell uninterpretable (checked BEFORE each run)

| # | invalidator | check | status |
|---|---|---|---|
| 1 | the comparator trace differs from the recipe | the regenerated recipe trace's `fairness_digest_A` equals 96c1a0b486381709e2fc63e9b0f33f9e1ba1d887d6cedf21d89d407621177849 (the committed comparator); `cell_config.py` refuses otherwise. Dry proof: the 240 s truncation was regenerated on flash from the same generator and its own digest recomputed (a354bc6d...). | to repeat on the H100 |
| 2 | D356 settings absent or restored to a default | `real_cell.check_d356`: FM_SS_FORMAT=B, FAIR_TABLE=v2, LIVE2_SS_TEXT_LOG=1, LIVE2_BELIEF_MEMO not 0, LIVE2_DECISION_BUF unset or >= 65,536, FM_HELDOUT unset, seed 4, n16, run dir containing `_L3_epg_rq30` and ending `_d356`; recorded in `harness.json`. Refusal is unit-tested for 13 violations plus a positive control. A second, declaration-time layer (`cell_config.check_d356`, run at cell load) refuses a live cell config whose `env` block, seed 4, 16 distinct devices, recipe `L3_epg_rq30`, tag `_L3_epg_rq30_d356`, or `_d356` comparator (no `_qp`) is not D356, unless it is a declared stub-coordinator transport test; its env rule is stricter on the two fix variables (LIVE2_BELIEF_MEMO unset or 1, LIVE2_DECISION_BUF unset), so a cell that sets a DECISION_BUF at or above 65,536 passes `real_cell` but is refused by `cell_config`. The pinned-blob invariant covers 35 files and is pinned to origin/main 2164bdfa. | passes in tests |
| 3 | a switch does not reach the object | Step 2b below: `ss_format_arrived` true and `n_ss_b_bodies` > 0 in run_meta; harness.json env equals the process env | per cell |
| 4 | decision log truncated by a hard kill | close path only: `br.close()` through `RemoteCoordinator`; SIGINT/SIGTERM set `stop_requested`; never SIGKILL. `LIVE2_DECISION_BUF` default buffers 1 MiB of rows; the check is decision.jsonl row count == `n_decisions` in coordinator_result.json | per cell |
| 5 | the twin and the real cell straddle a change | both cells in one session, same commit (`head_commit` in harness.json equal), same GPU slot, same server restart policy, same core set | per pair |
| 6 | the receive path or the server loop silently drops or delays traffic | two defects of exactly this kind were found by the first dry run and are fixed and tested: (a) a 10 s connect timeout left on the device socket made every device deaf after 10 s idle (the fleet received 325 of 1,884 replies sent; 14 of 16 devices received none); (b) `select()` fired on the socket while a second message sat in the Wire buffer, so a recall question was stamped 2.000 s late (exactly its deadline). Cell gate: `answers_without_device_ack` == 0 and the server's arrival stamp minus the device's own `t_done` stamp (uplink log) is below 50 ms for >= 99.9 percent of messages on the unshaped cells | per cell |
| 7 | the 5G profile is not what it claims | `netem` delays egress only, and `mnwifi_profiles.tc_commands` halves the added delay because the reply "traverses the peer's own qdisc". If the H100 side has no qdisc, the effective RTT is floor + half the added delay, not 44 ms. Before cell 4: `ping -c 200` from each Orin to the server under `tc`, require RTT p50 within 5 percent of 44 ms and measured uplink within 5 percent of 13.6 Mbit/s (iperf3), else apply the other half on the server's egress for those flows or stop | BEFORE cell 4 |
| 8 | the comparator number moves | the Gate 7 band is borrowed from pre-fix same-config repeats (section 8); no committed D356-configuration repeat pair exists. Option for the user: run the twin twice (one more 1,200 s) to obtain a D356 same-config A/A on the network path | open, user decision |
| 9 | a regime the study cannot reach at this size | seed 4 is near a metastable boundary (effect_table_2026-11-29.md caption: prefill-capacity cliff in minute 1 to 2); a real cell can tip over where the twin did not. The cell reports `cached_fraction` and `uncached tokens/min` at minute 3 for both, so a tip is visible and is classified, not averaged | per pair |

### 3. Step 1: the causal chain

FORMULATION.md section Setting and Constraint 3 (Reachability) say transfers happen only along edges at B(t) and RTT, and the Objective (section Objective) is the fraction of requests meeting both the latency SLO and the quality SLO. In every committed cell B and RTT are the D75 constants (13.6 Mbit/s, 44 ms) applied arithmetically by `fleet/links.py`, and the device is a Python object. The chain this study tests: if the uplink is a real transport (real bytes, a real FIFO uplink queue on a real board, a real clock), then each frame and each question reaches the coordinator at a measured `t_arrive` instead of a computed one (links.py serialisation + RTT/2); the coordinator and arm read `t_arrive` as the request's arrival (cstate.py:485, :800) and the device's link as its belief (cstate.py:781 to 782, from the registered link); releases, request submission and the cloud answer's `t_done` move with it; the answer reaches the device at a measured instant, and the device's own deadline test (device_agent.py:449) decides cloud-or-fallback; the replayed profiled device answer replaces a late cloud answer (D165 B); the scorer reads `t_delivered` against the deadline (score.py:760 to 762) and the headline is correct-by-deadline per type. The claim at Gate 7 is conservative: with no shaping and a quiet lab fabric (about 1 ms), the real cell reproduces the twin within same-config noise, so the new transport adds no policy-visible artefact. The claim at the main cell is descriptive: under the committed 5G profile on real devices the headline moves by an amount reported with its band, never by a verdict on policy superiority. Link to C5 (CLAIMS.md: joint policy under a quality SLO) is "does not speak to the policy ordering"; it bears on the validity of the emulator's transport model (D75, D209).

### 4. Step 2: the quantity table (dry-proof values; live columns to be filled at the smoke cell)

Dry proof: truncated 240 s recipe trace, arm `covex-v6-fair-final`, dry backend (no engine), 16 emulated clients on flash loopback, unshaped. Emulated = the in-process `FleetEmulator` run of the same arm and trace through `run_live2_real`.

| causal link | implementing quantity | value / range, emulated vs network (dry) | varies as expected? | read site (file:line) |
|---|---|---|---|---|
| frame reaches the coordinator at a measured time | `t_frame_arrive - t_opportunity`, monitor frames | p50 0.0596 s / 0.0041 s, p99 0.1348 s / 0.0084 s (n 2,223) | yes: emulated charges 66 KB at 13.6 Mbit/s + RTT/2, loopback does not; must rise under `tc` in cell 4 | arrival stamped `net_fleet_server.py:374`, passed as `t_arrive` at :396, :409, :418; read `cstate.py:485`, `cstate.py:800` |
| uplink queue wait is real | `uplink_queue_s` (device stamps `_t_start - _t_offer`) | p99 0.0145 s / 0.0005 s, max 0.0145 / 0.002 | yes, near zero on loopback by design; must be non-zero in cell 4 (13.6 Mbit/s vs a 0.5 s dashcam cadence) | written `real_cell.py:194, :201`; read by `figdata/f3_latency_stamps.py:358` and run_meta `uplink` |
| device link belief | `uplink_mbps`, `rtt_ms` on `device_register` | 13.6 / 44.0 for all 16 (the cell config's resolved shaping when `--cell` is given) | CONSTANT by design in cells 2 to 4 (the config declares the profile); not a causal link under test | set `net_fleet_server.py:_link_for`; read `cstate.py:781-782` |
| cloud answer delivery time | `t_delivered - t_cloud_done` (device receive stamp) | p50 0.0222 s / 0.0042 s, p99 0.0222 / 0.0137 | yes: emulated is the constant D75 22.18 ms, real is measured and jittered; clock note: early by about the one-way delay of `run_start` | written `real_cell.py:293` from `device_done.recv`; read `score.py:761` |
| deadline decides cloud vs device | `within_L`, `used_cloud` | within_L 1,877 / 1,875 of 1,892 served; 40 of 2,319 opportunities flip | varies (timing-induced) | `device_agent.py:449`; `score.py:760` |
| fallback replaces a late answer | device log `source`, `deadline_met` | unshaped: ~all cloud; cell 4 must show a non-zero device fraction on the 4 real devices | live only | `device_agent.py:449-460` |
| coordinator decisions respond to timing | decision log | 2,236 vs 2,239 decisions; 98.5 percent of decisions identical as a multiset; 98.0 percent per-opportunity kind agreement; first real difference is `release_infeasible` vs `release_monitor` on a frame whose emulated arrival is 60 ms later | yes (timing-induced) | `coordinator.py` release rules (unchanged); `decision.jsonl` |
| representation / tier action (D356 per-action fix) | `decision.jsonl` rows == `n_decisions` | rows 2,239 == n_decisions (check in dry proof README) | n/a | `schema.py:612-613` |

No link is ABSENT or CONSTANT except the declared link belief. The live columns (engine, KV pressure, request count 12,000 plus) cannot be filled without the GPU; they are the smoke cell's job and are a stopping condition if any is zero.

### 5. Step 2b: does the switch reach a decision

Two comparisons, both on one cell before the sweep, decision logs diffed:

1. Real coordinator vs the committed path: dry proof, same arm, same truncated trace: 2,236 vs 2,239 decisions, 710 index-misaligned (tie order within an epoch) and 34 decisions differing as a multiset; first per-opportunity difference `opp0000189` (`release_infeasible` emulated, `release_monitor` network), caused by arrival timing (emulated arrival 60 ms after capture). Not identical, so the transport switch does reach a decision; and not wildly different, so the arm itself is intact.
2. Twin vs real (cell 3 vs cell 2): the same diff is computed with `dry_proof/compare_dry.py`; an identical decision log would be an ABSENT LINK (the real devices changed nothing), not a pass; a log that differs only by arrival-timing-induced reorderings is the expected outcome.

Each switch must arrive with its declared type and value: `harness.json` env block equals `os.environ`; run_meta `ss_format_arrived` true; `n_ss_b_bodies` > 0; `split_processes` true; `heldout` None.

### 6. Step 3: one traced unit (dry proof; opportunity `opp0000008`, a recall question, asst001, deadline 2.0 s)

| quantity | emulated | network |
|---|---|---|
| t_opportunity | 9.285107 | 9.285107 |
| device offers question to uplink | n/a | 9.286645 (device clock; 1.5 ms sleep overshoot) |
| uplink queue wait | 0.014453 s | 0.000222 s |
| reaches coordinator | about 9.31 (computed) | 9.287561 (server stamp) |
| decision (d14, release_recall, D2) | t 9.41 | t 9.30 |
| request r11 submitted | 9.41 | 9.30 |
| cloud first token, t_cloud_done | 9.706889 | 9.596889 |
| t_delivered | 9.729065 (+22.18 ms) | 9.620046 (+23.2 ms) |
| within deadline | true | true |
| budget that bound | neither (dry) | neither (dry) |

(The decision epoch is the 0.1 s period; the earlier arrival moved the release to the previous epoch, and the dry backend's service time is the same 0.297 s in both.) The live trace of one epoch (KV bytes, accelerator ms, which budget bound) is part of the smoke cell and must be pasted into the report before cell 2.

### 7. Step 4: negative controls

1. Transport control (the Gate 7 twin IS this control): the same arm, trace and config through the same network front end with no real device. If real and twin differ beyond the band, the difference is attributable to the real devices or links, not to the new code; if the twin itself differs from a committed in-process cell beyond the band (optional comparator: a fresh in-process D356 `covex-v6-fair-final` seed 4 cell), the new front end is the cause and Gate 7 is not interpretable.
2. Mechanism control (cell 4): the shaping must bite. Positive control: with `tc` on one Orin, that device's measured `uplink_queue_s` p99 and `t_arrive - t_capture` must exceed the unshaped cell's by the arithmetic of 13.6 Mbit/s (a 66,595 B frame serialises in 39.2 ms, offered every 0.5 s on a dashcam, so queue wait stays near zero at the mean and rises on history bursts), and the 3 unshaped emulated robots must not move. If the shaped device's stamps equal the unshaped ones, shaping was not applied: stop, ABSENT LINK.
3. Disable-the-mechanism control for the headline: replacing every device answer by the cloud-first-token path changes nothing about arrival; the relevant control is `deadline_s` set to infinity for the scoring only (re-score offline, no new run): correct-by-deadline must then equal the correct-if-delivered count in all three cells, showing the headline difference is a deadline effect and not an accuracy effect.

### 8. Step 5 and the pass rule

Alternative explanations for a Gate 7 difference (or a null): (a) host load and core contention on the H100 or flash instead of the network (distinguish: `host_load.jsonl.gz`, lateness_detail p99, and the twin's own lateness; both cells must show tick lateness p99 under 50 ms); (b) the Orin boards' clock and scheduler jitter (11.6x the flash path's jitter, per `emulated_fleet_client.py` doc) rather than the link; (c) metastable-regime tipping at seed 4 (item 9 above): a real-vs-twin gap there is run-to-run noise at the cliff, which the same-config spread already includes only partly; (d) the clock-offset bias in `t_delivered` (up to the one-way delay of `run_start`, about 0.5 ms unshaped, about 22 ms shaped). Distinguishing data: per-quantity table in section 4 recomputed per type, and the per-device real vs emulated rows inside the same cell (4 real and 12 emulated share one server, one clock, one trace).

**Gate 7 PASS rule (fixed before cell 3).** Real minus twin, one cell each:

| metric | rule | band value | source |
|---|---|---|---|
| robot correct-by-deadline (of 132) | within +/-4 | observed same-config range 81 to 87 (cand-tl: 84 committed, 85 A/A `_aacheck`, 84, 85, 81 fix-on, 87 fix-off); covex pair 83 and 85 (delta 2 = the fixcheck BAND cbd 0.01515 x 1.1) | `research/effect_table_2026-11-29.md` caption; `research/format_b_reference_cand_tl_s4.md`; `experiments/analysis/fixcheck/fixcheck_compare.py:12-13` (BAND, derived from the covex n16 s4 and `_rep2` pair); cells scored by `figdata.cell_core` |
| assistive (SS) on-time | within the A/A band | fixcheck BAND `ontime` = 0.008 (x 1.10 SLACK = 0.0088); observed: covex pair 0.9832 and 0.9832 (delta 0.0000), cand-tl committed 0.9888 vs A/A 0.9804 (0.0084), fix-on 0.9384 vs fix-off 0.9496 (0.0112) | same; `cell.json` `score.score.sweep[0].ss_pool_fraction` |
| pooled correct-by-deadline (robot + SS, of 489) | within the A/A band | covex pair 296 and 298 (delta 2, 0.41 pp); cand-tl 295 to 300 (range 5, 1.02 pp) | `figdata.cell_core` `pooled_correct`/`pooled_n` |

"Pooled gain" is read as the pooled correct-by-deadline fraction, robot plus SS (the `pooled_correct` of `cell_core`); no row in the repo names a "pooled gain" band, so this is a definition the user must confirm. The bands are PRE-FIX same-config repeats (letter-format SS, no per-action fix) except the single fix-on and fix-off cells; a D356-configuration repeat pair does not exist on main (item 8). PASS requires all three, plus `run_valid` and `digests_equal` true in both cells, plus `answers_without_device_ack` == 0 and tick lateness p99 < 50 ms. A pass is "within noise of the twin at this n", not an equivalence proof: n = 1 per cell, so the test cannot detect a difference smaller than the band.

**Null classification (Rule 2).** A Gate 7 pass with identical decision logs is ABSENT LINK. A pass with logs differing by timing is a real negative for "the transport adds an artefact", subject to Step 4 item 2 having shown the shaping bites in cell 4. A fail is classified as real device effect, harness artefact (item 6 gates), or metastable tipping (item 9) before any word is written about policy.

### 9. Consistency check plan (CLAUDE.md six checks plus the control audit)

1. Prior values: committed cand-tl and covex cells above (cbd, SS on-time, pooled), `lateness_detail`, request count (about 12,176 for mooncake d356; about 12,415 for cand-tl committed), and the dry proof's own emulated cell.
2. Physical plausibility: arrival rate vs measured link; implied uplink rate from `uplink_*.jsonl` (bytes / (t_done - t_start)) must be at or below the shaped rate (13.6 Mbit/s) and not faster than the wired floor in `DECISIONS.md` 2.1; delivered minus done must exceed the measured floor RTT/2.
3. Distribution: report min, p50, p99, max per device for arrival lateness and queue wait; flag any constant.
4. Definitions: win-10, sum-200, turn, session unchanged (the coordinator is byte-identical); "on time" = `within_L` with L from the trace (robot 3.0 s, assistive 2.0 s, dashcam 1.0 s).
5. Claim linkage: C5 (does not speak to ordering), FORMULATION Constraint 3 and Objective; D75/D209 transport model.
6. Proxy validity: `t_delivered` is a device-clock stamp (proxy for delivery at the application); `uplink_queue_s` is the sender's pre-transmit wait, not NIC queueing; bytes on the wire are synthetic-size only in the dry proof, real JPEG bytes in cells 2 to 4.
7. Control validation: the twin is the control; its own numbers are cross-checked against the committed same-config cells (section 8 bands) before the real cell is read; a positive control (a committed cell passes the band check against its own repeat) is part of the report.
