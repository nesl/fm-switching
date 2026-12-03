# E46: parameter sweeps of the evaluated COVEX configuration (kappa, lookahead, planner margin)

Status: PREFLIGHT ONLY (2026-12-03). CPU work only. No GPU cell has run. Results sections are empty.

Register used below: "committed" = read or re-scored from committed H100 cells; "dry" = CPU simulated-clock
cell (`experiments/orchestration/e46/e46_dry.py`, seed 4, n32, 1200 s, one cell per setting), not a measurement.

## 0. Stop conditions and discrepancies against the task description

1. **STOP, sweep B (lookahead).** The 120 s horizon (`live2/v5/cf_cost.py:126`, `HORIZON_WARM_CAP_S`) is read at
   `v5/cf_planner.py:672` into `horizon_s`, which is only recorded (`:689`, `:786`). The planner's benefit uses
   `p_question` = elapsed time over the estimated question gap (`arms_v6state.py`, `_p_question`). Dry proof: caps 0,
   60, 120, 240 s give the identical decision digest `52ecd30c3fcd850b` over 18,018 rows. The link is ABSENT. Sweeping
   it needs a change of planner logic, which is not permitted. Sweep B is not in the run lists. The paper text that
   says the next query time is capped at a horizon for the benefit does not match the code
   (also flagged in `research/d356_reports/a6_planner_prior.md`).
2. Seeds are 4, 5, 7. There is no seed 6 reference cell.
3. Reference suffix is `_qp_d356`, not `_qp`.
4. The reference cells ran on two code trees (section 1). Reference GPUs: s4 GPU 2, s5 GPU 3, s7 GPU 3.
5. Alert shortfall in code is the mean over closed episodes of max(0.25 - on_time/19, 0), not
   max(0, rho - A_hat)/rho on one running A_hat. Recall and assistance match the stated formula.
6. Planner margin mu: default is not 0. `MARGIN_CF = 0.16456` (`v5/cf_margin.py:67`), used as 0.65824 on-time units
   (`MARGIN_CF / 0.250`). `--mu-mode ewma` in the harness command is a different quantity (a price), unused by cand-tl.
7. kappa is not a planner-only parameter. It also feeds the dispatch ordering key (section 3).
8. FORMULATION.md (D249 draft) states "deviate only if value - harm > margin" with the weight in the value; the code
   also multiplies the margin by the weight (the form stated in the task).
9. Geometry, found before the sweep (CLAUDE.md Step 0):
   - kappa 1 and 4 change almost no decision in the dry cell (section 5). The ordering key sorts by weight, and the
     order is the same for every kappa > 0; in the planner test w p dp - h > mu w the weight cancels except through
     harm and through HOLD_BACK, whose value did not scale with the weight in the traced row. Live kappa 1 and 4 cells
     are expected to differ from kappa 2 by no more than the A/A spread. Only kappa 0 is informative about decisions.
   - mu x 2 (1.31648) is above the largest value per unit weight seen (V/w at most 1.0 in the dry cells), so the
     state planner never deviates: it is a planner-off setting.
   - mu 0 turns almost every evaluation into a Refresh (dry: 119,945 against 4,650). Live this is of order 100 extra
     one-token requests per second. Risk of an invalid or saturated cell, and of `decision.jsonl.gz` and
     `request.jsonl.gz` exceeding the driver's 5 MB commit limit.

## 1. Reference cells (committed, re-scored for this preflight)

Names: `covex-v6-fair-final-cand-tl_n32_s{4,5,7}_1200s_h27_3t_L3_epg_rq30_qp_d356` (A/A: `..._qp_aa_d356`).

