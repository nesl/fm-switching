# D356 n32 main-evaluation table, seed 4 (n32, `_L3_epg_rq30`, 1,200 s): 15 arms (14 baselines plus COVEX)

COVEX (`covex-v6-fair-final-cand-tl` with `_qp`) and the 14 baselines, one cell each: the five fleet-sweep cells of seed 4 (cand-tl, mooncake-v3, confidence-cascade, llf, simplestream; the B3 n32 cells, run on queue A) and the ten n32 main-eval cells added by the user's addendum (mooncake, mooncake-v2-dedup, eco-llm-slo, streamscout-prompted-uni25, b7-edf-feasibility, always-cloud-fcfs, kvflow-prefetch-livefix-v3, attentionstore-prefetch-livefix, edf, lmcache-v3; run on queues A and B, 23:26 to 01:32 host time, 2026-11-30/12-01). Same configuration as the B3 cells (format B, FAIR v2, text log on, per-action fix ON, 1,200 s, same trace and fairness digest `digests_equal` true in every cell, source agreement OK). Scores: `figdata.cell_core`; pooled = robot + SS correct-by-deadline over 954 units (242 robot + 712 SS); device-only floor 441. **Single seed, one run per cell, no confidence intervals.** Dashcam = on-time attainment per episode, beside the pooled score.

| arm | robot | SS | pooled | gain over device | dashcam | n_err | what the errors are |
|---|---|---|---|---|---|---|---|
| cand-tl (COVEX) | 121/242 | 411/712 | 532 | +91 | 0.212 | 2 | error types not recorded (n = 2) |
| mooncake-v3 | 71/242 | 377/712 | 448 | +7 | 0.004 | 4 | error types not recorded (n = 4) |
| confidence-cascade | 73/242 | 371/712 | 444 | +3 | 0.009 | 0 | |
| llf | 71/242 | 370/712 | 441 | +0 | 0.004 | 1 | error type not recorded (n = 1) |
| edf | 71/242 | 370/712 | 441 | +0 | 0.004 | 0 | |
| attentionstore-prefetch-livefix | 71/242 | 370/712 | 441 | +0 | 0.001 | 360 | ReadTimeouts |
| mooncake | 71/242 | 369/712 | 440 | -1 | 0.004 | 4,346 | ReadTimeouts |
| mooncake-v2-dedup | 71/242 | 369/712 | 440 | -1 | 0.004 | 4,563 | 4,561 ReadTimeouts + 2 ReadErrors |
| streamscout-prompted-uni25 | 71/242 | 369/712 | 440 | -1 | 0.004 | 2,689 | ReadTimeouts |
| b7-edf-feasibility | 71/242 | 369/712 | 440 | -1 | 0.004 | 3,772 | 3,768 ReadTimeouts + 4 ReadErrors |
| always-cloud-fcfs | 71/242 | 369/712 | 440 | -1 | 0.004 | 2,175 | ReadTimeouts |
| lmcache-v3 | 71/242 | 369/712 | 440 | -1 | 0.004 | 2,138 | ReadTimeouts |
| simplestream | 71/242 | 368/712 | 439 | -2 | 0.004 | 1,984 | error types not recorded here (the n24 seed-7 cell of this arm: 1,988 ReadTimeouts) |
| kvflow-prefetch-livefix-v3 | 71/242 | 368/712 | 439 | -2 | 0.004 | 1 | ReadError |
| eco-llm-slo | 71/242 | 369/712 | 440 | -1 | 0.004 | 1,247 | ReadTimeouts 1,222 + ReadErrors 25 (the rerun on the fixed tree, see the note below) |

COVEX gain over the best baseline: +91 / +7 (mooncake-v3) = 13.0 (seed-4 B3 n32: the same cells).

## Reading (single seed; no CIs)
- At n32 on seed 4 every baseline sits at the device-only floor: pooled gain between -2 and +7, dashcam 0.001 to 0.009 (the device answers are all they deliver); COVEX is +91 pooled with dashcam 0.212. The 12 scored baselines are within 9 pooled points of each other, so their ranking at this load is within noise of one another.
- Nine baselines are in a queue collapse (first-token medians from about 15 s at minute 0 to hundreds of seconds from minute 3; ReadTimeouts and abandoned requests dominate the error counts); edf and attentionstore also overload but with far fewer requests (edf: 3,156 rows, first-token about 2 s; attentionstore: 7,809 rows, 14 s at minute 0, nothing finishes after minute 3); confidence-cascade and llf have 0 and 1 errors (no timeout storm in the error counts; their queueing was not tabulated here).
- No HTTP 400 over-context refusal at n32 on seed 4 (edf's request volume is low; the always-cloud-fcfs, attentionstore, lmcache-v3 and kvflow 400s at n16 seed 7 did not occur).
- **Wall times:** every cell 21.3 to 21.5 min (the harness cuts at 1,200 s); no cell above 30 min; eco-llm-slo's two crashed runs ended at 17.2 and 19.1 min (no result). Lateness: p99 0.16 to 0.17 ms in every cell; the largest single events were 1,148.9 ms (always-cloud-fcfs, run clock 441 s), 890.9 (streamscout, 543 s), 831.8 (attentionstore, 323 s) and 436.2 (b7-edf-feasibility, 216 s): all valid under the p99 bar, cause unknown.
- Queue A and queue B ran concurrently throughout; start checks exempted each other's tree.

## Gaps
- eco-llm-slo has no seed-4 result (deterministic coordinator crash at n32); seeds 5 and 7 are queued (the user's decision on those two cells is pending); single seed; no CIs; the 3-seed table follows when seeds 7 and 5 are in.

## Update (2026-12-01 17:43 host time): eco-llm-slo n32 seed 4 now has a result
The two earlier runs of this cell crashed (`RuntimeError: dictionary changed size during iteration`, `share_admission.py:148`; the crashed runs are kept as `..._d356_crashed_a` and `..._d356_rerun_crashed_a`). The harness bug was fixed (commit 85554e20, `WTracker.items` retries the copy; no policy change) and the cell was run again on the fixed tree (whole experiments tree c6fdb88403b1; all other cells of this table ran on tree 0acf14d44fc3). The new run is valid (digests equal, SA OK, no traceback; wall 21 min 27 s; 15,818 requests, 10,744 http 200, 3,827 abandoned at the cut, 1,247 errors, 0 HTTP 400; first-token median 11.2 s at minute 0 and 544 s at minute 6; lateness p99 0.159 ms, max 529.5 ms). Its score: robot 71/242, assistance 369/712, pooled 440, gain -1, alert attainment 0.004: at the device-only floor like the other collapsed baselines. The table row above is this run; the original text of this report is otherwise unchanged (the earlier sentence that the cell has no result no longer holds).
