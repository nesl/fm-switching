# Seed-7 outage placement record (D347 rule, B5)

STATUS: computed on flash, CPU only, nothing pushed. Agent verdict: result deterministic, but see AMBIGUITY FLAG (caller decides).

## Rule (loop log lines 832 / 860 / 1006 on origin/main, re-read; same text as the seed-5 record at line 1401)
n20 `_c3-11-2`, k14, d300 (300 s), 1,200 s, buffered semantics. t0 grid 0 to 750 s, 0.5 s steps, 1,501 candidates (>= 150 s after R = t0 + 300).
Q = victim-robot questions in [R+10, R+120] whose session was interrupted by the outage (a session with a history_batch in [t0, t0+300)).
Constraint: 0 over-limit asks (history at ask + question-text bound (chars/3 + 20) > 32,768 tokens, over all interrupted-session asks at or after R).
Choose max Q among t0 with 0 over-limit asks; tie-break EARLIEST t0. Tag = t0 x 10 as integer.

## Inputs
- Fleet files: `git archive origin/main experiments/orchestration/live2/fleet experiments/orchestration/live2/ss_format.py` (+ baselines, lib for imports) at origin/main 9ab1dfab78dca447067620f08b5ca9286257de37 (git fetch at run time); last commit touching fleet/trace.py and data_sources.py: 50625e0e. Fleet dir identical to the seed-5 agent's tree except one added test file.
- Results inputs (D14b Nexar trace etc.): symlink to the d300 scratch tree results (same as seed-5 agent).
- Seed-7 trace: no file; generated in memory: `lib.base(7)` = `trace.generate_trace(seed=7, n_devices=20, ratio="3:11:2", run_s=1200.0, mode="A", robot_question_set="lh_req", ss_question_set="ss2", dashcam_format="epg", dashcam_min_frames=3, robot_upload="per-frame", robot_reask_mean_s=30.0)` with `DS.ROBOT_DEADLINE_S = 3.0`. Default SS format (FM_SS_FORMAT unset); placement uses robot records only.
- Scripts: provenance/search.py, provenance/lib.py (identical to seed-5 agent's), provenance/run7.py (loop + CSV dump; run `PYTHONPATH=. python3 run7.py 4 5 1 7`).

## Reproduction (before trusting s7)
| seed | maxQ (0 over-limit) | chosen t0 / R | ties | t0 values with any over-limit | committed |
|---|---|---|---|---|---|
| 4 | 46 | 622.0 / 922.0 | 3 (622.0, 625.0, 625.5) | 0 | 622.0, Q 46, 3 ties: REPRODUCED |
| 5 | 29 | 401.0 / 701.0 | 2 (401.0, 401.5) | 0 | 401.0, Q 29, 2 ties: REPRODUCED |
| 1 (extra) | 50 | 448.0 / 748.0 | 1 | 587 | 448.0, Q 50, 587: REPRODUCED |
| 6 (extra) | 37 | 736.0 / 1036.0 | 14 | 0 | t7360, Q 37, 14 ties: REPRODUCED |
| 2 (extra) | 20 | 702.5 | 9 | 1403 | t7025: REPRODUCED |
| 3 (extra) | 35 | 723.5 | 1 | 1447 | t7235: REPRODUCED |

## Result, seed 7
- Q = 29 at chosen t0 = 741.0, R = 1041.0 (159 s remain after R; the grid end is t0 = 750). Tag `t7410`. Key tag `evid-t7410`.
- Ties at max Q 29 with 0 over-limit: 3 values, 741.0, 741.5, 742.0 (contiguous). Neighbours 740.5 and 742.5 have Q 28.
- Over-limit asks at chosen t0: 0 (max prompt bound 26,646 tokens). t0 values with any over-limit ask: 1,234 of 1,501.
- Cross-check: lib.gen(7, 741.0, 300) generates the trace (14 victims, t_start 741.0, t_end 1041.0); the search evaluation at 741.0 gives Q 29, pre10 3, [R+120,R+300) 12, whole post-R 44, during-outage asks 56.
- Unconstrained max Q = 35 at t0 297.5 to 303.0+ (13 over-limit asks each): excluded by the constraint.

## AMBIGUITY FLAGS (the rule's own selection is deterministic; flags are for the caller)
1. The constraint binds hard at s7 (unlike s4 and s5): unconstrained max 35 vs constrained 29. Same as s1, s2, s3 precedent (D351 accepted those).
2. Q = 29 is also reached by 46 other t0 values (262.0 to 272.5, 325.5 to 328.0, 332.5 to 334.0, 350 to 367, 447.5 to 449.0) that all have over-limit asks (8 to 14) and are excluded; so distinct t0 values share the max Q with different over-limit status. Under the rule they are not candidates. Among constrained candidates the maximum is unique as a value (29) with a 3-point tie 741.0 to 742.0.
3. Boundary: 741.0 is 9 s from the grid end (750), not within 1 s; R margin 159 s vs 150 s requirement (9 s slack). The plateau sits in the last 10 s of the grid, so the optimum is near the boundary of the search region (Q falls to 26 at 750.0).
4. Q is low (29, same as s5) but above the stop level 15.

## B5 key lines, seed 7
```
covex-v6-fair-final-cand-tl 20 7 _c3-11-2_L3_epg_rq30_out-k14-d300_evid-t7410_link_qp_d356
mooncake-v3 20 7 _c3-11-2_L3_epg_rq30_out-k14-d300_evid-t7410_link_d356
confidence-cascade 20 7 _c3-11-2_L3_epg_rq30_out-k14-d300_evid-t7410_link_d356
llf 20 7 _c3-11-2_L3_epg_rq30_out-k14-d300_evid-t7410_link_d356
```

## Files
per_t0_table_s4_s5_s7.csv (t0, Q, over_limit_asks per seed, 1,501 rows); table_s{4,5,7}.csv; provenance/{search.py,lib.py,run7.py}.