| seed | floor | cell | gain | recall / assist gain | alert attain. | meet (of 32) | zero | first token median, queries / all (s) | WARM / REFRESH / RELOAD / HOLD | GPU | head | live2 tree |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 441 | qp | 91 | 50 / 41 | 0.212 | 11 | 1 | 0.442 / 0.499 | 7 / 4580 / 0 / 9 | 2 | 9f288366 | 70188991 |
| 5 | 424 | qp | 93 | 47 / 46 | 0.246 | 16 | 1 | 0.429 / 0.444 | 7 / 5457 / 0 / 7 | 3 | 008d5476 | 4b9d6a93 |
| 7 | 423 | qp | 69 | 24 / 45 | 0.241 | 10 | 1 | 0.407 / 0.426 | 1 / 1443 / 0 / 12 | 3 | 3b2bded5 | 4b9d6a93 |
| 4 | 441 | aa | 93 | 49 / 44 | 0.234 | 17 | 0 | 0.437 / 0.476 | 5 / 3158 / 0 / 12 | 2 | 920c90e1 | 4b9d6a93 |
| 5 | 424 | aa | 93 | 46 / 47 | 0.244 | 17 | 1 | 0.439 / 0.466 | 7 / 5359 / 0 / 6 | 3 | 92e70881 | 4b9d6a93 |
| 7 | 423 | aa | 67 | 25 / 42 | 0.218 | 8 | 1 | 0.429 / 0.443 | 2 / 1982 / 0 / 10 | 2 | 9c50b992 | 4b9d6a93 |

Means over seeds, qp: gain 84.33 (69, 93), recall 40.33, assistance 44.0, alert 0.233, meet 37 of 96, zero 3 of 96.
A/A: gain 84.33 (67, 93), meet 42 of 96, zero 2 of 96. Same-seed A/A differences: gain 2, 0, 2; meet 6, 1, 2;
REFRESH count 1422, 98, 539. All six are valid (err null, run_valid, digests_equal) with the expected harness
environment. All six have `mm_gate` FAIL (assistance timing flag). n_errors 0 to 2.

Orchestration trees: s4 qp `b9a0fbf4`, the other five `617f1799` (adds only the leave-one-out arms).
Run settings: GPU KV pool 62944 tokens, host tier 27 GiB, no server extra flags, 40:40:20, `_L3_epg_rq30_qp`.

Launch command (frozen-grid driver `study_frozen_grid_driver_v50q.sh`, function `cell`):

```
python experiments/orchestration/live2/run_live2_real.py --arm $arm --n-devices 32 --run-s 1200 --host-tier-gib 27 \
  --seed $seed --ratio 40:40:20 --robot-question-set lh_req --kv-capacity-enforced --ss-question-set ss2 \
  --robot-deadline-s 3 --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30 --uplink-question-priority \
  --mode A --calibration results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json \
  --decision-period-s 0.1 --mu-mode ewma --h-s 0.5 --frame-manifest $HOME/data/live2/jpeg/combined_manifest.jsonl \
  --frames-root $HOME/data/live2/frames_by_ref --work $RAW/work --server http://127.0.0.1:$PORT --server-kind vllm \
  --start-server --label ... --out $RAW/runs/$name
```

Environment: FM_SS_FORMAT=B, FAIR_TABLE=v2, LIVE2_SS_TEXT_LOG=1; LIVE2_DECISION_BUF, LIVE2_BELIEF_MEMO, FM_HELDOUT unset.

## 2. Code tree for new cells

Base: `9c50b992` (experiments tree `0acf14d44fc3`, the tree of the s7 A/A cell; same orchestration and live2 trees as
five of the six reference cells) plus the E46 patch. Dry digest of cand-tl is identical on `9c50b992`, on current
main `2b9d21e08`, and on the patched tree: `52ecd30c3fcd850b`, 18,018 rows. Current main adds E43/E45 code (default
off) and a share-admission crash fix; it is not needed.

Patch commit: `8223fd19740414946698dec6549c714acf801eea` (experiments tree `9de65812`, orchestration `ad38f949`,
live2 `d6e13a6a`).
- `live2/arms_v6e46.py` (new): arms `covex-v6-fair-final-cand-tl-e46-{kap0,kap1,kap4,mu0,mu0p5,mu2,log}`.
- `live2/arms.py`: additive registration. `live2/coordinator.py`: writer of the sidecar `e46_planner.jsonl.gz`,
  no file for any other arm.
