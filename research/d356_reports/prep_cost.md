# Why evidence preparation costs alerts, and does not help recall, in the R1 cells

Analysis of existing cells only. No GPU, no live run, no git write, no fetch. Pinned origin/main `a3f9d0f4ddb64315a02c77113f18c9439af44523`.
Register: "observed" is a count read from committed logs. "constructed" is a one-step counterfactual (one input of one decision changed, nothing re-simulated). "traced" is one unit by hand. "inference" is marked.

## 0. Bottom line

1. **Alerts (observed).** The alerts lost to preparation are mostly never sent. They are refused by the release re-check (predicted first token = 0.0678 + 0.0001824 u + 0.0001536 W against the time left). At half memory W at the refusals is 75 to 83 percent warm-piece tokens. Touches are about 1 percent of it.
2. **Alerts (constructed).** Removing only the preparation tokens from W flips 2,798 / 2,871 / 3,075 cand-tl refusals (seeds 5 / 4 / 7) to admitted. The excess refusals over planner-off are 2,809 / 4,641 / 3,327, so the one-step flips equal 100 / 62 / 92 percent of the excess. At full memory the figures are 62 / 57 / 58 percent.
3. **Why half memory is worse (observed).** 204 to 206 of about 300 pieces are booked as cold-prefix pieces (37 to 71 at full). Pieces prefill 1.39 to 1.53 M tokens per cell at half against 0.48 to 0.70 M at full.
4. **Recall (observed).** When both arms answer a query from the cloud in time, correctness is identical (37/37, 44/44, 20/20 on 61, 66, 46 shared queries). The half-memory recall difference comes from admission. cand-tl rejects more queries at arrival, and histories it had built earlier are more often gone. It does not come from holds, release wait or slower engine answers.
5. **Not separated.** At half memory no cell has warming without the planner or the planner without warming. At full memory the committed planner-off-only cells (`loo-noplantl`, rule warming kept) reproduce the cand-tl alert attainment, so rule warming alone is enough for the alert loss there.

## 1. What was run

Cells, all n32, 1200 s, tag `_L3_epg_rq30`, half = `_kv0.5r_h0.5` (31,472 KV tokens), full = 62,944. Seeds 4, 5, 7.
- half: `covex-v6-fair-final-cand-tl` `_qp_d356` and `_qp_aa_d356`, `-r1-planoff` `_qp_d356`, `-r1-simplewarm` `_qp_d356` (12 cells)
- full: the same four plus `covex-v6-fair-final-loo-noplantl` `_qp_d356` (15 cells)

All 27 cells have err null, run_valid true, digests_equal true, FAIR_TABLE v2, and one fairness digest per seed across arms and memory settings.

Commands (scripts in `prepcost/py/`, each `python3 -I`): `fetch_score.py`, `alerts.py`, `tab.py <prepcost>`, `recall.py`, `cache.py`, `waste.py`, `trace.py`, `trace2.py`. Outputs `scores.json`, `alerts.json`, `recall.json`, `cache.json`, `waste.json`. The cell mirror under `prepcost/work/root` and the code extract under `prepcost/code` were deleted after the run. The scripts re-fetch cells from the pinned sha (re-extract `experiments/orchestration/live2` into `prepcost/code` first).

Code identity. cand-tl, A/A and planner-off cells ran at different commits. Diffing `experiments/orchestration/*.py` between each paired commit shows new arm registrations and arm files, a `slack_scale` option in Mooncake v3, the E43 prediction log in `coordinator.py` (default off), and in the full-memory pairs a copy-retry in `share_admission.WTracker.items`. I read none of these as changing a cand-tl decision (read, not proven live). `loo-noplantl` s5 and s7 have no `.py` difference from the matching cand-tl commit, and s4 differs only in arm registration and `arms_v6loo.py` and its test. FM_QUEUE differs within some pairs (A against B).

### Scores (match `research/AUTONOMOUS_LOOP_2026-11-26.md` flash entries where listed there)

