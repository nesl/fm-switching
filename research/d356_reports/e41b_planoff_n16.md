# E41b: planner-off (no preparation) against cand-tl, n16 full memory, seeds 4, 5, 7

Scored by flash, 2026-12-02, figdata.cell_core through experiments/analysis/ablation_screen/block_score.py. Comparator is the same-seed cand-tl _qp_cmp cell; the bar is 3 x |gain(_qp_cmp) - gain(_qp_aa)|, on all three seeds, as pre-registered. All cells err None, run_valid, digests_equal, 0 request errors (older s7 cell 2).

| seed | floor | cmp gain / alert | A/A gain / alert | planner-off gain / alert | older cand-tl (beside) | bar | planner-off minus cmp (gain) | alert difference |
|---|---|---|---|---|---|---|---|---|
| 4 | 241 | +57 / .750 | +52 / .742 | +51 / .817 | +54 / .741 | 15 | -6 | +.067 |
| 5 | 230 | +36 / .735 | +37 / .749 | +36 / .809 | +33 / .742 | 3 | 0 | +.074 |
| 7 | 224 | +43 / .770 | +42 / .782 | +42 / .826 | +43 / .760 | 3 | -1 | +.056 |

Verdict: DOES NOT SEPARATE on gain on any seed. Alert attainment (not in the bar) is higher without preparation on all three seeds, by .056 to .074 against A/A differences of .008, .014, .012. Recall correct, cmp vs planner-off: 84/78 of 132, 53/53 of 127, 50/50 of 105.

Step 2b (dry, n16 s4): 7,319 differing decisions; pieces 0 vs 149 (research/d356_reports/e41b_dry_n16.txt). Rule 2: fired and did not help on gain at s4 and s7; at s5 the A/A cell submitted no touches (H100 count), so refresh was not exercised in every repeat. Control: the older cand-tl cells lie within 4 of the comparator on every seed. Limits: planner-off cells ran on the E45b tree (9330db12 lineage plus the default-off switch), comparators on the tree before it; dry byte-identity with the switch off was shown for cand-tl at n32 only. One run per arm and seed plus one repeat. Planner-off removes rule warming, refresh and holds together.
