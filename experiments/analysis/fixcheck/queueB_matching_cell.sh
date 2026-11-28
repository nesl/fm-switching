#!/bin/bash
# D351 MATCHING CELL: rerun committed GPU-A cells on GPU B and compare with fixcheck_compare.py (REF = the GPU-A cell). NOT part of any
# grid, never scored, new run dirs only. Run from queue B's clone, BEFORE queue B's driver starts (it takes GPU B and port 8032).
#   CELL=cand : covex-v6-fair-final-cand-tl n16 `_L3_epg_rq30_qp` (REF committed; same argv as d346 cell A, which is the driver's argv)
#   CELL=base : b7-edf-feasibility n16 `_L3_epg_rq30` (cheap baseline; REF committed)
#   SEED (default 4: the calibration pair CALIB_A/CALIB_B is a seed-4 covex-v6-fair-final pair; no seed-1 cell is committed (seeds 0 and 4-7 only);
#   SEED=5 gives a held-out REF with the SAME seed-4 pair as the noise floor, which is a floor for a different arm and seed: say so in the verdict).
#   PRINT=1: print the harness command and the paths, run nothing (works on flash).  DRY=1 is the same as PRINT=1.
# Noise-floor caveat: the pair measures run-to-run spread on GPU A. GPU A vs GPU B adds a hardware difference the pair cannot see: a FAIL is
# not by itself a bug in B's wiring; a PASS within the band is the claim.
set -u
CELL=${CELL:-cand}; SEED=${SEED:-4}; N=${N:-16}
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
. ${QUEUES_CONF:-$HERE/../../orchestration/queues.conf}
# D345: a matching cell compares against a committed LETTER-format cell, so it pins the SS format whatever queues.local.conf holds for the held-out queue
export FM_SS_FORMAT=${CHECK_SS_FORMAT:-letter} LIVE2_SS_TEXT_LOG=${CHECK_SS_TEXT_LOG:-0} FAIR_TABLE=${CHECK_FAIR_TABLE:-v1}
REPO=${REPO:-$B_REPO}; cd "$REPO" || { echo "no repo $REPO"; exit 1; }
RUNS=results/orchestration/live2/frozen_test/runs
CAL=results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json
CMP=experiments/analysis/fixcheck/fixcheck_compare.py
CALIB_A=$RUNS/covex-v6-fair-final_n16_s4_1200s_h27_3t_L3_epg_rq30
CALIB_B=${CALIB_A}_rep2
case $CELL in
  cand) ARM=covex-v6-fair-final-cand-tl; TAG=_L3_epg_rq30_qp; EXTRA="--uplink-question-priority";;
  base) ARM=b7-edf-feasibility; TAG=_L3_epg_rq30; EXTRA="";;
  *) echo "CELL must be cand or base"; exit 2;;
esac
REF=$RUNS/${ARM}_n${N}_s${SEED}_1200s_h27_3t$TAG
NAME=${ARM}_n${N}_s${SEED}_1200s_h27_3t${TAG}_gpub
RAW=${RAW:-$B_RAW/matching}; D=$RAW/runs/$NAME; PY=~/.venvs/fm-switching-vllm/bin/python
ARGV=(--arm $ARM --n-devices $N --run-s 1200 --host-tier-gib 27 --seed $SEED --ratio 40:40:20 --robot-question-set lh_req --kv-capacity-enforced
  --ss-question-set ss2 --robot-deadline-s 3 --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30 $EXTRA
  --mode A --calibration $CAL --decision-period-s 0.1 --mu-mode ewma --h-s 0.5
  --frame-manifest $HOME/data/live2/jpeg/combined_manifest.jsonl --frames-root $HOME/data/live2/frames_by_ref
  --work $RAW/work --server http://127.0.0.1:$B_PORT --server-kind vllm --start-server
  --label "D351_MATCHING_GPUB_NOT_SCORED $NAME" --out $D)
