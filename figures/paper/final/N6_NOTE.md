# N6 note (HOLD)

Question. Do belief.gpu_tokens_by_session[session_id] in decision.jsonl and the engine's cached_tokens in request.jsonl cover the same prefix?

Belief scope. The value is written by experiments/orchestration/live2/coordinator.py (docstring lines 2885 to 2915, code lines 2920 to 2931). For each session with a non-zero history estimate it is min(built_tokens, est_tokens), filed under the session's current believed tier (the argmax of the belief, SessionRec.believed_tier()). So gpu_tokens_by_session[sid] is the number of this session's history tokens that the coordinator believes are GPU-resident, taken from its own count of the prefix the cloud has built (lines 2897 to 2900). It is a recording only and feeds no decision (lines 2904 to 2911). It is not the quantity arms_policy._belief_tokens (arms_policy.py:1067 to 1075), which is a different field source and is not used in this arm.

Engine scope. request.jsonl cached_tokens is the prefix-cache hit of that request's entire prompt as reported by the serving engine, which includes the whole prompt prefix (history evidence plus the question and wrapper), measured at the moment the request ran.

Observed (seed 4, COVEX, recall requests at decision time, DATA_CHECKS.md 4a). Median believed 5,120 tokens against median engine cached 12,784 and median prompt 14,206 at n16, correlation 0.69. At half memory the medians are 4,096, 11,504 and 12,859 with correlation 0.38. The belief is far below the engine value in most requests.

What I could not establish. (1) How est_tokens and built_tokens are accumulated for robot sessions, so I cannot say whether the belief omits history that the engine still holds, such as the preloaded history, or whether the belief is simply conservative. (2) Whether the engine prefix is the same session prefix, since the prompt also holds text outside the session evidence. So the two quantities are not shown to cover the same prefix and N6 stays on HOLD.