- `experiments/orchestration/e46/`: lane tooling, dry runner, checker, metrics (`block_score.py` is a verbatim copy
  of the working-tree scorer, which is not on origin).

## 3. Parameters

Paths under `experiments/orchestration/live2/`.

| parameter | name, default | set | read to change a decision | settable by arm kwarg before E46 | shared |
|---|---|---|---|---|---|
| kappa | `GAIN = 2.0` | `deficit_gain_d178.py:96`; `make_rung3(gain=)` `arms_final_ladder.py:477,514`; `arms_v6fairfeed.py:130` | `deficit_feed.py:309` `weight_device`; ordering `arms_v6fairfeed.py:189` into `hybrid/hybrid_arm.py:414,505-509`; planner `planner_deficit_weights.py:66` into `v5/cf_planner.py` (gain, bar, harm) | yes (`gain`) | ordering and planner; flexible split uses it but is off in cand-tl |
| rho | `TARGETS` alert 0.25, recall 0.90, assistance 0.90 | `deficit_feed.py:96` | `deficit_feed.py:293` `shortfall_device` | not swept | all consumers of the weight |
| A_hat | cloud on-time over offered per device (alerts: closed episodes) | deficit feed | same | not swept | same |
| mu | `MARGIN_CF = 0.16456` (0.65824 on-time) | `v5/cf_margin.py:67`; `cf_planner.Counterfactual._margin` | `v5/cf_planner.py:671` (`m_eff`), `:772` (`delta > m_eff`) | only an override scoped to another arm (D261) | other readers of MARGIN_CF are inactive in cand-tl |
| lookahead | `HORIZON_WARM_CAP_S = 120.0` | `v5/cf_cost.py:126` | none (`cf_planner.py:672` records only) | no | other readers inactive in cand-tl |

Committed cells do not log per-decision weight, A_hat, V, mu or horizon (`decision.jsonl` holds emitted actions only;
`coordinator_result.json` holds aggregate counters and end-of-run weights). The sidecar adds them: one row per planner
evaluation (t, device, w, shortfall, p_question, V = value minus KEEP value, mu, mu*w, recorded horizon, chosen,
best) and one row per distinct feed state (device, offered, on_time, episodes, shortfall, w). About 1.0 MB gz.

## 4. Reachability in the committed cells

| cell | planner evaluations | not KEEP | WARM / REFRESH / RELOAD / HOLD | Refresh submitted | MATERIALIZE (rule arm) |
|---|---|---|---|---|---|
| s4 qp | 119766 | 4596 | 7 / 4580 / 0 / 9 | 4580 | 281 |
| s4 aa | 123852 | 3175 | 5 / 3158 / 0 / 12 | 3158 | 269 |
| s5 qp | 114160 | 5471 | 7 / 5457 / 0 / 7 | 5457 | 288 |
| s5 aa | 112864 | 5372 | 7 / 5359 / 0 / 7 | 5359 | 292 |
| s7 qp | 108118 | 1456 | 1 / 1443 / 0 / 12 | 1442 | 282 |
| s7 aa | 106015 | 1994 | 2 / 1982 / 0 / 10 | 1883 | 289 |

End-of-run deficit weights (kappa 2): types range 1.0 to 3.0, type means 1.19 to 1.66; at the end of s4 qp, 8 of 13
alert, 11 of 13 recall and 5 of 6 assistance devices have w > 1. Reload is never chosen. Per-evaluation weights and mu
flips cannot be computed from committed logs. From the dry s4 cell (default): 124,534 evaluations, w != 1 in 119,074
(mean 2.14 where != 1, max 3.0). Static recount on the same evaluations (no closed loop): mu 0 gives 120,009
deviations, 0.5x gives 20,306 (15,645 KEEP rows flip), 1x 4,661, 2x 0 (all 4,661 lost).