| mem | seed | arm | recall correct (gain) | assistance gain | pooled gain | alert attainment (per episode) |
|---|---|---|---|---|---|---|
| half | 5 | cand / A/A / planoff / simplewarm | 75 / 79 / 98 / 64 of 193 (+20 / +24 / +43 / +9) | +32 / +24 / +47 / -1 | +52 / +48 / +90 / +8 | .159 / .159 / .273 / .055 |
| half | 4 | same order | 98 / 104 / 111 / 79 of 242 (+27 / +33 / +40 / +8) | +35 / +42 / +38 / +9 | +62 / +75 / +78 / +17 | .139 / .149 / .273 / .056 |
| half | 7 | same order | 64 / 65 / 72 / 64 of 211 (+12 / +13 / +20 / +12) | +35 / +27 / +38 / +16 | +47 / +40 / +58 / +28 | .160 / .178 / .257 / .069 |
| full | 5 | cand / A/A / planoff / noplantl | 102 / 101 / 101 / 101 | +46 / +47 / +44 / +39 | +93 / +93 / +90 / +85 | .246 / .244 / .321 / .254 |
| full | 4 | same order | 121 / 120 / 132 / 132 | +41 / +44 / +41 / +49 | +91 / +93 / +102 / +110 | .212 / .234 / .299 / .221 |
| full | 7 | same order | 76 / 77 / 80 / 75 | +45 / +42 / +47 / +37 | +69 / +67 / +75 / +60 | .241 / .218 / .322 / .223 |

## 2. Mechanism under test (Steps 1, 2, 2b, 4)

Causal chain. Warming sends 1,024-token history slices ahead of any question. At half memory the earlier part of that history has often been evicted, so the slice request prefills the prefix again and carries several thousand uncached tokens. Until its first token those tokens sit in W. Two admission tests read W, the alert release re-check and the load-aware recall arrival test, so a queued warm piece raises the predicted first token of every alert and recall behind it. Separately, the same pieces and touches use the same small KV pool, which can change which recall histories are still resident at the next question. This bears on the project premise that maintenance has a representation and memory dependent cost on the accelerator. No numbered claim in `research/CLAIMS.md` covers it.

| link | quantity | value, half s5 cand against planoff | read site (live2 tree at the pinned sha) | varies |
|---|---|---|---|---|
| warming is issued | pieces | 299 against 0 | `arms_v5rules2.py:506,511,521`; `coordinator.py:1703` `_advance_build` | yes |
| cold prefix is booked | book0b cold pieces, piece uncached tokens | 206, 1.39 M (full 37, 0.48 M) | `coordinator.py:1743` | yes, with memory |
| pieces enter W | W share of prep at refusals | 76 percent against 0 | `coordinator.py:2067` `on_submit`, drain `:2814` | yes |
| W refuses alerts | release_infeasible alerts | 7,222 against 4,413 | `coordinator.py:1473-1500`, `release_recheck.py:224-235` | yes |
| W refuses recall | recall rejections (robot) | 100 against 69 | `coordinator.py:758` rows, `la_arrival_admission.py:72`, `hybrid/hybrid_arm.py:427,439-446` | yes |
| history lost | previously covered query, predicted cached < 0.5 | 71/134 against 5/106 | `la_arrival_admission.uncached_for` (pb) | yes |
| touches issued | touches | 4,354 against 0 | `arms_v6state.py:901`; `coordinator.py:301,1276` | yes |
| holds | hold-back enacted | 6 against 0 | `arms_v6state.py:904` | barely |

Step 2b: the decision logs differ throughout (21,890 against 13,033 decisions at half s5, first difference at the first pieces, t = 0.1 s).
Negative control: planner-off has 0 preparation tokens in W and 0 flips by construction, so it is not an independent check of the attribution. The independent ones are (a) A/A reproduces the decomposition (flips 2,483 / 2,592 / 2,819), and (b) full-memory `loo-noplantl` removes touches and holds, keeps pieces, and keeps both the low alert attainment and the flips (1,190 / 1,454 / 1,496).
Step 5 is section 5.

## 3. Alerts

### 3.1 Where the on-time instants go (observed)

