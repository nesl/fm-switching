# Pre-registration: StudyREAL-NET live study (user ruling 2026-11-30 07:10), written 2026-11-30 before any live cell runs

Row: `StudyREAL-NET` in `research/EXPERIMENTS.md` (this repo names rows `Study<NAME>`; no E-number and no D-number is minted here). This file must be committed, together with the row, BEFORE the smoke cell. Nothing here has been run on hardware.

What a cell may claim: device answers are REPLAYED from the profiled StudyORIN1 set; network, timing, uplink queueing, deadline misses and the fallback are real. Nothing claims device-side inference. A live cell is a new measurement class (D209 parity). Live and emulated numbers are NEVER pooled; a live number is compared with an emulated one only through the Gate 7 twin, one pair at a time.

## 0. The question

Does a real network front end with 4 real Jetson Orins (plus 12 emulated devices) reproduce the in-process emulator within same-config noise when unshaped (Gate 7), and, if so, how do the headline metrics move under the committed 5G profile (13.6 Mbit/s, 44 ms RTT) applied by `tc` on the Orins? The main cell is descriptive; it carries no claim about policy ordering.

## 1. Ruling and what is fixed

- Authorization: user ruling Mon 2026-11-30 07:10. The live study starts when both queues have finished seed 4/5 work (about 16:45 today) on ONE GPU: GPU 2 (queue A) goes to the live study; GPU 3 (queue B) starts seed 7 alone. When the live study ends, GPU 2 rejoins seed 7 through the claim dir.
- Arms (two): `covex-v6-fair-final-cand-tl` with tag `_qp`, and `mooncake-v3`.
- Fixed: seed 4, n16, recipe `_L3_epg_rq30` (trace `seed4_n16_1200s_A_r40-40-20_lh_req_ss2_L3_epg_perframe_rq30`, fairness digest 96c1a0b486381709e2fc63e9b0f33f9e1ba1d887d6cedf21d89d407621177849), run-dir suffix `_d356`, 1x memory, 1,200 s, FM_SS_FORMAT=B, FAIR_TABLE=v2 (sha256 b7261dea...7161f), LIVE2_SS_TEXT_LOG=1, per-action fix ON (LIVE2_BELIEF_MEMO unset = ON; LIVE2_DECISION_BUF unset), FM_HELDOUT unset. Live coordinator is the committed one (coordinator.py, bridge.py, fleet/links.py and the 29 arms_*.py plus arms.py byte-identical to main, enforced by `tests/pinned_blobs.json`, 33 files).
- Scorer: `experiments/analysis/figdata/figdata.py::cell_core` and `scorer/score.py`, unchanged, for every cell.
- Core set: the live server uses the GPU 2 queue-A core set ONLY while queue A is off: `A_CPUS` = 0-7,9-15,64-71,73-79 (from `research/live_study/run_plan.md`). Queue B (GPU 3, seed 7) keeps 17-19,21-31,81-83,85-95; the set must stay disjoint from it (`check_pinning.sh` must learn the live set). The 6-thread set 8,72,16,80,20,84 of the earlier plan is not used. Confirm with `lscpu -e` and `taskset -cp` on every pid of the tree before the smoke cell.
- Excluded by ruling: Mininet-WiFi, the Wi-Fi 6 cell (cell D of the old plan).

## 2. Prerequisites and cell order

Prerequisites, all before the smoke cell:
P1. This pre-registration and the `StudyREAL-NET` row are committed to `research/EXPERIMENTS.md` (user commits; CC does not).
P2. Device-side checks: the live (Mac) agent runs the Orin checklist (`research/live_study/live_study_readiness_checklist.md` items 1 to 8 reachability, sudo and NIC for `tc`, item 12 to 15 replay-set hashes, item 3 selftest 8/8 per Orin, item 4 slice byte-identity, frames present on each Orin) and reports PASS per item. ANY failing check STOPS the live study and returns GPU 2 to seed 7.
P3. Build state: the `live-experiment-d356` code is on origin and on the H100 clone with `git diff --name-only origin/main HEAD -- experiments/orchestration experiments/lib` empty (checklist item 18).

