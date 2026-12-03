# Audit of reviewer questions Q1 to Q10 (2026-12-03)

Read-only audit: no experiment, no GPU, no project code executed, no change to code, configs, results, figures or paper.
Committed files were parsed read-only. Policy switch values are inferred from code where headers record none.
Scratch scripts referred to below are not committed.

## Findings that bear on paper text (detail below)

1. The paper gain scores assistance on time by FIRST TOKEN within 2 s; D146 and the cell rule string say completion (Q5). Completion-rule values are a re-derivation (PARTIAL), not a rescore with a committed scorer.
2. Only the full COVEX cells of Fig 7a carry uplink question priority; Base and +Evidence do not (headers).
3. A 1,200 priced GPU-s budget refuses work in baseline cells (Q4).
4. The 120 s planner horizon is recorded only and changes no decision (Q9).
5. The Appendix A displaced-query loss description is not what cand-tl computes (Q6).

## Part 1: Q1 to Q3

# COVEX audit Q1 to Q3 (read-only, 2026-12-03)

Registry note: the D356 matrix row E39 in research/EXPERIMENTS.md is marked PROVISIONAL; no cell cited here was found marked INVALID or ABORTED.

Sources: origin/main 2b9d21e0, origin/figs-v416-appendix ab26f998. No project code executed; only git show, git diff/rev-parse and JSON/CSV parsing (scripts beside this file). Paths below: LIVE2 = experiments/orchestration/live2, RUNS = results/orchestration/live2/frozen_test/runs. Switch values are INFERRED FROM CODE: header.json of every cell has flags {} and records no policy switches; arm_stats / counts in coordinator_result.json corroborate firing.

## Q1. What Base does, and how it differs from EDF + feasibility (B7)

### One sentence
The gap is a configuration difference, not a fleet-size difference: Base uses the same recall admission test, predictor and 0.5 s deferral as B7 and likewise prepares no evidence, but it throttles and caps which alert (dashcam) instants go to the cloud (C2 throttle and C5 adaptive cap, in C1 order) while B7 sends every one and exhausts the engine queue and the 1,200 GPU-s budget; the files do not isolate which of C1, C2 or C5 (or the over-limit rule) produces the gain. (Config vs fleet size: ESTABLISHED as an observed comparison, one run per seed. Component attribution: NOT ESTABLISHED.)

### Construction (ESTABLISHED from code)
- covex-v6-base = HybridArm with CONFIGS["hybrid-F-lhreq-noc3"] plus over_limit_infeasible=True. LIVE2/arm_names_v6.py:39, :158-165; LIVE2/hybrid/hybrid_arm.py:890, :899, :951.
- Effective switches: c1, c2, c5 on; c3 off; c4 false; c6 off; defs v2; k_r 1.5, k_r_frac 0.3; m_d 0.05; throttle_floor 2; reserve False (:259); workload lh_req; quality_fit lh_req_dev; over_limit_infeasible True.
- B7 = baselines/constructed.py:163-194 (B7EDFFeasibility, defer_s 0.5), wrapped without overriding decide at LIVE2/arms_published.py:107.
- HybridArm is "b7 plus switchable components" and holds a B7 instance (hybrid_arm.py header; __getattr__ delegates to it).

### Every rule of Base in plain words
| rule | what it does | read site (hybrid_arm.py) |
|---|---|---|
| b7 (admission) | For each recall/assistance question: est = zero-load first-token time costs.recall_ttft_s(history tokens, readiness). est <= slack: cloud. est <= slack + 0.5 s: defer 0.5 s. Otherwise reject (device answer). No queue term. | :416, :439-446 |
| over-limit (D170, on for covex-v6 names) | History above the server context limit (32,768 tokens): reject. Observed: 0 / 1 / 18 at n32 seeds 4 / 5 / 7. | :428-438 |
| C1 ordering | index = value x (1 / max(slack, 0.1 s)) / predicted work. Sort: at-risk first, then index, then deadline. Alerts and cloud recalls share the list. | :502-506 |
| C2 at-risk + throttle | A question is at risk when deadline - now - (est + cold rebuild of un-built history) < 0.3 x its own deadline. While any is at risk (pending, or sent at risk and not finished), new alert frames are held beyond 2 alert requests in flight. An alert device whose on-time fraction over 60 s is below 0.30 is at risk and exempt from that throttle (still under the cap). | :392, :421-424, :617-660, :679-708 |
| C5 adaptive cap | Alert-only in-flight cap, starts 8; halves (floor 4) when the episodic latency estimate exceeds 0.8 s (at most once per 1 s); +1 per 5 s back to 8. Recall/assistance are never held by it. A held alert instant is set to "local" (device), not deferred. | :511-516, :535, :679-708, :803-826 |
| C3 off ("noc3") = "no RECENT" | No fallback to the RECENT window; cloud recalls use the default representation, as in B7. | :466 (guard sw["c3"]) |
| C4 | off / inert. | :890-905 |
| "lhreq" | Robot question set lh_req; recall value in C1 weighted by that category mix; quality_fit lh_req_dev is read only by the C6 chooser, which is off. | :899, :281-285 |
| ordering field "EDF" | Emitted by both; the coordinator never reads it (research/d356_reports/a1_baselines.md section 1, "Common to all"). | |
| latency predictor | Admission: costs.recall_ttft_s, same as B7. C1 work: costs.recall_gpu_s; alert slack: constant costs.episodic_cloud_latency_s("32BI",1,25). C5 signal: live obs.cloud.latency_estimate_s["episodic"]. No load-aware arrival estimate (LA not declared). | :384, :416, :809 |
| deferral | Recall: B7's 0.5 s only. | :441-442 |
| chunking / slicing / warm-ahead | None. Base emits no session actions. | :531-546; coordinator.py:1389 |
| host-memory retention | No policy control (no offload controls, no touch). Engine-level native host offload 27 GiB is the same for both. | coordinator.py:298, :302; header.json |
| release re-check | None. release_infeasible_events_total = 0. | coordinator.py:332 |
| D162 uncached pricing, belief apply | Not declared by either (belief corrections computed and "observed only" in both). | coordinator.py:316; counts |

### Concrete differences from B7 (ESTABLISHED from code; counts observed)
| item | B7 | Base |
|---|---|---|
| recall predictor and admit/defer/reject | zero-load TTFT, 0.5 s | same; plus over-limit reject |
| recall order | deadline | at-risk, then C1 index, then deadline; all cloud recalls still released in the same epoch |
| alert admission | every stream "cloud" every epoch (constructed.py:192) | C2 throttle + C5 cap; the rest "local" |
| deferral, chunking, representation / recall tier, host control, re-check, pricing | 0.5 s, none, default, none, none, none | identical |

### Cell records
- header.json of Base n32 s4 vs B7 n20 s4 differ only in arm, fleet size, trace (hence fairness digest), commit hash, server start/port/log/timestamps. Same 62,944 KV tokens, 27 GiB host, deadline 3.0 s, flags {}. harness.json: identical trees (orchestration fde3879a, live2 0800009a, baselines d166641d); queue A vs B.
- Base n32 vs B7 n32, seeds 4/5/7: same fairness digest per seed (89ad411c / 47bf7695 / 2ab8a883) and identical blobs of hybrid_arm.py (8ab9c7b8), coordinator.py (456fcce1) and constructed.py (e1deab3e) at the commits recorded in all six headers. coordinator.py line numbers below are origin/main (the cells ran an earlier blob, so they locate the read only).