| half | seed | N | on time | released, late | released, error | refused at re-check | never released |
|---|---|---|---|---|---|---|---|
| cand | 5 | 25,513 | 4,003 | 681 | 4 | 7,222 | 13,603 |
| A/A | 5 | 25,513 | 3,939 | 726 | 5 | 7,658 | 13,185 |
| planoff | 5 | 25,513 | 6,987 | 698 | 5 | 4,413 | 13,410 |
| cand | 4 | 25,485 | 3,536 | 585 | 3 | 8,919 | 12,442 |
| A/A | 4 | 25,485 | 3,769 | 616 | 5 | 8,795 | 12,300 |
| planoff | 4 | 25,485 | 6,992 | 685 | 2 | 4,278 | 13,528 |
| cand | 7 | 25,469 | 4,028 | 692 | 4 | 7,805 | 12,940 |
| A/A | 7 | 25,469 | 4,492 | 616 | 5 | 7,206 | 13,150 |
| planoff | 7 | 25,469 | 6,636 | 755 | 4 | 4,478 | 13,596 |

planoff minus cand on-time instants = excess refusals + excess never released + excess late + error.
s5 +2,984 = 2,809 + 193 - 17 - 1. s4 +3,456 = 4,641 - 1,086 - 100 + 1. s7 +2,608 = 3,327 - 656 - 63 + 0.
Full: s5 +2,028 = 1,312 + 509 + 210 - 3. s4 +2,319 = 2,240 + 68 + 13 - 2. s7 +2,075 = 2,057 - 43 + 61 + 0.
Of released alerts, the on-time share at half is .854 / .857 / .853 for cand and .909 / .911 / .897 for planoff.

### 3.2 The refusals (observed W, constructed flips)

W was rebuilt from `booking.jsonl.gz` and first-token times. It matches the logged `queued_uncached_ahead` exactly at 94 to 98 percent of half-memory refusals (90 to 96 at full).

| cell | refusals | infeasible even with W = 0 | flip if prep tokens removed | prep share of W | mean W |
|---|---|---|---|---|---|
| half s5 cand / planoff | 7,222 / 4,413 | 2,336 / 2,355 | 2,798 / 0 | .76 / 0 | 9,662 / 3,794 |
| half s4 | 8,919 / 4,278 | 3,824 / 2,040 | 2,871 / 0 | .81 / 0 | 12,433 / 3,929 |
| half s7 | 7,805 / 4,478 | 2,670 / 2,297 | 3,075 / 0 | .83 / 0 | 12,564 / 4,247 |
| full s5 cand / planoff / noplantl | 4,863 / 3,551 / 5,692 | 2,182 / 1,786 / 2,613 | 815 / 0 / 1,190 | .38 / 0 / .55 | s5 cand 4,344 |
| full s4 | 6,442 / 4,202 / 6,420 | 3,195 / 2,087 / 3,054 | 1,274 / 0 / 1,454 | .60 / 0 / .69 | |
| full s7 | 5,459 / 3,402 / 6,530 | 2,347 / 1,684 / 2,963 | 1,203 / 0 / 1,496 | .59 / 0 / .69 | |

- Touch-only removal flips 7 to 53 refusals per cand or A/A cell. Piece-only removal gives nearly all the flips.
- Margin of the flipped refusals (predicted minus time left) at half: median 1.57 / 2.01 / 2.01 s, above 0.5 s in 81 / 89 / 86 percent. At full: median 0.44 / 0.89 / 1.42 s.
- Model check on released alerts only (selected sample). Where a piece was in W and the prediction was at least 0.5 s, median predicted against actual is .75/.68, .76/.63, .74/.65 (half s5/4/7) and .73/.54 at full s7. Without a piece it is .67/.64, .65/.62, .66/.64 and .64/.52. The gate over-predicts somewhat, more with pieces. **Whether a refused alert would in fact have been late is not observable (UNVERIFIED).**
- Inference: the part of the excess not flipped matches the excess of refusals that fail even with W = 0 (s4 +1,784 against a residual of 1,770). A plausible cause is closed-loop, since a skipped instant's frame is carried into the next request. s5 (-19) and s7 (+373) do not show it strongly.

### 3.3 Latency of released alerts against overlap with preparation in the engine (observed)

Alerts with booked uncached < 1,500, stratified by non-preparation W at release. Cells are median first token s (on-time share).

