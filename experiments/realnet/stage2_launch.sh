#!/usr/bin/env bash
# StudyREAL-NET stage 2 (user ruling 2026-11-30): live cells with the wifi6-8clients latency (44.8 ms RTT)
# applied as a software delay in every client. One subcommand per host. Nothing here starts by itself.
#   server           H100: real_cell + the harness-started vLLM on GPU 2, core set A
#                    env: ARM NAME CELL_JSON N [QP=1] [RUN_S=1200] [TRACE]
#   real <dev>       a real Jetson; env: SERVER TAG ADDED_UP_MS
#   virtual          flash; env: SERVER TAG ADDED_UP_MS DEVICES (comma list)
set -euo pipefail
RUN_S=${RUN_S:-1200}
case "${1:-}" in
server)
  : "${ARM:?}" "${NAME:?}" "${CELL_JSON:?}" "${N:?}"
  cd "${REPO:-$HOME/realnet_d356_live/repo}"
  export CUDA_VISIBLE_DEVICES=GPU-4f1d7e47-e769-a289-4860-e71c0d97267c
  export F_GPU_UUID=$CUDA_VISIBLE_DEVICES CLEAN_GPU_UUID=$CUDA_VISIBLE_DEVICES
  export FM_SS_FORMAT=B FAIR_TABLE=v2 LIVE2_SS_TEXT_LOG=1
  unset FM_HELDOUT LIVE2_DECISION_BUF LIVE2_BELIEF_MEMO || true
  export FM_QUEUE=LIVE F_PORT=8031      # never A or B (user ruling); both queue trees are exempt, LIVE.pids registers us
  export FM_PILOT_OUT=results/orchestration/realnet_pilot FM_PILOT_WORK=$HOME/realnet_d356_live/pilot_work
  mkdir -p "$FM_PILOT_OUT" "$FM_PILOT_WORK" logs results/orchestration/live2/pilot
  TRACE=${TRACE:-$HOME/data/live2/frozen_grid/work/traces/seed4_n${N}_1200s_A_r40-40-20_lh_req_ss2_L3_epg_perframe_rq30}
  QPFLAG=""; [ "${QP:-0}" = 1 ] && QPFLAG="--uplink-question-priority"
  mkdir -p "$HOME/realnet_d356_live/run"; echo $$ > "$HOME/realnet_d356_live/run/server.pid"
  exec taskset -c 0-7,9-15,64-71,73-79 $HOME/.venvs/fm-switching-vllm/bin/python experiments/realnet/real_cell.py \
    --expect-devices "$N" --port 47900 --barrier-timeout-s "${BARRIER_S:-300}" --cell "$CELL_JSON" ${ALLOW_SHORT:+--allow-short-run} \
    --arm "$ARM" --n-devices "$N" --run-s "$RUN_S" --host-tier-gib 27 \
    --seed 4 --ratio 40:40:20 --robot-question-set lh_req --kv-capacity-enforced --ss-question-set ss2 \
    --robot-deadline-s 3 --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30 $QPFLAG --mode A \
    --calibration results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json \
    --decision-period-s 0.1 --mu-mode ewma --h-s 0.5 \
    --frame-manifest $HOME/data/live2/jpeg/combined_manifest.jsonl --frames-root $HOME/data/live2/frames_by_ref \
    --work $HOME/realnet_d356_live/work --server http://127.0.0.1:8031 --server-kind vllm --start-server \
    --trace-dir "$TRACE" --label "REALNET_STAGE2 ${NAME}" --out "results/orchestration/realnet/${NAME}"
  ;;
