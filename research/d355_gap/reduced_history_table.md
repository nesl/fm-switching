# Reduced-history accuracy check (cloud 32B, format B, cold prefill)

Scoring: runner calls SC.recall_letter(text)['cloud_letter'] and compares to gold MCQ letter; empty text -> 'X' (wrong). Errors (HTTP) are excluded from n and counted in n_errors. Wilson 95% CI.

## Per variant (all answered)

| variant | n answered | n_err | correct | acc | Wilson95 | acc/69 (err=wrong) | prompt tok mean/med/p90 | ttft_s mean/med/p90 | total_s mean/med/p90 |
|---|---|---|---|---|---|---|---|---|---|
| full | 66 | 3 | 37 | 0.561 | [0.441,0.674] | 0.536 | 15023.00/14033.50/24996.50 | 3.86/3.41/6.98 | 3.90/3.45/7.03 |
| recent | 69 | 0 | 14 | 0.203 | [0.125,0.312] | 0.203 | 668.14/664.00/706.60 | 0.17/0.17/0.19 | 0.20/0.20/0.21 |
| uni25 | 69 | 0 | 26 | 0.377 | [0.272,0.495] | 0.377 | 4193.80/3650.00/6532.40 | 0.90/0.76/1.45 | 0.93/0.78/1.48 |
| uni10 | 69 | 0 | 16 | 0.232 | [0.148,0.344] | 0.232 | 1755.97/1565.00/2723.80 | 0.38/0.35/0.56 | 0.41/0.37/0.58 |
| qdp30 | 69 | 0 | 26 | 0.377 | [0.272,0.495] | 0.377 | 5002.49/4370.00/7882.40 | 1.10/0.94/1.77 | 1.13/0.97/1.80 |

## 66-common subset (n=66; questions answered under all variants)

| variant | correct | acc | Wilson95 | both right | only full | only variant | both wrong | diff vs full (pp) | bootstrap95 (seed 7, 2000) |
|---|---|---|---|---|---|---|---|---|---|
| full | 37 | 0.561 | [0.441,0.674] | - | - | - | - | ref | - |
| recent | 14 | 0.212 | [0.131,0.325] | 11 | 26 | 3 | 26 | -34.8 | [-48.5,-21.2] |
| uni25 | 26 | 0.394 | [0.285,0.515] | 22 | 15 | 4 | 25 | -16.7 | [-28.8,-4.5] |
| uni10 | 16 | 0.242 | [0.155,0.358] | 11 | 26 | 5 | 24 | -31.8 | [-45.5,-18.2] |
| qdp30 | 26 | 0.394 | [0.285,0.515] | 26 | 11 | 0 | 29 | -16.7 | [-25.8,-7.6] |

## Per category (counts correct/n on the 66-common subset)

| category | n | full | recent | uni25 | uni10 | qdp30 |
|---|---|---|---|---|---|---|
| location_trace | 21 | 9/21 | 5/21 | 7/21 | 4/21 | 7/21 |
| visual_detail_recall | 21 | 15/21 | 5/21 | 10/21 | 5/21 | 11/21 |
| sequential_action | 14 | 10/14 | 3/14 | 6/14 | 4/14 | 5/14 |
| temporal_ordering_recognition | 3 | 1/3 | 1/3 | 1/3 | 1/3 | 1/3 |
| object_comparison | 2 | 1/2 | 0/2 | 1/2 | 1/2 | 1/2 |
| time_duration | 2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| spatial_aware_reasoning | 2 | 1/2 | 0/2 | 1/2 | 1/2 | 1/2 |
| counting_objects_events | 1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |

## Caching
Runner condition string: {rows[0]['cold_condition']}. max usage cached_tokens over all rows = {mc}. The runner prints /metrics counters only BEFORE the run (stdout); no after-run counters are in requests.jsonl, so prefix_cache_queries_total 0 / hits_total 0 must be confirmed from the H100 log (not verified here).

## Caveats
- 'full' = LIVE-harness history (frames to t_ask, ~16k tok mean), NOT StudyR1 RICH input behind committed 45.36% / 21.65%.
- RECENT = harness 467-token (6-frame) window, not R1's 120 s window. Not comparable to committed R1 numbers.
- uni25/uni10 = uniform subsample (paper's look-back view); user rules on the arm from these.
- qdp30 = LEXICAL adaptation of QueryStream QDP (tf-idf on committed captions + MMR), NOT the official CLIP-based QDP.
- 3 full questions were HTTP 400 over-limit; the 66-common subset excludes them for all variants.
