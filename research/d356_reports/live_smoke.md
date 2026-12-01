# StudyREAL-NET stage 1: smoke test (SMOKE, plumbing only, never scored), 2026-11-30

**Result: all 8 run checks pass.** This is a transport and harness test. Nothing here is a measurement,
no number below may be quoted as a result, and the cell is not comparable with any 1,200 s emulated cell.
Cell: `covex-v6-fair-final-cand-tl_n16_s4_300s_L3_epg_rq30_qp_smoke_d356`, seed 4, n 16, arm `covex-v6-fair-final-cand-tl` with `_qp`,
first 300 s of the `_L3_epg_rq30` recipe trace, raw lab LAN, no shaping. 3 real Jetsons (orin-2 dashcam dash000, orin-1 robot robo000,
orin-4 assistive asst000) + 13 virtual Jetsons on flash. Results: `results/orchestration/realnet/<cell>/` on this branch.

## Pre-flight

| check | result | evidence |
|---|---|---|
| a GPU 2 + core set A released | PASS | release post 11:56:29 relayed by flash. Read-only check at 13:53:33 (H100 clock): GPU 2 4 MiB, 0 %, no compute app, ports 8031 and 47900 free, queue A watchdog entry commented out (paused by flash at 13:50:37), no stale process on any host. |
| b slices, mapping, frames | PASS | gate 1 reunion digest `dea01c85776d1882`, also verified on the H100 itself. Real: dash000 on orin-2 (2,176 frames, 140,529,930 B, sha256 checked), robo000 on orin-1 (603 frames, 15,800,717 B real vs 14,742,000 B charged), asst000 on orin-4 (119 frames, 7,129,330 B real vs 2,923,830 B charged). Virtual: 13 slices, 15,128 frames, all on flash local disk at `~/realnet_d356/frames_virtual` (Nexar 11,012, S-EMBER 3,878, RealWorldQA 238; 14,890 sha256-verified, 238 RealWorldQA have no manifest entry). The 300 s window uses 502 / 153 / 29 frames for the three real devices. |
| c lookup table (gate 3) | PASS | `device_agent --selftest` 8/8 on the 3 real and 13 virtual 300 s slices, 0 missing answers. |
| d reachability | PASS | RTT p50/p99 ms to the H100: orin-1 1.230/1.340, orin-2 1.110/1.320, flash 0.331/0.450, orin-4 0.851/0.881 (IPv6 link-local). 2026-11-25 floors: orin-1 1.31/1.40, orin-2 1.11/1.33. TCP to port 47900 worked from all hosts in the run. |
| e tests | PASS | `tests/test_realnet.py` 137/137 at the code commit used for the run. |

orin-4 path used: **IPv6 link-local** `fe80::a236:bcff:fecc:9c1c%eth0` (user ruling), no H100 network change. orin-1, orin-2 and flash: 172.17.45.79.

## Run (H100 clock, 2026-11-30)

| event | time |
|---|---|
| pre-flight read-only check | 13:53:33 |
| front end started (real_cell PID 3852453, core set A, GPU 2 only) | 13:53:46 |
| 16 clients launched, barrier 16/16 released once, vLLM started | 13:53:51 |
| vLLM healthy (startup about 67 s) | 13:54:56 |
| t = 0 (`t0_unix` 1796075696.35) | 13:54:56 |
| run end (wall 301.56 s) | 13:59:57 |
| real_cell exited, vLLM stopped by the harness | about 14:00:03 |
| idle GPU holder started (PID 3868176, 85.0 GiB, logged in `~/realnet_d356_live/run/holder.log`) | 14:00:05.409 |

2,933 opportunities in the 300 s window: 2,813 monitor, 120 recall. 2,568 cloud answers delivered, 2,492 of them by their deadline.

## The 8 run checks