| # | cell | what | duration | gate to start |
|---|---|---|---|---|
| 1 | smoke | real coordinator, live backend, 16 emulated clients on loopback, truncated, no stub | minutes | P1 to P3; Step 2 live columns filled and Step 3 trace pasted before cell 2 |
| 2 | Gate 7 twin | 16 emulated clients through the network front end, UNSHAPED | 1,200 s per arm | cell 1 clean |
| 3 | Gate 7 real | 4 real Orins + 12 emulated, UNSHAPED, same seed, slices and config | 1,200 s per arm | cell 2 clean (run_valid, digests_equal) |
| 4 | MAIN | 4 real + 12 emulated, 5G via `tc` on the Orins (13.6 Mbit/s, 44 ms RTT) | 1,200 s per arm | Gate 7 PASS for that arm, and the RTT measurement of Step 0 item 7 |

Each arm runs cells 2, 3, 4 in that order, both arms in one session, same commit. Cell count: 1 smoke + 3 x 2 = 7 runs, 6 of 1,200 s (about 130 min wall with setup). The 2 h slot of the earlier plan assumed 4 cells; this is longer. If time runs out, finish `covex-v6-fair-final-cand-tl` completely first; mooncake-v3 cells that do not finish are reported as NOT RUN, never as partial.

Do not run cell 4 for an arm whose Gate 7 failed.

## 3. Step 0: what would make a cell uninterpretable (checked BEFORE each run)

| # | invalidator | check | status |
|---|---|---|---|
| 1 | comparator trace differs from the recipe | regenerated trace `fairness_digest_A` equals 96c1a0b4...77849; `cell_config.py` refuses otherwise | repeat on the H100 |
| 2 | D356 settings absent or a default restored | `real_cell.check_d356` (13 refusals and a positive control unit-tested) and `cell_config.check_d356` at cell load; recorded in `harness.json`. NOTE the `_qp` arm: `cell_config.check_d356` as built requires the `_d356` comparator tag WITHOUT `_qp`; the cand-tl arm needs `_qp`, so this check must be extended or the cell is refused | OPEN, see section 10 |
| 3 | a switch does not reach the object | `ss_format_arrived` true, `n_ss_b_bodies` > 0, harness.json env equals process env | per cell |
| 4 | decision log truncated by a hard kill | close path only (`br.close()`); never SIGKILL; decision.jsonl rows == `n_decisions` | per cell |
| 5 | twin and real straddle a change | same session, same `head_commit`, same GPU, same cores, same restart policy | per pair |
| 6 | receive path or server loop drops or delays traffic | two such defects found and fixed in the dry run (10 s device socket timeout; one-message-per-select with a buffered second message). Gate: `answers_without_device_ack` == 0 and arrival stamp minus device `t_done` below 50 ms for >= 99.9 percent of messages on unshaped cells | per cell |
| 7 | the 5G profile is not what it claims | `netem` delays egress only and `mnwifi_profiles.tc_commands` halves the added delay. BEFORE cell 4 measure with `tc`/netem applied on the Orins: `ping -c 200` Orin to server, RTT p50 within 5 percent of 44 ms; iperf3 uplink within 5 percent of 13.6 Mbit/s; else apply the other half on the server egress for those flows or STOP. Record the measured effective RTT and rate in the report | BEFORE cell 4 |
| 8 | the comparator band moves | the Gate 7 bands are borrowed from PRE-FIX same-config repeats (section 8); no D356-configuration repeat pair exists | open, user decision (optional extra twin run) |
| 9 | regime unreachable at this size | seed 4 sits near a metastable boundary (prefill-capacity cliff in minute 1 to 2); report `cached_fraction` and uncached tokens/min at minute 3 for both cells of a pair so a tip is classified, not averaged | per pair |
| 10 | the GPU is not exclusively the live study's | GPU 2 zero other processes, UUID claimed in `research/HOSTS.md`; seed 7 on GPU 3 does not use GPU 2 or the live core set | per cell |