### Scores (gain over device-only, pooled recall + assistance correct by deadline)
| arm / fleet | s4 | s5 | s7 | source |
|---|---|---|---|---|
| Base n32 (Fig 7a) | +39 | +54 | +37 (mean 43.3) | figs branch panels/Fig7_a.rows.json |
| B7 n32 | -1 | -1 | -1 | research/d356_reports/n32_main_3seed.md |
| B7 n20 (Fig 1 = s4) | -2 | -2 | -2 | research/d356_reports/n20_teaser_3seed.md |
| Base n20 (PRE-D356 cells) | +39 (311 vs 272 of 634) | +34 (315 vs 281 of 639) | no cell | reports/figdata/archive/pre_d356/selected/cells.csv lines 124-127 (+ F9.csv) |
| B7 n16 | +0 | +16 | +23 | research/d356_reports/s4_B1.md, s5_B1.md, s7_B1.md |

Base n20 caveat: cells RUNS/covex-v6-base_n20_s{4,5}_..._L3_epg_rq30 have no _d356 tag, ran on older code (commits 1cfe9c6f, cbe2b81b; hybrid_arm.py blob differs), no harness.json; fairness digests equal the B7 n20 d356 cells (db40a2e6, 99a2a657). Status in F9.csv "provisional". Not a same-code comparison.

### What the runs did (observed counts, coordinator_result.json counts / budget_log; request.jsonl rows)
| cell (s4) | alerts submitted | budget first refusal | refusals | rows / abandoned | median first token (rows that got one) |
|---|---|---|---|---|---|
| B7 n20 | 13,326 | 1,022.65 s | 12,304 | 13,784 / 5,777 | 264 s |
| B7 n32 | 13,168 | 628.8 s | 64,605 | 13,591 / 631 (a1: 4.6 % cut) | 284 s |
| Base n20 (pre-D356) | 4,657 | none recorded (spent 1,137.5 of 1,200) | 0 recorded | 5,195 / 0 | 0.72 s |
| Base n32 | 2,491 | 1,180.8 s | 872 | 3,272 / 0 | 1.39 s |
Base n32 s4 arm_stats: c5_decrease 1,101; c2_throttled_dash 12,319; c5_dash_held 151,363 (item-periods, not instants).

### What is configuration, what is fleet size, what is established
- Configuration: C1 + C2 + C5 + over-limit (table above). ESTABLISHED.
- Fleet size: does not explain the sign. At n32 on the same traces and code B7 is -1 and Base +37 to +54; at n20 B7 is -2 and (older-code) Base +34 to +39. ESTABLISHED at n32; PARTIAL at n20. Load does matter for B7 itself (n16: 0 / +16 / +23).
- Cause: the reading "alert flooding causes the queue collapse and Base avoids it" fits the counts but is an inference. No committed one-component cell at n20/n32 d356 was found that isolates C5, C2, C1 or the over-limit rule (search not exhaustive over older screening runs). NOT ESTABLISHED.
- Fig 1 "-2" and Fig 7a "+43" are different fleet sizes and seed sets (seed 4 vs 3-seed mean); they should not be differenced as one quantity.

## Q2. Fig 1 configuration and Fig 8a 20-device values (ESTABLISHED)

Fig 1: n20, seed 4 ONLY, standard mix 40:40:20, tag _L3_epg_rq30, 1,200 s, one run per cell. figs branch figures/paper/selected_v4/Fig01_teaser.rows.json ("seeds":[4]; rows at lines around 71, 82, 126); research/d356_reports/n20_teaser_s4.md. (SOURCES_v416.md says Fig01 is a byte copy of the v4.15 panel; its rows.json records origin/main b06fa222.)
- COVEX +67: covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 (339/634 vs floor 272)
- Mooncake +25: mooncake-v3_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (297)
- EDF + feasibility -2: b7-edf-feasibility_n20_s4_1200s_h27_3t_L3_epg_rq30_d356 (270)
- n20_teaser_s4.md: the COVEX/mooncake-v3 group (B3 cells) ran on experiments tree 0acf14d44fc3, the ten others (incl. B7) on c6fdb88403b1; the report states the fix changes no policy.

Fig 8a 20 devices are 3-seed means (seeds 4, 5, 7): panels/Fig8_a.rows.json ("seeds":[4,5,7]); n20_teaser_3seed.md.
| arm | s4 | s5 | s7 | mean | cells |
|---|---|---|---|---|---|
| COVEX | 67 | 34 | 59 | 53.3 | covex-v6-fair-final-cand-tl_n20_s{4,5,7}_1200s_h27_3t_L3_epg_rq30_qp_d356 |
| Mooncake | 25 | 22 | 18 | 21.7 | mooncake-v3_n20_s{4,5,7}_1200s_h27_3t_L3_epg_rq30_d356 |
| EDF + feasibility (not drawn in Fig 8a) | -2 | -2 | -2 | -2.0 | b7-edf-feasibility_n20_s{4,5,7}_1200s_h27_3t_L3_epg_rq30_d356 |
Floors 272 / 281 / 254. 16 devices: COVEX 54 (s4, _qp_actionfix), 33, 43 = 43.3; mooncake-v3 25 (s4, no _d356 suffix), 21, 25 = 23.7.

## Q3. Testbed-vs-emulated panel ("Fig 6d"; Fig5_d in the v416b key) vs Fig 8a/E.1 at 16 devices

### Configuration (ESTABLISHED)
- SINGLE SEED 4, one run per point. panels/Fig5_d.rows.json ("seeds":[4]); research/d356_reports/live_latency_sweep.md.
- Cells (results/orchestration/realnet/): {covex-v6-fair-final-cand-tl ... _qp, mooncake-v3} _n16_s4_1200s_L3_epg_rq30_{lat20ms, wifi44 (44.8 ms), lat250ms}[_twin]_d356, 12 cells; COVEX names carry _qp before the level.
- Fleet: n16, 40:40:20. Live: 3 real Jetsons (one per type) + 13 virtual on flash (research/prereg_studyrealnet_2026-11-30.md lines 16-18; sweep report). Emulated twins: in-process, run_live2_real.py --uniform-link-rtt-ms (sweep report).
- Memory: 62,944 GPU KV tokens, 27 GiB host, "tight" (header.json), same as Fig 8a cells.
- Link: constant RTT 20 / 44.8 / 250 ms, no rate cap (coordinator told 1e6 Mbit/s); live adds the delay on the uplink over the lab LAN (sweep report, "How the delay was applied"; run_live2_real.py NO_CAP_MBPS at 76f238ad:872).
- Values (live_latency_sweep.csv pooled_gain, floor 241 of 489): COVEX live 56 / 60 / 58, twin 57 / 55 / 56 (20 / 44.8 / 250 ms). Mooncake live 29 / 23 / 30, twin 29 / 29 / 22.

### Why 56-60 there and 43.3 in Fig 8a/E.1
- 43.3 is the mean of seeds 4, 5, 7 (54, 33, 43). The testbed panel is seed 4 only. The matched seed-4 emulated cell of Fig 8a is COVEX +54 (panels/Fig8_a.rows.json), against 55 to 60 in the sweep. So 10.7 of the difference to the 3-seed mean is seed selection. ESTABLISHED (arithmetic on committed values).
- Mooncake the same way: Fig 8a s4 = 25, 3-seed mean 23.7; sweep 22 to 30.

