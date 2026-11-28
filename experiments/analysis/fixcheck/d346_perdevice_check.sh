#!/bin/bash
# D347 PER-DEVICE HTTP CLIENT CHECK on the H100 (the user-approved fallback after the D346 bundle left the Mooncake n20 s4 child at `live2-http` 80 pct GIL, `_post` 76.6 pct:
# the httpcore pool scan over ~3,000 open connections). The change is `AsyncLive2Backend`: one httpx.AsyncClient per device_id (FM_HTTP_CLIENT=perdevice, the default;
# FM_HTTP_CLIENT=single restores the D346 behaviour byte for byte). Two cells back to back on GPU 2, then the comparisons. NOT part of any grid; never scored; every run dir is NEW.
# Place: experiments/analysis/fixcheck/ (outside experiments/orchestration). Needs the per-device change applied on the H100 checkout (step 0 hashes), the frozen-grid driver NOT running,
# GPU 2 idle, py-spy in a separate venv ($PYSPY), and (for the three-way table) the D346 `_fixcheck` and `_aacheck` cells under ~/data/live2 (the table is skipped for an absent one).
# Wall time about 65 min. H100 only.
#   A  _fixcheck2 : covex-v6-fair-final-cand-tl n16 s4 1200 s `_L3_epg_rq30_qp` (same argv as _fixcheck), NO py-spy. Compared with (1) the committed cell, (2) the bundle's _fixcheck, (3) the A/A _aacheck.
#   B  _fixrerun2 : mooncake n20 s4 1200 s `_L3_epg_rq30`, v4 py-spy child wrapper ENABLED. Criteria: completes; lag_med_max < 0.5 s TARGET (the compare's saturation bound is 5 s); ft2_p99 < 10 s.
# Both cells must record http_client_mode=perdevice in run_meta.json (checked below: a cell that ran `single` is a FAIL of the check, not of the change).
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=${REPO:-/home/pragya/Desktop/fm-switching}
cd "$REPO" || { echo "no repo $REPO"; exit 1; }
# ---- expected trees AFTER the per-device change (computed on flash in a scratch repo: origin/main 107ab3dd + perdevice_client.diff; BEFORE (= the D346 bundle trees): orchestration f4ddef15 live2 365f97b6)
EXP_ORCH=45706220c5b60193d50861280a72f52c96692843
EXP_LIVE2=2f5943ce7b16b2ad5bc3a07864f872f9d860beea
EXP_BASE=41c430d75ce8ec1fdf8db7fb687bb44733a31d32
EXP_DIAG=421e43e59ebd074c38ed3f64cc3c4a3e7c1f47a9
export CUDA_VISIBLE_DEVICES=GPU-4f1d7e47-e769-a289-4860-e71c0d97267c
export F_GPU_UUID=$CUDA_VISIBLE_DEVICES CLEAN_GPU_UUID=$CUDA_VISIBLE_DEVICES
export HF_TOKEN=$(cat hf-token.txt)
PY=~/.venvs/fm-switching-vllm/bin/python
PYSPY=${PYSPY:-$(command -v py-spy || echo ~/.venvs/pyspy/bin/py-spy)}
RAW=$HOME/data/live2/d347_perdevice
CAL=results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json
RUNS=results/orchestration/live2/frozen_test/runs
REF_A=$RUNS/covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp
CALIB_A=$RUNS/covex-v6-fair-final_n16_s4_1200s_h27_3t_L3_epg_rq30
CALIB_B=$RUNS/covex-v6-fair-final_n16_s4_1200s_h27_3t_L3_epg_rq30_rep2
CMP=experiments/analysis/fixcheck/fixcheck_compare.py
NAME_A=covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_fixcheck2
BUNDLE_A=$HOME/data/live2/d346_combined/runs/covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_fixcheck
AA_A=$HOME/data/live2/d346_aacheck/runs/covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_aacheck2
NAME_B=mooncake_n20_s4_1200s_h27_3t_L3_epg_rq30_fixrerun2
VERDICT=$RAW/verdict.txt
die() { echo "STOP: $*" | tee -a $VERDICT 2>/dev/null; exit 1; }

# ---------------- step 0: preflight (every line is a stop condition)
mkdir -p $RAW/runs $RAW/work; : > $VERDICT
[ "$(git rev-parse HEAD:experiments/orchestration)" = "$EXP_ORCH" ] || die "HEAD experiments/orchestration is $(git rev-parse HEAD:experiments/orchestration), expected $EXP_ORCH (bundle not applied/committed here)"
[ "$(git rev-parse HEAD:experiments/orchestration/live2)" = "$EXP_LIVE2" ] || die "live2 tree differs from the expected AFTER tree"
[ "$(git rev-parse HEAD:experiments/orchestration/baselines)" = "$EXP_BASE" ] || die "baselines tree moved (it must not)"
[ "$(git rev-parse HEAD:experiments/orchestration/diag)" = "$EXP_DIAG" ] || die "diag tree moved (it must not)"
git diff --quiet HEAD -- experiments/orchestration || die "working tree differs from HEAD under experiments/orchestration"
grep -q "class _InFlight" experiments/orchestration/live2/coordinator.py && grep -q "def live_monitor_ids" experiments/orchestration/live2/cstate.py && grep -q "def _client_for" experiments/orchestration/live2/asyncbackend.py || die "bundle / per-device markers missing"
[ -z "${FM_HTTP_CLIENT:-}" ] || [ "${FM_HTTP_CLIENT}" = perdevice ] || die "FM_HTTP_CLIENT=${FM_HTTP_CLIENT} in the environment: this check is the per-device mode"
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
    --label "D347_FIXCHECK2_NOT_SCORED $NAME_A" --out $D ) > $D.stdout 2>&1 < /dev/null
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
    --label "D347_FIXRERUN2_NOT_SCORED $NAME_B" --out $D ) > $D.stdout 2>&1 < /dev/null &
