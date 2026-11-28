#!/bin/bash
# SUPERSEDED (D351, 2026-11-28): historical record of the bundle-only check (it already ran). Its EXP_ORCH is the bundle tree f4ddef15; on the final configuration step 0 refuses by design. Use d346_perdevice_check.sh. Not edited otherwise.
# D346 COMBINED H100 CHECK of the bundle (structural `_collect` fix + live index for `_expire` / `_serve_monitor`), two cells
# back to back on GPU 2, then the comparison. NOT part of any grid; never scored; every run dir is NEW (the harness does not clear one).
# Place: experiments/analysis/fixcheck/ (OUTSIDE experiments/orchestration, so pushing this file does not move the orchestration tree
# hashes that step 0 checks). Needs: the bundle applied on the H100 checkout and COMMITTED or at least identical to the expected trees
# (step 0), the frozen-grid driver NOT running, GPU 2 idle, py-spy in a separate venv ($PYSPY), the committed diag/v4 files.
# Wall time: about 27 min per cell plus 3 to 6 min server start / drain each, so about 65 min. H100 only; not runnable on flash.
#   A  _fixcheck : covex-v6-fair-final-cand-tl n16 s4 1200 s `_L3_epg_rq30_qp`  (the committed cell's exact argv, tag `_qp` = --uplink-question-priority)
#   B  _fixrerun : mooncake n20 s4 1200 s `_L3_epg_rq30` (the cell whose coordinator child crashed), v4 py-spy child wrapper ENABLED
# Argv is the v49 driver's (study_frozen_grid_driver_v49.sh line 517 ff.: ssargs = --ss-question-set ss2 plus the deadline/upload/reask flags; no lflag, no
# outage/uplink/host tags) and the same one diag_coordrx_v4.sh uses, plus --uplink-question-priority for A. Differences from the driver are ONLY: --label,
# --out/--work (new dirs), no watchers (no outage, uplink, host or engine tag is in either cell, so none applies), and B runs under the py-spy wrapper.
# The wrapper changes timing slightly (20 Hz sampling of the child); A runs WITHOUT it so A is the unperturbed policy check.
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=${REPO:-/home/pragya/Desktop/fm-switching}
cd "$REPO" || { echo "no repo $REPO"; exit 1; }
# ---- expected trees AFTER the bundle (computed on flash in a scratch repo from origin/main 922ca0ae + fix_bundle.diff; BEFORE: orchestration 1ceffff1 live2 a6e78656)
EXP_ORCH=f4ddef1595d5c71db4e2d0f95c98f638ef7bc50a
EXP_LIVE2=365f97b6a6a385156d0844e500b983907cbad2ac
EXP_BASE=4d6dc5dabcb22996d1d2dc624187902278073b3b
EXP_DIAG=421e43e59ebd074c38ed3f64cc3c4a3e7c1f47a9
export CUDA_VISIBLE_DEVICES=GPU-4f1d7e47-e769-a289-4860-e71c0d97267c
export F_GPU_UUID=$CUDA_VISIBLE_DEVICES CLEAN_GPU_UUID=$CUDA_VISIBLE_DEVICES
export HF_TOKEN=$(cat hf-token.txt)
PY=~/.venvs/fm-switching-vllm/bin/python
PYSPY=${PYSPY:-$(command -v py-spy || echo ~/.venvs/pyspy/bin/py-spy)}
RAW=$HOME/data/live2/d346_combined
CAL=results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json
RUNS=results/orchestration/live2/frozen_test/runs
REF_A=$RUNS/covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp
CALIB_A=$RUNS/covex-v6-fair-final_n16_s4_1200s_h27_3t_L3_epg_rq30
CALIB_B=$RUNS/covex-v6-fair-final_n16_s4_1200s_h27_3t_L3_epg_rq30_rep2
CMP=experiments/analysis/fixcheck/fixcheck_compare.py
NAME_A=covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_fixcheck
NAME_B=mooncake_n20_s4_1200s_h27_3t_L3_epg_rq30_fixrerun
VERDICT=$RAW/verdict.txt
die() { echo "STOP: $*" | tee -a $VERDICT 2>/dev/null; exit 1; }

