#!/bin/bash
# queueB_matching_cell.sh <CELL NAME>   (env PRINT=1: print the harness command and paths, run nothing)
# Generalises experiments/analysis/fixcheck/queueB_matching_cell.sh: the cell is an ARGUMENT (a cell already done on queue A, e.g. the held-out
# covex-v6-fair-final-cand-tl_n16_s1_1200s_h27_3t_L3_epg_rq30_qp). Supported tags: _L3_epg_rq30 and _L3_epg_rq30_qp (n16). Not part of any grid,
# never scored, new run dir under $B_RAW/matching. Held-out seeds (1,2,3,8) run with FM_SS_FORMAT=B LIVE2_SS_TEXT_LOG=1 FAIR_TABLE=v2 FM_HELDOUT=1 like the driver.
# Verdict: queueB_lib.py verdict: band centred on A's own result for this cell (--a-run-dir), width = half-range of the same-code repeats. Test/dry hooks: B_CPUS_OVERRIDE B_GPU_UUID_OVERRIDE B_PORT_OVERRIDE REPEATS.
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CELL=""; ADIR=""
while [ $# -gt 0 ]; do case "$1" in --a-run-dir) ADIR=${2:-}; shift;; *) CELL=$1;; esac; shift; done
[ -n "$CELL" ] || { echo "usage: $0 CELLNAME [--a-run-dir DIR]"; exit 2; }
. ${QUEUES_CONF:-$HERE/queues.conf}
B_CPUS=${B_CPUS_OVERRIDE:-$B_CPUS}; B_GPU_UUID=${B_GPU_UUID_OVERRIDE:-$B_GPU_UUID}; B_PORT=${B_PORT_OVERRIDE:-$B_PORT}
[[ "$CELL" =~ ^(.+)_n([0-9]+)_s([0-9]+)_1200s_h27_3t(_L3_epg_rq30(_qp)?)$ ]] || { echo "STOP: cell [$CELL] is not <arm>_n<N>_s<S>_1200s_h27_3t_L3_epg_rq30[_qp]"; exit 2; }
ARM=${BASH_REMATCH[1]}; N=${BASH_REMATCH[2]}; SEED=${BASH_REMATCH[3]}; TAG=${BASH_REMATCH[4]}; QP=${BASH_REMATCH[5]}
EXTRA=""; [ -n "$QP" ] && EXTRA="--uplink-question-priority"
REPO=${REPO:-$B_REPO}; cd "$REPO" 2>/dev/null || { [ "${PRINT:-0}" = 1 ] && echo "(B_REPO $REPO not present here: printing from conf only)" || { echo "STOP: no repo $REPO"; exit 1; }; }
RUNS=results/orchestration/live2/frozen_test/runs
# A's result for THIS cell: default = A's raw run dir (~/data/live2/frozen_grid/runs/<cell>, the driver's $RAW/runs), else the committed copy under $RUNS (pushed by A's commit_cell)
[ -n "$ADIR" ] || { ADIR=${A_RAW:-$HOME/data/live2/frozen_grid}/runs/$CELL; [ -d "$ADIR" ] || ADIR=$RUNS/$CELL; }
REF=$ADIR
CAL=results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json
CMP=experiments/analysis/fixcheck/fixcheck_compare.py
NAME=${CELL}_gpub; RAW=${RAW:-$B_RAW/matching}; D=$RAW/runs/$NAME; PY=~/.venvs/fm-switching-vllm/bin/python
SSARGS=$(cat $RUNS/SS_POOL_ARGS 2>/dev/null || echo "--ss-question-set ss2")
REPEATS=${REPEATS:-"$RUNS/covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp research/diag_coordrx_2026-11-28/d346_aacheck research/diag_coordrx_2026-11-28/d346_combined/A research/diag_coordrx_2026-11-28/d347_perdevice/A"}
case $SEED in 1|2|3|8) FMENV="FM_SS_FORMAT=B LIVE2_SS_TEXT_LOG=1 FAIR_TABLE=v2 FM_HELDOUT=1";; *) FMENV="FM_SS_FORMAT=letter LIVE2_SS_TEXT_LOG=0 FAIR_TABLE=v1";; esac
ARGV=(--arm $ARM --n-devices $N --run-s 1200 --host-tier-gib 27 --seed $SEED --ratio 40:40:20 --robot-question-set lh_req --kv-capacity-enforced
  $SSARGS --robot-deadline-s 3 --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30 $EXTRA
  --mode A --calibration $CAL --decision-period-s 0.1 --mu-mode ewma --h-s 0.5
  --frame-manifest $HOME/data/live2/jpeg/combined_manifest.jsonl --frames-root $HOME/data/live2/frames_by_ref
  --work $RAW/work --server http://127.0.0.1:$B_PORT --server-kind vllm --start-server
  --label "D351_MATCHING_GPUB_NOT_SCORED $NAME" --out $D)