## 5. Mechanism verification (dry, seed 4, n32)

### Step 0
Findings in section 0 item 9. Comparator: the committed `_qp_d356` cells; their trees and the E46 tree give the same
dry decisions. No default is changed.

### Step 1, causal chain
kappa: a device's shortfall against its target sets its deficit weight (D177 currency: deficit-weighted on-time cloud
answers); the weight orders dispatch and enters the value of a state action (FORMULATION.md D249 draft, VALUE OF A
STATE ACTION); different weights give different send order and different state actions, hence different on-time cloud
answers. mu: a state action is taken only if value minus harm exceeds the margin (D249 draft, DECISION RULE); a lower
bar admits more Refresh, Warm and Hold actions, which change residency (benefit) and engine load (harm), hence
first-token time and on-time answers. Lookahead: no chain can be written to a decision (ABSENT).

### Step 2, links

| link | quantity | value in the dry cell | varies | read at | verdict |
|---|---|---|---|---|---|
| shortfall to weight | w | 1.0 to 3.0 (kappa 2); all 1.0 (kappa 0); max 2.0 (1); max 5.0 (4) | yes | `deficit_feed.py:309` | present |
| weight to send order | ordering key -w | constant at kappa 0; same order for any kappa > 0 | only 0 against > 0 | `hybrid/hybrid_arm.py:414,505-509` | present at 0, invariant across 1, 2, 4 |
| weight to planner test | w in V and mu*w | as above | mostly cancels | `v5/cf_planner.py:671,772` | present, weak |
| mu to planner test | mu | 0, 0.329, 0.658, 1.316 | yes | `v5/cf_planner.py:772` | present |
| choice to action | KEEP_GPU_WARM, hold, warm | TOUCH 119945 / 19509 / 4650 / 0 | yes | `arms_v6state.py:856-902` | present |
| lookahead cap to benefit | horizon_s | recorded only | no decision change | none | ABSENT |

### Step 2b, decision diffs against default (dry)
Rows present only in default / only in the setting (multiset), and the first differing row.

| setting | rows | only default | only setting | first differing row | planner KEEP / REFRESH / WARM / HOLD |
|---|---|---|---|---|---|
| default | 18018 | 0 | 0 | none | 119873 / 4650 / 7 / 4 |
| kap0 | 29058 | 16354 | 27394 | 314, t 37.7: release_monitor becomes release_infeasible | 121462 / 3182 / 5 / 15 |
| kap1 | 18017 | 23 | 22 | 7095, t 649.3: release_piece becomes release_recall | 119872 / 4650 / 7 / 5 |
| kap4 | 18014 | 92 | 88 | 2892, t 282.5: another monitor request | 119873 / 4650 / 7 / 4 |
| mu0 | 133305 | 6579 | 121866 | 272, t 34.9: release_recall becomes state_action | 4538 / 119945 / 168 / 13 |
| mu0p5 | 32869 | 6579 | 21430 | 2685, t 260.5: release_monitor becomes state_action | 105108 / 19509 / 34 / 13 |
| mu2 | 13390 | 7971 | 3343 | 2868, t 279.3: release_recall becomes release_piece | 124534 / 0 / 0 / 0 |
| cap 0, 60, 240 | 18018 | 0 | 0 | none | as default |

Type read-back at construction (strict, raises): kappa float in `arm._feed.gain`; mu float in `cf._margin().value`:
0.0, 0.32912, 0.65824, 1.31648. In every dry sidecar: 0 weight-formula mismatches, 0 recall or assistance shortfall
mismatches, 0 rows where mu or mu*w differs from the set value.

### Step 3, traced decisions (dry sidecar)
- Default, t 780.6, robo006: shortfall 0.65 (target 0.90), w = 1 + 2 x 0.65/0.9 = 2.4444; mu*w = 0.65824 x 2.4444 =
  1.6090; V = 1.6847 > 1.6090, chosen Refresh.