| half | non-prep W | no overlap | overlaps a piece | overlaps touches only | planoff |
|---|---|---|---|---|---|
| s5 | 1-2k | .295 (.963) | .434 (.840) | .314 (.914) | .288 (.969) |
| s4 | 1-2k | .292 (.956) | .445 (.781) | .317 (.917) | .298 (.970) |
| s7 | 1-2k | .297 (.953) | .438 (.824) | .297 (.898) | .295 (.962) |
| s5 | 2-6k | .549 (.857) | .733 (.570) | .603 (.710) | .560 (.816) |
| s4 | 2-6k | .536 (.869) | .807 (.519) | .598 (.707) | .543 (.843) |
| s7 | 2-6k | .570 (.846) | .635 (.679) | .636 (.719) | .556 (.809) |

Caveat: overlap is measured over submit to first token, so a slow alert has more chance to overlap. Read this as association. Alerts with no overlap look like planner-off alerts.

### 3.4 Pieces, touches, cap, throttle, budget, pressure (observed)

| | half cand s5 / s4 / s7 | half planoff | full cand s5 / s4 / s7 |
|---|---|---|---|
| pieces n | 299 / 294 / 299 | 0 | 287 / 275 / 278 |
| piece first token median s (p90) | 1.50 (4.2) / 2.14 (5.7) / 1.78 (4.8) | | 1.04 (1.9) / 1.14 (2.8) / 1.12 (2.7) |
| touches n | 4,354 / 2,586 / 2,069 | 0 | 5,457 / 4,580 / 1,442 |
| touch prompt tokens M (uncached k) | 42.7 (23) / 27.9 (83) / 21.2 (10) | | 54.5 (33) / 45.4 (26) / 13.8 (10) |
| touch first token median s | 0.82 / 1.14 / 0.69 | | 0.45 / 0.59 / 0.51 |
| summed touch in-flight s per 1200 s | 5,262 / 4,857 / 2,478 | | 3,180 / 3,979 / 1,230 |
| engine uncached tokens, all requests, M | 5.38 / 5.46 / 5.50 | 5.26 / 5.33 / 5.36 | 5.22 / 5.19 / 5.33 |
| host-tier store bytes GB (final counter) | 460 / 552 / 485 | 92 / 114 / 103 | 198 / 294 / 265 |
| alert C5 cap decreases | 27 / 14 / 10 | 12 / 8 / 7 | |
| C2 throttle periods (of 11,994) | 1,203 / 1,506 / 1,191 | 389 / 572 / 696 | s5 1,281 against 373 |
| C2 throttled item-periods | 14,017 / 17,307 / 13,905 | 4,593 / 6,631 / 7,959 | |
| warming guard active periods | 1,015 / 2,593 / 1,640 | 0 | 66 / 402 / 500 |
| budget charged GPU-s of 1,200 | about 950 / 924 / 973 | 884 / 910 / 876 | |
| budget refusals | 0 | 0 | 0 |
| alert uncached beyond booked, tokens per released request | 45 / 74 / 45 | 49 / 42 / 71 | 1 / 8 / 2 (planoff s5 -3) |

- Cap trajectory over time is **not logged**. Only the counters above exist. A per-period cap log would be a logging-only change plus a new run.
- The C2 throttle reacts to at-risk recall questions, not to alert latency (`hybrid_arm.py:640`). The C5 cap reacts to alert latency (`:803`). Both trigger more often in cand-tl, yet never-released instants are not consistently higher (+193, -1,086, -656 relative to planoff, sign as cand minus planoff). The net contribution to the gap is therefore small or negative. The gross effect is not separable, because a refusal frees a cap slot.
- Alert prefix eviction by pieces is not visible (last row, mixed sign). The lower alert cache hit share in cand (.81 to .82 against .85) is consistent with more skipped instants, whose frames arrive as new tokens.

## 4. Recall

### 4.1 Paired queries (observed)

"Y only" = queries the second arm gets right and the first does not.

| mem | seed | cand against planoff: planoff only / cand only / net | A/A against planoff | cand against A/A (churn): A/A only / cand only / net |
|---|---|---|---|---|
| half | 5 | 27 / 4 / +23 | 22 / 3 / +19 | 7 / 3 / +4 |
| half | 4 | 21 / 8 / +13 | 21 / 14 / +7 | 19 / 13 / +6 |
| half | 7 | 19 / 11 / +8 | 18 / 11 / +7 | 7 / 6 / +1 |
| full | 5 | 7 / 8 / -1 | 7 / 7 / 0 | 0 / 1 / -1 |
| full | 4 | 21 / 10 / +11 | 15 / 3 / +12 | 13 / 14 / -1 |
| full | 7 | 9 / 5 / +4 | 9 / 6 / +3 | 7 / 6 / +1 |

