# D356 block report addendum: seed 4, B3 fleet sweep with simplestream as the 4th baseline (n20, n24, n32)

Per the user ruling (simplestream added to B3 only, shown as its own row; best-baseline ratio over all four baselines). Three cells on queue A (GPU 2), tag `_d356`, run 21:44 to 22:49 host time on the leave-one-out code trees (arm and harness behaviour unchanged for existing arms: dry digest of cand-tl identical before and after). All three valid by the rule (err None, run_valid, digests_equal) but fully collapsed, with many client ReadTimeouts (n_errors 260, 1,909, 1,984: the harness's 600 s client timeout against a server queue of several minutes; counted as not delivered by the scorer). Scores: `figdata.cell_core`; floors as in the B3 report (n20 272, n24 373, n32 441).

| fleet | arm | robot | SS | pooled | gain | dashcam | n_err |
|---|---|---|---|---|---|---|---|
| n20 | cand-tl (COVEX) | 94/159 | 245/475 | 339 | +67 | 0.520 | 0 |
| n20 | mooncake-v3 | 57/159 | 240/475 | 297 | +25 | 0.013 | 0 |
| n20 | confidence-cascade | 66/159 | 223/475 | 289 | +17 | 0.138 | 0 |
| n20 | llf | 56/159 | 213/475 | 269 | -3 | 0.016 | 1 |
| n20 | simplestream | 56/159 | 214/475 | 270 | -2 | 0.011 | 260 |
| n24 | cand-tl (COVEX) | 107/182 | 332/597 | 439 | +66 | 0.371 | 0 |
| n24 | mooncake-v3 | 71/182 | 308/597 | 379 | +6 | 0.008 | 2 |
| n24 | confidence-cascade | 78/182 | 307/597 | 385 | +12 | 0.062 | 1 |
| n24 | llf | 71/182 | 301/597 | 372 | -1 | 0.007 | 3 |
| n24 | simplestream | 71/182 | 300/597 | 371 | -2 | 0.009 | 1,909 |
| n32 | cand-tl (COVEX) | 121/242 | 411/712 | 532 | +91 | 0.212 | 2 |
| n32 | mooncake-v3 | 71/242 | 377/712 | 448 | +7 | 0.004 | 4 |
| n32 | confidence-cascade | 73/242 | 371/712 | 444 | +3 | 0.009 | 0 |
| n32 | llf | 71/242 | 370/712 | 441 | +0 | 0.004 | 1 |
| n32 | simplestream | 71/242 | 368/712 | 439 | -2 | 0.004 | 1,984 |

COVEX / best baseline gain over ALL FOUR baselines: n20 +67 / +25 (mooncake-v3) = 2.68; n24 +66 / +12 (confidence-cascade) = 5.50; n32 +91 / +7 (mooncake-v3) = 13.0: unchanged from the three-baseline B3 report, because simplestream is below the device floor at every size.

## Reading (single cells; no CIs)
- simplestream collapses between n16 and n20 at seed 4: at n16 it kept dashcam at 0.946 with SS 310 of 357 and robot cost-benefit-decided 22; at n20 to n32 its first-token median goes 2.7 s, 5.8 s and 11.8 s at minute 0 and to 200 to 430 s by minutes 3 to 6, nothing completes by minute 12, and the budget runs out (monitor 1,155 to 1,158 spent; first refusals at 1,179, 946 and 732 s). It sends every request to the cloud with the full history (about 16k prompt tokens, about 16,000 rows per cell), so its offered load grows with the fleet while the server is already saturated: this is the mechanism (offered-load growth), read from the cell counters, not separately tested.
- Its gain over device is -2 at all three sizes (pooled 270, 371, 439): at the floor.
- The seed-5 n16 teaser had simplestream as the strongest baseline (+23); this is a different fleet size, and the seed-5 fleet sweep (queue B, about Monday 04:30) will show whether it collapses at n20 there too.

## Gaps
- One seed; no confidence intervals; ReadTimeout counts come from the H100 relays and the scorer's n_err column.
