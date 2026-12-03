# A3: what is the oracle behind "94% of the oracle" (reviewer Q4)

Offline CPU analysis. Repo state origin/main b6a955f3f1c38cb4cfc6044faf4cbb3a664a0e29. No E-id row exists for this review analysis (not registered; flag). No file in the repo was changed.

## STOP: the abstract's 94% has no supporting definition that matches the sentence

The paper says (abstract) "COVEX attains 94% of the oracle's correct-by-deadline responses, 2.7x that of the strongest ... baselines" and (contributions) "Across fleets of 16 to 32 devices, COVEX attains 94% of the improvement of an ideal-resource oracle and 2.7x ...". The paper text contains no definition of the oracle (searched paper.txt for oracle, ideal, bound; observed, not exhaustive over figures).

Two committed artefacts give 0.94. Which one the author used cannot be determined from the repository (UNVERIFIED). Neither supports the sentence.

| | source A, StudyORACLE feasibility (2026-11-25/27) | source B, A2 empirical ceiling (2026-11-30) |
|---|---|---|
| file | research/study_oracle_feasibility.md s4 and s7; results/orchestration/live2/oracle/oracle_results.json; script experiments/analysis/oracle/oracle_bootstrap.py + bound_scope.py | research/d356_reports/a2_ceiling_final/ (ceiling_report.md, ceiling_final.py, cell_sets.txt) |
| number | 0.9438 pooled FAIR share, CI [0.901, 0.974] (read from committed JSON, not rerun) | 0.944 at seed 4 n20, (339-272)/(343-272) = 67/71 (reproduced here) |
| definition | share of EXPECTED accuracy gain (flat per-type table, not realised correctness) against an ideal-resource bound that serves every recall and assistance query from the cloud with history, on time, no capacity | share of gain over device-only against the count of units some committed cell answered correctly FROM THE CLOUD; units where the device is right and the cloud wrong are not credited to the ceiling |
| cells | covex-v6-fair-final (rung 3, a predecessor, not the paper's COVEX), n16, 1x, seeds 4 to 7, pre-D356, v1 table | D356 cells, cell set fixed per condition (n16 19 and 18, n20 5, n24 5, n32 9 and 8), seeds 4 and 5 only |
| current D356 (seeds 4,5,7)? | No | Partly (seeds 4,5; no seed 7) |
| alerts | excluded | excluded |

Conflicts with the sentence:
1. "ideal-resource oracle" is source A's wording; source A is not the current policy or cells, and its own file says the n20/n32 shares are far lower on the old cells (rung 3 pooled FAIR 0.481 at n20 c3-11-2 and 0.165 at n32 c3-11-2, seed 4, a different mix).
2. "correct-by-deadline responses" is not what A measures (expected values). Its realised (HINDSIGHT) share on the same cells was 0.475.
3. "Across fleets of 16 to 32 devices" is false for B. Reproduced B values: seed 4 n16/n20/n24/n32 = 0.794 / 0.944 / 0.943 / 0.791, seed 5 = 0.550 / 0.829 / 0.892 / 0.949 (all 8 reproduced exactly: ceilings 309,343,443,556 and 290,322,417,522). The main-session pointer is confirmed.
4. B is not an oracle or an upper bound. It is a lower bound on a ceiling that depends on which cells are pooled. At n20 seed 4, 54 of the 98 robot cloud-correct units in the five-cell union come only from COVEX. With only the five plotted arms at n32 seed 5 the ratio is 1.094 (COVEX exceeds the "ceiling"). Pooling all valid cells moves n20 s4 from 0.944 to 0.870 and n32 s4 from 0.875 (5 arms) to 0.784. (Adding the other ten teaser arms alone leaves n20 s4 at 0.944.)
5. The proposed definition (task (b)) conflicts with both. It is realised, per query, and keeps a correct device response. It gives 0.29 to 0.50, not 0.94. A2 had already flagged this as its "option B" (0.45 to 0.49 on seed 4) before the user ruled for option A.

Changing 94% changes a committed paper number, so no replacement is applied. User decision needed.

## Proposed definition, as computed

Units: recall (robot) rows and assistance outcome rows, the same units and scorer as the figures (figdata.cell_core). Per unit, device value = device correct (recall: also device latency <= 3 s, D155; assistance: recorded device correctness, as the scorer does). Oracle gain = number of units with device value 0 whose full-evidence cloud response is correct and feasible. COVEX gain = pooled correct-by-deadline minus device-only floor.

- Cloud correctness, recall: answers from committed requests with HTTP 200 and prompt_tokens >= 0.98 x the largest prompt seen for that opportunity (and >= 2,000) over all valid cells of the same seed and fleet; correct if any such answer is correct. The answers can differ between cells on 0 to 5 units per condition; "all agree" and "majority" variants move the oracle by at most 2 units.
- Cloud correctness, assistance: recorded per-question 32B answers (results/casestudy/study_ss2/*_cloud32b.json via ss2_correctness), as the scorer.
- Feasibility "alone, uncontended, warm": NO committed per-query profile exists for recall. Evidence used: a full-evidence answer of that opportunity was delivered within 3 s (assistance 2 s) in at least one committed cell, hence under load. This assumes removing load cannot slow a request. "observed feasible" counts only these. "all feasible" also counts the 1 to 8 units per condition never observed on time. The truth under the definition lies between them. "All feasible" is the expected side, since StudyORACLE feasibility found 0 recall rows infeasible at the warm tier (0.38 to 0.87 s first token, an interpolated cost model, not used here as evidence).
- Alerts: excluded. The scorer reports them as per-episode on-time attainment, they have no per-query correct-by-deadline unit, the figure gains are recall + assistance only, and the committed ruling D280 dropped them from the pooled oracle share. The claim must therefore say recall and assistance.
- Recalls without any full-evidence answer: seed 7 has 16 to 22 device-wrong units per fleet whose full history is refused (HTTP 400, over the engine context limit); seed 5 has 1 unit at n24 and at n32 that no cell ever got answered. The oracle keeps the device on all of them. None of their shorter-context answers was correct.

### Per seed
| n | seed | cells pooled | floor | COVEX gain | oracle gain (all feasible / observed feasible) | COVEX/oracle (all / observed) | empirical ceiling gain, 5 plotted arms | COVEX/that | corrections kept / oracle (won) | device-right overwritten (lost) | best of 4 plotted baselines, share of oracle (all) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 16 | 4 | 42 | 241 | +54 | 112 / 109 | 0.482 / 0.495 | 66 | 0.818 | 102/112 = 0.911 | 48 | mooncake-v3 +25, 0.223 |
| 16 | 5 | 41 | 230 | +33 | 94 / 93 | 0.351 / 0.355 | 52 | 0.635 | 89/94 = 0.947 | 56 | simplestream +23, 0.245 |
| 16 | 7 | 34 | 224 | +43 | 89 / 88 | 0.483 / 0.489 | 49 | 0.878 | 86/89 = 0.966 | 43 | mooncake-v3 +25, 0.281 |
| 20 | 4 | 30 | 272 | +67 | 138 / 134 | 0.486 / 0.500 | 71 | 0.944 | 128/138 = 0.928 | 61 | mooncake-v3 +25, 0.181 |
| 20 | 5 | 15 | 281 | +34 | 116 / 113 | 0.293 / 0.301 | 41 | 0.829 | 112/116 = 0.966 | 78 | mooncake-v3 +22, 0.190 |
| 20 | 7 | 15 | 254 | +59 | 125 / 121 | 0.472 / 0.488 | 67 | 0.881 | 118/125 = 0.944 | 59 | confidence-cascade +30, 0.240 |
| 24 | 4 | 21 | 373 | +66 | 151 / 150 | 0.437 / 0.440 | 70 | 0.943 | 140/151 = 0.927 | 74 | confidence-cascade +12, 0.079 |
| 24 | 5 | 5 | 352 | +58 | 145 / 141 | 0.400 / 0.411 | 65 | 0.892 | 141/145 = 0.972 | 83 | mooncake-v3 +13, 0.090 |
| 24 | 7 | 5 | 343 | +69 | 153 / 145 | 0.451 / 0.476 | 79 | 0.873 | 143/153 = 0.935 | 74 | mooncake-v3 +11, 0.072 |
| 32 | 4 | 34 | 441 | +91 | 207 / 204 | 0.440 / 0.446 | 104 | 0.875 | 167/207 = 0.807 | 76 | mooncake-v3 +7, 0.034 |
| 32 | 5 | 27 | 424 | +93 | 189 / 186 | 0.492 / 0.500 | 85 | 1.094 | 178/189 = 0.942 | 85 | mooncake-v3 +1, 0.005 |
| 32 | 7 | 26 | 423 | +69 | 177 / 173 | 0.390 / 0.399 | 78 | 0.885 | 150/177 = 0.847 | 81 | mooncake-v3 +9, 0.051 |

### Three-seed means (seeds 4, 5, 7)
| n | mean gain | mean oracle gain (all) | COVEX/oracle, mean of seed ratios (all / observed) | ratio of mean gains (all / observed) | corrections kept, pooled 3 seeds | empirical ceiling 5 arms, mean | empirical ceiling all pooled cells, mean |
|---|---|---|---|---|---|---|---|
| 16 | 43.3 | 98.3 | 0.439 / 0.446 | 0.441 / 0.448 | 277/295 = 0.939 | 0.777 | 0.709 |
| 20 | 53.3 | 126.3 | 0.417 / 0.429 | 0.422 / 0.435 | 358/379 = 0.945 | 0.885 | 0.856 |
| 24 | 64.3 | 149.7 | 0.429 / 0.442 | 0.430 / 0.443 | 424/449 = 0.944 | 0.903 | 0.886 |
| 32 | 84.3 | 191.0 | 0.441 / 0.448 | 0.442 / 0.449 | 495/573 = 0.864 | 0.951 | 0.818 |

All 12 fleet-by-seed cells: COVEX/oracle mean 0.431 (all feasible), range 0.293 to 0.492; observed-feasible mean 0.442, range 0.301 to 0.500.

Teaser pairing (n20, seed 4): COVEX +67 of an oracle gain of 138 (all) or 134 (observed) = 0.486 to 0.500. Mooncake +25 = 0.181 to 0.187. The 2.7x (67/25 = 2.68) is a ratio of gains and does not depend on the oracle definition. It is a seed-4, n20 value. The three-seed n20 ratio of means is 2.46 (research/d356_reports/n20_teaser_3seed.md), n16 is 1.8 and n32 15 in the paper's s5.3, so "2.7x across fleets of 16 to 32" is also not what the cells show (paper-consistency item).

Variant "any context" (recall correct in any cell with any context sent, a looser oracle): COVEX/oracle n16 0.412, n20 0.412, n24 0.425, n32 0.431 (means of seed ratios).

### Why it is about 0.44 and not 0.94
Observed counts at n20, three seeds: COVEX corrects the device on 358 units and replaces a correct device response with a wrong cloud response on 198. The oracle corrects 379 (all feasible) and never loses. So COVEX keeps 0.945 of the oracle's corrections (0.939 at n16, 0.944 at n24, 0.864 at n32), but its net gain is 0.42 of the oracle's. The gap is mostly knowledge of correctness, which no causal policy has, and the scorer's rule that an on-time cloud response replaces the device response. The corrections share is a recall-like quantity that ignores harm (a policy that always answered from an unlimited cloud would score 1.0), so it can only be quoted together with that statement. I cannot tell whether it is related to the abstract's 94%; no committed file computes it.

### Total correct responses (not gain)
Read literally, "94% of the oracle's correct-by-deadline responses" is a ratio of totals. COVEX/oracle totals (all feasible, three-seed means): n16 0.833, n20 0.815, n24 0.831, n32 0.828. Device-only alone reaches 0.703, 0.680, 0.704, 0.692 of the oracle total.

## The FAIR definition (source A family) applied to the current D356 COVEX cells
Computed here for comparison only. This is a NEW application, not a committed result. v2 table (the harness env of D356 cells is FAIR_TABLE v2; constants are pre-D356 dev values, frozen), over-32k rows excluded as in oracle_bootstrap.py.

| n | s4 | s5 | s7 | mean (v2) | mean (v1) |
|---|---|---|---|---|---|
| 16 | 0.958 | 0.978 | 0.896 | 0.944 | 0.938 |
| 20 | 0.924 | 0.964 | 0.893 | 0.927 | 0.919 |
| 24 | 0.944 | 0.952 | 0.885 | 0.927 | 0.920 |
| 32 | 0.770 | 0.848 | 0.779 | 0.799 | 0.783 |

It supports about 0.93 to 0.94 at 16 to 24 devices and 0.80 at 32, as an EXPECTED-accuracy share. It essentially credits on-time service with history at a flat rate and cannot see the 198 harmful replacements as unit-level events. It does not measure correct-by-deadline responses.

## (d) What the paper can claim
- Recommended (proposed definition): COVEX attains about 42% of the hindsight oracle's gain at 20 devices and 44% at 32 devices (three-seed means; per-fleet means 0.42 to 0.44 over 16 to 32; seed 4 at 20 devices 0.49).
- If the authors want a high number, the only one I can state precisely on current cells with realised correctness is the corrections share: 94% at 16 to 24 devices and 86% at 32, stated with the net share beside it.
- Not claimable: 94% of correct-by-deadline responses, or 94% of an ideal-resource oracle across 16 to 32 devices.

Setup sentence (one sentence, paper register):
"As a reference we compute a hindsight oracle that knows the correctness of every response and replaces the on-device response of a recall or assistance query with the cloud response only when the cloud response from the full evidence is correct, the on-device response is not, and the cloud serving that query alone with its evidence resident would deliver it before the deadline."

Paper-ready summary:
"We compare COVEX with a hindsight oracle that uses the cloud response only when it corrects the on-device response and can arrive before the deadline on an uncontended accelerator. Over recall and assistance queries and three workload seeds, COVEX attains 42% of the oracle's gain over the on-device configuration with 20 devices and 44% with 32 devices. With 20 devices it delivers 94% of the responses with which the oracle corrects the device, and the difference in net gain arises largely because COVEX cannot know in advance whether a cloud response will be correct."
(The last clause is an interpretation of observed counts, not a controlled test.)

## What is missing / possible run R3
Not needed to settle the claim: the unobserved feasibility moves the ratio by at most 0.025 (seed 7, n24). Needed only to satisfy the definition literally: an end-to-end latency for each recall opportunity served alone with its full history resident, on the same engine and link. No committed file has it per query (StudyR1 and StudyR5 use different history representations; costs.py is an interpolation). Minimum R3 set: the never-on-time cloud-correct recall units (opportunity ids per seed and fleet in extra.log, 1 to 8 each, contexts about 12k to 28k tokens, best observed 3.1 to 119 s under load). One assistance unit (seed 7 n20, realworldqa/0658, never delivered in any cell) is covered by the committed one-at-a-time profile (realworldqa total <= 0.52 s, without uplink).

## Mechanism and control notes
No sweep and no causal policy claim; Steps 1 to 5 apply only partly. Controls run: device-only floor recomputed per unit equals cell_core in 12/12; COVEX pooled per unit equals cell_core in 12/12 (positive control); no 3 s-deadline cell (all arms pooled) exceeds the oracle gain in any condition (largest 110 against 207 at n32 s4). Per unit, the full-evidence oracle misses 2 to 5 units that SimpleStream gets right at n16 with reduced context (0 for COVEX, Mooncake, confidence cascade, LLF), so it is not a strict bound over context-truncating policies; the any-context variant covers this. Negative control by construction (cloud set equal to device gives oracle gain 0) was not run separately (UNVERIFIED as a run). Alternative explanation for a low share: the oracle's advantage is foresight of correctness, not scheduling; the won/lost counts support this, and no experiment here separates them further.

## Results consistency check (seven checks)
1. Cross-check: A2 ceilings and ratios reproduced 8/8 exactly (agree). FAIR oracle totals reproduce committed 67.44 (n16 s4, v1) and 75.78 / 74.13 / 95.66 / 114.68 / 144.53 (v2) (agree). Gains equal the committed teaser and n32 tables (n20 +67,+34,+59; n32 +91,+93,+69). Source A 0.9438 read, not rerun.
2. Plausibility: best observed end-to-end latency of needed units, minimum 0.19 to 0.48 s recall and 0.10 to 0.19 s assistance, medians 0.7 to 1.2 s and 0.3 to 0.6 s, includes a 44 ms RTT. Assistance minimum is below the cold one-at-a-time profile minimum (0.15 s) by under 2x (cache and format B differ).
3. Distribution: per-seed ratios reported; spread 0.29 to 0.49 (all feasible). Seed 5 n20 is low (COVEX recall gain +5 against oracle 30 observed). Max latencies up to 119 s are queueing.
4. Definitions: "oracle"/"ceiling" is used for at least four objects (FAIR ideal-resource, HINDSIGHT, A2 empirical ceiling, this one). "Full evidence" = >= 0.98 x max prompt. Assistance device correctness has no latency test in the scorer (inherited; device assistance latency not verified here).
5. Claim linkage: bears on the paper abstract/contribution claim; weakens it. CLAIMS.md and FORMULATION.md mapping not checked (UNVERIFIED).
6. Proxy validity: observed on-time under load as a proxy for uncontended feasibility (one-sided, assumption stated); committed live answers as the full-evidence cloud answer (0 to 5 disagreements).
7. Control validated: floors identical across all pooled cells of each seed and fleet; the A2 comparator was audited and found cell-set dependent.
No null result.

## Caveats
- Three seeds, one run per cell; no confidence intervals computed.
- Cell pool: every valid (err null, run_valid, digests_equal) D356 or reused cell on origin/main for seeds 4,5,7, n16/20/24/32, standard mix, any deadline or memory variant, no outage or composition cells: 295 cells (cells_used.csv). 4 excluded (3 crashed eco-llm-slo, 1 refused-start stub). Two pooled cells fail the block_score harness-env check (cand-tl gpuB n16 s4; eco-llm-slo n32 s4, 1,247 request errors); they only contribute observations. The pool sets correctness and feasibility only; scored COVEX and baseline cells are the figure cells (n16 s4 COVEX _qp_actionfix and reused mooncake-v3).
- "Best baseline" here is over the four plotted baselines only.
- Register: all counts are observed counts from full tables; oracle gains are constructed bounds.

## Commands (all python3 -I, in this folder)
extract.py (cells to cells.pkl; run twice, the second pass added the streamscout cells that a name filter had skipped), oracle.py (main tables, oracle_results.json, cells_used.csv, A2 reproduction), extra.py (teaser union, unobserved units, SS profile, FAIR on D356), totals.py (total shares, bound control), tab.py, mk.py (this report). Logs: oracle.log, extra.log. block_score.py is a copy used for cell fetch and validity; mirror/ holds the fetched cells.