## 4. Step 1: the causal chain

FORMULATION.md section Setting says a trace determines reachability and effective bandwidth B_ij(t) and RTT; Constraint 3 (Reachability) says transfers move only along edges at B(t); Constraint 2 (Serving feasibility) says the serving node must serve within the latency SLO or pay materialization first; the Objective is the fraction of requests meeting both the latency and the quality SLO. In every committed cell B and RTT are the D75 constants applied arithmetically by `fleet/links.py` and the device is a Python object. The chain tested: if the uplink is a real transport (real bytes, a real FIFO uplink queue on a real board, a real clock; Setting, Constraint 3), each frame and question reaches the coordinator at a measured `t_arrive` instead of a computed one; the arm reads `t_arrive` as the request arrival (cstate.py:485, :800) and the registered link as its belief (cstate.py:781-782); releases, request submission and the cloud answer's `t_done` move with it (Constraint 2); the answer reaches the device at a measured instant and the device's own deadline test (device_agent.py:449) chooses cloud or fallback; the replayed profiled device answer replaces a late cloud answer (D165 B); the scorer reads `t_delivered` against the deadline (score.py:760-762) and the headline is correct-by-deadline per type (Objective). Gate 7 claim: unshaped on a quiet lab fabric the real cell reproduces the twin within same-config noise, so the transport adds no policy-visible artefact. Main-cell claim: descriptive only. Link to CLAIMS.md C5 (joint representation x placement x timing beats decomposed policies under a quality SLO): does not speak to the policy ordering; bears on the validity of the emulator's transport model (D75, D209). Scoping: model is single per deployment, KV does not move between tiers; the study moves frames and answers only, so FORMULATION Scoping is respected.

## 5. Step 2: quantity table (dry-proof values from BUILD_REPORT.md section 3)

Dry proof: 240 s truncated recipe trace (digest a354bc6d...), arm `covex-v6-fair-final`, dry backend (no engine), 16 emulated clients on flash loopback, unshaped; emulated = in-process `FleetEmulator` via `run_live2_real`. The two arms of this study (cand-tl `_qp`, mooncake-v3) have NO dry-proof values; they must be filled from the smoke cell. The live columns (engine, KV pressure, requests about 12,000 plus) are the smoke cell's job; any zero there is a stopping condition.

| causal link | implementing quantity | emulated vs network (dry) | varies as expected? | read site |
|---|---|---|---|---|
| frame reaches coordinator at a measured time | `t_frame_arrive - t_opportunity`, monitor frames (n 2,223) | p50 0.0596 s / 0.0041 s; p99 0.1348 / 0.0084 | yes; must rise under `tc` in cell 4 | stamp `net_fleet_server.py:374`, passed `:396,:409,:418`; read `cstate.py:485,:800` |
| uplink queue wait is real | `uplink_queue_s` | p99 0.0145 / 0.0005; max 0.0145 / 0.002 | near zero on loopback; must be non-zero in cell 4 | written `real_cell.py:194,:201`; read `figdata/f3_latency_stamps.py:358` |
| device link belief | `uplink_mbps`, `rtt_ms` on `device_register` | 13.6 / 44.0 all 16 | CONSTANT by design (declared profile); not a link under test | set `net_fleet_server.py:_link_for`; read `cstate.py:781-782` |
| cloud answer delivery | `t_delivered - t_cloud_done` | p50 0.0222 / 0.0042; p99 0.0222 / 0.0137 | yes (emulated constant D75 22.18 ms, real measured) | written `real_cell.py:293`; read `score.py:761` |
| deadline decides cloud vs device | `within_L`, `used_cloud` | within_L 1,877 / 1,875 of 1,892 served; 40 of 2,319 opportunities flip | yes (timing-induced) | `device_agent.py:449`; `score.py:760` |
| fallback replaces a late answer | device log `source`, `deadline_met` | unshaped ~all cloud; cell 4 must show a non-zero device fraction on the 4 real Orins | live only | `device_agent.py:449-460` |
| coordinator decisions respond to timing | decision log | 2,236 vs 2,239 decisions; 98.5 percent identical as a multiset; 98.0 percent per-opportunity kind agreement | yes | `coordinator.py` release rules (unchanged); `decision.jsonl` |
| per-action fix reaches the log | decision.jsonl rows == `n_decisions` | 2,239 == 2,239 | n/a | `schema.py:612-613` |