| # | check | result | evidence |
|---|---|---|---|
| 1 | all 16 devices register, barrier releases t=0 once | PASS | roster 16, "barrier: 16 devices registered" once in the server log, 16 `done` messages. |
| 2 | frames sent per device = frames in its slice, no schema errors | PASS | per-device `frame_check`: missing_from_wire 0 and extra_on_wire 0 for dash000, robo000, asst000. n_synthetic 0. `unmatched_wire_events` [], `recv_error`/`send_error` None, fairness digest sent equals trace over the first 300 s (`digests_equal` true). The only server "error" is the accepted short-run note. Virtual fleet: 13 of 13 ok, 0 failed. |
| 3 | every query ends in exactly one outcome | PASS | 2,933 opportunities, 2,933 device-log records, each opportunity id exactly once on all 16 devices. Cloud by deadline 2,492, profiled device response 441. |
| 4 | fallback exercised and logged with its `device_score` | PASS, 441 fallbacks (not forced) | all 441 carry `device_score`. 365 had no cloud answer, 76 arrived after the deadline. By device: dash000 98, dash001 31, dash002 64, dash003 71, dash004 61, dash005 116; no robot or assistive fallbacks. Example: dash000 `opp0000252` score -6.31, cloud answer 1.09 s after capture against a 1.0 s deadline. |
| 5 | `answers_without_device_ack` = 0, no invented opportunity_id | PASS | answers_without_device_ack 0, unroutable replies 0, 2,933 outcome ids all in the slices. |
| 6 | tick lateness p99 < 50 ms on the H100 | PASS | p99 0.59 ms, p50 0.13 ms, max 6.63 ms over 30,137 ticks. |
| 7 | uplink queue_s per device | reported | p50/p99/max in ms: real dash000 0.422/0.707/1.206, robo000 0.435/0.537/0.678, asst000 0.473/0.574/0.579. Virtual: dash 0.108-0.119 / 0.145-0.164 / 0.164-0.378, robo 0.112-0.117 / 0.162-0.242 / 0.173-0.266, asst 0.123-0.129 / 1.19-1.40 / 1.50-4.35. Worst p99 1.40 ms, worst max 4.35 ms. |
| 8 | `run_valid` and complete per-device logs | PASS | `run_valid` true, 16 of 16 device logs and 16 uplink logs, launch summaries for all four client hosts. |

## Deviations and facts the report must carry

