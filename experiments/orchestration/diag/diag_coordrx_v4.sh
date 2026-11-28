#!/bin/bash
# DIAG only, never scored. Run on the H100 ONLY when the frozen-grid driver is NOT holding GPU 2.
# Usage: bash diag_coordrx.sh [arm=mooncake] [n=20] [run_s=720]
# No harness edit. v4 (D346 ruling a): the coordinator CHILD is LAUNCHED under py-spy (ptrace of one's own child works under ptrace_scope=1;
# attach by pid failed in v3). Files next to this script: v4/site/sitecustomize.py, v4/pyspy_child_wrapper.sh, v4/sampler.py, v4/summarize_gil.py.
# Needs py-spy in a SEPARATE venv (PYSPY=...). Run only when the frozen-grid driver does NOT hold GPU 2. Never scored.
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ARM=${1:-mooncake}; N=${2:-20}; RUN_S=${3:-720}; SEED=4
cd /home/pragya/Desktop/fm-switching
export CUDA_VISIBLE_DEVICES=GPU-4f1d7e47-e769-a289-4860-e71c0d97267c
# v3: the same three GPU variables as the frozen-grid driver (lines 60-62), so the harness start check watches GPU 2 (v2 watched GPU 1: study_clean_vllm.py:54 default)
export F_GPU_UUID=$CUDA_VISIBLE_DEVICES CLEAN_GPU_UUID=$CUDA_VISIBLE_DEVICES
export HF_TOKEN=$(cat hf-token.txt)
PY=~/.venvs/fm-switching-vllm/bin/python
PYSPY=${PYSPY:-$(command -v py-spy || echo ~/.venvs/pyspy/bin/py-spy)}   # pip install py-spy into a SEPARATE venv
RAW=$HOME/data/live2/diag_coordrx
NAME=${ARM}_n${N}_s${SEED}_${RUN_S}s_h27_3t_L3_epg_rq30_DIAG4
D=$RAW/runs/$NAME
[ -e "$D" ] && { echo "refusing: $D exists (stale-dir hazard)"; exit 1; }
mkdir -p $D $RAW/work
CAL=results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json
ARGS=(experiments/orchestration/live2/run_live2_real.py --arm $ARM --n-devices $N --run-s $RUN_S --host-tier-gib 27
  --seed $SEED --ratio 40:40:20 --robot-question-set lh_req --kv-capacity-enforced --ss-question-set ss2
  --robot-deadline-s 3 --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30
  --mode A --calibration $CAL --decision-period-s 0.1 --mu-mode ewma --h-s 0.5
  --frame-manifest $HOME/data/live2/jpeg/combined_manifest.jsonl --frames-root $HOME/data/live2/frames_by_ref
  --work $RAW/work --server http://127.0.0.1:8031 --server-kind vllm --start-server
  --label "DIAG_NOT_SCORED coordrx $NAME" --out $D)