### All differences found, seed-4 n16 Fig 8a cell (RUNS/covex-...n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix) vs sweep cells
| item | Fig 8a s4 | sweep |
|---|---|---|
| trace / fairness digest | 96c1a0b4 | same 96c1a0b4; 132 recall, 357 assistance |
| seed, n, ratio, memory, server command, flags, uplink_question_priority (COVEX) | 4, 16, 40:40:20, tight, True | same |
| link | default 13.6 Mbit/s, 44 ms (LIVE2/traces.py:41-42; inferred from code; robo000 uplink busy 8.69 s for 620 transfers) | uncapped, constant 20 / 44.8 / 250 ms (twin robo000 busy 0.0001 s) |
| code commit | acd297cc (COVEX); 3c0f812e (mooncake-v3) | 76f238ad (20, 250 ms), b88b443f (44.8 live), 1568fe9b (44.8 twin) |
| code content | | hybrid/ and policy/ trees identical to acd297cc; arms_mooncake_v3.py blob identical to 3c0f812e; coordinator.py diff = 18 lines gated on the StreamScout uni25 switch; run_live2_real.py adds --uniform-link-rtt-ms; arms.py registers other arms |
| harness | label D355_ACTIONFIX_NOT_SCORED, run outside the queue 2026-11-28 (harness.json note), trees live2 215980da | label REALNET_STAGE2(_TWIN); live: realnet block, live2 tree d00ae339, FM_QUEUE LIVE; COVEX twins have no harness.json |
| env | B, FAIR v2, text log, fix ON | same for live (harness.json); twins: no env record |
| transport | in-process | live: network front end, device-clock delivery stamps, replayed device answers, tick stalls up to 4.15 s |
Note: Fig 8a seeds 5 and 7 cells also ran on other trees and queue B.

- Residual at seed 4 (+1 to +6 for COVEX live/twin over 54): which difference (link, code, transport, run noise) causes it is NOT ESTABLISHED. The sweep report itself says differences of about 6 pooled-correct between a cell and its twin are within run-to-run spread.

## Contradictions or wording risks against the context
- All quoted numbers match committed rows, except that "Mooncake ~24-30" is 23 to 30 live and 22 to 29 emulated.
- Base is not only "b7, C1, C2, C5, no RECENT": the covex-v6-base name also turns on the D170 over-limit rejection.
- FIGURE_KEY_v416.md labels the testbed-vs-emulated panel fig:row1 (d) / Fig5_d and the testbed photo Figure 6; check the paper's numbering. Its testbed caption says "emulated wireless link"; the sweep is a constant added delay with no rate cap, loss or jitter.
- Fig 7a: only the COVEX cells carry _qp (uplink question priority); Base and + Evidence do not (a1_baselines.md section 1), so the last ablation step also changes the uplink order.

## Part 2: Q4 to Q10

# COVEX read-only audit, Q4 to Q10 (2026-12-03)

Refs: origin/main 2b9d21e08587c8cbbe0080239b590e51d7cdb13d; origin/figs-v416-appendix ab26f998acaa7cb7c9f5a01660a7c11810f265db; origin/param-sweeps 62d3ac3e5b539889f2d50b5082c5be4dcecd8b77.
Paths below are repo-relative on origin/main unless stated. L = experiments/orchestration/live2. RUNS = results/orchestration/live2/frozen_test/runs.
No experiments, no project code executed. Parsing scripts are in the scratchpad audit/q4q10/ directory (q4.py, q5q7.py, teaser.py, q8q10.py, q10hit.py, q8null.py).
"Code reading" means inferred from source, not from a recorded switch value.

## Things that contradict the paper numbers or the briefing

1. Assistance on-time rule (Q5). The paper's gain scores assistance by FIRST TOKEN within 2 s; the cell's recorded rule string and D146 say completion. Under completion, Fig 1 (n20 s4) COVEX is 60 (paper 67), Mooncake 6 (paper 25), cascade 17 (17), LLF -2 (-3).
2. "Most baselines forward every query" (Q4). No plotted baseline literally sends every query in the n20 s4 cells: the 1,200 priced GPU-second budget refusals and unsent expiry remove some for all of them.
3. A "capped at a fixed horizon" next-query prediction (Q9) does not match the code: the 120 s cap is recorded only.
4. Appendix A "displaced-query loss scaled by expected correctness advantage" (Q6) is not what cand-tl computes (code reading).
5. Briefing "Mooncake cache hit about 0.18 at n32": the panel mean is 0.171 (0.190 / 0.176 / 0.147).
6. Side note from origin/param-sweeps:research/study_param_sweeps_kappa_planner.md point 5: the alert shortfall in code is a mean over closed episodes of max(0.25 - on_time/19, 0), not max(0, rho - A_hat)/rho. Not re-verified here.

## Q4. Late requests and cancellation

Answer: No policy and no code path cancels or aborts a dispatched request because its deadline passed.
- Client: L/asyncbackend.py about :90 timeout_s = 600.0 and :119 httpx.Timeout; _post streams and reads all lines; aclose only at backend close (about :169-173). No deadline-based abort.
- Coordinator: after the decision loop, 60 s drain then write_abandoned_requests (L/coordinator.py about :644-653); the only cancel found by git grep in non-proof live2 code is fut.cancel() at L/coordinator.py:670, at end of run.
- The 600 s httpx timeout can close a stream (b7 n20 s4 coordinator_result.json n_errors 1180, first errors include ReadTimeout and ReadError). Whether vLLM aborts work on a client disconnect: NOT ESTABLISHED.

Pre-dispatch gates common to all arms: priced budget 1,200 GPU-s refusal (L/coordinator.py about :1559-1563 alerts, :1925-1995 recall) and expiry of unsent past-deadline items as NOT-TAKEN (_expire, about :2883). research/d356_reports/a1_baselines.md:7 records that at n32 10 of 14 baselines exhaust the budget on all three seeds; research/d356_reports/a1_baselines.md:131 records 9 of 14 in the n20 s4 teaser. The paper mentions no budget (a1_baselines.md:98, "DISCLOSURE ITEM").

Release re-check (D179(4)): L/release_recheck.py, default off; for COVEX it declined alerts only (n20 s4: release_infeasible_alert 3081; out-of-scope recall 147, assistance 465). COVEX also has load-aware arrival admission for recall (L/la_arrival_admission.py; L/hybrid/hybrid_arm.py:427-446: CLOUD / DEFER / REJECT).

Per plotted policy (code reading; counts are committed n20 s4):