if [ "${PRINT:-${DRY:-0}}" = 1 ]; then echo "REF=$REF"; echo "NEW=$D"; echo "CALIB=$CALIB_A $CALIB_B"; echo "CMD: taskset -c $B_CPUS $PY experiments/orchestration/live2/run_live2_real.py ${ARGV[*]}"; exit 0; fi
die() { echo "STOP: $*"; exit 1; }
# ---- preflight: every line a stop condition
[ -d $REF ] && [ -d $CALIB_A ] && [ -d $CALIB_B ] && [ -f $CMP ] || die "REF / calibration pair / compare script missing (git pull origin main in this clone)"
[ -e $D ] && die "run dir $D exists (the harness does not clear one)"
case "$B_GPU_UUID" in GPU-????????-????-????-????-????????????) ;; *) die "B_GPU_UUID not filled";; esac
case "${B_CPUS:-}" in ""|FILL*|*[!0-9,-]*) die "B_CPUS unset / FILL (fill it in queues.local.conf): the cell runs pinned to queue B's core set";; esac
git diff --quiet HEAD -- experiments || die "working tree differs from HEAD under experiments/"
[ "$(git rev-parse HEAD:experiments)" = "${EXPECT_TREE_EXPERIMENTS:-$(git rev-parse HEAD:experiments)}" ] || die "experiments tree $(git rev-parse HEAD:experiments) != EXPECT_TREE_EXPERIMENTS (queue A's tree)"
[ "$(git rev-parse HEAD:experiments/orchestration)" = "${EXPECT_TREE_ORCH:-abc4c58bdbb3ed46e5cb8728ef4495dde433ff70}" ] || die "experiments/orchestration tree $(git rev-parse HEAD:experiments/orchestration) != the final configuration 98c7452bfbb6dd0ed70ba945c08e86b5cd927398 (bundle + per-device client + queue scoping + A migration; override only with EXPECT_TREE_ORCH)"
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $B_GPU_UUID | tr -d ' '); [ "${used:-99999}" -lt 2000 ] || die "GPU B holds ${used} MiB"
ss -ltn "( sport = :$B_PORT )" | grep -q ":$B_PORT" && die "port $B_PORT in use"
mkdir -p $RAW/runs $RAW/work
echo "preflight OK $(date -Is) HEAD $(git rev-parse --short HEAD) experiments-tree $(git rev-parse HEAD:experiments)"
export CUDA_VISIBLE_DEVICES=$B_GPU_UUID F_GPU_UUID=$B_GPU_UUID CLEAN_GPU_UUID=$B_GPU_UUID F_PORT=$B_PORT FM_QUEUE=B HF_TOKEN=$(cat hf-token.txt)
export FM_PILOT_OUT=$B_PILOT_OUT FM_PILOT_WORK=$B_PILOT_WORK VLLM_CACHE_ROOT=$B_VLLM_CACHE TRITON_CACHE_DIR=$B_VLLM_CACHE/triton TORCHINDUCTOR_CACHE_DIR=$B_VLLM_CACHE/inductor
mkdir -p $B_VLLM_CACHE $B_PILOT_WORK ${FM_QUEUES_DIR:-$HOME/data/live2/queues}
( echo "$BASHPID:$(sed 's/^.*) //' /proc/$BASHPID/stat | awk '{print $20}')" > ${FM_QUEUES_DIR:-$HOME/data/live2/queues}/B.pids; exec taskset -c $B_CPUS $PY experiments/orchestration/live2/run_live2_real.py "${ARGV[@]}" ) > $D.stdout 2>&1 < /dev/null
echo "harness rc=$? $(date -Is)"; rm -f ${FM_QUEUES_DIR:-$HOME/data/live2/queues}/B.pids
python3 $CMP policy $REF $D --calib $CALIB_A $CALIB_B 2>&1 | tee $RAW/verdict_${CELL}.txt; PA=${PIPESTATUS[0]}
python3 $CMP crashed $D 2>&1 | tee -a $RAW/verdict_${CELL}.txt
echo "RESULT $CELL seed $SEED: policy-check=$([ $PA = 0 ] && echo PASS || echo FAIL) (REF = GPU-A $REF; floor = seed-4 covex pair on GPU A)"
exit $PA
