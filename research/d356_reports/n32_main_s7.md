# D356 n32 main-evaluation table, seed 7 (n32, `_L3_epg_rq30`, 1,200 s): 15 arms (14 baselines plus COVEX)

COVEX (`covex-v6-fair-final-cand-tl`, `_qp`) and the 14 baselines, one cell each: the five seed-7 B3 n32 cells (cand-tl, mooncake-v3, confidence-cascade, llf, simplestream) and the ten n32 main-eval cells (mooncake, mooncake-v2-dedup, eco-llm-slo, streamscout-prompted-uni25, b7-edf-feasibility, always-cloud-fcfs, kvflow-prefetch-livefix-v3, attentionstore-prefetch-livefix, edf, lmcache-v3; run on queues A and B, 01:29 to 03:21 host time, 2026-12-01). Same configuration as the B3 cells (format B, FAIR v2, text log on, per-action fix ON, 1,200 s, `digests_equal` true in every cell, source agreement OK). Scores: `figdata.cell_core`; pooled = robot + SS correct-by-deadline over 925 units (211 robot + 714 SS); device-only floor 423. **Single seed, one run per cell, no confidence intervals.** Dashcam = on-time attainment per episode, beside the pooled score.

| arm | robot | SS | pooled | gain over device | dashcam | n_err |
|---|---|---|---|---|---|---|
| cand-tl (COVEX) | 76/211 | 416/714 | 492 | +69 | 0.241 | 1 |
| mooncake-v3 | 54/211 | 378/714 | 432 | +9 | 0.002 | 5 |
| confidence-cascade | 57/211 | 371/714 | 428 | +5 | 0.006 | 0 |
| llf | 53/211 | 370/714 | 423 | +0 | 0.002 | 0 |
| attentionstore-prefetch-livefix | 52/211 | 371/714 | 423 | +0 | 0.000 | 604 |
| simplestream | 52/211 | 370/714 | 422 | -1 | 0.003 | 885 |
| mooncake | 52/211 | 370/714 | 422 | -1 | 0.002 | 2,903 |
| mooncake-v2-dedup | 52/211 | 370/714 | 422 | -1 | 0.002 | 3,304 |
| eco-llm-slo | 52/211 | 370/714 | 422 | -1 | 0.002 | 32 |
| streamscout-prompted-uni25 | 52/211 | 370/714 | 422 | -1 | 0.002 | 1,805 |
| b7-edf-feasibility | 52/211 | 370/714 | 422 | -1 | 0.002 | 3,763 |
| always-cloud-fcfs | 52/211 | 370/714 | 422 | -1 | 0.002 | 2,816 (1 HTTP 400) |
| kvflow-prefetch-livefix-v3 | 52/211 | 370/714 | 422 | -1 | 0.002 | 0 |
| edf | 52/211 | 370/714 | 422 | -1 | 0.002 | 3 (2 HTTP 400) |
| lmcache-v3 | 52/211 | 370/714 | 422 | -1 | 0.002 | 3,095 (2 HTTP 400) |

COVEX gain over the best baseline: +69 / +9 (mooncake-v3) = 7.7. The seed-7 n32 B3 cells are the same cells as in `s7_B3.md`; the seed-7 n32 COVEX gain +69 and mooncake-v3 +9 agree with that report.

Note: the robot and SS split of the device-only floor (423 pooled) was not tabulated here; the baselines at robot 52 and SS 370 sum to 422, one below the floor, which suggests they deliver essentially only the device answers (inference from the sums, not a separate measurement).

## Reading (single seed; no CIs)
- All 12 baselines other than mooncake-v3 and confidence-cascade sit at the device-only floor (pooled gain -1 to +0); mooncake-v3 +9 and confidence-cascade +5 are the only baselines above it; COVEX +69, dashcam 0.241 against 0.000 to 0.006 for every baseline.
- Collapse is the common state: eight baselines have thousands of ReadTimeouts or abandoned requests (queueing from minute 0: first-token medians 14 to 29 s at minute 0, 197 to 495 s at minute 3); kvflow and attentionstore finish very few requests (6,089 and 6,027 rows) and attentionstore delivers zero dashcam on time; edf is overloaded with a low request volume (3,125 rows, first-token about 1 to 3 s).
- HTTP 400 over-context refusals appear at n32 on seed 7 for the first time: always-cloud-fcfs 1 (34,109 tokens), lmcache-v3 2 (34,109 and 34,649), edf 2 (38,891 and 43,841); all on `robo004`, whose history grows past `--max-model-len 32768`. Each is a miss and the device answer stands; none changes a pooled score (those cells have robot at the floor).
- **Wall times:** every cell 21.3 to 21.5 min (the harness cuts at 1,200 s); no cell above 30 min. eco-llm-slo n32 seed 7 ran valid (no coordinator crash; the seed-4 crash is intermittent). Lateness p99 0.16 to 0.18 ms in every cell; the largest single events: 1,429.6 ms (streamscout, 582 s), 1,376.2 (b7-edf, 833 s), 948.5 (always-cloud-fcfs, 409 s), 831.8 (n32 seed-4 attentionstore), 785.8 (eco-llm-slo, 408 s), 663.3 (lmcache-v3, 301 s): all valid under the p99 bar, causes unknown. The seed-7 eco-llm-slo cell had harness submit lag up to 73 to 102 s in minute 12 (the load generator behind its schedule), reported by the H100 and not independently checked.
- Queue A and queue B ran concurrently throughout.

## Gaps
- Single seed; no CIs; the 3-seed table follows when seed 5 is in. eco-llm-slo has no seed-4 result (crash twice) but a valid seed-7 result.
