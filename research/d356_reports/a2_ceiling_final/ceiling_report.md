# A2 EMPIRICAL CEILING (option A, fixed cell sets), final

DEFINITION (ruling, option A): EMPIRICAL CEILING = number of cloud-correct units = (robot opportunities answered correctly by a CLOUD response in at least one cell of the fixed set, `robot_rows[].cloud_correct`, excluding over-32k opportunities) + (SS outcome rows whose question has recorded cloud correctness, `study_ss2/{realworldqa,refspatial}_cloud32b.json` via `episodic_lib.ss2_correctness`, counted per outcome row). It is a LOWER BOUND on the true ceiling: it depends on the cell set. Device-correct units that are cloud-correct are counted in it. Device floor = `cell_core(device_only=True)` pooled_correct (mode over the cells; equal in every cell of every condition; it also equals the sum of per-unit device-correct counts below, a positive control). Captured fraction = (arm pooled - device floor) / (empirical ceiling - device floor). No other definition is output. Dashcam units are not in pooled.

CELL SET RULE (fixed before computing): every `_d356` cell of the seed and condition found by `git ls-tree` on origin/main, origin/overnight-results-b and origin/overnight-results, every arm, plus the 5 seed-4 reused cells (names without `_d356`: mooncake-v3, mooncake-v2-dedup, eco-llm-slo, attentionstore-prefetch-livefix, cand-tl `_qp_actionfix`; marked R below), included. Validity = cell.json err None, run_valid True, digests_equal True (n_errors shown, not a gate). Conditions as listed in the ruling; not listed in the ruling and so excluded: the 2 L1.5 link cells (cand-tl and mooncake-v3, seed 4), seed-5 outage and compositions (none exist). The `_gpuB` cand-tl cell, the A/A repeat (`_aa`) and the LOO cells are `_d356` cells and are included. Complete listing: cell_sets.txt (all 113 cells valid).

## Per-condition table (units, floor, empirical ceiling, device-correct overlap)

| seed | condition | cells | robot+SS units | device floor | robot cloud | SS cloud | EMPIRICAL CEILING | device-correct (rob+SS) | cloud-correct AND device-correct | device-correct, cloud-wrong |
|---|---|---|---|---|---|---|---|---|---|---|
| 4 | n16_1x | 19 | 132+357=489 | 241 | 95 | 214 | 309 | 49+192=241 | 41+153=194 | 8+39=47 |
| 4 | n16_c0-0-1 | 4 | 0+1905=1905 | 1032 | 0 | 1141 | 1141 | 0+1032=1032 | 0+834=834 | 0+198=198 |
| 4 | n16_c0-1-0 | 4 | 290+0=290 | 89 | 149 | 0 | 149 | 89+0=89 | 47+0=47 | 42+0=42 |
| 4 | n16_c1-0-0 | 4 | 0+0=0 | None | 0 | 0 | 0 | 0+0=0 | 0+0=0 | 0+0=0 |
| 4 | n16_c3-11-2 | 4 | 229+238=467 | 205 | 141 | 133 | 274 | 90+115=205 | 61+89=150 | 29+26=55 |
| 4 | n16_half | 7 | 132+357=489 | 241 | 88 | 214 | 302 | 49+192=241 | 37+153=190 | 12+39=51 |
| 4 | n20_1x | 5 | 159+475=634 | 272 | 98 | 245 | 343 | 56+216=272 | 42+163=205 | 14+53=67 |
| 4 | n20_c3-11-2 | 4 | 283+237=520 | 208 | 168 | 133 | 301 | 93+115=208 | 67+89=156 | 26+26=52 |
| 4 | n20_c3-11-2_outage | 4 | 283+237=520 | 208 | 133 | 133 | 266 | 93+115=208 | 43+89=132 | 50+26=76 |
| 4 | n24_1x | 5 | 182+597=779 | 373 | 107 | 336 | 443 | 71+302=373 | 58+237=295 | 13+65=78 |
| 4 | n32_1x | 9 | 242+712=954 | 441 | 143 | 413 | 556 | 71+370=441 | 56+291=347 | 15+79=94 |
| 5 | n16_1x | 18 | 127+356=483 | 230 | 76 | 214 | 290 | 38+192=230 | 32+153=185 | 6+39=45 |
| 5 | n16_half | 4 | 127+356=483 | 230 | 53 | 214 | 267 | 38+192=230 | 20+153=173 | 18+39=57 |
| 5 | n20_1x | 5 | 159+480=639 | 281 | 74 | 248 | 322 | 62+219=281 | 37+165=202 | 25+54=79 |
| 5 | n20_c3-11-2 | 4 | 222+240=462 | 184 | 121 | 135 | 256 | 67+117=184 | 50+91=141 | 17+26=43 |
| 5 | n24_1x | 5 | 183+593=776 | 352 | 86 | 331 | 417 | 54+298=352 | 34+233=267 | 20+65=85 |
| 5 | n32_1x | 8 | 193+712=905 | 424 | 108 | 414 | 522 | 55+369=424 | 42+291=333 | 13+78=91 |

Notes: n16_c1-0-0 (dashcam only) has 0 robot and 0 SS units, so pooled, floor and ceiling are undefined (not applicable). The device-correct flag does not vary across cells within any condition. Ceiling minus floor = cloud-correct units that are device-wrong.

