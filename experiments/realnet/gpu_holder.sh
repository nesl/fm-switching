#!/usr/bin/env bash
# start | stop the idle GPU holder on GPU 2 (core set A). Every action is logged with PID and time.
set -u
RUN=${RUN:-$HOME/realnet_d356_live/run}; mkdir -p "$RUN"
LOG=$RUN/holder.log; PIDF=$RUN/holder.pid
GPU2=GPU-4f1d7e47-e769-a289-4860-e71c0d97267c
case "${1:-}" in
start)
  if [ -f "$PIDF" ] && kill -0 "$(cat $PIDF)" 2>/dev/null; then echo "holder already running pid $(cat $PIDF)"; exit 1; fi
  CUDA_VISIBLE_DEVICES=$GPU2 setsid nohup taskset -c 0-7,9-15,64-71,73-79 \
    $HOME/.venvs/fm-switching-vllm/bin/python3 "$(dirname "$0")/gpu_holder.py" "${GIB:-85}" > "$RUN/holder.out" 2>&1 < /dev/null &
  echo $! > "$PIDF"
  for i in $(seq 1 40); do grep -q "holding" "$RUN/holder.out" 2>/dev/null && break; sleep 0.5; done
  echo "$(date '+%F %T.%3N') HOLDER START pid $(cat $PIDF) $(cat $RUN/holder.out | tail -1) gpu2_used=$(nvidia-smi -i $GPU2 --query-gpu=memory.used --format=csv,noheader)" | tee -a "$LOG";;
stop)
  p=$(cat "$PIDF" 2>/dev/null) || { echo "no holder pid file"; exit 1; }
  kill -TERM "$p" 2>/dev/null
  for i in $(seq 1 40); do kill -0 "$p" 2>/dev/null || break; sleep 0.5; done
  kill -0 "$p" 2>/dev/null && { echo "$(date '+%F %T.%3N') HOLDER pid $p still alive after 20 s: NOT killing harder; report" | tee -a "$LOG"; exit 2; }
  rm -f "$PIDF"
  echo "$(date '+%F %T.%3N') HOLDER STOP pid $p gpu2_used=$(nvidia-smi -i $GPU2 --query-gpu=memory.used --format=csv,noheader) apps=$(nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader | grep -c 4f1d7e47)" | tee -a "$LOG";;
*) echo "usage: gpu_holder.sh start|stop" >&2; exit 2;;
esac
