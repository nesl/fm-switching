# R3 preparation (E43): one instrumented cand-tl cell, logging only. Nothing run on a GPU.

E43 approved (provisional row on branch review-d356). The before-versus-after correction tracker was dropped by the user and is not built. Patch: E43 part of `build/deliver/e41_e43_integrated.patch`: new `live2/e43_pred_log.py` (switch `live2_pred_log`, instance attribute, default off), new `live2/arms_v6r3.py` (arm `covex-v6-fair-final-cand-tl-predlog`, same constructor flags as cand-tl, switch table read back), `live2/coordinator.py` (three guarded blocks and one writer), registration in `live2/arms.py`.

## What is logged
Sidecar `pred_log.jsonl.gz`, one row per submitted request of every kind, keyed by `request_id`:
`kind, device_id, session_id, opportunity_id, decision_id, t_submit, est_tokens, booked_uncached (u), queued_uncached_ahead (U, read before this request is added), est_first_token_s = d162_price.first_token_s(u, U), deadline_abs, p_key, p_prompt_tokens, p_shared_tokens, p_cached_tokens, p_cached_frac` (layer P, the pre-send value the coordinator already computes).
The commit step must check that the H100 result commit includes this new file.

Two facts for whoever reads the log:
- For alerts, the estimate is taken at release (wire time), the same inputs as the release re-check. Refused alerts are not submitted and stay in `release_infeasible_events`.
- For alerts, u is the newly appended frames (`B.epg_prompt_tokens(n_new)`), not a belief-corrected count. So the alert first-token estimate does not use the residency belief; the logged belief is a separate quantity. This bears on the wording of paper sections 4.3 and 4.5 (code reading, one dry row below).

## Cell (queue position 4)
`build/deliver/lists/4_e43_n32_s4.txt` (sha256 1d493525987c11ffc70dec69d4d28cfbff321f5ccb13741c2a944efc46ee7b18)
```
covex-v6-fair-final-cand-tl-predlog 32 4 _L3_epg_rq30_qp_d356
```
Reference: committed cand-tl `_qp` +91 and `_qp_aa` +93 (floor 441, n32 seed 4). E43 row: the score must match the committed cell within A/A noise (A/A difference 2).

## Mechanism verification draft (a logging run, no causal claim)
**Step 0 (invalidators).** The switch changes a decision; the sidecar is not written or not committed; the new tree differs in behaviour from the reference tree; the score differs from +91 / +93 by more than 2 points (one repeat pair is a weak noise estimate, so a miss needs a look before it is called a logging effect). Logging adds per-request work on the live path (one dict per request, no extra belief call); check lateness p99 and epoch time against the reference.
**Step 1 (chain).** None tested. The run measures predicted against measured first-token time and belief against engine cached fraction for alerts (paper sections 3.3, 4.3, 4.5).
**Step 2 (quantities, dry, qp, seed 4, n32).**
| quantity | rows | range (min / median / max) | read |
|---|---|---|---|
| alert est_first_token_s | 10,605 of 10,605 monitor rows | 0.076 / 0.101 / 0.920 s | analysis only (never read in the run) |
| alert p_cached_frac | 10,605 | 0.000 / 0.898 / 0.952, 138 distinct values | analysis only |
| recall est_first_token_s | 786 | 0.074 / 0.337 / 2.942 s | analysis only |
| piece | 275 | 0.103 / 0.293 / 2.663 s | analysis only |
All 11,666 submitted requests have a row (equal to the booking rows). No row departs from the D162 formula.
**Step 2b (switch reaches no decision, which is the requirement here).** cand-tl vs predlog: digests identical without qp (08b7933efa1a6b92) and with forced qp (52ecd30c3fcd850b); coordinator counts, arm stats and budget spend identical.
**Step 3 (traced unit, dry).** Alert request r227, device dash011, t=33.8 s: prompt 4,774 tokens, booked uncached u = 42, queued ahead U = 42, predicted first token 0.0819 s, deadline 34.648 s, belief 4,432 of 4,774 tokens (0.928). Measured time: not available dry.
**Step 4 (negative control).** Switch off: no `pred_log.jsonl.gz` is created (writer returns early) and the decision log is the cand-tl one.
**Step 5 (alternative explanations).** Not applicable to a logging run. A prediction error measured here includes upload and server effects that the first-token model omits.

## Results consistency check
Run after the live cell: match against a2 (recall and assistance error, belief error) and the committed score; alerts have no prior error value.

## Limits
The sidecar write was exercised through a stub logs object after a dry run; the real writer path in a live cell is UNVERIFIED.
