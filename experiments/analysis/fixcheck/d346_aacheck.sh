#!/bin/bash
# D346 A/A TEST (user ruling 2026-11-28): the SAME policy cell as `_fixcheck` (cand-tl n16 s4 1200 s `_L3_epg_rq30_qp`) on the UNFIXED harness
# (origin 46efd1eb = the bundle's base, in a separate git worktree: the main checkout is untouched), label `_aacheck`, then THREE comparisons:
#   unfixed vs committed, fixed (`_fixcheck`) vs committed (already in the d346_combined verdict), fixed vs unfixed (`policy REF=unfixed NEW=fixed`).
# Needs: the worktree (created below if absent: `git worktree add`), the frozen-grid driver NOT running, GPU 2 idle, port 8031 free. About 27 min plus
# server start / drain. NOT part of any grid; never scored. Placed in experiments/analysis/fixcheck/ (outside the orchestration tree).
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
MAIN=${MAIN:-/home/pragya/Desktop/fm-switching}
WT=${WT:-$HOME/data/live2/wt_unfixed_46efd1eb}
UNFIXED_SHA=46efd1eb
cd "$MAIN" || { echo "no repo $MAIN"; exit 1; }
git fetch -q origin 2>/dev/null
[ -d "$WT" ] || git worktree add --detach "$WT" $UNFIXED_SHA || { echo "cannot create the worktree"; exit 1; }
REPO=$WT
cd "$REPO" || exit 1
[ "$(git rev-parse --short=8 HEAD)" = "$UNFIXED_SHA" ] || { echo "worktree is not at $UNFIXED_SHA"; exit 1; }
cp -n "$MAIN/hf-token.txt" "$REPO/hf-token.txt" 2>/dev/null || true
# ---- expected trees AFTER the bundle (computed on flash in a scratch repo from origin/main 922ca0ae + fix_bundle.diff; BEFORE: orchestration 1ceffff1 live2 a6e78656)
EXP_ORCH=1ceffff1fe27aa0cd92cfbfbe2e66fab33201a5c
EXP_LIVE2=a6e78656692c914d0da1b88400e75e56ebc43406
EXP_BASE=41c430d75ce8ec1fdf8db7fb687bb44733a31d32
EXP_DIAG=421e43e59ebd074c38ed3f64cc3c4a3e7c1f47a9
export CUDA_VISIBLE_DEVICES=GPU-4f1d7e47-e769-a289-4860-e71c0d97267c
export F_GPU_UUID=$CUDA_VISIBLE_DEVICES CLEAN_GPU_UUID=$CUDA_VISIBLE_DEVICES
export HF_TOKEN=$(cat hf-token.txt)
PY=~/.venvs/fm-switching-vllm/bin/python
PYSPY=${PYSPY:-$(command -v py-spy || echo ~/.venvs/pyspy/bin/py-spy)}
RAW=$HOME/data/live2/d346_aacheck
CAL=results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json
RUNS=results/orchestration/live2/frozen_test/runs
REF_A=$RUNS/covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp
CALIB_A=$RUNS/covex-v6-fair-final_n16_s4_1200s_h27_3t_L3_epg_rq30
CALIB_B=$RUNS/covex-v6-fair-final_n16_s4_1200s_h27_3t_L3_epg_rq30_rep2
CMP=experiments/analysis/fixcheck/fixcheck_compare.py
NAME_A=covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_aacheck
FIXED_A=$HOME/data/live2/d346_combined/runs/covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_fixcheck
VERDICT=$RAW/verdict.txt
die() { echo "STOP: $*" | tee -a $VERDICT 2>/dev/null; exit 1; }