# ---------------- step 0: preflight (every line is a stop condition)
mkdir -p $RAW/runs $RAW/work; : > $VERDICT
[ "$(git rev-parse HEAD:experiments/orchestration)" = "$EXP_ORCH" ] || die "HEAD experiments/orchestration is $(git rev-parse HEAD:experiments/orchestration), expected $EXP_ORCH (bundle not applied/committed here)"
[ "$(git rev-parse HEAD:experiments/orchestration/live2)" = "$EXP_LIVE2" ] || die "live2 tree differs from the expected AFTER tree"
[ "$(git rev-parse HEAD:experiments/orchestration/baselines)" = "$EXP_BASE" ] || die "baselines tree moved (it must not)"
[ "$(git rev-parse HEAD:experiments/orchestration/diag)" = "$EXP_DIAG" ] || die "diag tree moved (it must not)"
git diff --quiet HEAD -- experiments/orchestration || die "working tree differs from HEAD under experiments/orchestration"
grep -q "class _InFlight" experiments/orchestration/live2/coordinator.py && grep -q "def live_monitor_ids" experiments/orchestration/live2/cstate.py || die "bundle markers missing"
# (the tmux SERVER daemon's argv also contains 'study_frozen_grid_driver' (it was started by that command): match only a process whose argv STARTS with bash / sh)
ps -eo args= | grep -Eq '^(/usr/bin/|/bin/)?(bash|sh) .*[s]tudy_frozen_grid_driver' && die "the frozen-grid driver is running (GPU 2 must be free)"
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $CUDA_VISIBLE_DEVICES | tr -d ' '); [ "${used:-99999}" -lt 2000 ] || die "GPU 2 holds ${used} MiB"
ss -ltn '( sport = :8031 )' | grep -q 8031 && die "port 8031 in use"
[ -x "$PYSPY" ] || die "py-spy not found (set PYSPY=...)"
for f in $REF_A $CALIB_A $CALIB_B $CMP experiments/orchestration/diag/v4/site/sitecustomize.py experiments/orchestration/diag/v4/pyspy_child_wrapper.sh; do [ -e "$f" ] || die "missing $f"; done
for n in $NAME_A $NAME_B; do [ -e $RAW/runs/$n ] && die "run dir $RAW/runs/$n exists (stale-dir hazard)"; done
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
    --label "D346_FIXCHECK_NOT_SCORED $NAME_A" --out $D ) > $D.stdout 2>&1 < /dev/null
echo "A rc=$? $(date -Is)" | tee -a $VERDICT
wait_free || die "server/GPU not released after A"

# ---------------- cell B: _fixrerun, v4 py-spy child wrapper ENABLED (same mechanism as diag_coordrx_v4.sh)
V4=$RAW/v4; rm -rf $V4; mkdir -p $V4; cp -r experiments/orchestration/diag/v4/. $V4/; chmod +x $V4/pyspy_child_wrapper.sh
ln -sf "$(command -v python3)" $V4/dsampler
D=$RAW/runs/$NAME_B; PYOUT=$D.pyspy; mkdir -p $PYOUT
(
  export DIAG_PYSPY_OUT=$PYOUT DIAG_PYSPY_WRAPPER=$V4/pyspy_child_wrapper.sh DIAG_PYSPY_BIN=$PYSPY DIAG_PYSPY_RATE=${PYSPY_RATE:-20}
  export PYTHONPATH="$V4/site:${PYTHONPATH:-}"
  exec $PY experiments/orchestration/live2/run_live2_real.py --arm mooncake $(argv 20) \
    --label "D346_FIXRERUN_NOT_SCORED $NAME_B" --out $D ) > $D.stdout 2>&1 < /dev/null &
WP=$!
sleep 2
setsid -f $V4/dsampler $V4/sampler.py $WP $D.sampler.tsv 5 8031 > $D.sampler.err 2>&1
wait $WP; echo "B rc=$? $(date -Is)" | tee -a $VERDICT
sleep 5
cp $PYOUT/pyspy_gil_child.txt $D.pyspy_gil.txt 2>/dev/null
python3 $V4/summarize_gil.py $D.pyspy_gil.txt 15 > $D.pyspy_summary.txt 2>&1
grep -E "_collect|_expire|_serve_monitor|done \(concurrent" $D.pyspy_summary.txt | tee -a $VERDICT
wait_free || echo "WARN server/GPU not released after B" | tee -a $VERDICT

# ---------------- comparison (CPU, fixcheck_compare.py on origin)
echo "=== A: policy check vs committed cell (bands: acc 0.015, on-time 0.008, AP@0 0.0027, AP@1 0.0007, n_requests 0.13 pct, +10 pct slack; decision-log agreement >= calibration floor - 0.01)" | tee -a $VERDICT
python3 $CMP policy $REF_A $RAW/runs/$NAME_A --calib $CALIB_A $CALIB_B 2>&1 | tee -a $VERDICT; PA=${PIPESTATUS[0]}
echo "=== B: crashed-cell rerun check (completes; coordinator_result.json > 1 KB; result received; no REQUEST_LOG_INCOMPLETE / COORDINATOR_RESULT_MISSING; saturation rule lag_med_max < 5 s, ft2_p99 < 10 s)" | tee -a $VERDICT
python3 $CMP crashed $RAW/runs/$NAME_B 2>&1 | tee -a $VERDICT; PB=${PIPESTATUS[0]}
echo "RESULT A(policy)=$([ $PA = 0 ] && echo PASS || echo FAIL) B(completes, not saturated)=$([ $PB = 0 ] && echo PASS || echo FAIL)" | tee -a $VERDICT
echo "If B FAILS only on saturation (lag_med_max / ft2_p99) with a clean completion: the structural fix is not sufficient; fallback = one HTTP client per device (separate estimate). If B fails on completion: read $D.stdout and $D.pyspy_summary.txt first."
exit $(( PA | PB ))