Only declared CONSTANT entry: the link belief. No link is ABSENT in the dry proof. Written-and-read sites are given for every row; a row whose read site is unconfirmed on the live backend is ABSENT until the smoke cell shows it.

## 6. Step 2b: does the switch reach a decision

(1) Dry proof, same arm and trace: 2,236 vs 2,239 decisions, 710 index-misaligned (tie order inside one epoch), 34 differing as a multiset; first real difference `opp0000189` (`release_infeasible` emulated, `release_monitor` network), caused by arrival timing (emulated arrival 60 ms later). (2) Per arm, cell 3 vs cell 2: diff the decision logs with `dry_proof/compare_dry.py`; identical logs = ABSENT LINK (the real devices changed nothing), not a pass. Also report, per arm, the count of the arm's characteristic decisions (CLAUDE.md "Citing results": must be non-zero) in each cell. Each switch must arrive with declared type and value (harness.json env equals os.environ).

## 7. Step 3: traced unit (dry proof, `opp0000008`, recall question, asst001, deadline 2.0 s)

| quantity | emulated | network |
|---|---|---|
| t_opportunity | 9.285107 | 9.285107 |
| device offers to uplink | n/a | 9.286645 |
| uplink queue wait | 0.014453 s | 0.000222 s |
| reaches coordinator | about 9.31 (computed) | 9.287561 |
| decision (d14 release_recall, D2) | t 9.41 | t 9.30 |
| t_cloud_done | 9.706889 | 9.596889 |
| t_delivered | 9.729065 (+22.18 ms) | 9.620046 (+23.2 ms) |
| within deadline | true | true |
| binding budget | neither (dry) | neither (dry) |

Required before cell 2: the same trace for one epoch of the smoke cell on the live backend (KV bytes, accelerator ms, binding budget, outcome), for each arm.

## 8. Step 4: negative controls

1. Transport control: the Gate 7 twin is the control (same arm, trace, config, same front end, no real device). If the twin differs from a committed in-process cell of the same arm beyond the band, the new front end is the cause and Gate 7 is not interpretable. Control validation (CLAUDE.md check 7): the twin is checked against the committed same-config cells of the same arm before the real cell is read; positive control: a committed cell passes the band check against its own repeat.
2. Mechanism control (cell 4): the shaping must bite. Shaped Orins' `uplink_queue_s` p99 and `t_arrive - t_capture` must exceed cell 3's by the arithmetic of 13.6 Mbit/s (a 66,595 B frame serialises in 39.2 ms), and the 12 emulated devices' link behaviour per the cell config. If shaped stamps equal unshaped stamps, shaping was not applied: STOP, ABSENT LINK.
3. Deadline control (offline re-score, no new run): with the scoring `deadline_s` set to infinity, correct-by-deadline must equal correct-if-delivered in all cells, showing the headline difference is a deadline effect and not an accuracy effect.

## 9. Step 5: alternative explanations