| policy | declines by its own rule | when | code |
|---|---|---|---|
| COVEX | recall REJECT or DEFER at arrival; alerts re-checked at release; alerts also capped | admission and release | hybrid_arm.py:427-446, release_recheck.py |
| Mooncake (v3) | predictive reject (queue ahead + own > slack), all types | admission | L/arms_mooncake_v3.py:106-155 |
| EDF + feasibility (B7) | recall CLOUD / DEFER 0.5 s / REJECT on isolated cost; alerts ungated | recall admission only | L/baselines/constructed.py about :163-193 |
| ECO-LLM | recall to DEVICE if SLO latency with queue does not fit | recall admission | L/arms_d355_g3.py (ECOLLMSLOAdapted) |
| LLF | laxity < 0 to device, re-evaluated each epoch | while pending | L/arms.py about :293-409 |
| EDF | only DEFER, never rejects | never rejects | L/arms.py about :109-290 |
| Confidence cascade | confidence threshold, no deadline test | never on deadline | L/baselines/cascade_adapted.py about :127-185 |
| Always-cloud FCFS | none | never | L/baselines/naive.py about :41-57 |
| SimpleStream, StreamScout | none (all cloud, recent window) | never | L/baselines/simplestream_adapted.py about :84-95; L/arms_streamscout_prompted.py about :48-51 |
| LMCache (v3) | none | never | L/baselines/lmcache_adapted.py about :42-55 |
| KVFlow, AttentionStore | prefetch wrappers; no REJECT/DEVICE counts in cells; base admission not fully read | never (inferred) | L/arms_kvprefetch*.py |

Committed outcome counts, n20 s4 (offered: alert 15,673, recall 159, assistance 475). "late" = HTTP 200 but done after deadline.

| policy | sent a/r/s | late a/r/s | abandoned | other |
|---|---|---|---|---|
| COVEX | 8687/147/465 | 1040/39/8 (first-token late 461/1/7) | 3 | recall_REJECT 22 |
| Mooncake | 4753/18/337 | 4558/179/8 (rows, ft late 4508/15/6) | 6 | recall_REJECT 279 |
| Cascade | 4607/56/266 | 2571/78/40 | 5 | recall_DEVICE 312 |
| AttentionStore | 7490/65/109 | 7301/102/64 | 0 | budget refusal events monitor 42685, build 24591, recall 458 |
| EDF | 5176/1/154 | 4965/148/1 | 8 | recall_DEFER 13482 |
| EDF+feas | 13326/55/403 | 7540/227/41 | 5777 | recall_REJECT 93, DEFER 16; budget monitor 12221, recall 83 |
| SimpleStream | 15377/154/467 | 7538/227/71 | 7962 | budget monitor 1470, recall 13 |
| StreamScout | 15217/154/461 | 7615/228/72 | 7711 | budget 2338/19 |
| ECO-LLM | 15672/3/12 | 6807/4/2 | 8397 | recall_DEVICE 619, CLOUD 15 |
| LMCache | 10354/107/315 | 7547/227/71 | 2739 | budget 27720/212 |
| KVFlow | 6165/60/187 | 5973/179/59 | 0 | budget monitor 49601, build 8437, recall 386 |
| Always-cloud | 10354/107/315 | 7544/227/71 | 2739 | budget 27739/212 |
| LLF | 6031/5/223 | 5786/217/4 | 6 | recall DEFER 7642, DEVICE 368 |

Caveat: "sent" is distinct opportunities sent; the late column counts request rows, which can exceed distinct recall or assistance opportunities (re-sends or rows linked to the same type), so do not divide one by the other. Budget counts are refusal events, not distinct queries. COVEX was never budget refused.

Confidence: ESTABLISHED (no deadline cancel; gates by code). PARTIAL (KVFlow/AttentionStore admission; counts re-derived by my script).

## Q5. Gain definition

- Gain = recall + assistance correct minus the device-only floor; alerts excluded. experiments/analysis/figdata/figdata.py cell_core (:297 on) pooled_correct = rk + sk; origin/figs-v416-appendix:experiments/analysis/figures/final/fdata.py score(); research/d356_reports/a5_per_type.md. ESTABLISHED.
- Recall on-time: COMPLETION plus downlink within 3 s. L/episodic_lib.py:89 robot_correct_in_time; L/scorer/score.py:156 (DELIVERY "completion"), about :614-652, :760, :137 (ROB_L_S 3.0), :860 (device fallback if cloud misses). ESTABLISHED.
- Assistance, deadline 2 s (score.py:144; share_admission.py:51): the paper gain uses L/episodic_lib.py:195 ss_correct_in_time, which accepts cloud_payload.on_time or within_L with verified delivery. Both are FIRST TOKEN based (L/coordinator.py _settle about :2681, :2721; L/fleet/emulator.py about :776). Device fallback is credited with no device-latency check. This disagrees with the cell.json score.on_time_rule string, research/policy_design_log.md:161 (D146) and score.py assistive_value. Already noted in research/d356_reports/a4_per_device.md about :72. ESTABLISHED.
- Alerts: first token plus downlink within 1.0 s (score.py:134; d179_rung2_verdict.py about :290-344; canon/canon.py:85 dash_attainment, mean per-episode on-time cloud attainment, actual instants per episode per D232(2)). Not in gain. ESTABLISHED.
- Device floor: score.py device_only_value (about :1090), no timing; figdata device_only branch; results/casestudy/study_ss2/{realworldqa,refspatial}_{device,cloud32b}.json.

Re-derivation with assistance scored at completion (my definition: cloud counts only if request present with HTTP 200 and t_done + (t_delivered - t_cloud_done) - t_opportunity <= 2.0; recall and floor unchanged). Validation: my first-token variant reproduces all 15 Fig 1 rows.json gains; my completion variant reproduces a4's n16 and n32 means. PARTIAL.

| cell group (seeds 4, 5, 7) | first token (paper) | completion |
|---|---|---|
| Fig 1 n20 s4 COVEX / Mooncake / cascade / LLF | 67 / 25 / 17 / -3 | 60 / 6 / 17 / -2 |
| n20 COVEX per seed (mean) | 67, 34, 59 (53.3) | 60, 28, 59 (49.0) |
| n20 Mooncake | 25, 22, 18 (21.7) | 6, 3, 13 (7.33) |
| n16 mean COVEX / Mooncake / cascade / LLF | 43.3 / 23.7 / 10.3 / 13.3 | 41.3 / 15.7 / 9.7 / 9.0 |
| n32 mean COVEX / Mooncake / cascade / LLF | 84.3 / 5.7 / 2.3 / -0.3 | 78.0 / 6.3 / 1.7 / 0.3 |

n32 completion COVEX 81, 86, 67; Mooncake 8, 2, 9. Other drawn Fig 1 baselines unchanged (AttentionStore -1, rest -2). n20 s4 split: COVEX recall +38, assistance +29 (first token) or +22 (completion); Mooncake recall +1, assistance +24 or +5. Ignoring downlink at n20 s4: COVEX 61, Mooncake 6. origin/figs-v416-appendix SOURCES_v416.md also says assistance timing carries the known mm_gate FAIL.

## Q6. Displaced-query loss in cand-tl _qp

Answer: A displaced-query term exists only in the state planner, and it is NOT scaled by a correctness advantage. Alert and recall admission have no displaced-query loss. Code reading; no switch record names "correctness advantage".

Recorded in cell covex-v6-fair-final-cand-tl_n20_s4_..._qp_d356: header.json fair_table v2, switches live2_la_arrival_admission true, live2_value_aware_admission false (also cell.json).
Arm: L/arms_v6cfr3.py:832 r3candtl -> L/arms_final_ladder.py:475 make_rung3; q4_credit, q5_holdback, catchup_prefill default False (:485-499). Base is hybrid-F-lhreq-noc3 (L/arms_v5rules2.py:62; L/hybrid/hybrid_arm.py:951), so c3 off and c3_value_reader False (:192).