if [ "${PRINT:-0}" = 1 ]; then echo "cell $CELL (arm $ARM n $N seed $SEED tag $TAG)"; echo "REF=$REF  NEW=$D"; echo "env: $FMENV FM_QUEUE=B CUDA_VISIBLE_DEVICES=$B_GPU_UUID"; echo "CMD: taskset -c $B_CPUS $PY experiments/orchestration/live2/run_live2_real.py ${ARGV[*]}"; echo "judge: python3 experiments/orchestration/queueB_lib.py verdict --cell $CELL --a-run-dir $REF --new $D --repeats $REPEATS"; exit 0; fi
die() { echo "STOP: $*"; exit 1; }
[ -d $REF ] && [ -f $CMP ] || die "REF $REF or $CMP missing (git pull origin main in this clone: A's cell must be pushed)"
[ -e $D ] && die "run dir $D exists (the harness does not clear one)"
case "$B_GPU_UUID" in GPU-????????-????-????-????-????????????) ;; *) die "B_GPU_UUID not filled";; esac
case "${B_CPUS:-}" in ""|FILL*|*[!0-9,-]*) die "B_CPUS unset / FILL";; esac
[ "$B_GPU_UUID" = "GPU-b3c6399e-00c9-2ba7-8bd4-88570c884250" ] && die "GPU 3 is never used"
[ "$B_GPU_UUID" = "$A_GPU_UUID" ] && die "B_GPU_UUID equals queue A's GPU"
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $B_GPU_UUID | tr -d ' '); [ "${used:-99999}" -lt 2000 ] || die "GPU B holds ${used} MiB"
ss -ltn "( sport = :$B_PORT )" | grep -q ":$B_PORT" && die "port $B_PORT in use"
mkdir -p $RAW/runs $RAW/work
export $FMENV
export CUDA_VISIBLE_DEVICES=$B_GPU_UUID F_GPU_UUID=$B_GPU_UUID CLEAN_GPU_UUID=$B_GPU_UUID F_PORT=$B_PORT FM_QUEUE=B HF_TOKEN=$(cat hf-token.txt)
export FM_PILOT_OUT=$B_PILOT_OUT FM_PILOT_WORK=$B_PILOT_WORK VLLM_CACHE_ROOT=$B_VLLM_CACHE TRITON_CACHE_DIR=$B_VLLM_CACHE/triton TORCHINDUCTOR_CACHE_DIR=$B_VLLM_CACHE/inductor
mkdir -p $B_VLLM_CACHE $B_PILOT_WORK ${FM_QUEUES_DIR:-$HOME/data/live2/queues}
( echo "$BASHPID:$(sed 's/^.*) //' /proc/$BASHPID/stat | awk '{print $20}')" > ${FM_QUEUES_DIR:-$HOME/data/live2/queues}/B.pids; exec taskset -c $B_CPUS $PY experiments/orchestration/live2/run_live2_real.py "${ARGV[@]}" ) > $D.stdout 2>&1 < /dev/null
echo "harness rc=$? $(date -Is)"; rm -f ${FM_QUEUES_DIR:-$HOME/data/live2/queues}/B.pids
python3 $HERE/queueB_lib.py verdict --compare $CMP --cell $CELL --a-run-dir $REF --new $D --repeats $REPEATS 2>&1 | tee $RAW/verdict_$NAME.txt; PA=${PIPESTATUS[0]}
echo "RESULT matching cell $CELL: $([ $PA = 0 ] && echo PASS || echo FAIL) (REF = GPU-A $REF)"
exit $PA