- kappa 0, t 293.4, robo010: default w 2.111, mu*w 1.3896, V 1.0, KEEP (best HOLD_BACK); kappa 0 w 1.0, mu*w 0.6582,
  V 1.0, HOLD_BACK (that run's shortfall is 0.3 against 0.5 by then).
- mu x 2, t 279.3, robo005: w 1.333, V 1.1179; default bar 0.8777, HOLD_BACK; doubled bar 1.7553, KEEP.
- mu x 0.5, t 260.5, robo006: w 1.0, V 0.3338; default bar 0.6582, KEEP; halved bar 0.3291, Refresh.
Not in this trace: KV bytes and accelerator time charged by the resulting engine request (the dry cell has no engine;
the planner's harm term is inside V and is not logged separately). This is a partial trace by CLAUDE.md Step 3.

### Step 4, negative control
kappa 0 (declared negative control of the weight) changes decisions heavily; mu x 2 removes every planner deviation.
Whether either moves the score can only be read from live cells.

### Step 5, alternative explanations
- kappa 0 effects can come from losing the ordering key rather than from the planner. kappa 1 and 4 leave ordering as
  at 2, so a score change there would have to come from the planner channel, which barely moves in the dry cell.
- mu 0 effects can come from engine load of the added Refresh requests rather than from retention; distinguish by
  first-token time and the submitted Refresh count.

## 6. Consistency baseline (before any new cell)
- Gain mean 84.33 re-scored here, paper 84.3: agree. Meet 37 of 96 and zero 3 of 96: agree with
  `d356_reports/a4_per_device.md`. E43 instrumented cell re-scored +96 (reported +96); its pre-registered score check
  against +91 / +93 failed, and that stands.
- Dry against live (s4): planner evaluations 124,534 against 119,766; Refresh 4,650 against 4,580.
- Proxy: dry cells show which decisions change, not scores or latency.
- Claim linkage: parameter sensitivity of the evaluated policy; no new claim in CLAIMS.md.

## 7. Run plan (18 cells: A then C; B stopped)

Cell name: `covex-v6-fair-final-cand-tl-e46-<key>_n32_s<seed>_1200s_h27_3t_L3_epg_rq30_qp_<key>`.

| slot | GPU 2 (lane g2, port 8031) | GPU 3 (lane g3, port 8032) |
|---|---|---|
| A1 | kap0 s4 | kap1 s4 |
| A2 | kap4 s4 | kap0 s5 |
| A3 | kap1 s5 | kap4 s5 |
| A4 | kap0 s7 | kap1 s7 |
| A5 / C1 | kap4 s7 | mu0 s4 |
| C | mu0p5 s4 | mu2 s4 |
| C | mu0 s5 | mu0p5 s5 |
| C | mu2 s5 | mu0 s7 |
| C | mu0p5 s7 | mu2 s7 |

Every swept value is on both GPUs. Same-seed reference GPU: s4 = 2, s5 = 3, s7 = 3; the checker records the lane in
`harness.json`. About 21.5 min per cell (reference start to end), 9 per lane: about 3.3 h plus a 10 min stagger;
each rerun adds about 22 min.

Disk: about 10 MB committed and about 0.13 GB total per cell (mu0 may be larger); two lane clones of about 6.4 GB each
plus a sparse push clone; the driver refuses to launch below 50 GB free in $HOME.

Commands on the H100 (SRC = the existing queue A clone; BUNDLE = absolute path of the copied bundle):

```
# 0. stop the old queues at a run boundary, keep cron from restarting them, confirm GPUs 2 and 3 are free
touch $SRC/results/orchestration/live2/frozen_test/runs/STOP ~/data/live2/queues/B/STOP
mkdir -p ~/data/live2/watchdog ~/data/live2/watchdog_b
echo E46 > ~/data/live2/watchdog/HOLD; echo E46 > ~/data/live2/watchdog_b/HOLD
nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv
# 1. clones
git -C $SRC fetch $BUNDLE param-sweeps
git -C $SRC show FETCH_HEAD:experiments/orchestration/e46/e46_setup.sh > /tmp/e46_setup.sh
bash /tmp/e46_setup.sh $SRC $BUNDLE
G2=~/Desktop/fm-switching-e46-g2; G3=~/Desktop/fm-switching-e46-g3
# 2. dry launch lines
for q in A B; do DRY=1 QUEUES_CONF=$G2/experiments/orchestration/e46/e46_queues.conf bash $G2/experiments/orchestration/run_queue.sh $q experiments/orchestration/study_frozen_grid_driver_v50q.sh; done
# 3. start (GPU 2 lane first, GPU 3 lane 10 minutes later)
tmux new -d -s envcap2 "bash $G2/experiments/orchestration/e46/e46_envcap.sh $G2 $HOME/data/live2/e46_g2"
tmux new -d -s e46lane2 "cd $G2 && QUEUES_CONF=$G2/experiments/orchestration/e46/e46_queues.conf Q_SKIP_SFX=.e46g2 bash experiments/orchestration/run_queue.sh A experiments/orchestration/study_frozen_grid_driver_v50q.sh"
tmux new -d -s envcap3 "bash $G3/experiments/orchestration/e46/e46_envcap.sh $G3 $HOME/data/live2/e46_g3"
tmux new -d -s e46lane3 "cd $G3 && QUEUES_CONF=$G3/experiments/orchestration/e46/e46_queues.conf Q_SKIP_SFX=.e46g3 bash experiments/orchestration/run_queue.sh B experiments/orchestration/study_frozen_grid_driver_v50q.sh"
# 4. per cell check (lane L = g2 with WD=watchdog, or g3 with WD=watchdog_b)
cd ~/Desktop/fm-switching-e46-$L; R=results/orchestration/live2/frozen_test
python3 -I experiments/orchestration/e46/e46_check.py $R/runs/$NAME \
  --ref $R/runs/covex-v6-fair-final-cand-tl_n32_s${SEED}_1200s_h27_3t_L3_epg_rq30_qp_d356 --key $KEY \
  --queue-log $R/frozen_grid_e46_$L.log --watchdog-log ~/data/live2/$WD/watchdog.log
# 5. push (param-sweeps only), after any cell
bash ~/Desktop/fm-switching-e46-push/experiments/orchestration/e46/e46_push.sh
# 6. stop when the lists are done (the driver otherwise polls)
touch ~/data/live2/queues/e46_g2.STOP ~/data/live2/queues/e46_g3.STOP; rm ~/data/live2/watchdog/HOLD ~/data/live2/watchdog_b/HOLD
```

Notes. The lane clones are on non-main branches, so the unchanged driver commits locally and never pushes ("SYNC
REFUSED" and "PUSH NOT ON ORIGIN" in the lane log are expected). The driver reruns an invalid cell once (`_rerun`).
A cell that is valid but fails check 3 (engine restart or watchdog event) is rerun once by hand: append the same line
with tag `..._rerun` to the lane's list file and CELLS file and update that list's sha256 in `V6_GATE_OK`. A cell with
no `cell.json` within 120 s sets STOP and HOLD. Any untracked file the existing queue clones need besides
`hf-token.txt` must be copied into the lane clones before starting. Files over 5 MB stay uncommitted on the H100.

Metrics (after the cells, where the scorer and an `origin/main` clone are available):

```
FM_BLOCKSCORE_ROOT=<empty dir> python3 -I experiments/orchestration/e46/e46_metrics.py cells.txt --repo <clone> --out e46_metrics.md
# cells.txt lines: setting | seed | gpu | cell directory   (include the three reference cells as "default")
```

Positive control done: on the six reference cells the metrics script reproduces section 1.

## 8. Results
Not run.

## 9. Sanity results and anomalies
Not run.
