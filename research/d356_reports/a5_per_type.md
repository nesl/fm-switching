# A5 (reviewer Q6): results by query type, n16 and n32, seeds 4, 5, 7

## Bottom line
- All 90 cells exist and are valid (15 arms = COVEX plus 14 baselines, x 2 fleet sizes x 3 seeds). Every column below is a mean over the same three seeds. No cell is missing.
- n32, three-seed mean: COVEX recall +40.3, assistance +44.0, pooled +84.3. Best baseline per type is +2.3 recall (confidence cascade) and +4.7 assistance (Mooncake v3). Alert attainment 0.233 against at most 0.0057.
- n16, three-seed mean: COVEX recall +22.0, assistance +21.3, pooled +43.3. COVEX leads recall (best baseline +8.0, confidence cascade). It does NOT lead assistance (SimpleStream +22.3, StreamScout +21.7, against COVEX +21.3) and does NOT lead alert attainment (SimpleStream 0.957, ECO-LLM 0.789, StreamScout 0.764, COVEX 0.748). SimpleStream (-11.0), ECO-LLM (-7.7) and StreamScout (-6.3) lose recall responses relative to device-only.

## STOP / paper-consistency items (not applied anywhere, for the author to decide)
1. Paper sec. 5 (32 devices): "Most of the gain of COVEX comes from recall queries" is NOT supported by the committed cells. Three-seed mean: recall 40.3 of 84.3 (47.8 percent), assistance 44.0 (52.2 percent). Per seed recall / assistance: 50 / 41, 47 / 46, 24 / 45. What is true is a per-query statement: the recall gain is 18.7 percent of recall queries (40.3 of 215.3 mean) against 6.2 percent of assistance queries (44.0 of 712.7).
2. Same paragraph: "alert attainment of 0.23 against at most 0.005 for every baseline". The confidence cascade three-seed mean from the cells is 0.00568 (seeds 0.00939, 0.00146, 0.00620), which rounds to 0.006. The 0.005 in n32_main_3seed.md equals the mean of the already rounded per-seed values (0.009, 0.001, 0.006) (inferred from the arithmetic, the report's code was not read). "At most 0.006" is correct.
3. Same paragraph: "the only policy that still delivers on-time cloud responses to alert queries". Baselines do deliver on-time cloud alerts (40 to 238 per cell, except AttentionStore with 0 on seeds 5 and 7). Nearly all fall early in the run (one traced property, counted per cell in a5_alert_times.txt): after 300 s only Mooncake v3 (8, 8, 4) and LLF (1 on seed 4) have any, against 3,810 to 4,479 for COVEX. "Only policy that keeps delivering them through the run" needs that qualifier.
4. Minor: "The remaining baselines stay within two responses of the device-only configuration". The confidence cascade mean at 32 devices is +2.3 (seeds +3, -1, +5).

## Definitions
- Recall gain = cell recall correct-by-deadline (figdata.cell_core robot_correct, cell.json robot_headline: cloud answer if delivered within 3 s, else the device answer if on time, else a miss) minus the device-only recall count of the same cell (score.device_only.robot_accuracy x robot_n).
- Assistance gain = cell assistance correct (ss_correct: cloud correctness if a verified cloud answer is within the 2 s deadline, else device correctness) minus the device-only assistance count.
- Pooled gain (the figure value) = recall gain + assistance gain. It contains NO alerts.
- The device-only floor is identical across all 15 arms for each (fleet size, seed), for both types separately (observed, table below). It also equals the count of device-correct-and-on-time recall rows.
- Alerts have NO committed per-alert gain or per-alert correctness in the cell scorer. canon.py says dashcam is a ranking metric with no per-unit correctness and does not pool it. A D192 thresholded episode correctness exists (experiments/analysis/episodic) and is labelled not part of the claim, so it was not used. No alert gain was invented.
- Alert attainment (the paper's number) = mean over alert episodes of (cloud alert instants delivered within 1.0 s) / (that episode's actual number of decision instants), d179_rung2_verdict per_episode_PRIMARY (D232 (2)). Device on-time answers are never added, so device-only is 0 by definition. FLAG: the docstring of canon.dash_attainment still describes a fixed denominator of 19. The code returns the actual-denominator value. Under the fixed 19 the 32-device means would be COVEX 0.202 and confidence cascade 0.0051.
- "On-time cloud alerts" is a timeliness count of instants. It is not a correct count.
- Baseline set: the paper's fourteen, including the two older Mooncake ports (the paper figures draw 12 distinct baselines and omit "Mooncake (v1)" and "Mooncake v2-dedup").

## What was run
- origin/main b6a955f3f1c38cb4cfc6044faf4cbb3a664a0e29. CPU only, read only, no fetch.
- FLAG: experiments/analysis/ablation_screen/block_score.py is NOT on origin/main (local commit e190cc52). The working-tree file was copied to code/block_score.py (sha256 af799e6d401f7c5bb4f995af023151229f9f9e96f3026b3d8880f26ee9dd32b8). Only its helpers were imported (its main(), which runs git fetch, was not called). The scorer itself (figdata, canon, episodic, d179) was extracted from origin/main with git archive, and cells with git show.
- Commands (all under /tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/review/a5):
  - python3 -I code/a5_score.py (writes a5_cells.json, a5_cells.csv, score.log)
  - python3 -I code/a5_tables.py (writes a5_tables.md, runs the controls against committed/)
  - python3 -I code/a5_alert_times.py <this folder> (a5_alert_times.txt)
  - python3 -I code/a5_panel.py (panel)
- Cell naming: tag _L3_epg_rq30_d356. COVEX _qp_d356, except n16 seed 4 _qp_actionfix. n16 seed 4 mooncake-v3, mooncake-v2-dedup, eco-llm-slo and attentionstore-prefetch-livefix are the reused cells without suffix (research/d356_lists/reused.txt). n32 seed 5 eco-llm-slo is _d356_rerun.
- Harness env: 89 of 90 cells pass the block_score env check. eco-llm-slo n32 seed 4 has no harness.json on origin. Its header shows ss_format B and fair_table v2, the report records it valid on the fixed harness tree c6fdb88403b1 (a different tree from the others, retry fix 85554e20). Its remaining env switches are UNVERIFIED. It sits at the floor (-1) like seeds 5 and 7.

## Mechanism verification
Not applicable. This is a re-scoring of committed cells with no new sweep and no new causal claim. No Step 1 to 5 was run, and nothing here attributes the per-type split to a mechanism.

## Results consistency check (CLAUDE.md, seven checks)
1. Committed values: recall count, assistance count and pooled gain match the six committed block reports (s4_B1, s5_B1, s7_B1, n32_main_s4, s5, s7) for 90 of 90 cells, 0 mismatches. Alert attainment agrees to the 3 printed decimals. 69 per-seed rows of Fig05_b and AppC_all rows.json at 16 and 32 devices match on cell name and value, 0 mismatches. Paper means 84 (COVEX n32), 6 (Mooncake n32), 0.23 reproduce. One disagreement, the 0.005 bound (item 2 above).
2. Physical plausibility: no latency, rate or size was measured. Not applicable.
3. Distribution: per-seed values are shown for every arm. Constants appear at 32 devices (many baselines at recall 0 and assistance -1, and exactly 46 on-time alerts on seed 7 for several arms). Their recall on-time cloud share is at most 0.011. For the arms with identical alert counts the on-time alerts all fall within the first 22 s of the run, a common start-up window before queues grow. Concentration: COVEX recall gain varies widely across seeds (n32 50, 47, 24).
4. Definitions: as above. Recall deadline 3 s, assistance 2 s, alert 1 s, match the paper. The attainment denominator naming conflict is flagged above.
5. Claim linkage: speaks to the end-to-end gain claim (E39 row, research/CLAIMS.md not re-derived). It weakens the sentence "Most of the gain of COVEX comes from recall queries", supports COVEX leading all three types at 32 devices, and does not support a per-type lead on assistance or alerts at 16 devices. No FORMULATION.md scoped-out object is measured.
6. Proxy: alert attainment is a proxy for alert service (timely cloud coverage of an episode). It says nothing about alert correctness or hazard detection.
7. Control: split control recall gain + assistance gain = pooled gain, 90 of 90 cells exact. This identity follows from the scorer's own sum, so the independent control is check 1 (committed pooled gains, 90 of 90). Positive control: committed baseline arms pass the same comparison as COVEX. Floors identical across arms.

## Null classification (Rule 2)
Baselines at about 0 gain at 32 devices are not an equivalence finding between policies. The channel (an on-time cloud answer) is almost never reached (recall on-time share at most 0.011), so these are overload outcomes in these cells. No claim about their per-type behaviour in an uncongested regime follows.

## Caveats
- One run per cell, three seeds, no intervals. Register: full table of observed counts.
- COVEX n16 seed 4 comes from a different tag (_qp_actionfix) and four n16 seed 4 baselines are reused cells, as in the paper figures.
- Gains are net counts (rescued minus lost answers), not gross cloud replacements.
- Recall and assistance have different query counts (n32 about 215 against 713, n16 about 121 against 357), so equal gains are not equal per-query effects.
- Device-only recall answers carry the committed D87 caveat (4B answers produced off the Orin).

## Paper-ready summary
On 32 devices COVEX adds 40 correct recall responses and 44 correct assistance responses over device-only, as means of three seeds, whereas no baseline adds more than 3 recall or 5 assistance responses. Its alert attainment is 0.23, and every baseline stays below 0.006. On 16 devices COVEX adds the most recall responses, 22 against 8 for the best baseline, while its assistance gain of 21 is matched by the strongest baselines at 22. The baselines that lead on alert attainment at this size, led by SimpleStream at 0.96 against 0.75 for COVEX, lose recall responses relative to device-only.

Note on the last sentence: it holds for SimpleStream, ECO-LLM and StreamScout, the three arms above COVEX on n16 alert attainment (observed, mean recall gain -11.0, -7.7, -6.3). Per seed the loss is not universal (SimpleStream seed 5 +1, ECO-LLM seed 7 +1).

## Candidate panel
A5_gain_by_type.pdf / .pgf / .png / .rows.json / .caption.txt. Three-seed mean recall and assistance gain at 16 and 32 devices for COVEX, Mooncake (v3), confidence cascade and LLF, 3.33 x 2.05 in, 9.5 pt Libertinus, row colours, no error bars. Alerts are not drawn because they are not in the gain. The four arms are the Fig. 5 set, so SimpleStream, StreamScout and ECO-LLM, which matter for the n16 assistance and alert reading, appear only in the table. The PGF was written but not compile-tested in the paper (UNVERIFIED).

## Tables (full)

### n16: gain over device-only by query type (responses), seeds 4 / 5 / 7 and three-seed mean

| arm | recall s4/s5/s7 | recall mean | assistance s4/s5/s7 | assistance mean | pooled s4/s5/s7 | pooled mean |
|---|---|---|---|---|---|---|
| COVEX | +32 / +15 / +19 | **+22.0** | +22 / +18 / +24 | **+21.3** | +54 / +33 / +43 | **+43.3** |
| Mooncake (v3) | +6 / +1 / +4 | **+3.7** | +19 / +20 / +21 | **+20.0** | +25 / +21 / +25 | **+23.7** |
| StreamScout | -12 / -3 / -4 | **-6.3** | +18 / +24 / +23 | **+21.7** | +6 / +21 / +19 | **+15.3** |
| Mooncake (v1) | +0 / +2 / +5 | **+2.3** | +0 / +17 / +20 | **+12.3** | +0 / +19 / +25 | **+14.7** |
| LLF | +1 / -1 / +4 | **+1.3** | +8 / +14 / +14 | **+12.0** | +9 / +13 / +18 | **+13.3** |
| EDF + feasibility | +0 / +2 / +3 | **+1.7** | +0 / +14 / +20 | **+11.3** | +0 / +16 / +23 | **+13.0** |
| ECO-LLM | -22 / -2 / +1 | **-7.7** | +19 / +23 / +19 | **+20.3** | -3 / +21 / +20 | **+12.7** |
| SimpleStream | -27 / +1 / -7 | **-11.0** | +22 / +22 / +23 | **+22.3** | -5 / +23 / +16 | **+11.3** |
| Confidence cascade | +14 / -3 / +13 | **+8.0** | +3 / +2 / +2 | **+2.3** | +17 / -1 / +15 | **+10.3** |
| Mooncake v2-dedup | +0 / +1 / +2 | **+1.0** | +0 / -2 / +12 | **+3.3** | +0 / -1 / +14 | **+4.3** |
| EDF | +0 / -1 / +0 | **-0.3** | -1 / +3 / +1 | **+1.0** | -1 / +2 / +1 | **+0.7** |
| Always-cloud FCFS | +0 / +2 / +0 | **+0.7** | +0 / -2 / -2 | **-1.3** | +0 / +0 / -2 | **-0.7** |
| LMCache | +0 / +2 / +0 | **+0.7** | -1 / -1 / -2 | **-1.3** | -1 / +1 / -2 | **-0.7** |
| KVFlow | +0 / +2 / +0 | **+0.7** | +0 / -3 / -2 | **-1.7** | +0 / -1 / -2 | **-1.0** |
| AttentionStore | +0 / +2 / +0 | **+0.7** | -1 / -3 / -2 | **-2.0** | -1 / -1 / -2 | **-1.3** |

### n16: alerts (attainment metric, no gain)

| arm | attainment s4/s5/s7 | mean | on-time cloud alerts s4/s5/s7 (count) | mean count | pooled on-time share (3 seeds) | episodes >= 0.25 s4/s5/s7 |
|---|---|---|---|---|---|---|
| SimpleStream | 0.946 / 0.941 / 0.985 | **0.957** | 11182 / 11110 / 11623 | 11305.0 | 0.9604 | 710 / 714 / 713 |
| ECO-LLM | 0.744 / 0.748 / 0.874 | **0.789** | 8798 / 8786 / 10361 | 9315.0 | 0.7914 | 606 / 624 / 675 |
| StreamScout | 0.697 / 0.722 / 0.873 | **0.764** | 8276 / 8491 / 10341 | 9036.0 | 0.7677 | 619 / 646 / 694 |
| COVEX | 0.741 / 0.742 / 0.760 | **0.748** | 8742 / 8779 / 9054 | 8858.3 | 0.7526 | 636 / 647 / 638 |
| LLF | 0.599 / 0.762 / 0.743 | **0.701** | 7095 / 8970 / 8840 | 8301.7 | 0.7053 | 523 / 631 / 596 |
| Mooncake (v3) | 0.501 / 0.740 / 0.806 | **0.682** | 5838 / 8684 / 9590 | 8037.3 | 0.6828 | 441 / 612 / 632 |
| EDF + feasibility | 0.069 / 0.665 / 0.816 | **0.517** | 817 / 7852 / 9713 | 6127.3 | 0.5206 | 63 / 559 / 635 |
| Mooncake (v1) | 0.064 / 0.661 / 0.817 | **0.514** | 765 / 7798 / 9714 | 6092.3 | 0.5176 | 57 / 561 / 636 |
| EDF | 0.232 / 0.300 / 0.375 | **0.302** | 2765 / 3528 / 4488 | 3593.7 | 0.3053 | 240 / 276 / 347 |
| Mooncake v2-dedup | 0.071 / 0.056 / 0.631 | **0.252** | 839 / 695 / 7532 | 3022.0 | 0.2567 | 63 / 55 / 498 |
| Confidence cascade | 0.195 / 0.204 / 0.185 | **0.194** | 2256 / 2388 / 2180 | 2274.7 | 0.1932 | 202 / 219 / 206 |
| AttentionStore | 0.069 / 0.057 / 0.079 | **0.068** | 823 / 696 / 938 | 819.0 | 0.0696 | 62 / 54 / 62 |
| Always-cloud FCFS | 0.069 / 0.051 / 0.080 | **0.067** | 822 / 627 / 964 | 804.3 | 0.0683 | 63 / 47 / 62 |
| LMCache | 0.061 / 0.055 / 0.081 | **0.065** | 723 / 674 / 968 | 788.3 | 0.0670 | 51 / 53 / 62 |
| KVFlow | 0.061 / 0.054 / 0.081 | **0.065** | 740 / 670 / 971 | 793.7 | 0.0674 | 53 / 54 / 62 |

### n16: share of queries with an on-time cloud answer (context, from cell.json sweep), mean of 3 seeds

| arm | recall | assistance |
|---|---|---|
| COVEX | 0.902 | 0.945 |
| Mooncake (v3) | 0.192 | 0.791 |
| StreamScout | 0.679 | 0.785 |
| Mooncake (v1) | 0.076 | 0.533 |
| LLF | 0.047 | 0.408 |
| EDF + feasibility | 0.076 | 0.531 |
| ECO-LLM | 0.832 | 0.776 |
| SimpleStream | 0.997 | 0.919 |
| Confidence cascade | 0.168 | 0.431 |
| Mooncake v2-dedup | 0.054 | 0.254 |
| EDF | 0.021 | 0.123 |
| Always-cloud FCFS | 0.028 | 0.075 |
| LMCache | 0.026 | 0.073 |
| KVFlow | 0.031 | 0.073 |
| AttentionStore | 0.037 | 0.056 |

### n32: gain over device-only by query type (responses), seeds 4 / 5 / 7 and three-seed mean

| arm | recall s4/s5/s7 | recall mean | assistance s4/s5/s7 | assistance mean | pooled s4/s5/s7 | pooled mean |
|---|---|---|---|---|---|---|
| COVEX | +50 / +47 / +24 | **+40.3** | +41 / +46 / +45 | **+44.0** | +91 / +93 / +69 | **+84.3** |
| Mooncake (v3) | +0 / +1 / +2 | **+1.0** | +7 / +0 / +7 | **+4.7** | +7 / +1 / +9 | **+5.7** |
| Confidence cascade | +2 / +0 / +5 | **+2.3** | +1 / -1 / +0 | **+0.0** | +3 / -1 / +5 | **+2.3** |
| AttentionStore | +0 / +0 / +0 | **+0.0** | +0 / +0 / +0 | **+0.0** | +0 / +0 / +0 | **+0.0** |
| LLF | +0 / +0 / +1 | **+0.3** | +0 / -1 / -1 | **-0.7** | +0 / -1 / +0 | **-0.3** |
| EDF | +0 / +0 / +0 | **+0.0** | +0 / +0 / -1 | **-0.3** | +0 / +0 / -1 | **-0.3** |
| Mooncake v2-dedup | +0 / +0 / +0 | **+0.0** | -1 / -1 / -1 | **-1.0** | -1 / -1 / -1 | **-1.0** |
| Mooncake (v1) | +0 / +0 / +0 | **+0.0** | -1 / -1 / -1 | **-1.0** | -1 / -1 / -1 | **-1.0** |
| EDF + feasibility | +0 / +0 / +0 | **+0.0** | -1 / -1 / -1 | **-1.0** | -1 / -1 / -1 | **-1.0** |
| Always-cloud FCFS | +0 / +0 / +0 | **+0.0** | -1 / -1 / -1 | **-1.0** | -1 / -1 / -1 | **-1.0** |
| ECO-LLM | +0 / +0 / +0 | **+0.0** | -1 / -1 / -1 | **-1.0** | -1 / -1 / -1 | **-1.0** |
| LMCache | +0 / +0 / +0 | **+0.0** | -1 / -1 / -1 | **-1.0** | -1 / -1 / -1 | **-1.0** |
| StreamScout | +0 / +0 / +0 | **+0.0** | -1 / -1 / -1 | **-1.0** | -1 / -1 / -1 | **-1.0** |
| KVFlow | +0 / +0 / +0 | **+0.0** | -2 / -1 / -1 | **-1.3** | -2 / -1 / -1 | **-1.3** |
| SimpleStream | +0 / +0 / +0 | **+0.0** | -2 / -1 / -1 | **-1.3** | -2 / -1 / -1 | **-1.3** |

### n32: alerts (attainment metric, no gain)

| arm | attainment s4/s5/s7 | mean | on-time cloud alerts s4/s5/s7 (count) | mean count | pooled on-time share (3 seeds) | episodes >= 0.25 s4/s5/s7 |
|---|---|---|---|---|---|---|
| COVEX | 0.212 / 0.246 / 0.241 | **0.233** | 5438 / 6220 / 6163 | 5940.3 | 0.2331 | 475 / 538 / 515 |
| Confidence cascade | 0.009 / 0.001 / 0.006 | **0.006** | 238 / 43 / 169 | 150.0 | 0.0059 | 24 / 2 / 12 |
| SimpleStream | 0.004 / 0.004 / 0.003 | **0.004** | 115 / 107 / 101 | 107.7 | 0.0042 | 8 / 8 / 8 |
| Mooncake (v3) | 0.004 / 0.004 / 0.002 | **0.003** | 120 / 120 / 52 | 97.3 | 0.0038 | 7 / 8 / 3 |
| StreamScout | 0.004 / 0.004 / 0.002 | **0.003** | 119 / 106 / 73 | 99.3 | 0.0039 | 8 / 8 / 4 |
| LLF | 0.004 / 0.004 / 0.002 | **0.003** | 120 / 106 / 51 | 92.3 | 0.0036 | 8 / 8 / 3 |
| EDF | 0.004 / 0.003 / 0.002 | **0.003** | 117 / 95 / 66 | 92.7 | 0.0036 | 8 / 8 / 4 |
| EDF + feasibility | 0.004 / 0.004 / 0.002 | **0.003** | 118 / 108 / 46 | 90.7 | 0.0036 | 8 / 8 / 3 |
| ECO-LLM | 0.004 / 0.004 / 0.002 | **0.003** | 118 / 105 / 46 | 89.7 | 0.0035 | 8 / 8 / 3 |
| Mooncake (v1) | 0.004 / 0.004 / 0.002 | **0.003** | 114 / 109 / 46 | 89.7 | 0.0035 | 8 / 8 / 3 |
| Always-cloud FCFS | 0.004 / 0.004 / 0.002 | **0.003** | 113 / 109 / 46 | 89.3 | 0.0035 | 8 / 8 / 3 |
| LMCache | 0.004 / 0.004 / 0.002 | **0.003** | 108 / 105 / 46 | 86.3 | 0.0034 | 8 / 8 / 3 |
| Mooncake v2-dedup | 0.004 / 0.004 / 0.002 | **0.003** | 107 / 105 / 46 | 86.0 | 0.0034 | 8 / 8 / 3 |
| KVFlow | 0.004 / 0.004 / 0.002 | **0.003** | 106 / 106 / 46 | 86.0 | 0.0034 | 8 / 8 / 3 |
| AttentionStore | 0.001 / 0.000 / 0.000 | **0.000** | 40 / 0 / 0 | 13.3 | 0.0005 | 5 / 0 / 0 |

### n32: share of queries with an on-time cloud answer (context, from cell.json sweep), mean of 3 seeds

| arm | recall | assistance |
|---|---|---|
| COVEX | 0.677 | 0.795 |
| Mooncake (v3) | 0.009 | 0.087 |
| Confidence cascade | 0.011 | 0.024 |
| AttentionStore | 0.000 | 0.000 |
| LLF | 0.002 | 0.002 |
| EDF | 0.000 | 0.002 |
| Mooncake v2-dedup | 0.001 | 0.004 |
| Mooncake (v1) | 0.001 | 0.004 |
| EDF + feasibility | 0.001 | 0.004 |
| Always-cloud FCFS | 0.001 | 0.004 |
| ECO-LLM | 0.001 | 0.004 |
| LMCache | 0.001 | 0.004 |
| StreamScout | 0.001 | 0.005 |
| KVFlow | 0.001 | 0.004 |
| SimpleStream | 0.006 | 0.005 |

### Device-only floors and denominators (identical across all 15 arms of a size and seed)

| n | seed | recall floor / n | assistance floor / n | pooled floor / n | alert instants | alert episodes |
|---|---|---|---|---|---|---|
| 16 | 4 | 49/132 | 192/357 | 241/489 | 11764 | 712 |
| 16 | 5 | 38/127 | 192/356 | 230/483 | 11769 | 714 |
| 16 | 7 | 31/105 | 193/359 | 224/464 | 11779 | 714 |
| 32 | 4 | 71/242 | 370/712 | 441/954 | 25485 | 1544 |
| 32 | 5 | 55/193 | 369/712 | 424/905 | 25513 | 1552 |
| 32 | 7 | 52/211 | 371/714 | 423/925 | 25469 | 1545 |

### Cell list (all valid: err null, run_valid true, digests_equal true)

| n | seed | arm | cell | n_errors | harness env check |
|---|---|---|---|---|---|
| 16 | 4 | COVEX | covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix | 0 | OK |
| 16 | 4 | Mooncake (v3) | mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30 | 1 | OK |
| 16 | 4 | Mooncake v2-dedup | mooncake-v2-dedup_n16_s4_1200s_h27_3t_L3_epg_rq30 | 1 | OK |
| 16 | 4 | Mooncake (v1) | mooncake_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 4 | Confidence cascade | confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 4 | LLF | llf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 4 | EDF | edf_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 4 | EDF + feasibility | b7-edf-feasibility_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 1 | OK |
| 16 | 4 | Always-cloud FCFS | always-cloud-fcfs_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 4 | ECO-LLM | eco-llm-slo_n16_s4_1200s_h27_3t_L3_epg_rq30 | 0 | OK |
| 16 | 4 | LMCache | lmcache-v3_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 2 | OK |
| 16 | 4 | KVFlow | kvflow-prefetch-livefix-v3_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 4 | AttentionStore | attentionstore-prefetch-livefix_n16_s4_1200s_h27_3t_L3_epg_rq30 | 0 | OK |
| 16 | 4 | SimpleStream | simplestream_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 1 | OK |
| 16 | 4 | StreamScout | streamscout-prompted-uni25_n16_s4_1200s_h27_3t_L3_epg_rq30_d356 | 1 | OK |
| 16 | 5 | COVEX | covex-v6-fair-final-cand-tl_n16_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | 0 | OK |
| 16 | 5 | Mooncake (v3) | mooncake-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 1 | OK |
| 16 | 5 | Mooncake v2-dedup | mooncake-v2-dedup_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 3 | OK |
| 16 | 5 | Mooncake (v1) | mooncake_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 5 | Confidence cascade | confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 5 | LLF | llf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 5 | EDF | edf_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 5 | EDF + feasibility | b7-edf-feasibility_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 5 | Always-cloud FCFS | always-cloud-fcfs_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 5 | ECO-LLM | eco-llm-slo_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 2 | OK |
| 16 | 5 | LMCache | lmcache-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 2 | OK |
| 16 | 5 | KVFlow | kvflow-prefetch-livefix-v3_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 5 | AttentionStore | attentionstore-prefetch-livefix_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 2 | OK |
| 16 | 5 | SimpleStream | simplestream_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 5 | StreamScout | streamscout-prompted-uni25_n16_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 7 | COVEX | covex-v6-fair-final-cand-tl_n16_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | 2 | OK |
| 16 | 7 | Mooncake (v3) | mooncake-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 7 | Mooncake v2-dedup | mooncake-v2-dedup_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 1 | OK |
| 16 | 7 | Mooncake (v1) | mooncake_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 7 | Confidence cascade | confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 7 | LLF | llf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 7 | EDF | edf_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 14 | OK |
| 16 | 7 | EDF + feasibility | b7-edf-feasibility_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 7 | Always-cloud FCFS | always-cloud-fcfs_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 16 | OK |
| 16 | 7 | ECO-LLM | eco-llm-slo_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 7 | LMCache | lmcache-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 16 | OK |
| 16 | 7 | KVFlow | kvflow-prefetch-livefix-v3_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 13 | OK |
| 16 | 7 | AttentionStore | attentionstore-prefetch-livefix_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 25 | OK |
| 16 | 7 | SimpleStream | simplestream_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 16 | 7 | StreamScout | streamscout-prompted-uni25_n16_s7_1200s_h27_3t_L3_epg_rq30_d356 | 1 | OK |
| 32 | 4 | COVEX | covex-v6-fair-final-cand-tl_n32_s4_1200s_h27_3t_L3_epg_rq30_qp_d356 | 2 | OK |
| 32 | 4 | Mooncake (v3) | mooncake-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 4 | OK |
| 32 | 4 | Mooncake v2-dedup | mooncake-v2-dedup_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 4563 | OK |
| 32 | 4 | Mooncake (v1) | mooncake_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 4346 | OK |
| 32 | 4 | Confidence cascade | confidence-cascade_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 32 | 4 | LLF | llf_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 1 | OK |
| 32 | 4 | EDF | edf_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 32 | 4 | EDF + feasibility | b7-edf-feasibility_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 3772 | OK |
| 32 | 4 | Always-cloud FCFS | always-cloud-fcfs_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 2175 | OK |
| 32 | 4 | ECO-LLM | eco-llm-slo_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 1247 | no harness.json |
| 32 | 4 | LMCache | lmcache-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 2138 | OK |
| 32 | 4 | KVFlow | kvflow-prefetch-livefix-v3_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 1 | OK |
| 32 | 4 | AttentionStore | attentionstore-prefetch-livefix_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 360 | OK |
| 32 | 4 | SimpleStream | simplestream_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 1984 | OK |
| 32 | 4 | StreamScout | streamscout-prompted-uni25_n32_s4_1200s_h27_3t_L3_epg_rq30_d356 | 2689 | OK |
| 32 | 5 | COVEX | covex-v6-fair-final-cand-tl_n32_s5_1200s_h27_3t_L3_epg_rq30_qp_d356 | 0 | OK |
| 32 | 5 | Mooncake (v3) | mooncake-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 3 | OK |
| 32 | 5 | Mooncake v2-dedup | mooncake-v2-dedup_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 3442 | OK |
| 32 | 5 | Mooncake (v1) | mooncake_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 3502 | OK |
| 32 | 5 | Confidence cascade | confidence-cascade_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 1 | OK |
| 32 | 5 | LLF | llf_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 32 | 5 | EDF | edf_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 1 | OK |
| 32 | 5 | EDF + feasibility | b7-edf-feasibility_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 3863 | OK |
| 32 | 5 | Always-cloud FCFS | always-cloud-fcfs_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 3272 | OK |
| 32 | 5 | ECO-LLM | eco-llm-slo_n32_s5_1200s_h27_3t_L3_epg_rq30_d356_rerun | 54 | OK |
| 32 | 5 | LMCache | lmcache-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 3348 | OK |
| 32 | 5 | KVFlow | kvflow-prefetch-livefix-v3_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 32 | 5 | AttentionStore | attentionstore-prefetch-livefix_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 348 | OK |
| 32 | 5 | SimpleStream | simplestream_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 5852 | OK |
| 32 | 5 | StreamScout | streamscout-prompted-uni25_n32_s5_1200s_h27_3t_L3_epg_rq30_d356 | 4591 | OK |
| 32 | 7 | COVEX | covex-v6-fair-final-cand-tl_n32_s7_1200s_h27_3t_L3_epg_rq30_qp_d356 | 1 | OK |
| 32 | 7 | Mooncake (v3) | mooncake-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 5 | OK |
| 32 | 7 | Mooncake v2-dedup | mooncake-v2-dedup_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 3304 | OK |
| 32 | 7 | Mooncake (v1) | mooncake_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 2903 | OK |
| 32 | 7 | Confidence cascade | confidence-cascade_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 32 | 7 | LLF | llf_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 32 | 7 | EDF | edf_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 3 | OK |
| 32 | 7 | EDF + feasibility | b7-edf-feasibility_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 3763 | OK |
| 32 | 7 | Always-cloud FCFS | always-cloud-fcfs_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 2816 | OK |
| 32 | 7 | ECO-LLM | eco-llm-slo_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 32 | OK |
| 32 | 7 | LMCache | lmcache-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 3095 | OK |
| 32 | 7 | KVFlow | kvflow-prefetch-livefix-v3_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 0 | OK |
| 32 | 7 | AttentionStore | attentionstore-prefetch-livefix_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 604 | OK |
| 32 | 7 | SimpleStream | simplestream_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 885 | OK |
| 32 | 7 | StreamScout | streamscout-prompted-uni25_n32_s7_1200s_h27_3t_L3_epg_rq30_d356 | 1805 | OK |
