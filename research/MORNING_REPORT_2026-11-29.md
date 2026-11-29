# Morning report, Sunday 2026-11-29 (host clock 06:55)

The H100 ran all night: 16 held-out cells finished since the resume at 00:30:07, all valid. Full effect-size table: `research/effect_table_2026-11-29.md`. Detail and numbers: the loop log `research/AUTONOMOUS_LOOP_2026-11-26.md` (entries of 2026-11-28 night and 2026-11-29).

## 1. Effect-size table (seed 4, n16, format B; fixed arm vs broken twin)
Near a metastable boundary (seed 4 at 92 to 110% of prefill capacity); one run per cell; no confidence intervals; FAIR share is an agent recomputation (robot + SS terms only; cand-tl 0.962), not the official oracle scorer.

| Arm | cbd fixed (twin) | SS /357 (twin) | Dashcam (twin) | FAIR | Flag |
|---|---|---|---|---|---|
| mooncake-v2-dedup | 49 (49) | 27 (32) | 839 (806) | 0.059 | none |
| lmcache-v2-dedup | 49 (49) | 26 (22) | 800 (810) | 0.054 | none |
| attentionstore-prefetch-livefix | 49 (49) | 19 (22) | 823 (803) | 0.049 | none |
| kvflow-prefetch-livefix | 49 (49) | 26 (30) | 810 (809) | 0.058 | none |
| mooncake-v2 (fix on, valid rerun) | 49 (49) | 26 | 838 | 0.054 | none |
| eco-llm-slo | 27 (49) | 251 (32) | 8,798 (833) | 0.311 | moves more than 20 |
| streamscout-prompted | 37 (18) | 117 (357) | 3,956 (9,119) | 0.133 | +19 |
| mooncake-v3 | 55 (49) | 237 (32) | 5,838 (806) | 0.419 | within 30 of cand-tl 84 and 81, not 87 |

- cand-tl: cbd 81 to 87 (format-B twins), 84 committed.
- The harness fix removed the harness failures, not the server-side collapse.
- eco-llm-slo cbd 27 is below the device floor 49 although cloud on-time rose 6 to 105: cbd is a poor summary for it. mooncake-v3 buys SS and dashcam by shedding 17.4% of monitor windows. The old streamscout twin's FAIR 0.379 is an artefact of placeholder answers.

## 2. Saturation, corrected
Seed 4 puts cloud-first arms at 92 to 110% of prefill capacity; whether a cell tips into a prefix-cache thrash cliff depends on small differences in minute-2 load. Not a monitor flood, not recall-history prefill. No preemption or swap events. Residency arms peak 20 to 35% higher queue (3.3k and 2.9k vs 2.4 to 2.5k): unattributed.

## 3. Questions
- Mooncake early rejection fired 76 times (15.5% of recalls); the predictor has no queue term; monitors (96.6% of requests) cannot be rejected.
- Residency is not the cause of the collapse (first-token curves match always-cloud).
- LMCache has no request-level admission or timeout in paper or code; the port inherits the 600 s client timeout and the common late-answer rule.

## 4. Check, kills, alerts
- Fix-off twin: FAIL on 5 metrics (robot cbd 81 vs 87, limit 4); same-config range 81 to 87: not separable from noise. Held-out runs fix OFF, flagged in each cell's `harness.json`.
- Kills: none. Alerts: server-queue lag only.
- Plain mooncake-v2 with fix on completed validly (9.2 GB log): the fix removes the crash, not the volume.

## 5. Gap results
- Reduced history (69 questions, accuracy [95% CI]): full 0.561 [0.441, 0.674]; recent 0.203; uni25 0.377; uni10 0.232; qdp30 0.377 (lexical adaptation). Uni25 is 16.7 points below full [-28.8, -4.5]. Not comparable to committed R1 numbers.
- Marker pilot (R1 format): 9.7% emitted [6.8%, 13.5%]; live cell 50%; only 1 of 66 escalated recalls on time; escalation value unmeasured.

## 6. Held-out progress
16 cells since 00:30, all valid, 150 GB free. About 147 allowed cells remain at about 21.7 min each: about 53 h on one GPU (Tuesday 12-01 midday host clock). The H100 relayed nothing between 00:30 and 06:29 although the queue ran; it now relays each cell within about 2 min. The three apparent mismatches in the agent's check were a naming slip (they are the half-memory `_kv0.5r_h0.5` cells).

## Needs rulings
`lmcache-v3` and `kvflow-prefetch-livefix-v3` (staged patches under `research/d355_baseline_fixes/`); StreamScout (adopt / relabel / hold); the second GPU; the per-action fix verdict.