(a) host load or core contention on the H100 or flash instead of the network (distinguish: `host_load.jsonl.gz`, lateness p99 under 50 ms in both cells); (b) Orin clock and scheduler jitter (about 11.6x the flash path's) rather than the link; (c) metastable tipping at seed 4 (item 9), a gap there being run-to-run noise at the cliff; (d) clock-offset bias in `t_delivered` (up to the `run_start` one-way delay: about 0.5 ms unshaped, about 22 ms shaped); (e) for the pair gap: the arm's own run-to-run variation, which the borrowed band only partly measures. Distinguishing data: the section 5 table per type and per-device real vs emulated rows inside the same cell (one server, one clock, one trace).

## 10. Metrics and pass rules (fixed before any data)

Reported per cell and per arm: correct-by-deadline per type (robot of 132; SS), SS on-time, pooled correct-by-deadline (robot + SS, of 489), fallback rate, uplink queue wait, arrival lateness (min, p50, p99, max per device), request count, `cached_fraction`. All scored by `figdata.cell_core`.

**Gate 7 PASS rule (per arm, one cell each, real minus emulated twin, same arm, seed, condition).** The bands are borrowed from PRE-FIX same-config repeats (letter-format SS, no per-action fix; only the single fix-on and fix-off cells are D356-like). No D356-configuration repeat pair exists on main. State this in every report.

| metric | rule | value | source |
|---|---|---|---|
| robot correct-by-deadline (of 132) | |real - twin| <= 4 | 4 (same-config range 81 to 87 across cand-tl cells; covex pair 83 and 85, delta 2 = fixcheck BAND cbd 0.01515 x 1.10) | `research/effect_table_2026-11-29.md` caption; `research/format_b_reference_cand_tl_s4.md`; `experiments/analysis/fixcheck/fixcheck_compare.py:12-13` |
| SS (assistive) on-time | |real - twin| <= 0.0088 | BAND `ontime` 0.008 x 1.10 SLACK; observed deltas 0.0000 (covex pair), 0.0084 (cand-tl committed vs A/A), 0.0112 (fix-on vs fix-off, outside the rule) | `fixcheck_compare.py:12-13`; `cell.json` `score.score.sweep[0].ss_pool_fraction` |
| pooled correct-by-deadline (of 489) | |real - twin| <= 5 | spread 2 of 489 (covex pair 296 and 298) to 5 of 489 (cand-tl 295 to 300, 1.02 pp); the rule takes the wider value 5 | `figdata.cell_core` `pooled_correct`/`pooled_n` |

PASS requires all three plus `run_valid` and `digests_equal` true in both cells, `answers_without_device_ack` == 0 and tick lateness p99 < 50 ms. A pass means "within noise of the twin at n = 1 per cell"; it cannot detect a difference smaller than the band. "Pooled gain" is read as pooled correct-by-deadline (robot + SS); no repo row names it. The user must confirm that reading and the choice of 5 over 2. For `mooncake-v3` no same-config repeat exists in the sources read: the same numeric bands are applied and marked UNVALIDATED for that arm.

**Main cell (cell 4):** no pass/fail on policy. Reported against the same arm's twin with the same band shown for scale; any difference beyond the band is a descriptive result under a shaped real link, not a verdict on COVEX.

**Null classification (Rule 2).** Gate 7 pass with identical decision logs is ABSENT LINK. Pass with timing-induced differences is a real negative for "the transport adds an artefact", provided the Step 4 item 2 control showed the shaping bites. A fail is classified as real device effect, harness artefact (Step 0 item 6 gates) or metastable tipping (item 9) before any statement about policy.

## 11. Stop conditions

Stop the live study, hand GPU 2 back to seed 7 through the claim dir, and report, if: (1) any device check of P2 fails; (2) this pre-registration and the row are not committed before the smoke cell; (3) any live cell is INVALID twice (run_valid or digests_equal false, an unflagged interrupt, truncated decision log); (4) anything needs a methodological change (dropping a cell or arm, changing n, seed, metric, band, arm tag, recipe, shaping profile, or the core set); (5) any Step 2 live quantity is zero, constant or unread; (6) the effective RTT or rate check (Step 0 item 7) fails and cannot be corrected without a change in (4); (7) the identical-decision-log case (ABSENT LINK). Implementation fixes may be applied and reported afterwards.

## 12. Consistency check plan (CLAUDE.md checks 1 to 7)

1. Prior values: committed cand-tl and covex cells (cbd, SS on-time, pooled), `lateness_detail`, request counts (about 12,176 mooncake d356; about 12,415 cand-tl committed), the dry-proof emulated cell. 2. Physical plausibility: implied uplink rate from `uplink_*.jsonl` (bytes / (t_done - t_start)) at or below the shaped rate; delivered minus done above the measured floor RTT/2 (floors in checklist item 8). 3. Distribution: min, p50, p99, max per device; flag any constant. 4. Definitions unchanged (coordinator byte-identical); on-time = `within_L` with L from the trace (robot 3.0 s, assistive 2.0 s, dashcam 1.0 s). 5. Claim linkage: C5 (does not speak to ordering), FORMULATION Constraints 2 and 3 and Objective. 6. Proxy validity: `t_delivered` is a device-clock stamp; `uplink_queue_s` is the sender's pre-transmit wait, not NIC queueing; dry proof uses synthetic payload sizes, cells 2 to 4 use real JPEG bytes (frames root must exist on every Orin). 7. Control validation: see Step 4 item 1.

## 13. Outputs and gaps

Cells to `results/orchestration/realnet/<cell>_d356/` (new directory; resolution R1). Reports to `research/d356_reports/live_*.md`. Provenance and INDEX.md row per CLAUDE.md after the cells.

Resolutions recorded by flash before this pre-registration was committed (2026-11-30, within the user's ruling of 07:10; flagged so the user can overrule): (R1) output directory: `results/orchestration/realnet/<cell>_d356/` (the draft's choice; never under `frozen_grid*`, `frozen_test/runs` or queue work dirs; live and emulated cells are never pooled); (R2) pooled band: the Gate-7 pooled correct-by-deadline band is 5 of 489 (the wider same-config range, as drafted), and 'pooled gain' means pooled correct-by-deadline (robot + SS); (R3) branch base: `live-experiment-d356` (already includes the Mac agent's ac5280ea D356 checks, merged and pushed as a52efad7): G6 is closed; (R4) the `cell_config.check_d356` conflict (it refuses a comparator tag containing `_qp`, while the ruling names cand-tl `_qp`): to be resolved by a change on the live branch BEFORE the smoke cell (flash owns all realnet code), with unit tests, pushed to `live-experiment-d356` and listed in the live report; (R5) the dry proof of the real-coordinator mode used `covex-v6-fair-final` (no `_qp`): a dry proof through the real coordinator for the two ruled arms (cand-tl `_qp`, mooncake-v3) is run on flash (no GPU) BEFORE the smoke cell and its values fill the Step 2 table; (R6) time: 2 arms x (emulated twin + real) plus the main cell is 6 cells of 1,200 s plus the smoke run, about 130 minutes wall; rule: run cand-tl first; any unfinished mooncake-v3 cell is reported NOT RUN; (R7) cores: the live server uses the queue-A core set (0-7, 9-15, 64-71, 73-79) while queue A is off; queue B on GPU 3 keeps its own set; `check_pinning.sh` must learn the live set.

Gaps still open at the time of writing:
G1. 5G effective RTT under `tc`/netem on the Orins not yet measured (Step 0 item 7).
G2. Frames root on the Orins: untested; the checklist covers the H100 frame store only (item 26). Real JPEG bytes need `frames_root` on every Orin.
G3. Live backend, 1,200 s duration, real Orins, real JPEG bytes, `--cell` shaping, long idle Orin connections: all unverified (BUILD_REPORT section 2).
G4. Draft was written for arm `covex-v6-fair-final` (no `_qp`); ruling names cand-tl `_qp` and mooncake-v3. The dry proof, digest comparisons and `cell_config` check have no values for the two ruled arms.
G5. No D356-configuration same-config repeat band (the bands are borrowed from PRE-FIX repeats; stated in every live report); the pooled band 5 and the pooled-gain reading are resolution R2.
G6. CLOSED by resolution R3 (branch base `live-experiment-d356`).
G7. Time: 6 x 1,200 s cells exceed the 4-cell 2 h plan.
G8. F17 schema (`reports/figdata/F17.schema.json`) has no data columns defined; live reports are markdown until it is.