WP=$!
sleep 2
setsid -f $V4/dsampler $V4/sampler.py $WP $D.sampler.tsv 5 8031 > $D.sampler.err 2>&1
wait $WP; echo "B rc=$? $(date -Is)" | tee -a $VERDICT
sleep 5
cp $PYOUT/pyspy_gil_child.txt $D.pyspy_gil.txt 2>/dev/null
python3 $V4/summarize_gil.py $D.pyspy_gil.txt 15 > $D.pyspy_summary.txt 2>&1
grep -E "_collect|_expire|_serve_monitor|done \(concurrent" $D.pyspy_summary.txt | tee -a $VERDICT
wait_free || echo "WARN server/GPU not released after B" | tee -a $VERDICT

# ---------------- comparisons (CPU, fixcheck_compare.py on origin)
for n in A B; do d=$RAW/runs/$([ $n = A ] && echo $NAME_A || echo $NAME_B); m=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('http_client_mode'))" $d/run_meta.json 2>/dev/null); echo "cell $n run_meta http_client_mode=$m" | tee -a $VERDICT; [ "$m" = perdevice ] || echo "FAIL: cell $n did not run in perdevice mode" | tee -a $VERDICT; [ "$m" = perdevice ] || MODEFAIL=1; done
MODEFAIL=${MODEFAIL:-0}
echo "=== A.1 per-device (_fixcheck2) vs the COMMITTED cell (bands: acc 0.015, on-time 0.008, AP@0 0.0027, AP@1 0.0007, n_requests 0.13 pct, +10 pct slack; decision-log agreement >= calibration floor - 0.01)" | tee -a $VERDICT
python3 $CMP policy $REF_A $RAW/runs/$NAME_A --calib $CALIB_A $CALIB_B 2>&1 | tee -a $VERDICT; PA=${PIPESTATUS[0]}
PA2=NA; PA3=NA
if [ -d "$BUNDLE_A" ]; then echo "=== A.2 per-device (_fixcheck2) vs the D346 BUNDLE cell (_fixcheck) (REF = bundle)" | tee -a $VERDICT
  python3 $CMP policy $BUNDLE_A $RAW/runs/$NAME_A --calib $CALIB_A $CALIB_B 2>&1 | tee -a $VERDICT; PA2=${PIPESTATUS[0]}; else echo "A.2 skipped: $BUNDLE_A absent" | tee -a $VERDICT; fi
if [ -d "$AA_A" ]; then echo "=== A.3 per-device (_fixcheck2) vs the A/A UNFIXED cell (_aacheck) (REF = unfixed)" | tee -a $VERDICT
  python3 $CMP policy $AA_A $RAW/runs/$NAME_A --calib $CALIB_A $CALIB_B 2>&1 | tee -a $VERDICT; PA3=${PIPESTATUS[0]}; else echo "A.3 skipped: $AA_A absent" | tee -a $VERDICT; fi
echo "=== B: crashed-cell rerun check (completes; coordinator_result.json > 1 KB; result received; no REQUEST_LOG_INCOMPLETE / COORDINATOR_RESULT_MISSING; saturation rule lag_med_max < 5 s, ft2_p99 < 10 s)" | tee -a $VERDICT
python3 $CMP crashed $RAW/runs/$NAME_B 2>&1 | tee -a $VERDICT; PB=${PIPESTATUS[0]}
LAG=$(grep -E "lag_med_max" $VERDICT | tail -1 | awk '{print $NF}')
TGT=$(python3 -c "import sys;v=sys.argv[1];print('MET' if v not in ('None','') and float(v)<0.5 else 'NOT MET')" "$LAG" 2>/dev/null)
echo "B lag_med_max=$LAG s; the < 0.5 s TARGET: $TGT (a miss with PASS on the 5 s rule means the per-device client helped but did not remove the lag)" | tee -a $VERDICT
echo "RESULT A.1(vs committed)=$([ $PA = 0 ] && echo PASS || echo FAIL) A.2(vs bundle)=$PA2 A.3(vs A/A unfixed)=$PA3 (0 = PASS) B(completes, not saturated)=$([ $PB = 0 ] && echo PASS || echo FAIL) mode-recorded=$([ $MODEFAIL = 0 ] && echo OK || echo FAIL)" | tee -a $VERDICT
echo "If B fails on completion: read $D.stdout and $D.pyspy_summary.txt first. If A.1 fails but A.3 is within the A/A band, the cell differs from the committed one in the same way the unfixed harness does (not the change)."
exit $(( PA | PB | MODEFAIL ))