- Planner: harm = L/v5/cf_objective.py:809 harm_warm_from_queue_delay, sum of w_o * (p_before - p_after) over queued requests, priced through option_value (:661-680) which returns weight * p. Accuracy arguments are passed (L/arms_v6state.py:682: cloud_D2 .25, device .071429) but not read. Gain: L/v5/cf_planner.py:680-682, w * p_question * (p_warm - p_cold) - harm, "NO ACCURACY FACTOR (D177 (1))". Units: expected on-time cloud answers. D171(2)'s device-replacement factor is stated as arithmetically inert (cf_objective.py docstring of harm_to_others). Live counters, n20 s4 coordinator_result.json arm_stats: harm_warm_priced 3975, nonzero 2183, milli_sum 1664, max 998; HOLD_BACK chosen 1, TOUCH 1343, KEEP 75296.
- Recall admission: feasibility only, load-aware estimate against slack (hybrid_arm.py:427-446). No value or harm term. la counters: 641 evals, 31 decisions changed against the isolated estimate.
- Alert admission: no harm term. Items are ordered by deficit key, then at-risk, then value / slack / work (hybrid_arm.py:502-508), with a dashcam cap and the release feasibility re-check. The "value" constants do contain accuracy advantages (_quality_values :89-110: recall = 32B minus 4B accuracy; dashcam 0.090 challenge mAP; assistance cloud minus device), but this is an ordering index, not a loss on displaced queries, and it sits behind the deficit key. I did not measure how often it changes an order.

Confidence: ESTABLISHED for planner and recall gates by code; PARTIAL for "nowhere else" (static reading of the chain).

## Q7. Denominators

Paper COVEX cells: covex-v6-fair-final-cand-tl_n{20,32}_s{4,5,7}_1200s_h27_3t_L3_epg_rq30_qp_d356. From outcomes.jsonl.gz. "max asst" = assistance queries with cloud correct and device wrong (offline SS2 tables); in parentheses the reverse (device right, cloud wrong). "floor r/s" = device-only correct.

| n, seed | issued recall / assist / alert | COVEX sent r/s/a | max asst (reverse) | floor r/s |
|---|---|---|---|---|
| 20 s4 | 159 / 475 / 15673 | 147/465/8687 | 82 (53) | 56/216 |
| 20 s5 | 159 / 480 / 15716 | 153/479/8684 | 83 (54) | 62/219 |
| 20 s7 | 141 / 478 / 15710 | 119/475/9174 | 83 (53) | 36/218 |
| 32 s4 | 242 / 712 / 25485 | 183/649/6123 | 122 (79) | 71/370 |
| 32 s5 | 193 / 712 / 25513 | 149/697/7001 | 123 (78) | 55/369 |
| 32 s7 | 211 / 714 / 25469 | 154/661/6790 | 123 (78) | 52/371 |

For reference n16 (s4 _qp_actionfix, s5/s7 _qp_d356): recall 132/127/105, assist 357/356/359, alert 11764/11769/11779, max asst 61/61/62.

- Assistance cloud correctness is known offline for every question, including never-sent ones.
- Recall cloud correctness (cloud_letter) is known only for queries that reached the cloud in that run; I found no committed offline per-question 32B recall table. Per-run recall (and so recall+assistance) maximum: NOT ESTABLISHED from the run's own files.
- A cross-cell hindsight oracle exists in research/d356_reports/a3_oracle.md, but it has no E-id (unregistered; use with that flag). Recall+assistance oracle gain, all-feasible / observed: n20 138/134, 116/113, 125/121 (mean 126.3); n32 207/204, 189/186, 177/173 (mean 191.0). Recall part by subtraction (my derivation, PARTIAL): n20 56/33/42, n32 85/66/54. a3 notes seed 7 has 16 to 22 device-wrong recall units per fleet refused over context (HTTP 400). a3 also flags the abstract's "94% of oracle" as unsupported (proposed definition gives 0.42 at n20, 0.44 at n32).
- Alerts: the scorer has no per-alert correctness or gain (a5_per_type.md).

Confidence: ESTABLISHED counts and assistance maximum; NOT ESTABLISHED recall maximum.

## Q8. Fig 7b total prefill tokens

Source: origin/figs-v416-appendix:figures/paper/selected_v4/panels/Fig7_b.rows.json (rows identical to Fig08_b.rows.json). Seeds 4, 5, 7, means, millions of tokens. Total = on-time + late-or-unused + preparation, each prompt_tokens minus cached_tokens (engine reported) from request.jsonl (experiments/analysis/figures/selected_v4/figs_v3a.py uw_stats, about :466-488, on that branch). Requests with no usage are skipped. I recomputed all 24 cell totals from request.jsonl and they match exactly.

| policy, n16 | total per seed 4/5/7 | mean | on-time | late/unused | prep | hit | budget GPU-s |
|---|---|---|---|---|---|---|---|
| COVEX | 5.058/5.058/5.033 | 5.050 | 4.484 | 0.407 | 0.159 | .905 | 931 |
| Mooncake | 5.533/5.411/5.379 | 5.441 | 3.766 | 1.675 | 0 | .869 | 984 |
| Cascade | 2.779/2.919/2.836 | 2.845 | 1.210 | 1.634 | 0 | .799 | 647 |
| LLF | 5.446/5.352/5.402 | 5.400 | 3.461 | 1.485 | 0.455 | .871 | 975 |

Yes: at 16 devices the cascade total is lower than COVEX (2.84M against 5.05M). Its on-time part is also lower (1.21M against 4.48M).
n32 means: COVEX 5.245 (on-time 3.766), Mooncake 6.234 (0.120), cascade 6.561 (0.088), LLF 6.336 (0.041). Cascade spent 1200/1200 budget GPU-s on all n32 seeds.
Caveat on "total": at n32 the cascade cells have 1819/1773/1227 request rows with no token count, almost all abandoned (1815/1759/1220), so they add zero; other plotted cells have 2 to 21 such rows. The cascade n32 total therefore omits whatever the engine computed for those.

Confidence: ESTABLISHED.

## Q9. Planner next-query prediction

- Exponentially weighted average of past inter-arrival gaps per device: new = 0.3 * gap + 0.7 * old (L/arms_v5rules2.py:428-445, :444). Causal: built only from questions already in obs.recall (called at :505).
- Initial value: the first positive gap. No estimate until a second question; the planner then skips the session (L/arms_v6state.py:754, :798; n20 s4 state_skipped_no_question_estimate 17047). No prior.
- What the gain uses: p_question = min(elapsed since last question / EWMA gap, 1) (arms_v6state.py:742-761). It stays at 1 once overdue. next_question_s = max(last + gap, now).
- Horizon: HORIZON_WARM_CAP_S = 120.0 (L/v5/cf_cost.py:126) is read at L/v5/cf_planner.py:672 into horizon_s, which only goes to trace/detail fields (:689, :786). It changes no cand-tl decision (code reading, agrees with the briefing). Its other readers are in arms/modules not in cand-tl (catch-up, r1, cfstep3). origin/param-sweeps:research/study_param_sweeps_kappa_planner.md point 1 reports a dry proof: caps 0/60/120/240 s give one identical decision digest over 18,018 rows (quoted, not re-run). Also research/d356_reports/a6_planner_prior.md:102.
- Separately, the fixed warming rule's "just in time" horizon is the gap itself (arms_v5rules2.py:493-501), so its test reduces to now >= last question, limited to once per question cycle.
- Margin: MARGIN_CF = 0.16456 (L/v5/cf_margin.py:67), in correctness units, divided by A_D2_DEV = 0.250 (L/v5/cf_objective.py:502, :570-597) to give 0.65824 expected on-time cloud answers, then multiplied by the deciding device's deficit weight (cf_planner.py:86, :114-117, :671). Deviate only if best value minus KEEP value > that bar (:772). The only override is scoped to another arm (cf_planner._margin, :414 on). header.json mu_mode is null; the harness --mu-mode ewma price is a different quantity, per the param-sweeps report point 6.