# ---------------- step 0: preflight (every line is a stop condition)
mkdir -p $RAW/runs $RAW/work; : > $VERDICT
[ "$(git rev-parse HEAD:experiments/orchestration)" = "$EXP_ORCH" ] || die "HEAD experiments/orchestration is $(git rev-parse HEAD:experiments/orchestration), expected $EXP_ORCH (bundle not applied/committed here)"
[ "$(git rev-parse HEAD:experiments/orchestration/live2)" = "$EXP_LIVE2" ] || die "live2 tree differs from the expected AFTER tree"
[ "$(git rev-parse HEAD:experiments/orchestration/baselines)" = "$EXP_BASE" ] || die "baselines tree moved (it must not)"
[ "$(git rev-parse HEAD:experiments/orchestration/diag)" = "$EXP_DIAG" ] || die "diag tree moved (it must not)"
git diff --quiet HEAD -- experiments/orchestration || die "working tree differs from HEAD under experiments/orchestration"
! grep -q "class _InFlight" experiments/orchestration/live2/coordinator.py && ! grep -q "def live_monitor_ids" experiments/orchestration/live2/cstate.py || die "bundle markers PRESENT: this is not the unfixed tree"
# (the tmux SERVER daemon's argv also contains 'study_frozen_grid_driver' (it was started by that command): match only a process whose argv STARTS with bash / sh)
ps -eo args= | grep -Eq '^(/usr/bin/|/bin/)?(bash|sh) .*[s]tudy_frozen_grid_driver' && die "the frozen-grid driver is running (GPU 2 must be free)"
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $CUDA_VISIBLE_DEVICES | tr -d ' '); [ "${used:-99999}" -lt 2000 ] || die "GPU 2 holds ${used} MiB"
ss -ltn '( sport = :8031 )' | grep -q 8031 && die "port 8031 in use"
for f in $REF_A $CALIB_A $CALIB_B $CMP ; do [ -e "$f" ] || die "missing $f"; done
for n in $NAME_A; do [ -e $RAW/runs/$n ] && die "run dir $RAW/runs/$n exists (stale-dir hazard)"; done
echo "preflight OK $(date -Is) HEAD $(git rev-parse --short HEAD) orchestration $EXP_ORCH" | tee -a $VERDICT

COMMON=(--n-devices N --run-s 1200 --host-tier-gib 27 --seed 4 --ratio 40:40:20 --robot-question-set lh_req --kv-capacity-enforced
  --ss-question-set ss2 --robot-deadline-s 3 --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30
  --mode A --calibration $CAL --decision-period-s 0.1 --mu-mode ewma --h-s 0.5
  --frame-manifest $HOME/data/live2/jpeg/combined_manifest.jsonl --frames-root $HOME/data/live2/frames_by_ref
  --work $RAW/work --server http://127.0.0.1:8031 --server-kind vllm --start-server)
argv() { local n=$1; shift; local a=("${COMMON[@]}"); a=("${a[@]/#N/$n}"); echo "${a[@]}"; }
wait_free() { for i in $(seq 1 120); do ss -ltn '( sport = :8031 )' | grep -q 8031 || { u=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $CUDA_VISIBLE_DEVICES | tr -d ' '); [ "$u" -lt 2000 ] && return 0; }; sleep 5; done; return 1; }

# ---------------- cell A: _fixcheck (no py-spy)
D=$RAW/runs/$NAME_A
( exec $PY experiments/orchestration/live2/run_live2_real.py --arm covex-v6-fair-final-cand-tl $(argv 16) --uplink-question-priority \
    --label "D346_AACHECK_NOT_SCORED $NAME_A" --out $D ) > $D.stdout 2>&1 < /dev/null
echo "A rc=$? $(date -Is)" | tee -a $VERDICT
wait_free || die "server/GPU not released after A"

# ---------------- comparisons (CPU; fixcheck_compare.py)
[ -d "$FIXED_A" ] || echo "WARN: the fixed cell $FIXED_A is not on this host: the fixed-vs-unfixed comparison is skipped"
echo "=== 1. UNFIXED (_aacheck) vs the committed cell" | tee -a $VERDICT
python3 $CMP policy $REF_A $RAW/runs/$NAME_A --calib $CALIB_A $CALIB_B 2>&1 | tee -a $VERDICT; P1=${PIPESTATUS[0]}
if [ -d "$FIXED_A" ]; then
  echo "=== 2. FIXED (_fixcheck) vs UNFIXED (_aacheck) (REF = unfixed)" | tee -a $VERDICT
  python3 $CMP policy $RAW/runs/$NAME_A $FIXED_A --calib $CALIB_A $CALIB_B 2>&1 | tee -a $VERDICT; P2=${PIPESTATUS[0]}
else P2=2; fi
echo "RESULT unfixed-vs-committed=$([ $P1 = 0 ] && echo PASS || echo FAIL) fixed-vs-unfixed=$([ $P2 = 0 ] && echo PASS || echo FAIL/NA)" | tee -a $VERDICT
exit $(( P1 | P2 ))
