# E45: why evidence preparation costs alerts at half memory (dry preparation only, no live result)

CPU only. No GPU, no live cell. Proofs ran against `c019ed61114e6b4ddad7a1c64f58100f6c44ee09`; the branch was
fast-forwarded to `2710c7834` before commit (no file under `experiments/` differs between the two). Python 3.13.11 (miniconda),
`FM_SS_FORMAT=B FAIR_TABLE=v2 LIVE2_SS_TEXT_LOG=1`, n32, 40:40:20, 1,200 s.
Register: "dry" is a stub-backend decision log, not a measurement. "constructed" is a one-step counterfactual.

## 1. Dry runner

The R1 prep runner (`test_hybrid.dry` with `uplink_question_priority` forced, the `r1_prep.md` method), unchanged for
full memory. Half memory is an ADDITION to that runner (the earlier R1 dry never ran it), with the values of the
committed live half header: logical KV 31,472, host 13.5 GiB (55,315 tokens), `kv_capacity_enforced` True, context
limit 31,472 from `--max-model-len 31472`.
Positive control: cand-tl s4 full reproduces the earlier R1 digest `52ecd30c3fcd850b` (18,018 rows). The half cand-tl
digest repeats exactly. The setting is read: cand-tl half against full differs in 10,943 decisions.

## 2. E45a, CLAUDE.md Step 2b: `loo-noplantl` against `cand-tl`, s4 half

| quantity | loo-noplantl (A) | cand-tl (B) |
|---|---|---|
| digest (rows) | `34f7022ca571f877` (13,304) | `1b63ecb36e0929f5` (17,965) |
| warm: `submitted_piece` = `session_MATERIALIZE` | 279 | 275 |
| touch: `session_KEEP_GPU_WARM` | 0 | 4,650 |
| touch refused `no_confirmed_prefix` / submitted | 0 / 0 | 4,650 / 0 |
| `state_decisions` / holds enacted | 0 / 0 | 124,534 / 4 |
| `release_infeasible_alert` | 1,391 | 1,423 |
| recall CLOUD / DEFER / REJECT | 793 / 46 / 161 | 793 / 45 / 161 |

Differing decisions (setwise on t, kind, opportunities, representation, defer): 8,537 (only A 1,938, only B 6,599).
First: t = 279.3, a `release_piece` only in loo-noplantl (positional index 2,882, where cand-tl releases recall
`opp0005868` D2). By kind, only cand-tl: `state_action` 4,650, `release_monitor` 1,749, `release_infeasible` 196,
others 4. Only loo: `release_monitor` 1,765, `release_infeasible` 164, `release_piece` 4, others 5.
The switch reaches decisions. Touches, the planner's main live lever, are ABSENT dry (all refused), so
`submitted_touch` above 0 in the `_qp_cmp` cells and 0 in loo-noplantl must be read from the first live cells.

## 3. E45b: the switch

| item | content |
|---|---|
| switch | `live2_alert_recheck_excludes_prep`, new module `live2/e45_prep_w.py`. Instance attribute, default False. A class-level value or a non-bool raises `PrepWSwitchError`; an arm without the alert release re-check raises at coordinator construction |
| arm | `covex-v6-fair-final-cand-tl-noprepw`, new file `live2/arms_v6e45.py` (the `arms_v6r3.py` pattern): cand-tl constructor call and switch table, plus the one attribute; registered additively in `arms.py` |
| decision change | `coordinator.py`, alert re-check only: queue input = `W.total() - W.total_background()` |
| preparation | `share_admission.BACKGROUND_KINDS` = piece, whole, touch. `total_background()` is a new read-only sum of the tracker's existing per-type background register |
| log | `e45_prepw.jsonl.gz`, one row per alert re-check evaluation: t, opportunity, device, uncached, remaining, `w_with_prep`, `w_prep`, `w_used`, both estimates, both verdicts, released |
| counters | `e45_alert_recheck_evals`, `_evals_with_prep`, `e45_alert_recheck_refused`, `e45_alert_recheck_flipped` (new W passes, old W refuses), `e45_alert_released_old_w_refused` (the characteristic decision), `e45_alert_w_prep_tokens_sum` |
| header | `run_live2_real.py` `_SWITCH_KEYS_ON_ONLY` gains the switch name (record only, written only when on) |

Site check of `prep_cost.md` section 7: confirmed. W entry is the single `self._w.on_submit(..., background=...)` in
`_submit`. The alert reader is `queued_uncached_ahead=self._w.total()` in the alert re-check. The recall arrival gate
reads separately: `la_arrival_admission.queued_ahead` over `obs.cloud.in_flight_work`, rows built by
`_d249_inflight_rows` from `W.items()`.

