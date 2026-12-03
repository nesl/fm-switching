# Data checks before the rebuild (seed 4, n32 unless stated; origin/main sha is in each rows.json)

## 4a. N6 residency belief against the engine cached fraction (N6 is on HOLD)

What the first proxy compared (the one that gave correlations 0.10 at n16 and -0.25 at half memory): for each recall request of COVEX, the tier probability believed_dist.gpu from the last record of residency.jsonl at or before request.jsonl t_submit, for the same session_id, against request.jsonl cached_fraction (cached_tokens divided by prompt_tokens) of that request. Problems found.
- residency.jsonl is sampled sparsely. Records per session come about every 46 s plus event times. At the recall requests the last record is a median 35.5 s old (n16) and 38.7 s old (half memory), up to 178 s. So the belief used was not the belief at decision time.
- believed_dist.gpu is a tier label (almost always exactly 0 or 1), compared with a token fraction of the whole prompt. Different quantities.
- Times do not align, for the reason above. The submit time of the request is 0.03 s after the release_recall decision (median), so the decision-time belief is the right one.

The belief at decision time is in decision.jsonl (kind release_recall, decision_id equal to request.jsonl decision_id), key belief.gpu_tokens_by_session[session_id] with host_tokens_by_session and cold_tokens_by_session beside it. Compared in token units with request.jsonl cached_tokens for the same request, the scope still differs. Results (128 requests n16, 103 half memory).
- n16: correlation 0.69. Median believed GPU tokens 5,120 against median engine cached tokens 12,784 and median prompt 14,206. Median absolute error 8,519 tokens. Belief GPU above zero in 99% of requests, engine cached above zero in 100%.
- Half memory: correlation 0.38. Median believed 4,096, median cached 11,504, median prompt 12,859. Belief above zero in 86%, engine in 97%, agreeing on the sign in 83%.
- The belief fraction of the prompt against the engine fraction correlates -0.15 and -0.17 (belief GPU tokens divided by prompt tokens), so the belief does not scale with the prompt.
Reading. The belief tracks the evidence pieces COVEX released while the engine caches whatever prefix of the whole prompt it still holds, so the belief is far below the engine value. Whether the two quantities cover the same prefix is not established and I did not verify it in the arm code. N6 is rebuilt with the decision-time comparison in token units, kept in figures/paper/final, tagged HOLD in INVENTORY.md and left out of GALLERY.pdf.

## 4b. First-token time per minute, n32 seed 4

Definition used by S6_2(a), F_collapse_timeline, E3 and F6: for each minute m, the median of t_first_token minus t_submit (request.jsonl) over requests with t_submit in [60m, 60m+60) that received a first token. Requests with no first token (abandoned or unfinished) are excluded. Cascade has 1,815 such requests, all submitted from about minute 12 on, so its curve stops at minute 12. Using the minute in which the first token arrived instead gives nearly the same values for Mooncake, COVEX and LLF and lets the cascade continue to 416 s at minute 19.

Median first-token time in seconds by minute 0 to 19 (submitted-in-minute definition).
- Mooncake: 0.94, 3.79, 3.74, 3.57, 3.62, 4.21, 4.00, 3.90, 3.79, 3.78, 4.07, 4.02, 3.96, 3.78, 4.16, 4.04, 4.62, 3.75, 3.98, 4.10
- COVEX: 0.41, 0.33, 0.40, 0.47, 0.42, 0.42, 0.42, 0.59, 0.44, 0.50, 0.41, 0.49, 0.57, 0.70, 0.57, 0.48, 0.53, 0.53, 0.50, 0.42
- Confidence cascade: 0.58, 1.24, 11.27, 28.64, 36.08, 46.31, 94.93, 109.95, 164.31, 237.01, 291.07, 366.45, 415.50, then no answered requests
- LLF: 0.65, 2.15, 2.04, 2.39, 1.92, 1.91, 2.15, 2.08, 2.03, 2.22, 2.21, 2.23, 1.84, 2.36, 2.19, 2.64, 2.22, 2.09, 2.41, 1.84
Requests submitted per minute for Mooncake: 276 in minute 0 and 91 to 107 afterwards.

Answer. Mooncake's queue is already about 4 s in minute 1 (3.79 s, up from 0.94 s in minute 0) and then stays flat between 3.6 and 4.6 s for the rest of the run. It does not grow. Only the confidence cascade grows (0.6 s to 415 s by minute 12). LLF is flat near 2 s. The paper text that says the baselines' queues grow is true for the cascade and not for Mooncake or LLF at n32 seed 4.

## Deadline tag _L<s>

The tag changes the RECALL deadline only. Evidence.
- experiments/orchestration/live2/run_live2_real.py:100 defines --robot-deadline-s and lines 290 to 291 add the suffix _L<s> to the cell name from it.
- experiments/orchestration/live2/fleet/trace.py:925 and :1023 set deadline_s=DS.ROBOT_DEADLINE_S on the robot (recall) questions, with data_sources.py:46 ROBOT_DEADLINE_S = 3.0 as the default.
- Assistance queries keep deadline_s=float(l_ss_s) at trace.py:773, with DEFAULT_L_SS_S = 2.0 at trace.py:140. Alerts use DS.NEXAR_DEADLINE_S (trace.py:704), 1 s.
- Measured in outcomes.jsonl of the seed-4 cells: L1.5 cell recall deadline 1.5 s (132 queries), assistance 2.0 s (357), alert 1.0 s; L3 cell 3.0, 2.0, 1.0; L5 cell 5.0, 2.0, 1.0. cell.json score.assistive_value.deadline_s is 2 in both L1.5 and L5 and score.sweep[0].L_rob is 1.5 and 5.
Consequence. The axis of S6_4, E6 and F10 is labelled "Recall deadline (s)". The statement in research/d356_reports/s4_B7.md that the deadline is applied to robot and SS is wrong for the SS (assistance) side, whose deadline stays 2 s. Small assistance score changes across L (214 to 215 for COVEX, 210 to 206 for Mooncake) come from load and queueing, not from a deadline change.

## Planner-removal arm (S6_6, E2 panel b)

covex-v6-fair-final-loo-noplantl is defined in experiments/orchestration/live2/arms_v6loo.py. Lines 100 to 110: make_rung3 with the cand-tl flags (predictive_belief, book_belief, la_arrival, engine_resync, pb_wire_tokens, pb_host_engine_model, pb_touch_guard all True, set at lines 49 to 50) plus plan_state=False, offload_controls=True, touch_requests=True, state_priced_costs=True, belief_apply=True. The read-back expectation is line 59: only plan_state differs from cand-tl. pb_touch_guard stays declared True but is unreachable because the touch step runs only from the KEEP_GPU_WARM handler whose only producer is the planner (docstring lines 13 to 22). So the arm removes the state planner and, as a consequence, the touch latch guard (tl). It keeps belief, booking, load-aware admission, offload controls, touch requests, state-priced costs and belief apply. Owner ruling: the touch-latch fix (tl, D330) is a correctness fix to the refresh guard, not a separate mechanism, and the guard is reached only through the planner. The figure label is "Without the evidence planner" and the caption and rows.json note say that the refresh guard and its latch fix go with the planner.
The admission arm (loo-noadm, lines 90 to 96) sets only la_arrival=False. The query-first uplink arm is the cand-tl arm run without the _qp tag.
