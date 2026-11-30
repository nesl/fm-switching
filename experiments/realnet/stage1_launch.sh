#!/usr/bin/env bash
# StudyREAL-NET stage 1 (SMOKE, plumbing only): the exact commands, one subcommand per host.
# Nothing here starts by itself; the live agent runs each subcommand in order after flash's GO.
#   server           H100: vLLM on GPU 2 (started by the harness) + real coordinator + front end, core set A
#   real  <dev>      a real Jetson (dash000 on orin-2, robo000 on orin-1, asst000 on orin-4)
#   virtual          flash: the 13 virtual Jetsons, one process, one thread per device
# Kill by PID only (never pkill -f): each subcommand writes its PID to $LAUNCH_DIR/<name>.pid.
set -euo pipefail
NAME=covex-v6-fair-final-cand-tl_n16_s4_300s_L3_epg_rq30_qp_smoke_d356
PORT=47900
case "${1:-}" in
server)
  cd "${REPO:-$HOME/realnet_d356_live/repo}"
  export CUDA_VISIBLE_DEVICES=GPU-4f1d7e47-e769-a289-4860-e71c0d97267c   # GPU 2 only
  export F_GPU_UUID=$CUDA_VISIBLE_DEVICES CLEAN_GPU_UUID=$CUDA_VISIBLE_DEVICES
  export FM_SS_FORMAT=B FAIR_TABLE=v2 LIVE2_SS_TEXT_LOG=1
  unset FM_HELDOUT LIVE2_DECISION_BUF LIVE2_BELIEF_MEMO || true
  # The pilot glue defaults to the queue's own work dir (~/data/live2/pilot) and output dir; keep every
  # write of this run inside the live study's own directory (D351 per-queue override).
  # D351 two-queue scoping: the harness's pre-start exclusivity guard counts every other process of this
  # user unless FM_QUEUE names a queue; with a name that is neither A nor B both registered queue trees
  # are exempt. LIVE.pids (written by the H100) registers our roots. This READS pid files only.
  export FM_QUEUE=LIVE F_PORT=8031     # user ruling 2026-11-30: never A or B; queue A and B trees are both exempt
  export FM_PILOT_OUT=results/orchestration/realnet_pilot FM_PILOT_WORK=$HOME/realnet_d356_live/pilot_work
  mkdir -p "$FM_PILOT_OUT" "$FM_PILOT_WORK" logs results/orchestration/live2/pilot
  TRACE=$HOME/data/live2/frozen_grid/work/traces/seed4_n16_1200s_A_r40-40-20_lh_req_ss2_L3_epg_perframe_rq30
  mkdir -p "${LAUNCH_DIR:-$HOME/realnet_d356_live/run}" "$HOME/realnet_d356_live/work"
  echo $$ > "${LAUNCH_DIR:-$HOME/realnet_d356_live/run}/server.pid"
  exec taskset -c 0-7,9-15,64-71,73-79 $HOME/.venvs/fm-switching-vllm/bin/python experiments/realnet/real_cell.py \
    --expect-devices 16 --port $PORT --cell experiments/realnet/cells/cell_stage1_smoke.json --allow-short-run \
    --arm covex-v6-fair-final-cand-tl --n-devices 16 --run-s 300 --host-tier-gib 27 \
    --seed 4 --ratio 40:40:20 --robot-question-set lh_req --kv-capacity-enforced --ss-question-set ss2 \
    --robot-deadline-s 3 --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30 \
    --uplink-question-priority --mode A \
    --calibration results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json \
    --decision-period-s 0.1 --mu-mode ewma --h-s 0.5 \
    --frame-manifest $HOME/data/live2/jpeg/combined_manifest.jsonl --frames-root $HOME/data/live2/frames_by_ref \
    --work $HOME/realnet_d356_live/work --server http://127.0.0.1:8031 --server-kind vllm --start-server \
    --trace-dir "$TRACE" --label "REALNET_STAGE1_SMOKE (plumbing only, never scored)" \
    --out results/orchestration/realnet/$NAME
  ;;
real)
  DEV=${2:?device id}; SRV=${SERVER:?SERVER=host:port (orin-4: fe80::a236:bcff:fecc:9c1c%eth0:47900)}
  cd "$HOME/realnet_d356/code"
  mkdir -p "$HOME/realnet_d356/out_$DEV"
  echo $$ > "$HOME/realnet_d356/out_$DEV/client.pid"
  exec python3 -B device_agent.py --slice "$HOME/realnet_d356/slices300/$DEV" --server "$SRV" \
    --frames-root "$HOME/realnet_d356/frames_$DEV" --require-real-frames --out "$HOME/realnet_d356/out_$DEV" \
    --added-delay-up-ms "${ADDED_UP_MS:-0}"
  ;;
virtual)
  SRV=${SERVER:?SERVER=172.17.45.79:47900}
  cd "$HOME/realnet_d356/code"
  mkdir -p "$HOME/realnet_d356/out_virtual"
  echo $$ > "$HOME/realnet_d356/out_virtual/client.pid"
  exec python3 -B emulated_fleet_client.py --slice-root "$HOME/realnet_d356/slices300" \
    --devices dash001,dash002,dash003,dash004,dash005,robo001,robo002,robo003,robo004,robo005,robo006,asst001,asst002 \
    --server "$SRV" --frames-root "$HOME/realnet_d356/frames_virtual" --require-real-frames \
    --out "$HOME/realnet_d356/out_virtual" --added-delay-up-ms "${ADDED_UP_MS:-0}"
  ;;
*) echo "usage: stage1_launch.sh server | real <dev> | virtual" >&2; exit 2;;
esac