**Recall arrival gate: NOT affected** (main session's ruling: alert release re-check only). The code separates them.
Also unchanged: the recall and assistance release re-check (cand-tl re-checks `('alert',)` only, so it is out of scope
there anyway), share admission, the D162 budget charge, the published in-flight rows, the E43 prediction log, and W itself.

## 4. Proofs

### (a) Switch off is byte-identical (cand-tl, s4)

| memory | origin/main tree digest | branch tree digest | rows | rows file bytes, counts, arm stats, budget spent |
|---|---|---|---|---|
| full | `52ecd30c3fcd850b` | `52ecd30c3fcd850b` | 18,018 | all identical |
| half | `1b63ecb36e0929f5` | `1b63ecb36e0929f5` | 17,965 | all identical |

No `e45_*` counter and no sidecar appears for cand-tl.

### (b) Step 2b: switch on (noprepw) against off (cand-tl)

| cell | differing (only off / only on) | first differing decision | flips = old-W-refused alerts released | `release_infeasible_alert` off / on | `submitted_monitor` off / on |
|---|---|---|---|---|---|
| s4 half | 10,299 (5,178 / 5,121) | t = 28.3, `opp0000249`: refused off, released on | **59** | 1,423 / 1,330 | 10,618 / 10,654 |
| s5 half | 10,319 (5,143 / 5,176) | t = 91.3, `opp0001718`, same direction | **74** | 1,204 / 1,140 | 10,812 / 10,909 |
| s7 half | 10,657 (5,364 / 5,293) | t = 44.5, `opp0000598`, same direction | **81** | 1,350 / 1,253 | 10,906 / 10,932 |
| s4 full | 11,137 (5,535 / 5,602) | t = 28.3, `opp0000249` | 79 | 1,482 / 1,379 | 10,605 / 10,774 |

Digests, switch on: s4 half `c24483e79950d0f8`, s5 half `a930b6434a834d48`, s7 half `4ecd12287cc9564f`, s4 full
`dd8df3fcad71e357`. Switch off: s5 half `c3d4ba1046fa8444`, s7 half `5e0188ed0975d7ce`.
The characteristic decision count is non-zero in every cell. Most setwise differences are downstream (the closed loop
diverges after the first flip), so only the flip counters count the switch's own decisions. Recall CLOUD / DEFER /
REJECT at half are identical off and on (s4 793/45/161, s5 781/40/124, s7 768/52/157). At s4 full they move slightly
(786/52/168 to 789/54/165), a downstream effect, since the gate's own input is unchanged.

### (c) Mechanism verification, Steps 0 to 5, as far as dry allows

**Step 0, what would invalidate the live run.**

| risk | state |
|---|---|
| switch does not arrive on the H100 | check `header.json` `switches.live2_alert_recheck_excludes_prep`, `e45_*` counters and the sidecar in the first cell |
| `e45_alert_released_old_w_refused` is 0 live | then ABSENT LINK, not a negative |
| comparator | cand-tl `_qp_cmp` half cells of E45a on the current tree; this change leaves cand-tl byte-identical dry. The noprepw list uses the tag `_qp_d356` (as asked) |
| tree hashes, supervisor pins, gate | need re-pinning after any merge; not done here |
| W drain differs dry and live | dry W drains at settle, live at first token |
| unit tests on main | `tests/test_release_recheck.py` already fails 7 of 24 on unpatched `c019ed611` (same 7 on the branch). The failing tests set `_uncached_in_flight`, which the re-check has not read since D187 r2 |

**Step 1, causal chain.** A queued warm piece or touch adds its booked uncached tokens to W (FORMULATION.md
Decisions, provision and refresh: preparation is work on the shared accelerator). The alert release re-check predicts the
first token from W and refuses an alert whose prediction exceeds the time left, so that the device answers
(Constraints, deadline). Leaving preparation tokens out of that one input releases alerts that the old input refuses.
If the refusal is a wrong price (the engine would have served the alert in time), on-time alerts rise. If preparation
really occupies the engine, the released alerts are late and attainment does not rise. Link-by-link anchoring to
numbered FORMULATION claims is UNVERIFIED (section names only, as in E40 and E41).

**Step 2, links (dry, s4 / s5 / s7 half, switch on).**

| link | quantity | value | varies | read that changes a decision | status dry |
|---|---|---|---|---|---|
| preparation is issued | pieces | 275 / 293 / 280 | yes | `coordinator._advance_build` | present |
| touches are issued | `submitted_touch` | 0 (2,363 to 5,402 refused) | no | `coordinator._submit_touch` | **ABSENT dry** |
| cold-prefix pieces (live half: 204 to 206) | `book0b_cold_pieces` | 0 / 0 / 0 | no | `coordinator._advance_build` booking | **ABSENT dry** |
| preparation enters W | alert evaluations with `w_prep` > 0 | 1,955 / 2,283 / 2,126 of about 12,000; 1,024 to 6,144 tokens | yes | `_submit` `W.on_submit`; `total_background` at the alert re-check | present |
| switch moves the alert verdict | flips | 59 / 74 / 81 | yes | alert re-check `RR.decide(queued_uncached_ahead=_qw)` | present |
| released alert is on time | first token under engine load | not produced | n/a | live only | **cannot be shown dry** |
| accelerator budget binds | budget refusals | none (301 to 321 GPU-s spent) | no | `can_spend` | ABSENT, as in live R1 |

Per CLAUDE.md the ABSENT entries stop any claim that rests on them. Touches, cold-prefix pieces and alert timing must
be read from the first live cells.

**Step 3, one traced alert (dry, s4 half, switch on; one unit).** `opp0000249`, dash004, t = 28.3 s, deadline
28.499952 s, time left 0.199952 s, booked uncached u = 42.
In W ahead: alert r168 (dash003) 42, warm piece r169 (robo007) 1,024, alert r170 (dash011) 42. W = 1,108,
preparation 1,024.
D162 model: 0.0677976 + 0.000182431 x u + 0.000153581 x W.
Old: 0.0677976 + 0.0076621 + 0.1701674 = 0.245627 s > 0.199952, refused. cand-tl refuses this instant at the same t
(the logs are identical up to here).
New: W = 1,108 - 1,024 = 84; 0.0677976 + 0.0076621 + 0.0129008 = 0.088361 s <= 0.199952, released
(`release_monitor`).
Budget: not binding. KV: not part of the test. TTFT and outcome: not produced dry. The piece is still ahead of this
alert in the engine, so the 0.088 s estimate is optimistic by construction.

**Step 4, negative control.** noprepw with `total_background` forced to 0 gives exactly the cand-tl decision log at s4
half (`1b63ecb36e0929f5`) and s4 full (`52ecd30c3fcd850b`): rows, counts, arm stats and budget spend identical, flips 0.
The only difference is the added `e45_*` counters and sidecar. No KV-infinite or budget control was run.

**Step 5, alternative explanations.**
- Alerts could rise live because any smaller queue input admits more, whether or not preparation is mispriced. The
  count of released alerts alone cannot tell the two apart. Released-late alerts and attainment together can: rise in
  on-time alerts supports price; more released and late with flat attainment supports engine occupancy.
- A change in recall under the new arm is downstream (more alert load in the engine, alert cap and throttle reactions),
  since the recall gate's input is unchanged.
- Closed loop: a released instant changes the next episode request's size and later decisions.
- Run-to-run noise: the E41 half bars and A/A differences, as pre-registered in the E45 row.

**What dry cannot show.** Engine timing, engine queueing and engine cache. Whether an admitted alert is on time. In
the live cells alerts that overlap a piece had median first token .29 to .44 s at 1-2k non-preparation W (and .64 to
.81 against .54 to .57 s at 2-6k, `prep_cost.md` 3.3), so admitted alerts may well be late. Touches. Cold-prefix pieces.

### (d) Unit tests

`tests/test_e45_prep_w.py`, 8 tests, pass under Python 3.13.11 and the repo `.venv` 3.10: tracker background register
across submit, first token and double settle; switch default and refusals (non-bool, class attribute, arm without the
re-check); arm differs from cand-tl in no ablation switch; a queued piece refuses cand-tl and releases noprepw;
negative control, a foreground queue of the same effect refuses both; no preparation, same decision; the published
rows the recall gate reads still include preparation.

### (e) Through the real runner

`run_live2_real.py` with no server (split processes, dry backend, `--run-s 200`, s4, half flags without a server so
the context limit is the arch default 32,768; not a cell). noprepw: `header.json` `switches` carries
`live2_alert_recheck_excludes_prep: true`, 1,951 sidecar rows equal `e45_alert_recheck_evals`, flips 9, released
old-W-refused 9, refusals 272. cand-tl: no header key, no `e45_*` counter, no sidecar, refusals 298.

## 5. Results consistency check (dry runs; no conclusion is drawn from them)

1. Cross-check. cand-tl full digest equals the R1 prep digest (pass). **Disagreement above 2 x with live:** the
   one-step constructed flips in `prep_cost.md` are 2,871 / 2,798 / 3,075 (s4 / s5 / s7 half); dry flips are
   59 / 74 / 81, about 1/40. Preparation share of W at old-W refusals is 3 to 4 percent dry against 76 to 83 percent
   live. Observed dry differences that bear on it: 0 cold-prefix pieces (live 204 to 206 of about 300), 0 submitted
   touches, dry W drains at settle and not at first token. That these cause the gap is inference, not tested. Dry flip
   counts must not be used to size the live effect.
2. Plausibility. No latency is claimed. The estimates are the D162 model, not a measurement.
3. Distribution. Flips on 8, 8, 9 distinct dashcam devices (s4, s5, s7), one per instant. Time left at flips: median
   .22 to .24 s against .86 to .87 s over all evaluations. Preparation tokens at flips: median 1,024, maximum 4,096 to
   6,144. Old estimate minus time left at flips: median .08 to .10 s.
4. Definitions. Preparation = kinds piece, whole, touch (`prep_cost.md` "request row with no opportunity id").
   W = booked uncached tokens submitted and not yet at first token (dry: not yet settled). Flip = alert re-check
   evaluation that passes on the new W and fails on the old one.
5. Claim linkage. Prepares the E45 row; no numbered `CLAIMS.md` entry is tested by dry runs.
6. Proxy. Dry decisions are not live behaviour.
7. Control. Step 4 collapse exact; (a) identity exact. Sidecar rows reconcile with counters in all five switch-on runs
   (evaluations, refusals, flips, `w_used = w_with_prep - w_prep`, no row refused on the new W and passed on the old).

## 6. Cells

`research/d356_lists/review_10_e45b_n32_half.txt`: `covex-v6-fair-final-cand-tl-noprepw` n32 seeds 4, 5, 7, half.
Read per cell: header switch, `e45_alert_released_old_w_refused` > 0, alert attainment and on-time instants together
with released-late, recall beside them, `submitted_touch`.

## E45a LIVE RESULT (flash, 2026-12-03): n32 half memory, seeds 4, 5, 7

Pre-registered in the E45 row before any cell ran. Comparator: same-seed cand-tl _qp_cmp cell. Separation bar: the E41 half bars (39, 12, 21) on all three seeds. Scored with figdata.cell_core; all cells err None, run_valid, digests_equal (request errors: comparator s5 4 httpx ReadError, others 0). The no-planner cells submitted no touches (H100 counts); the comparators submitted 3,363, 5,239 and 1,472.

| seed | comparator gain / recall / alert | no planner (rule warming kept) | planner-off, earlier-tree cell (beside) | no planner minus comparator, gain (bar) | alert difference |
|---|---|---|---|---|---|
| 4 | +67 / 102 of 242 / .140 | +65 / 99 / .144 | +78 / 111 / .272 | -2 (39) | +.004 |
| 5 | +70 / 88 of 193 / .157 | +52 / 81 / .172 | +90 / 98 / .272 | -18 (12) | +.015 |
| 7 | +47 / 64 of 211 / .161 | +53 / 68 / .174 | +58 / 72 / .257 | +6 (21) | +.013 |

Reading, as pre-registered: alert attainment stays near cand-tl without the planner on all three seeds (differences .004 to .015, against gaps of .096 to .132 to planner-off). The warming rule alone carries most of the alert cost; planner refresh and hold actions do not. Gain: removing the planner does not separate (signs mixed).

Limits: planner-off cells ran on an earlier tree and are not part of the pre-registered comparison; one run per arm and seed; the comparator at s5 is 18 to 22 above the earlier-tree cand-tl and A/A gains, so run-to-run spread at half memory is large.

## E45b LIVE RESULT (flash, 2026-12-03): preparation tokens left out of the alert re-check, n32 half memory

Same comparator and bar as E45a. All cells err None, run_valid, digests_equal (request errors: noprepw s4 1, comparator s5 4, others 0). The switch acted live: 524, 724 and 464 alerts released that the old estimate refused (e45_prepw.jsonl.gz, H100 counts).

| seed | comparator gain / recall / alert | noprepw gain / recall / alert | gain difference (bar) | alert difference |
|---|---|---|---|---|
| 4 | +67 / 102 of 242 / .140 | +37 / 94 / .100 | -30 (39) | -.040 |
| 5 | +70 / 88 of 193 / .157 | +57 / 76 / .136 | -13 (12) | -.021 |
| 7 | +47 / 64 of 211 / .161 | +29 / 57 / .132 | -18 (21) | -.029 |

Verdict: does not separate under the all-three rule (beyond the bar at s5 only); gain, recall correct and alert attainment are LOWER with the switch on all three seeds. Rule 2: fired and did not help. Reading: queued preparation work does delay alerts, so counting it in the release estimate is not what costs alerts; the load itself does. The one-step counterfactual in prep_cost.md (62 to 100 percent of excess refusals admissible) did not translate into on-time answers. Limits: one run per arm and seed; the comparator ran on the tree before the switch (off-switch byte identity shown dry); dry showed far fewer flips than live.