## Captured fraction, seed 4 n16_1x (teaser), all arms (EMPIRICAL CEILING 309, floor 241)

| arm | role | pooled | gain over floor | captured fraction |
|---|---|---|---|---|
| covex-v6-fair-final-p0b | covex_family | 299 | 58 | 0.853 |
| covex-v6-fair-final | covex_family | 297 | 56 | 0.824 |
| covex-v6-fair-final-cand-tl+gpuB | covex_family | 296 | 55 | 0.809 |
| covex-v6-fair-final-noplan | covex_family | 296 | 55 | 0.809 |
| covex-v6-fair-final-cand-tl+actionfix | covex | 295 | 54 | 0.794 |
| mooncake-v3 | baseline | 266 | 25 | 0.368 |
| confidence-cascade | baseline | 258 | 17 | 0.250 |
| llf | baseline | 250 | 9 | 0.132 |
| streamscout-prompted-uni25 | baseline | 247 | 6 | 0.088 |
| always-cloud-fcfs | baseline | 241 | 0 | 0.000 |
| b7-edf-feasibility | baseline | 241 | 0 | 0.000 |
| kvflow-prefetch-livefix-v3 | baseline | 241 | 0 | 0.000 |
| mooncake-v2-dedup | baseline | 241 | 0 | 0.000 |
| mooncake | baseline | 241 | 0 | 0.000 |
| attentionstore-prefetch-livefix | baseline | 240 | -1 | -0.015 |
| edf | baseline | 240 | -1 | -0.015 |
| lmcache-v3 | baseline | 240 | -1 | -0.015 |
| eco-llm-slo | baseline | 238 | -3 | -0.044 |
| simplestream | baseline | 236 | -5 | -0.073 |

## Captured fraction, COVEX vs best baseline, every condition

COVEX = cand-tl main cell (incl. `+actionfix` at seed-4 n16_1x); best baseline = highest pooled among non-COVEX-family arms; best COVEX-family other = best of rung3/noplan/p0b/loo/aa/gpuB cells (shown for completeness, not as baseline).

| seed | condition | EMPIRICAL CEILING | floor | COVEX pooled | COVEX captured | best baseline (arm) | pooled | captured | best other COVEX-family (arm) captured |
|---|---|---|---|---|---|---|---|---|---|
| 4 | n16_1x | 309 | 241 | 295 | 0.794 | mooncake-v3 | 266 | 0.368 | covex-v6-fair-final-p0b 0.853 |
| 4 | n16_c0-0-1 | 1141 | 1032 | 1141 | 1.000 | llf | 1141 | 1.000 | - |
| 4 | n16_c0-1-0 | 149 | 89 | 123 | 0.567 | confidence-cascade | 139 | 0.833 | - |
| 4 | n16_c1-0-0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| 4 | n16_c3-11-2 | 274 | 205 | 271 | 0.957 | mooncake-v3 | 245 | 0.580 | - |
| 4 | n16_half | 302 | 241 | 277 | 0.590 | mooncake-v3 | 263 | 0.361 | covex-v6-fair-final-noplan 0.639 |
| 4 | n20_1x | 343 | 272 | 339 | 0.944 | mooncake-v3 | 297 | 0.352 | - |
| 4 | n20_c3-11-2 | 301 | 208 | 259 | 0.548 | - | - | - | covex-v6-fair-final-p0b 0.613 |
| 4 | n20_c3-11-2_outage | 266 | 208 | 262 | 0.931 | mooncake-v3 | 240 | 0.552 | - |
| 4 | n24_1x | 443 | 373 | 439 | 0.943 | confidence-cascade | 385 | 0.171 | - |
| 4 | n32_1x | 556 | 441 | 532 | 0.791 | mooncake-v3 | 448 | 0.061 | covex-v6-fair-final-loo-noplantl 0.957 |
| 5 | n16_1x | 290 | 230 | 263 | 0.550 | simplestream | 253 | 0.383 | covex-v6-fair-final-p0b 0.667 |
| 5 | n16_half | 267 | 230 | 265 | 0.946 | - | - | - | covex-v6-fair-final-noplan 0.811 |
| 5 | n20_1x | 322 | 281 | 315 | 0.829 | mooncake-v3 | 303 | 0.537 | - |
| 5 | n20_c3-11-2 | 256 | 184 | 249 | 0.903 | - | - | - | covex-v6-fair-final-p0b 0.847 |
| 5 | n24_1x | 417 | 352 | 410 | 0.892 | mooncake-v3 | 365 | 0.200 | - |
| 5 | n32_1x | 522 | 424 | 517 | 0.949 | mooncake-v3 | 425 | 0.010 | covex-v6-fair-final-cand-tl+aa 0.949 |

## Gaps: seed-5 arms present at seed 4 but absent at seed 5 (same condition)

- seed 5 n16_1x: missing covex-v6-fair-final-cand-tl+actionfix, covex-v6-fair-final-cand-tl+gpuB
- seed 5 n16_half: missing confidence-cascade, llf, mooncake-v3
- seed 5 n32_1x: missing simplestream
- seed 5 outage and compositions: no cells (not in the ruling list for seed 5).
- Warnings from the script: none (robot sets and SS row sets identical across cells in every condition; floor unique per condition)