At half the direction favours planner-off on all three seeds. At s4 the net is within about twice the A/A net and the gross churn is of similar size. The E41 pooled bar (3 x A/A, all three seeds) does not separate. At full there is no consistent recall effect. `loo-noplantl` against planner-off at full is 7/7, 11/11, 13/8.

### 4.2 Proximate reason (observed)

| half | cand s5 / s4 / s7 | A/A | planoff |
|---|---|---|---|
| rejected at arrival | 100 / 123 / 125 | 107 / 110 / 117 | 69 / 112 / 84 |
| released, late | 22 / 29 / 20 | 16 / 30 / 27 | 16 / 22 / 28 |
| cloud in time | 71 / 90 / 66 | 70 / 102 / 67 | 108 / 108 / 99 |
| accuracy when cloud in time | 42/71, 56/90, 30/66 | 43/70, 61/102, 34/67 | 73/108, 73/108, 52/99 |

Net planoff advantage by what cand did with the query (s5 / s4 / s7): rejected +20 / +17 / +11, released late +7 / +2 / 0, cloud in time -4 / -6 / -3.

The queries "planoff right, cand wrong" are, s5: 20 cand rejected, 7 cand late. s4: 17 rejected, 3 late, 1 cand cloud wrong while planoff rejected. s7: 15 rejected, 1 late, 3 cand cloud wrong while planoff rejected. The reverse set (cand right, planoff wrong) is, s5: 1 planoff rejected, 3 planoff late. s4: 3 rejected, 4 late, 1 cand late. s7: 6 planoff late, 4 cand rejected, 1 cand late.
(Per-query labels for every query are rebuilt by `recall.py` into `work/recallQ_<mem>_<seed>.json`.)

No query was deferred to expiry, and none was refused by the budget, in any cell above.

### 4.3 Queries cand rejected and planoff answered in time (n = 34 / 26 / 42), constructed

| substitution that alone brings the prediction within the slack | s5 | s4 | s7 | sum |
|---|---|---|---|---|
| only planoff's smaller uncached count u (cache) | 20 | 7 | 27 | 54 |
| only removing prep tokens from the queue | 8 | 8 | 9 | 25 |
| either one | 1 | 6 | 1 | 8 |
| both needed | 4 | 4 | 3 | 11 |
| neither | 1 | 1 | 2 | 4 |

Median u is 15.0k / 12.5k / 17.3k tokens for cand against 1.2k / 1.3k / 0.9k for planoff on the same questions. This set is selected on the outcome, and planoff's u reflects planoff's own earlier history, so it is not a causal share.
Unselected version: of all cand rejections, 23 / 43 / 30 would not be rejected with prep tokens removed from the queue (A/A 22 / 25 / 24). Excess rejections over planoff are 31 / 11 / 41.

### 4.4 Was query evidence lost (observed)

A query is "previously covered" if an earlier request of the same session presented at least 70 percent of its prompt length.

| half | cand s5 / s4 / s7 | A/A | planoff |
|---|---|---|---|
| covered, predicted cached < 0.5 (all queries) | 71/134, 89/178, 63/129 | 50/107, 79/182, 67/131 | 5/106, 38/133, 22/119 |
| covered and released, engine cached < 0.5 | 13/71, 25/95, 9/64 | 6/64, 17/106, 12/70 | 6/105, 10/104, 6/103 |

Full memory, engine: cand 0/126, 3/154, 4/127, planoff 0/106, 2/178, 0/120.
The residency predictor agrees with the engine (median absolute error .006 to .007 on released queries).
Of the cand-rejected, planoff-answered queries with higher cand u, cand had covered the history before in 28/29, 19/20, 32/34.
Total engine prefill is about the same in both arms (section 3.4), so more insertion volume is not the explanation. **Which of pieces, touch recency promotion, host-tier churn, or the feedback "a rejected recall sends nothing and therefore refreshes nothing" causes the extra loss is not separable from these cells.** Unconditional per-query cache is not uniformly worse in cand (mean predicted-fraction difference -.11, +.02, -.09).