Confidence: ESTABLISHED (code); the dry-proof digest is quoted.

## Q10. Host KV tier and Mooncake hit rate

- 27 GiB: decision record D76, research/policy_design_log.md:91 (user decision 2026-11-17): "host tier TIGHT 27 GiB (about 48k tokens beyond the GPU pool) and ROOMY 256 GiB". Named at L/run_live2_cell.py:47.
- Measurement behind the figure: StudyENG1c-hostfull, reports/study_eng1c_hostfull.md:24-28 and research/EXPERIMENTS.md:256: caps chosen by host space beyond the 62,944-token GPU pool; 27 GiB = 110,592 tokens, 47,648 beyond GPU (4.26 histories of 11,184 tokens); mmap enforced. I found no record saying why a 4-history window rather than another size should be "the" deployment value (D76 is a user decision). Cell headers record 110,630 tokens (run_live2_cell.py conversion), 38 tokens above ENG1c's 110,592.
- Same for all baselines: yes. All 12 Fig 1 policies and COVEX, and the Fig 7b and listed main-figure cells with h27 headers (133 full-memory frozen_test cells plus 12 results/orchestration/realnet cells): --kv-offloading-size 27, host_tier_gib 27.0, 110,630 tokens, GPU 62,944. The 27 half-memory (kv0.5r_h0.5) cells have 13.5 GiB, 55,315 tokens, GPU 31,472, for all arms in them. Cell list = Fig7_b and Fig 1 rows plus cell names parsed from SOURCES_v416.md; this is not a guarantee that every figure cell was captured.
- Mooncake cache hit at n32: NOTHING in notes or records I searched explains it. Recorded: the rates (research/d356_reports/a5_r1_breakdown.md:32; a7_paper_numbers.md:47: 17.1%); and that Mooncake at n32 is mostly an alert queue, 2,067/2,030/1,938 of 2,156/2,108/2,031 rows being alert windows, with the stated cause of its alert lateness UNVERIFIED (a1_baselines.md:95). That line does not mention cache hit.
- My split of the same ratio by outcome kind (observed, not an explanation; PARTIAL): n32 monitor rows hit .192/.178/.149 (n16: .876/.886/.886); recall rows .000/.000/.052 on 89/78/92 rows (n16 .234/.164/.121). n32 s4 counts: session_KEEP_GPU_WARM 1918, session_OFFLOAD_TO_HOST 898, recall_CLOUD 89, recall_REJECT 865. Pool slots N = 4 (a1_baselines.md:18). No causal test exists.

Confidence: ESTABLISHED (source and headers); NOT ESTABLISHED (cause of the 0.17).

## Follow-ups (2026-12-03)

Read-only audit. No run, no GPU, no project code executed; committed files were parsed with plain `git show` plus small scripts. Refs: origin/main 2b9d21e0, origin/figs-v416-appendix ab26f998, origin/live-experiment-d356, origin/param-sweeps 62d3ac3e. `L` = `experiments/orchestration/live2`. `RUNS` = `results/orchestration/live2/frozen_test/runs`. Line numbers are origin/main unless a ref is given. "cand-tl" = `covex-v6-fair-final-cand-tl` (full COVEX).

### 1. The 1,200 GPU-second budget

**Same value and same refusal rule for cand-tl: YES. Same price per request as the baselines: NO. Confidence HIGH.**

- Value: an explicit coordinator input, default `window_s x 1.0` = 1,200 for a 1,200 s run, identical for every arm (`L/coordinator.py:519-528`; `--gpu-budget-s` default None, `L/run_live2_real.py:188`). All 59 COVEX-family cells read carry `budget_gpu_s` 1200.0.
- Meaning: cumulative per run, priced GPU-seconds, no refill (`experiments/orchestration/baselines/interface.py:508-530`: admit if `spent + cost <= budget`).
- Consumers: alerts ("monitor", `L/coordinator.py:1559-1565`), warm pieces ("build", :1800-1806), touch (:1721-1727), recall AND assistance through `_submit_recall` (:1983-1994). Example, cand-tl n20 s4 spent by path: monitor 794.8, recall 110.3, build 41.3, touch 3.7. n32 s4: monitor 619.0, recall 181.3, build 128.1, touch 12.5.
- Price: arms declaring `live2_d162_pricing` are charged 0.00018243 s per predicted UNCACHED token, no intercept or queue term (`L/d162_price.py`, ruled "uncached-only"; sites `L/coordinator.py:1471-1477, 1718-1720, 1783-1799, 1919-1920`). cand-tl, + Evidence (fair-final) and the eager-warming arm declare it (`L/arms_v6c5.py:53-54`). Base and B7 do not, and are charged the table price (`C.PREFILL_TOK_S["32BI"]`, `C.episodic_gpu_s`, `C.recall_gpu_s`).

**Does COVEX reach it in any reported cell: NO for cand-tl. Confidence HIGH.** All 40 cand-tl cells and the 1 cand-tl-predlog cell behind the panels have no budget refusal (empty `budget_log.refusals_by_path` and/or no `budget_refusal*` count). No cell was unreadable.

| cell group (cand-tl) | spent, GPU-s | budget refusals |
|---|---|---|
| teaser / n20 L3 (s4, s5, s7) | 950.1, 945.5, 954.8 | 0 |
| scaling n16 L3 | 933.7, 930.0, 929.9 | 0 |
| scaling n24 | 933.6 to 941.9 | 0 |
| scaling n32 full memory | 940.9, 953.8, 954.0 | 0 |
| deadline sweep n16 L1.5 / 2.5 / 4 / 5 | 922.2 to 945.5 | 0 |
| n32 half memory | 923.6, 949.7, 972.8 (maximum of any cand-tl cell) | 0 |
| n16 half memory | 845.3, 878.5, 865.2 | 0 (the s7 cell, tag `_qp` without `_d356`, has no `budget_log`; total from `budget_spent_gpu_s`, no budget refusal in counts) |
| outage n20 (outage / no outage; s4, s7) | 759.1 / 792.9, 740.3 / 794.5 | 0 |
| testbed, 6 realnet cand-tl cells (live and twin) | 912.8 to 942.5 | 0 |
| predlog n32 s4 | 952.9 | 0 |

`touch_refused_guard` counts in some cells are guard refusals, not budget refusals (no `touch_refused_budget`).

**Other plotted arms (needed to read the comparison):**

| group | spent | budget refusals |
|---|---|---|
| Base n32 full (Fig7_a) s4 / s5 / s7 | 1200.0 (s4) | monitor 859 + recall 13; monitor 419 + recall 8; monitor 25. First at 1181 to 1199 s |
| Base n32 half | 1178.1 to 1188.1 | 0 |
| + Evidence n32 full / half | 874.9 to 919.0 / 672.2 to 685.1 | 0 |
| eager warming n32 full / half | 866.9, 942.3, 1144.8 / 552.2, 554.8, 703.4 | 0 |
| B7 n20 s4 (teaser) | alerts charged 13,326 of 15,673 | monitor 12,221 + recall 83 refusal events; first at 1022.65 s |
| B7 n32 s4 / s5 / s7 (AppC_all_a) | alerts charged 13,168 / 13,636 / 13,870 of about 25,500 | monitor 64,235 / 61,862 / 60,449; recall 370 / 355 / 346; first monitor refusal at 628.8 / 647.5 / 660.4 s |

