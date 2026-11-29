# Task (c): budget binding, held-out s1 cells (origin/main, 9 cells present at start; re-listed at end, see last line)
Source: coordinator_result.json budget_log + decision/request logs. Budget 1200 GPU-s. Cells are all n16 s1 1200s; analysis script ovn_c/an.py.

| arm | spent | binds | spend shares (mon/rec/build/touch) | first refusal t (mon/rec/build) | refusals by path (counter) | est. spend by 800 s |
|---|---|---|---|---|---|---|
| always-cloud-fcfs | 1199.95 | Y | .56/.44/0/0 | 910.2/907.4/- | mon 15080, rec 135 | ~1045 (est) |
| querystream-proactive | 1199.97 | Y | .56/.44/0/0 | 910.1/907.7/- | mon 15079, rec 135 | ~1045 (est) |
| attentionstore-prefetch | 1199.99 | Y | .53/.06/.41(build)/0 | 858.9/859.1/856.9 | mon 17686, rec 212, build 5917 | not recoverable (no decision log) |
| mooncake | 1034.67 | N | .86/.14 | none | 0 | ~686 |
| b7-edf-feasibility | 1034.69 | N | .86/.14 | none | 0 | ~687 |
| simplestream | 924.16 | N | .96/.04 | none | 0 | ~612 |
| edf | 983.03 | N | .82/.04 rec/.135 build | none | 0 | ~622 |
| llf | 969.99 | N | .89/.03 rec/.08 build | none | 0 | ~585 |
| covex-v6-fair-final-cand-tl | 925.26 | N | .88/.09/.03/.003 | none | 0 | ~625 |

Time left after first refusal: always-cloud ~290 s (907), querystream ~290 s, attentionstore ~341 s (857). Their last charge is 910 / 910 / 861.

## Final-third (t>=800) share of refusals
First refusal for all three binding arms is after 800 s (857-910), so by construction 100% of refusals fall in t>=800. Per-minute check (offered = mooncake release_monitor+release_recall per minute, minus arm's submitted; minute index 0..19):
- always-cloud: -0,0,-2,-2,-8,-4,-2,-5,-10,-5,-3,-3,-3,-2,-11, then 519,627,604,614,627 (minutes 15-19). Total offered-minus-submitted 2931; minutes 14+ = 101.7% of net (pre-refusal minutes are slightly negative: arm submits a few more than offered).
- querystream: identical shape, 2931, 101.6%.
- attentionstore (no decision log; uses ALL requests per minute vs mooncake, so builds/prefetch pollute): -48,-18,-20,...,-30, +33 (min13), 337 (min14, refusals start 857), 617,627,604,614,627. Net 3137; minutes 14+ share 109%.
Baseline noise: mooncake vs simplestream offered: 12219 vs 12317, sum |per-minute diff| = 98 over 20 min (~5/min, signed -98). Refusal signal (~520-630/min) is ~100x the noise, so the final-third attribution is robust; the noise only matters for the small pre-binding negatives.

## Consistency checks
(i) refusals_by_path totals = budget_refusal counter exactly for all 3 binding arms (always-cloud 15215, querystream 15214, attentionstore 23815 = 5917+17686+212); touch_refused_budget = 0 in all cells; non-binding cells all 0/empty.
(ii) The refusal COUNTER (15080 monitor) is ~5x the offered-minus-submitted items (2931 total): the counter counts retry/poll attempts, not distinct releases. Do not read counter values as number of lost items; use the per-minute difference (~2900 items, ~24% of the ~12.2k offered).
(iii) Spend by 800 s: monitor charge per item is constant (671.81/8938 = 0.07516 GPU-s), so monitor spend is exact from decision t; recall uses the arm mean charge per recall (estimate, recall costs vary). booking.jsonl not extracted/recoverable. always-cloud/querystream recall is expensive (528 GPU-s, mean 1.51 each vs mooncake 0.38): that is what exhausts the budget.

## Fairness implications
- 3 of 9 arms exhaust the budget and are cut off: always-cloud-fcfs and querystream-proactive at ~910 s (last 290 s, 24% of window, all monitoring/recall dropped), attentionstore-prefetch at ~860 s (last ~340 s, 28%; its build path burns 494 GPU-s on 380 builds, 5917 build refusals after).
- always-cloud and querystream have near-identical budget numbers (recall 350, monitor 8938, spend within 0.02), so they behave as one policy here; verify they differ in decisions before counting them as separate evidence.
- Non-binding arms use 924-1035 GPU-s (77-86%), 165-276 GPU-s slack, so comparisons among them are budget-unconstrained. Any quality/latency comparison of the binding arms against the rest over the full 1200 s conflates policy with budget cutoff; compare on t<800 (or t<857) windows or report as budget-capped. Their post-cutoff requests are simply absent (not slow), so per-request SLO rates over submitted requests will look better than per-offered-opportunity rates; use offered as denominator.
- Mooncake and b7-edf-feasibility have virtually identical spend (1034.67 vs 1034.69) and counts: same caveat as above.