### 4.5 Holds, waits, engine time (observed)

- Release wait after arrival: median .07 s in both. Above 0.5 s: 1, 1, 2 queries in cand, 0 in planoff.
- Hold-back enacted: 6 / 13 / 5 per cell (holds are an upper bound on hold-delayed queries).
- A piece of the same session was in flight at the question: 10 / 16 / 13 queries, of which 6 / 10 / 9 were rejected.
- On queries both arms released, cand's first token is faster (median difference -.08, -.17, -.35 s), since planoff carries more alerts.

## 5. Competing explanations (Step 5)

| explanation | distinguishing prediction | observed | verdict |
|---|---|---|---|
| E1 warm pieces occupy the queue and engine and cost alerts | refusals rise, W at refusals is piece tokens, piece-overlapped alerts slower, noplantl keeps the loss | all four | supported. The admission-price part and the real engine-time part are not separated |
| E2 pieces evict useful KV at half memory | alert uncached beyond booked rises, covered recall histories lost more often | alerts no (mixed sign), recall yes | not supported for alerts. Consistent for recall, cause among pieces, touches and feedback unseparated |
| E3 alert cap or throttle reacts to inflated latency | more never-released instants in cand | triggers up, never-released not consistently up | not the net driver. Gross effect unverified, cap trajectory not logged |
| E4 planner hold or refresh delays recall | longer release wait, many holds, or queries behind their own build | wait unchanged, 5 to 13 holds, 10 to 16 in-flight cases | no support as a direct delay. Holds are reached too rarely to judge (unexercised at scale, not a settled negative). Touch effects at half are open |
| E5 budget charging displaces admissions | budget refusals | 0 in every cell | unexercised. Not a finding about the charge |

`simplewarm` (observed, not decomposed further): 1,102 to 1,628 pieces at half, 3.2 to 3.6 M piece prefill, median piece first token 6.7 to 13.9 s, prep share of refusal W .92 to .94. This is the E1 pattern at larger size. Its engine prefill is far above its booked tokens and I did not trace why.

## 6. Traced units (half, seed 5, cand-tl)

**Alert `opp0002190`, dash001, t = 112.99 s.** u = 380, time left 0.838 s. In flight ahead: alert r832 1,056, alert r833 2,070, warm piece r834 (robo000) booked 6,578 (the engine then prefilled 8,651 with 0 cached). W = 9,704, which equals the logged value.
Predicted = 0.0678 + 0.0001824 x 380 + 0.0001536 x 9,704 = 0.0678 + 0.0693 + 1.4903 = 1.627 s > 0.838, so refused and answered by the device.
Without the piece: W = 3,126, predicted 0.617 s, admitted.
Planner-off sent the same instant (prompt 5,112, cached 4,736), first token 0.27 s after submit, on time.
Budget: not binding (0 refusals). KV: not part of this test.

**Recall `opp0002685`, robo003, t = 134.59 s, slack 2.956 s.** Prompt 10,651.
cand: predicted cached 2,592, u = 8,059, queue 14,155 (one other recall, no preparation). 0.0678 + 1.470 + 2.174 = 3.712 s > 2.956 + 0.5, rejected, device wrong.
planoff: cached 9,120, u = 1,531, queue 3,114. 0.825 s, sent, correct in time.
cand with planoff's u only: 2.52 s, would have been sent (cache-only case).
History: at 100.5 s cand's own recall of this session held 9,200 tokens (engine cached 8,912). 34 s later 2,592 were predicted resident. Other requests inserted about 153k uncached tokens in between in cand (18k of them pieces) and 147k in planoff, where the history survived (9,120). Insertion volume does not explain the difference here. Touch recency is a candidate (inference).
This unit shows a queue that is not preparation. It is a different case from the alert unit.

## 7. What cannot be separated, and the smallest new cells (nothing run or queued)

Cannot be separated now:
- planner-off removes rule warming and planner touches and holds together. At half memory there is no one-factor cell.
- admission pricing of pieces against real engine occupancy by pieces.
- recall history loss from pieces, touches, or rejection feedback.
- the C5/C2 gross effect (no cap trajectory).