1. **Seven earlier attempts, none counted.** (1) Import error: my trimmed clone lacked a `results/` file; (2) missing `logs/` dir; (3) missing pilot dir; (4) the harness exclusivity guard refused because queue B's cell was running (fixed by `FM_QUEUE=A F_PORT=8031`, which exempts queue B's registered tree and only reads its pid file); (5) 13:27 run aborted by me at 13:28:34 on flash's instruction (no-start/no-stop window), archived `_ABORTED_1328_DROPPED`; (6) 13:30 vLLM could not allocate because user liying's job took 27 GB of GPU 2 at 13:30:22 (not touched, freed 13:40:18), archived `_FAILED_1330_GPU2_FOREIGN_DROPPED`; (7) 13:41 run invalid because queue A's cron watchdog (orphan-server rule, `kill -INT 3815668` at 13:44:01) killed my vLLM, 1,674 of 2,765 requests errored, archived `_INVALID_WATCHDOG_KILL_1344_DROPPED`. The watchdog was then paused by flash, the user's ruling.
2. **Short run.** `real_cell` refuses a run shorter than the trace; I added an opt-in `--allow-short-run` (default off) that compares the digest over the first `run_s` seconds and writes `digest_scope` in `run_meta.json`. Slices are trimmed with `trim_slices.py`.
3. **Launcher changes**: `FM_PILOT_WORK` and `FM_PILOT_OUT` point into `~/realnet_d356_live` (the pilot glue defaults to the queue's work dir); `FM_QUEUE=A`, `F_PORT=8031`.
4. **FIFO client** (D-L6): `_qp` is on the coordinator side only; question-first is not implemented on the device uplink, so `_qp` is not exercised there. `queue_s` on the raw LAN is about 0.1 to 1 ms and carries almost no information; it matters only under shaping.
5. **Real bytes exceed charged bytes** for robot (+57.8 %: 5,815,552 B real vs 3,685,500 B charged, 150 frames) and assistive (+180 %: 1,998,222 vs 712,530 B, 29 frames). The dashcam matches exactly (25,968,706 B, 502 frames). The coordinator was told the charged sizes.
6. **Little recall traffic in 300 s.** robo001 and robo003 asked 0 questions in the window, the other robots 3 to 9; the robot recall path is only lightly exercised by a 300 s smoke.
7. **Device answers are replayed** from the recipe trace's `device_answers.jsonl` (sha256 `d833467857b5766e4400143ff2aef1dc952d7b56606caafd641c70a12c265bef`). The assistive answers' host is `unconfirmed` in that file (StudySS1 8492e02, no `_provenance` block); robot answers per D87 were produced on A6000/H100, not Orin.
8. **Foreign processes on core set A** (kangyang agent-env python, load_gen.py) were present earlier; during the run GPU 2 held only my vLLM (compute list sampled every 7 to 12 s, no foreign app). I did not capture a `top` sample of core set A during the passing run, so I cannot report their CPU for it; the H100 side reports foreign load.
9. **Clocks.** orin-4's clock is about 2 h behind. The server stamps arrival and all reported times are server-side or device-local, so it enters no metric.
10. **Disk.** My H100 directory `~/realnet_d356_live` is about 4.2 GB (a clone with a sparse checkout, 1.7 GB tree plus 2.5 GB `.git`); it can be trimmed after stage 2.
11. **GPU holder.** Per the user's ruling an idle process holds GPU 2 between runs (no vLLM, no cache). It is killed by PID before the next run's vLLM and at "live runs done, GPU 2 released".
12. **Watchdog.** `watchdog.log` has no line that mentions my processes after the pause (last A line 13:50:02). The queue A watchdog stays paused until I post "live runs done, GPU 2 released".

## Exact commands

All on branch `live-experiment-d356`; the H100 clone was at `1a58a0c5` for the run. `experiments/realnet/stage1_launch.sh` holds the per-host commands.

    # H100 (real_cell, vLLM started by the harness as its child), after FM_QUEUE=A F_PORT=8031 FM_PILOT_OUT FM_PILOT_WORK exports
    taskset -c 0-7,9-15,64-71,73-79 ~/.venvs/fm-switching-vllm/bin/python experiments/realnet/real_cell.py \
      --expect-devices 16 --port 47900 --cell experiments/realnet/cells/cell_stage1_smoke.json --allow-short-run \
      --arm covex-v6-fair-final-cand-tl --n-devices 16 --run-s 300 --host-tier-gib 27 --seed 4 --ratio 40:40:20 \
      --robot-question-set lh_req --kv-capacity-enforced --ss-question-set ss2 --robot-deadline-s 3 \
      --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30 --uplink-question-priority --mode A \
      --calibration results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json \
      --decision-period-s 0.1 --mu-mode ewma --h-s 0.5 --frame-manifest $HOME/data/live2/jpeg/combined_manifest.jsonl \
      --frames-root $HOME/data/live2/frames_by_ref --work $HOME/realnet_d356_live/work --server http://127.0.0.1:8031 \
      --server-kind vllm --start-server --trace-dir <recipe trace on the H100> --label "REALNET_STAGE1_SMOKE" --out results/orchestration/realnet/<cell>
    # Jetsons (FIFO clients, real JPEGs, strict)
    SERVER=172.17.45.79:47900 bash stage1_launch.sh real dash000    # orin-2
    SERVER=172.17.45.79:47900 bash stage1_launch.sh real robo000    # orin-1
    SERVER='fe80::a236:bcff:fecc:9c1c%eth0:47900' bash stage1_launch.sh real asst000    # orin-4
    # flash: 13 virtual devices, one process
    SERVER=172.17.45.79:47900 bash stage1_launch.sh virtual

Not done: stage 2 (live `cand-tl` vs `mooncake-v3` with emulated twins, 1,200 s). It needs the user's go.