So the budget never binds COVEX but does bind B7 heavily (from about half-way through the n32 runs) and Base late in n32 full memory. Refusal counts are events (a refused alert can be re-offered and refused again), not distinct queries. Not checked here: budget state of the other baselines (LLF, cascade, Mooncake).

**What happens to a refused query. Confidence HIGH.**

- Recall and assistance (`L/coordinator.py:1983-1992`): final. Opportunity state "declined", answer `DEVICE-on-refusal`, served by device at time t. Build/touch refusal returns without sending; no query is answered or declined by it.
- Alert (:1559-1564): the refusal is counted and the function returns; the instant stays open. The device had already answered locally. If never sent, `_expire` (from :2883) marks it late, `NOT-TAKEN`, served by device, `on_time` False. Unsent B-arm rows checked: `t_delivered` null, `within_L` false, no `cloud_payload`, `presented` true.
- Scorer, recall: `L/scorer/score.py:860-871` (`_standing_by_deadline`: cloud if delivered within L, else the device answer if the device is within L, else a miss); headline read by `experiments/analysis/episodic/episodic_lib.py:89-97` (`robot_correct_in_time`).
- Scorer, assistance: `experiments/analysis/episodic/episodic_lib.py:195-229` (`ss_correct_in_time`: with no cloud delivery the device correctness counts, with no device latency check).
- Scorer, alert: `experiments/analysis/canon/canon.py:85-146` (`dash_attainment`: only an on-time cloud answer counts as served; otherwise the device value is used for correctness). Pooled gain (`figdata.cell_core`) excludes alerts.

### 2. "Displaced loss scaled by expected correctness advantage" in cand-tl

**No such factor on any displaced query's loss, in the state planner, the harm sum or admission. Confidence HIGH for the code path, MEDIUM for "nothing anywhere at run time".**

- Chain: `L/arms_v6cfr3.py:832` to `L/arms_final_ladder.py:475` (`make_rung3`), class = planner feed + alert recheck + deficit feed over `V6StateFinal` / `C5.V6StateUoC5AttrArm` over `V6StateArm`, whose rules base is `HybridArm` config `hybrid-F-lhreq-noc3`.
- Harm sum: `L/v5/cf_objective.py:809` (`harm_warm_from_queue_delay`), `option_value` :661-680 returns `weight * p`; accuracy arguments are passed by `L/arms_v6state.py:662-700` but not used.
- Gain: `L/v5/cf_planner.py:679-682` `w * p_question * (p_warm - p_cold) - harm`, comment "NO ACCURACY FACTOR (D177 (1))". `accuracy` is only recorded (`accuracy_enters_value: False`). KEEP / HOLD_BACK / deviate: :728, :743, :772.
- Margin: `MARGIN_CF / A_D2_DEV` (0.16456 / 0.250, then times w_d) uses the cloud accuracy constant as a unit conversion of the bar. It does not multiply any displaced query's loss, but it is an accuracy constant inside a decision threshold, so "no accuracy number anywhere" would be too strong.
- Recall/assistance admission: `L/hybrid/hybrid_arm.py:411-442` plus load-aware estimate: over-limit test, then estimate against slack. No value or harm term. `c3_value_reader` is False (`L/hybrid/hybrid_arm.py:951` config, :192 default).
- Alert release re-check and load-aware arrival: feasibility only. `live2_value_aware_admission` False and `live2_catchup_prefill` False in the cand-tl cell headers. Share admission is carried only by the shares arms, not this chain (`L/coordinator.py:394`; `L/arms_v6rr.py` description "share_admission OFF").
- Deficit weight w_d: from on-time CLOUD answer shortfalls, no accuracy table (`L/deficit_feed.py:175`, `L/arms_v6fairfeed.py:352`). It is the first sort key (`L/arms_v6fairfeed.py:154-190`; live `order_key_resolved` 96,725 at n20 s4).
- **Where an accuracy-advantage number does enter ordering:** `L/hybrid/hybrid_arm.py:502-508`, `idx = value / max(slack, 0.1) / max(work, 1e-3)`, third sort key after (-w_d, not risk). `value` (:89-110, :405, :495-496) is cloud-minus-device accuracy: a mix-weighted constant for recall, a per-dataset difference for assistance, 0.090 for alerts. It scales the CANDIDATE's own order key, never another query's loss. All alerts share one value, so it cancels among alerts, and the C5 cap holds only alerts while keeping every recall item (`_cap_dashcam_only`). It can change relative order among recall and assistance sends emitted in the same decision epoch (`L/coordinator.py:1328` iterates that list). Whether that ever changed an outcome: NOT ESTABLISHED.
- Drift: for all cand-tl cells, the arm, planner, objective, cost, margin, hybrid, deficit, load-aware, recheck and price files at each cell's header commit are byte-identical to origin/main. `coordinator.py` differs; on lines mentioning accuracy, horizon, budget, price, over-limit or share admission, 37 of 38 commits are identical and the one older commit only lacks the `budget_log` recording and related lines.
- A static read cannot exclude: runtime attribute or method overrides beyond those traced; effects through w_d or engine state; and there is no per-decision value log or with/without decision diff for the ordering factor.

Appendix wording consequence: as written ("loss of a displaced query scaled by its expected correctness advantage") it does not describe the evaluated cand-tl.

### 3. The 120 s horizon and next-query arrival

**cand-tl: `HORIZON_WARM_CAP_S` = 120 s is computed and logged, read by no decision. Confidence HIGH.**

- `L/v5/cf_cost.py:126`. cand-tl's planner computes `horizon_s` at `L/v5/cf_planner.py:672` and puts it only in candidate detail / trace (:689, :786-787); the gain at :680-682 does not take it. `:175` is a description string.
- Other readers: `arms_v6cfstep3.py` (:109, :201, :235, :343-377; separate arm factories, `L/arms_v6cfr3.py:862`); `cf_forfeit.py` (imported only by cfstep3, :34); `catchup_value.py:136,158` (reached only through catch-up switches, `L/catchup_prefill.py:193,312`; cand-tl catch-up False); `future_horizon.py` (receives the cap from those callers); `arms_v6r1.py:60` (E41 arms, below). None is in the cand-tl chain.
- Their record agrees: `origin/param-sweeps:research/study_param_sweeps_kappa_planner.md` lines 12-15 and 145-159 report a dry proof with caps 0, 60, 120, 240 s giving the identical decision digest `52ecd30c3fcd850b` over 18,018 rows, classed ABSENT (cited as theirs; not re-run).

**The eager-warming comparator in Fig 7a DOES read the cap in a decision. Confidence HIGH.** `L/arms_v6r1.py:42-66` (`horizon_candidates`, replaces `_candidates`): a robot session with unbuilt tail is a warm candidate only if `max(last_question + gap - now, 0) <= 120 s`. In the 6 plotted cells it was live: n32 full s4 `r1_horizon_candidates` 88,129 vs `r1_beyond_horizon` 2,952; half s4 16,701 vs 279 (s5, s7 likewise non-zero). So "the 120 s horizon is only logged" must not be said of that arm.