| order | cells (half, n32, s4/5/7) | switch | code needed | separates |
|---|---|---|---|---|
| 1 | `covex-v6-fair-final-loo-noplantl` x 3 | `plan_state=False`, `arms_v6loo.py:100-104`, read `arms_v6state.py:765` | none, arm exists, add the half-memory server flags | rule warming against planner (touch and hold) for alerts, recall and history loss |
| 2 | cand-tl with preparation tokens left out of admission W x 3 | new default-off switch. W entry `coordinator.py:2067` carries `background`. Readers to filter are the alert re-check `coordinator.py:1482` (`self._w.total()`) and recall `la_arrival_admission.py:72-74` over rows from `coordinator.py:758` | yes, a decision change, needs approval | admission price against engine occupancy. Report alert refusals and released-late together |
| 3, only if 1 shows a planner effect | cand-tl with `touch_requests=False` x 3 | `arms_v6state.py:164`, reads `coordinator.py:301,1276` | new arm registration over the cand-tl flags (the committed `-notouch` arm is built on rung 3, not verified to equal cand-tl) | touches against holds |
| alternative to 3 | planner on, `warm_ahead=False` x 3 | `arms_v5rules2.py:191`, read `:506` | new arm registration | touches without pieces |

Add a per-period log of the C5 cap and C2 throttle state to whichever cells run (logging only). The existing A/A cells give the noise.

## 8. Results consistency check

1. Cross-check. Half scores match the flash entries in `AUTONOMOUS_LOOP` (s5 cand +52, A/A +48, planoff +90, simplewarm +8; s7 +47, +40, +58, +28; s4 cand +62, A/A +75), ratio 1. Full pieces (287/275/278), touches (5,457/4,580/1,442) and alert refusals equal the earlier R1 breakdown. Pass.
2. Plausibility. 5.2 to 5.5 M uncached tokens in 1,200 s is 4.3 to 4.6k tok/s, below the D162 per-token rate of about 5.5k tok/s. Comparison with `results/cost/cost_matrix.csv` was not made (different model and stack), UNVERIFIED. 
3. Distribution. All counts per seed. Latencies as median with p90 or margin quantiles. No constant where a spread was expected. Never-released counts are similar across cand, A/A and planoff (12.3k to 13.9k) and I did not explain why about half of all instants are never released in every arm.
4. Definitions. Preparation request = request row with no opportunity id (piece or touch). Recall = robot rows. W = booked uncached tokens submitted and not yet at first token. Flip = refusal that passes with preparation tokens removed from the logged W. Covered = 70 percent rule above (my choice, not a committed definition). Alert attainment = D232 per episode.
5. Claim linkage. Bears on the maintenance-is-not-free premise and on how the paper explains planning against warming. No numbered `CLAIMS.md` entry. Nothing here uses cross-model KV transfer.
6. Proxies. The residency predictor stands in for engine cache on unsent queries (validated on sent ones). The D162 estimate is the gate's own model, not a latency measurement. Host store bytes are a churn indicator only, not a measure of evicted query evidence.
7. Control. A/A passes the same decompositions with the same signs. Planner-off reproduces its committed scores. W reconstruction was checked against the logged value in every cell including planner-off (94 to 95 percent exact).

## 9. Caveats and STOP items

- STOP (logging): C5 cap trajectory is not in any log.
- STOP (code): separating admission price from engine occupancy, and touches from holds, needs new switches or arms. Not made.
- No committed paper number is changed by this analysis. I did not check manuscript text against it.
- One-step counterfactuals ignore closed-loop effects. They are not predictions of a live run.
- Three seeds, one fleet size, one half-memory setting.

## 10. Paper-ready summary

At half memory most of the on-time alerts lost under evidence preparation are refused at release, because queued warming requests of several thousand tokens raise the predicted response time past the one second deadline. Removing only those tokens from the estimate, one decision at a time, would pass a number of refused alerts equal to 62 to 100 percent of the additional refusals over the policy without preparation across three seeds. Recall answers that both policies deliver in time are equally correct, and the lower recall under preparation arises at admission, where queued warming raises the predicted response time and previously built histories are more often no longer resident. These results come from existing runs and do not yet separate history warming from refresh and hold actions at half memory.