twin)
  # EMULATED TWIN of a live cell: the committed in-process harness (run_live2_real, no network) with the same arm,
  # seed, n and trace, and the SAME network condition: every device RTT 44.8 ms, no rate cap (--uniform-link-rtt-ms).
  : "${ARM:?}" "${NAME:?}" "${N:?}"
  cd "${REPO:-$HOME/realnet_d356_live/repo}"
  export CUDA_VISIBLE_DEVICES=GPU-4f1d7e47-e769-a289-4860-e71c0d97267c
  export F_GPU_UUID=$CUDA_VISIBLE_DEVICES CLEAN_GPU_UUID=$CUDA_VISIBLE_DEVICES
  export FM_SS_FORMAT=B FAIR_TABLE=v2 LIVE2_SS_TEXT_LOG=1
  unset FM_HELDOUT LIVE2_DECISION_BUF LIVE2_BELIEF_MEMO || true
  export FM_QUEUE=LIVE F_PORT=8031
  export FM_PILOT_OUT=results/orchestration/realnet_pilot FM_PILOT_WORK=$HOME/realnet_d356_live/pilot_work
  mkdir -p "$FM_PILOT_OUT" "$FM_PILOT_WORK" logs results/orchestration/live2/pilot
  TRACE=${TRACE:-$HOME/data/live2/frozen_grid/work/traces/seed4_n${N}_1200s_A_r40-40-20_lh_req_ss2_L3_epg_perframe_rq30}
  QPFLAG=""; [ "${QP:-0}" = 1 ] && QPFLAG="--uplink-question-priority"
  mkdir -p "$HOME/realnet_d356_live/run"; echo $$ > "$HOME/realnet_d356_live/run/server.pid"
  exec taskset -c 0-7,9-15,64-71,73-79 $HOME/.venvs/fm-switching-vllm/bin/python experiments/orchestration/live2/run_live2_real.py \
    --arm "$ARM" --n-devices "$N" --run-s "$RUN_S" --host-tier-gib 27 \
    --seed 4 --ratio 40:40:20 --robot-question-set lh_req --kv-capacity-enforced --ss-question-set ss2 \
    --robot-deadline-s 3 --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30 $QPFLAG --mode A \
    --calibration results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json \
    --decision-period-s 0.1 --mu-mode ewma --h-s 0.5 --uniform-link-rtt-ms "${RTT_MS:-44.8}" \
    --frame-manifest $HOME/data/live2/jpeg/combined_manifest.jsonl --frames-root $HOME/data/live2/frames_by_ref \
    --work $HOME/realnet_d356_live/work --server http://127.0.0.1:8031 --server-kind vllm --start-server \
    --trace-dir "$TRACE" --label "REALNET_STAGE2_TWIN ${NAME}" --out "results/orchestration/realnet/${NAME}"
  ;;
real)
  DEV=${2:?device id}; SRV=${SERVER:?}; TAG=${TAG:?}
  cd "$HOME/realnet_d356/code"; OUT="$HOME/realnet_d356/out_${TAG}_$DEV"; mkdir -p "$OUT"; echo $$ > "$OUT/client.pid"
  exec python3 -B device_agent.py --slice "$HOME/realnet_d356/${SLICES:-slices}/$DEV" --server "$SRV" \
    --frames-root "$HOME/realnet_d356/frames_$DEV" --require-real-frames --out "$OUT" \
    --added-delay-up-ms "${ADDED_UP_MS:-0}"
  ;;
virtual)
  SRV=${SERVER:?}; TAG=${TAG:?}; DEVICES=${DEVICES:?}
  cd "$HOME/realnet_d356/code"; OUT="$HOME/realnet_d356/out_${TAG}_virtual"; mkdir -p "$OUT"; echo $$ > "$OUT/client.pid"
  exec python3 -B emulated_fleet_client.py --slice-root "$HOME/realnet_d356/${SLICES:-slices}" --devices "$DEVICES" \
    --server "$SRV" --frames-root "$HOME/realnet_d356/frames_virtual" --require-real-frames --out "$OUT" \
    --added-delay-up-ms "${ADDED_UP_MS:-0}"
  ;;
*) echo "usage: stage2_launch.sh server | real <dev> | virtual" >&2; exit 2;;
esac