**Next-query arrival in cand-tl's benefit: YES, through `p_question`. Confidence HIGH.**

- Gap estimate: causal EWMA of inter-question gaps, `new = 0.3 * gap + 0.7 * old`, first observed gap initialises it (`L/arms_v5rules2.py:428-445`, :444).
- `p_question = min(elapsed since last question / gap, 1)` (`L/arms_v6state.py:742-761`); no estimate means the state candidate is skipped (:754, :798). It multiplies the on-time-probability gain (`L/v5/cf_planner.py:682`).
- The predicted next-question TIME otherwise only feeds the recorded `horizon_s`. It is an elapsed-fraction proxy, not a probability fitted to arrivals.

### 4. Over-length threshold, B7 alerts, eager warming and `_qp`

**Threshold is 32,768 tokens only in full-memory cells; it is 31,472 in half-memory cells. Confidence HIGH.**

- Rule: reject if `readiness_tokens > CL.limit_tokens()` (strictly greater), recall/assistance only (`L/hybrid/hybrid_arm.py:428-438`).
- Limit = the LAST `--max-model-len` in the server argv (`L/context_limit.py:15-27, 68-104`). Cell headers `context_limit.context_limit_tokens`: full 32,768; half 31,472 (second flag appended).
- Applies to the covex-v6 arms (`L/arm_names_v6.py:39, 158-165`), including cand-tl and the eager arm; counter `over_limit_infeasible` at n32 s4/s5/s7 is 0 / 1 / 18 in both full and half (largest 34,051 and 52,861 tokens). B7 and Mooncake carry no such counter.
- Base paper text should say "the server's configured context limit (32,768; 31,472 in the half-memory condition)".

**"EDF + feasibility (B7) sends every alert frame to the cloud": TRUE of the policy's request, FALSE of what was sent. Confidence HIGH.**

- Policy: every stream marked "cloud" every epoch (`experiments/orchestration/baselines/constructed.py:163-194`, :192-193); recall is CLOUD / DEFER / REJECT by estimate against slack.
- Executed: the 1,200 GPU-s budget stops it. Alerts charged: n20 s4 13,326 of 15,673 (s5 13,665, s7 13,970 charges); n32 s4/s5/s7 13,168 of 25,485, 13,636 of 25,513, 13,870 of 25,469. Outcome rows with a delivered cloud answer are fewer still (n20 s4 7,730; n32 12,553 / 12,606 / 12,541).
- Safe wording: "B7 requests the cloud for every alert frame; the shared GPU budget then refuses the rest once exhausted."

**Eager warming uses uplink question priority, like full COVEX: YES. Confidence HIGH.** Headers of all 6 `covex-v6-fair-final-r1-simplewarm` cells in `Fig7_a.rows.json` (n32, s4/s5/s7, full and half) have `uplink_question_priority: true`; so do all 6 cand-tl cells. The Base, + Evidence and Mooncake cells in the same panel have no such header field and no `_qp` tag. So the eager arm vs COVEX contrast is matched on `_qp`; COVEX vs + Evidence is not (`_qp` changes together with the planner).

### 5. What the testbed link emulates

**A constant added one-way delay on the uplink, applied in the client software; no tc/netem, no Mininet-WiFi, no rate cap, loss or jitter. Confidence HIGH.**

- `research/d356_reports/live_latency_sweep.md:3-11, 68-76`: per level (20, 44.8, 250 ms RTT) each client host (three Orins and the A6000 host of the 13 virtual devices) delays every outbound data message by `target RTT - measured floor p50`; `d_down = 0`; "The H100 was not shaped"; "No `tc`/netem was used". Registration and the final done message are not delayed. Verified RTT p50 within 5 percent of target (table at :79 on). Raw lab LAN underneath.
- Client code: `origin/live-experiment-d356:experiments/realnet/device_agent.py:146-151, 222-232` (one timer thread, release at offer time + delay, FIFO order kept); flags `--added-delay-up-ms` / `--added-delay-down-ms` (:689, :692), passed by `stage1_launch.sh:49,59` and `stage2_launch.sh:65,72`. Virtual devices: `emulated_fleet_client.py:104-120`.
- What the coordinator and the in-process twins are told: the level's RTT and uplink = downlink = 1e6 Mbit/s (`experiments/realnet/mnwifi_profiles.py`, profiles `sweep-20ms`, `sweep-250ms`, `wifi6-8clients-delay`, about :91-120; `run_live2_real.py:872, 894-905` `--uniform-link-rtt-ms`, on the live branch / cell commits, not on origin/main).
- Bandwidth cap: NONE configured on either side. The only limit is the physical LAN path; its capacity is NOT ESTABLISHED from these records.
- Mininet-WiFi / tc: `mnwifi_profiles.py:190` `tc_commands` can generate netem + tbf commands, but the only callers found are tests; the file name and the `mnwifi` fields in resolved cell configs are not evidence of use. `research/prereg_studyrealnet_2026-11-30.md` D-L4 (:19) and :24, :65: stages 1 and 2 unshaped by tc, Mininet-WiFi excluded, NetWaggle deferred to a later stage. Server side: no shaping found in the notes, launch scripts or server code searched; there is no system-level `tc qdisc show` capture that I found, so absence on the hosts rests on the notes (Jetson kernels lack netem, no passwordless sudo).
- Paper impact: a "Links emulated via Mininet-WiFi" label is wrong (already flagged at `research/d356_reports/a7_paper_numbers.md:36`). "Emulated wireless link" (`figures/paper/selected_v4/latex/FIGURE_KEY_v416.md:70`, figs branch) should read as "constant added uplink delay at three RTT levels, no throughput limit".

### Corrections and additions to earlier answers

1. Path error in `q4_q10.md` (Q5) and my earlier report: the in-time readers are in `experiments/analysis/episodic/episodic_lib.py`, not `L/episodic_lib.py`.
2. "120 s horizon is recorded only" holds for cand-tl only. The Fig 7a eager-warming arm uses it as a candidate filter.
3. Alert send-order accuracy constants: refine to "a correctness-advantage factor in the candidate's own third-level order key; no effect among alerts (common constant); can only reorder recall against assistance within an epoch; never scales a displaced query's loss".
4. The over-length threshold is not 32,768 everywhere (31,472 in half memory).
5. The shared budget is a binding constraint for B7 and, late in n32 full memory, for Base, and the COVEX arms are priced differently (uncached-only per token) from Base and B7 (table price). Any text calling the budget non-binding or identically priced across arms needs this qualifier.

### Notes added by the main session

- Corrects Part 2: the in-time readers are in experiments/analysis/episodic/episodic_lib.py. The statement that the 120 s horizon is only recorded holds for cand-tl, not for the eager-warming arm.
- research/d356_reports/a1_baselines.md (sections 0 and 7) records that Mooncake, LLF and COVEX are never refused under the budget; the three plotted baselines are never refused at n16, n20, n24 or in the deadline, half-memory, composition and outage cells; only the confidence cascade at n32 is (last 112 to 249 s). It also records that the two price rules agree within 4 percent per engine-computed token on non-refused cells.
- User ruling 2026-12-03: the paper keeps first-token scoring for assistance.