# ---- v4 instrument. The harness start check (E.snapshot('pre_start')) runs BEFORE the child exists and the child chain
# (wrapper bash -> py-spy -> python) is a descendant of the harness process, so tree(os.getpid()) excludes it from
# ours_outside_job. The sampler is NOT in that tree: it runs under a symlink name containing none of python/vllm/ffmpeg/torch
# (OURS_PAT) and uses ~1% CPU (< 20), so the rule does not match it. Both checked on flash with v4/chk_outside.py.
V4=$RAW/v4; rm -rf $V4; mkdir -p $V4; cp -r $HERE/v4/. $V4/; chmod +x $V4/pyspy_child_wrapper.sh
ln -sf "$(command -v python3)" $V4/dsampler
PYOUT=$RAW/runs/$NAME.pyspy; mkdir -p $PYOUT
export DIAG_PYSPY_OUT=$PYOUT DIAG_PYSPY_WRAPPER=$V4/pyspy_child_wrapper.sh DIAG_PYSPY_BIN=$PYSPY DIAG_PYSPY_RATE=${PYSPY_RATE:-20}
export PYTHONPATH="$V4/site:${PYTHONPATH:-}"
( exec $PY "${ARGS[@]}" ) > $D.stdout 2>&1 < /dev/null &
WP=$!
sleep 2
S=$D.sampler.tsv
setsid -f $V4/dsampler $V4/sampler.py $WP $S 5 8031 > $D.sampler.err 2>&1
# server-side series (unchanged from v3): vLLM running/waiting, generation tokens, decision/request log tails, close-wait counts
T0=$(date +%s.%N); SM=$D.server5s.tsv
echo -e "wall_s\tvllm_running\tvllm_waiting\tgen_tokens\thealth\tdec_rows\tdec_last_t\treq_rows\treq_last_t_submit\tclient_close_wait\tclient_fin_wait\tsrv_log_lines\tsrv_log_errlines" > $SM
while kill -0 $WP 2>/dev/null; do
  now=$(date +%s.%N); w=$(echo "$now - $T0" | bc)
  m=$(curl -s -m 2 http://127.0.0.1:8031/metrics 2>/dev/null)
  run=$(echo "$m" | awk '/^vllm:num_requests_running/{print $2; exit}'); wt=$(echo "$m" | awk '/^vllm:num_requests_waiting/{print $2; exit}')
  gen=$(echo "$m" | awk '/^vllm:generation_tokens_total/{print $2; exit}')
  hl=$(curl -s -m 2 -o /dev/null -w '%{http_code}' http://127.0.0.1:8031/health 2>/dev/null)
  dr=$(wc -l < $D/decision.jsonl 2>/dev/null); dt=$(tail -n 2 $D/decision.jsonl 2>/dev/null | head -1 | jq -r .t 2>/dev/null)
  rr=$(wc -l < $D/request.jsonl 2>/dev/null); rt=$(tail -n 2 $D/request.jsonl 2>/dev/null | head -1 | jq -r .t_submit 2>/dev/null)
  cw=$(ss -Htn state close-wait '( dport = :8031 )' 2>/dev/null | wc -l)
  fw=$(ss -Htn state fin-wait-1 state fin-wait-2 '( dport = :8031 )' 2>/dev/null | wc -l)
  SLOG=${SLOG:-$(grep -oE '"log": "[^"]+"' $D.stdout 2>/dev/null | head -1 | cut -d'"' -f4)}
  sl=$( [ -n "$SLOG" ] && wc -l < "$SLOG" 2>/dev/null); se=$( [ -n "$SLOG" ] && grep -ciE 'error|abort|disconnect|timeout|reset|exception' "$SLOG" 2>/dev/null)
  echo -e "$w\t$run\t$wt\t$gen\t$hl\t$dr\t$dt\t$rr\t$rt\t$cw\t$fw\t$sl\t$se" >> $SM
  sleep 5
done
wait $WP; echo "exit $?" >> $D.stdout
[ -n "${SLOG:-}" ] && cp "$SLOG" $D.server.log
grep -n "ReadError" $D/request.jsonl 2>/dev/null | head -50 > $D.readerrors.txt
sleep 5
cp $PYOUT/pyspy_gil_child.txt $D.pyspy_gil.txt 2>/dev/null
python3 $V4/summarize_gil.py $D.pyspy_gil.txt 15 > $D.pyspy_summary.txt 2>&1
echo "done: $D  sampler: $S  gil profile: $D.pyspy_gil.txt  summary: $D.pyspy_summary.txt"
# Read-out: pyspy_summary.txt 'share ... _collect' and 'done (concurrent/futures/_base.py' = the fraction of GIL-holding samples in the
# sweep (the claim under test); by-thread shows MainThread (decision) vs live2-coord-rx vs asyncio loop. sampler.tsv top_tid_cpu_pct ~100
# on the main thread + child_unix_recvq growing = rx starvation. http_estab ~ in-flight HTTP streams (client side). Inbox depth is NOT
# observable from outside (queue.Queue in-process): child_unix_recvq / parent_unix_sendq (bytes unread in the socket) is the proxy.
