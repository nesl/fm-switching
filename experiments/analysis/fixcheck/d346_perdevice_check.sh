#!/bin/bash
# D347 PER-DEVICE HTTP CLIENT CHECK on the H100 (the user-approved fallback after the D346 bundle left the Mooncake n20 s4 child at `live2-http` 80 pct GIL, `_post` 76.6 pct:
# the httpcore pool scan over ~3,000 open connections). The change is `AsyncLive2Backend`: one httpx.AsyncClient per device_id (FM_HTTP_CLIENT=perdevice, the default;
# FM_HTTP_CLIENT=single restores the D346 behaviour byte for byte). Two cells back to back on GPU 2, then the comparisons. NOT part of any grid; never scored; every run dir is NEW.
# Place: experiments/analysis/fixcheck/ (outside experiments/orchestration). Needs the per-device change applied on the H100 checkout (step 0 hashes), the frozen-grid driver NOT running,
# GPU 2 idle, py-spy in a separate venv ($PYSPY), and (for the three-way table) the D346 `_fixcheck` and `_aacheck` cells under ~/data/live2 (the table is skipped for an absent one).
# Wall time about 65 min. H100 only.
# D351 FINAL CONFIGURATION (user ruling: queue A migrates to the queue-aware setup at the held-out start; these cells verify EXACTLY what A will run):
#   bundle + per-device client + queue scoping (experiments/lib/queue_scope.py, the ours_outside_job exemption, run_queue.sh), with the cells run
#   PINNED to queue A's core set (taskset -c $A_CPUS, read from experiments/orchestration/queues.conf; the script REFUSES to run if it is unset,
#   a FILL placeholder, not a cpu list, or not satisfiable on this host), FM_QUEUE=A with F_PORT / FM_PILOT_OUT / FM_PILOT_WORK exported as the
#   driver exports them, and the harness tree registered in ~/data/live2/queues/A.pids exactly as `run_queue.sh A` + the driver register it
#   (`pid:starttime` of the pinned root; removed on exit). The driver is NOT running, so there is no other queue to exempt: queue scoping is
#   present and enabled but exempts nothing (the exempt_other_queue list of the pilot monitor must be empty; checked below).
#   Marker greps: def _client_for (per-device client), queue_scope (lib + e10b + f3 imports), F_PORT in study_f_common, run_queue.sh, the v50q driver.
#   A  _fixcheck2 : covex-v6-fair-final-cand-tl n16 s4 1200 s `_L3_epg_rq30_qp` (same argv as _fixcheck), NO py-spy. Compared with (1) the committed cell, (2) the bundle's _fixcheck, (3) the A/A _aacheck.
#   B  _fixrerun2 : mooncake n20 s4 1200 s `_L3_epg_rq30`, v4 py-spy child wrapper ENABLED. Criteria: completes; lag_med_max < 0.5 s TARGET (the compare's saturation bound is 5 s); ft2_p99 < 10 s.
# Both cells must record http_client_mode=perdevice in run_meta.json (checked below: a cell that ran `single` is a FAIL of the check, not of the change).
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=${REPO:-/home/pragya/Desktop/fm-switching}
cd "$REPO" || { echo "no repo $REPO"; exit 1; }
# D345 SS format B: EXP_ORCH and EXP_LIVE2 below are the trees AFTER the D345 patch (ss_format.py, SS device table, held-out guard); previously orchestration 98c7452b, live2 2f5943ce; now also D345 FAIR_TABLE=v2 (link_sync) and the format-B device-confidence wiring. Now also the logging-only budget_log patch (coordinator.py; previously orchestration d73afce9, live2 6ebd13bd).  Now also the format-B cascade floors (device_confidence.CALIBRATION_B, cascade_thresholds_B.json; previously orchestration 4e78fb3f, live2 674e2e55, baselines 057bd70e; EXP_BASE had been left at 41c430d7).
# ---- expected trees of the FINAL configuration (computed on flash in a scratch repo: origin/main d2e5cc68 + queueB_full_rebased.patch + queueB_A_migration.patch;
#      BEFORE this change: orchestration 45706220 (bundle + per-device client), live2 2f5943ce unchanged; the earlier values of this script: orchestration 45706220).
# USER RULING D: EXP_ORCH and EXP_LIVE2 below are the trees AFTER the single-type RATIOS_3 keys (1:0:0, 0:1:0, 0:0:1; fleet/trace.py + fleet/tests/test_ratios3_single_type.py); previously orchestration abc4c58b, live2 27b98da4.
# D354 ablation arms (new live2/arms_v6ablate.py + a 7-line registration hook in live2/arms.py): EXP_ORCH and EXP_LIVE2 are the trees AFTER it; previously orchestration 888340cc, live2 30f9041d.
# D355 per-action decision-log fix (schema.py buffered JsonlWriter + write_spliced; coordinator.py _enact belief memo, _log_decision) and StreamScout-style prompted stop rule (new live2/streamscout_prompted.py, arms_streamscout_prompted.py, tests/test_streamscout_prompted.py; additive edits to coordinator.py, bodies.py, arms.py, scorer/score.py): EXP_ORCH and EXP_LIVE2 are the trees AFTER both; previously orchestration cabd0d08, live2 9261ab77.
EXP_ORCH=460f58ea4312c37dd358b69fef02075909933551
EXP_LIVE2=215980dac061c03f23063ec0ce95c1a832862859
EXP_LIB=b84c63cb663be2ed007541c64c82532b116003f0
EXP_SEMBER=ee3970cba579a939f3696aa05a3c93893122377a
EXP_COST=17474b56859f48042c33ac9c93285432fb745eeb
EXP_BASE=d166641d8461bfb0b4120d517c633c2ee8f70dc0
EXP_DIAG=421e43e59ebd074c38ed3f64cc3c4a3e7c1f47a9
# ---- queue A's values from queues.conf (the same file run_queue.sh A reads); the core set is the one that A's driver will be pinned to
QCONF=${QUEUES_CONF:-experiments/orchestration/queues.conf}
[ -f "$QCONF" ] || { echo "STOP: no $QCONF"; exit 1; }
. "$QCONF"
# D345: a verification cell compares against committed LETTER-format cells, so it pins the SS format whatever queues.local.conf holds for the held-out queue (CHECK_SS_FORMAT / CHECK_SS_TEXT_LOG override, e.g. for the format-B wire check)
export FM_SS_FORMAT=${CHECK_SS_FORMAT:-letter} LIVE2_SS_TEXT_LOG=${CHECK_SS_TEXT_LOG:-0} FAIR_TABLE=${CHECK_FAIR_TABLE:-v1}
case "${A_CPUS:-}" in ''|FILL*|*[!0-9,-]*) echo "STOP: A_CPUS in $QCONF is unset / FILL / not a cpu list ([${A_CPUS:-}]): the cells must run pinned to queue A's core set; fill it from lscpu on the H100"; exit 1;; esac
echo "$A_CPUS" | grep -Eq '^[0-9]+(-[0-9]+)?(,[0-9]+(-[0-9]+)?)*$' || { echo "STOP: A_CPUS [$A_CPUS] is not a cpu list"; exit 1; }
taskset -c "$A_CPUS" true 2>/dev/null || { echo "STOP: taskset -c $A_CPUS is not satisfiable on this host (cpus not online / not allowed)"; exit 1; }
case "${A_GPU_UUID:-}" in GPU-????????-????-????-????-????????????) ;; *) echo "STOP: A_GPU_UUID not a full GPU uuid in $QCONF"; exit 1;; esac
[ -n "${A_PORT:-}" ] && [ -n "${A_PILOT_OUT:-}" ] && [ -n "${A_PILOT_WORK:-}" ] || { echo "STOP: A_PORT / A_PILOT_OUT / A_PILOT_WORK unset in $QCONF"; exit 1; }
[ "${FM_QUEUE:-A}" = A ] || { echo "STOP: FM_QUEUE=${FM_QUEUE} in the environment (this check sets FM_QUEUE=A itself)"; exit 1; }
QD=${FM_QUEUES_DIR:-$HOME/data/live2/queues}
export CUDA_VISIBLE_DEVICES=$A_GPU_UUID
export F_GPU_UUID=$CUDA_VISIBLE_DEVICES CLEAN_GPU_UUID=$CUDA_VISIBLE_DEVICES
export FM_QUEUE=A F_PORT=$A_PORT FM_PILOT_OUT=$A_PILOT_OUT FM_PILOT_WORK=$A_PILOT_WORK     # the driver's exports under FM_QUEUE (v49q block)
[ -n "${A_VLLM_CACHE:-}" ] && export VLLM_CACHE_ROOT=$A_VLLM_CACHE TRITON_CACHE_DIR=$A_VLLM_CACHE/triton TORCHINDUCTOR_CACHE_DIR=$A_VLLM_CACHE/inductor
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
for t in lib sember cost; do e=EXP_$(echo $t | tr a-z A-Z); [ "$(git rev-parse HEAD:experiments/$t)" = "${!e}" ] || die "experiments/$t tree $(git rev-parse HEAD:experiments/$t) != expected ${!e} (queue scoping / pilot port not the final configuration)"; done
[ "$(git rev-parse HEAD:experiments/orchestration/baselines)" = "$EXP_BASE" ] || die "baselines tree moved (it must not)"
[ "$(git rev-parse HEAD:experiments/orchestration/diag)" = "$EXP_DIAG" ] || die "diag tree moved (it must not)"
git diff --quiet HEAD -- experiments/orchestration || die "working tree differs from HEAD under experiments/orchestration"
grep -q "class _InFlight" experiments/orchestration/live2/coordinator.py && grep -q "def live_monitor_ids" experiments/orchestration/live2/cstate.py && grep -q "def _client_for" experiments/orchestration/live2/asyncbackend.py || die "bundle / per-device markers missing"
grep -q "FM_HTTP_CLIENT" experiments/orchestration/live2/asyncbackend.py || die "FM_HTTP_CLIENT switch missing in asyncbackend.py"
[ -f experiments/lib/queue_scope.py ] && grep -q "def other_queue_pids" experiments/lib/queue_scope.py && grep -q "import queue_scope as QS" experiments/cost/study_e10b_mixed.py && grep -q "import queue_scope as QS" experiments/cost/study_f3_latency.py || die "queue_scope markers missing (lib / e10b / f3)"
grep -q 'environ.get("F_PORT"' experiments/sember/study_f_common.py && grep -q "FM_PILOT_OUT" experiments/orchestration/study_live2_pilot.py || die "F_PORT / FM_PILOT_OUT markers missing"
[ -x experiments/orchestration/run_queue.sh ] && [ -f experiments/orchestration/study_frozen_grid_driver_v50q.sh ] || die "run_queue.sh / v50q driver missing"
[ -z "${FM_HTTP_CLIENT:-}" ] || [ "${FM_HTTP_CLIENT}" = perdevice ] || die "FM_HTTP_CLIENT=${FM_HTTP_CLIENT} in the environment: this check is the per-device mode"
# (the tmux SERVER daemon's argv also contains 'study_frozen_grid_driver' (it was started by that command): match only a process whose argv STARTS with bash / sh)
ps -eo args= | grep -Eq '^(/usr/bin/|/bin/)?(bash|sh) .*[s]tudy_frozen_grid_driver' && die "the frozen-grid driver is running (GPU 2 must be free)"
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $CUDA_VISIBLE_DEVICES | tr -d ' '); [ "${used:-99999}" -lt 2000 ] || die "GPU 2 holds ${used} MiB"
ss -ltn "( sport = :$A_PORT )" | grep -q ":$A_PORT" && die "port $A_PORT in use"
for f in $QD/A.pids; do [ -e $f ] && for p in $(grep -oE '^[0-9]+' $f); do [ -d /proc/$p ] && die "$f holds a LIVE root pid $p: queue A's driver is running"; done; rm -f $f; done
[ -x "$PYSPY" ] || die "py-spy not found (set PYSPY=...)"
for f in $REF_A $CALIB_A $CALIB_B $CMP experiments/orchestration/diag/v4/site/sitecustomize.py experiments/orchestration/diag/v4/pyspy_child_wrapper.sh; do [ -e "$f" ] || die "missing $f"; done
for n in $NAME_A $NAME_B; do [ -e $RAW/runs/$n ] && die "run dir $RAW/runs/$n exists (stale-dir hazard)"; done
echo "preflight OK $(date -Is) HEAD $(git rev-parse --short HEAD) orchestration $EXP_ORCH; FM_QUEUE=A pinned to cpus $A_CPUS port $A_PORT gpu ${A_GPU_UUID:0:12} pilot $FM_PILOT_OUT" | tee -a $VERDICT
mkdir -p $QD $HOME/data/live2/claims $FM_PILOT_WORK
trap 'rm -f $QD/A.pids' EXIT
# register the harness tree like the A driver does ($$:starttime of the root in queues/A.pids), then exec the pinned harness in that same pid
reg_exec() { echo "$BASHPID:$(sed 's/^.*) //' /proc/$BASHPID/stat | awk '{print $20}')" > $QD/A.pids.new && mv $QD/A.pids.new $QD/A.pids; exec taskset -c "$A_CPUS" "$@"; }
# pin report: ~3 min after a cell starts, every pid in A's registered tree must have Cpus_allowed_list inside A_CPUS (check_pinning.sh A); logged, FAIL recorded
MON=$REPO/$FM_PILOT_OUT/pilot_monitor.jsonl
mon_mark() { wc -l < $MON 2>/dev/null || echo 0; }
# the switch must REACH the object (Step 2b): every pre-start / monitor record this cell wrote carries exempt_other_queue (present only when FM_QUEUE reached study_e10b_mixed.snapshot), it is EMPTY (no other queue is registered) and ours_outside_job is empty
mon_check() { python3 -I - "$MON" "$1" "$2" <<'PY' | tee -a $VERDICT
import json, sys
mon, m0, cell = sys.argv[1], int(sys.argv[2]), sys.argv[3]
try: recs = [json.loads(l) for l in open(mon).read().splitlines()[m0:] if l.strip()]
except OSError: recs = []
absent = sum("exempt_other_queue" not in r for r in recs); nonempty = sum(bool(r.get("exempt_other_queue")) for r in recs)
outside = sum(bool(r.get("ours_outside_job")) for r in recs)
ok = bool(recs) and absent == 0 and nonempty == 0
print(f"monitor {cell}: {len(recs)} new records, exempt_other_queue absent in {absent}, non-empty in {nonempty}, ours_outside_job non-empty in {outside} -> {'PASS' if ok else 'FAIL'}")
PY
}
pin_report() { ( sleep ${PIN_DELAY_S:-180}; bash experiments/orchestration/check_pinning.sh A 2>&1 | sed 's/^/pin: /' | tee -a $VERDICT; ) & }

COMMON=(--n-devices N --run-s 1200 --host-tier-gib 27 --seed 4 --ratio 40:40:20 --robot-question-set lh_req --kv-capacity-enforced
  --ss-question-set ss2 --robot-deadline-s 3 --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30
  --mode A --calibration $CAL --decision-period-s 0.1 --mu-mode ewma --h-s 0.5
  --frame-manifest $HOME/data/live2/jpeg/combined_manifest.jsonl --frames-root $HOME/data/live2/frames_by_ref
  --work $RAW/work --server http://127.0.0.1:$A_PORT --server-kind vllm --start-server)
argv() { local n=$1; shift; local a=("${COMMON[@]}"); a=("${a[@]/#N/$n}"); echo "${a[@]}"; }
wait_free() { for i in $(seq 1 120); do ss -ltn "( sport = :$A_PORT )" | grep -q ":$A_PORT" || { u=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $CUDA_VISIBLE_DEVICES | tr -d ' '); [ "$u" -lt 2000 ] && return 0; }; sleep 5; done; return 1; }

# ---------------- cell A: _fixcheck (no py-spy)
D=$RAW/runs/$NAME_A
M0=$(mon_mark); pin_report
( reg_exec $PY experiments/orchestration/live2/run_live2_real.py --arm covex-v6-fair-final-cand-tl $(argv 16) --uplink-question-priority \
    --label "D347_FIXCHECK2_NOT_SCORED $NAME_A" --out $D ) > $D.stdout 2>&1 < /dev/null
echo "A rc=$? $(date -Is)" | tee -a $VERDICT
rm -f $QD/A.pids; wait
mon_check $M0 A
wait_free || die "server/GPU not released after A"

# ---------------- cell B: _fixrerun, v4 py-spy child wrapper ENABLED (same mechanism as diag_coordrx_v4.sh)
V4=$RAW/v4; rm -rf $V4; mkdir -p $V4; cp -r experiments/orchestration/diag/v4/. $V4/; chmod +x $V4/pyspy_child_wrapper.sh
ln -sf "$(command -v python3)" $V4/dsampler
D=$RAW/runs/$NAME_B; PYOUT=$D.pyspy; mkdir -p $PYOUT; M0=$(mon_mark)
(
  export DIAG_PYSPY_OUT=$PYOUT DIAG_PYSPY_WRAPPER=$V4/pyspy_child_wrapper.sh DIAG_PYSPY_BIN=$PYSPY DIAG_PYSPY_RATE=${PYSPY_RATE:-20}
  export PYTHONPATH="$V4/site:${PYTHONPATH:-}"
  reg_exec $PY experiments/orchestration/live2/run_live2_real.py --arm mooncake $(argv 20) \
    --label "D347_FIXRERUN2_NOT_SCORED $NAME_B" --out $D ) > $D.stdout 2>&1 < /dev/null &
WP=$!
pin_report
sleep 2
setsid -f taskset -c "$A_CPUS" $V4/dsampler $V4/sampler.py $WP $D.sampler.tsv 5 8031 > $D.sampler.err 2>&1
wait $WP; echo "B rc=$? $(date -Is)" | tee -a $VERDICT
rm -f $QD/A.pids; wait
mon_check $M0 B
sleep 5
cp $PYOUT/pyspy_gil_child.txt $D.pyspy_gil.txt 2>/dev/null
python3 $V4/summarize_gil.py $D.pyspy_gil.txt 15 > $D.pyspy_summary.txt 2>&1
grep -E "_collect|_expire|_serve_monitor|done \(concurrent" $D.pyspy_summary.txt | tee -a $VERDICT
wait_free || echo "WARN server/GPU not released after B" | tee -a $VERDICT

# ---------------- comparisons (CPU, fixcheck_compare.py on origin)
for n in A B; do d=$RAW/runs/$([ $n = A ] && echo $NAME_A || echo $NAME_B); m=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('http_client_mode'))" $d/run_meta.json 2>/dev/null); echo "cell $n run_meta http_client_mode=$m" | tee -a $VERDICT; [ "$m" = perdevice ] || echo "FAIL: cell $n did not run in perdevice mode" | tee -a $VERDICT; [ "$m" = perdevice ] || MODEFAIL=1; done
MODEFAIL=${MODEFAIL:-0}
SCOPEFAIL=$(( $(grep -c '^monitor .* -> FAIL' $VERDICT) > 0 || $(grep -c '^monitor .* -> PASS' $VERDICT) < 2 ))
PINFAIL=$(( $(grep -c '^pin: FAIL' $VERDICT) > 0 || $(grep -c '^pin: PASS  queue A' $VERDICT) < 2 ))
echo "queue-A setup: FM_QUEUE=A scoping reached the monitor in both cells: $([ $SCOPEFAIL = 0 ] && echo OK || echo FAIL); pinning verified in both cells (every pid of the registered tree inside $A_CPUS): $([ $PINFAIL = 0 ] && echo OK || echo FAIL)" | tee -a $VERDICT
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
echo "RESULT A.1(vs committed)=$([ $PA = 0 ] && echo PASS || echo FAIL) A.2(vs bundle)=$PA2 A.3(vs A/A unfixed)=$PA3 (0 = PASS) B(completes, not saturated)=$([ $PB = 0 ] && echo PASS || echo FAIL) mode-recorded=$([ $MODEFAIL = 0 ] && echo OK || echo FAIL) scoped=$([ $SCOPEFAIL = 0 ] && echo OK || echo FAIL) pinned=$([ $PINFAIL = 0 ] && echo OK || echo FAIL)" | tee -a $VERDICT
echo "If B fails on completion: read $D.stdout and $D.pyspy_summary.txt first. If A.1 fails but A.3 is within the A/A band, the cell differs from the committed one in the same way the unfixed harness does (not the change)."
exit $(( PA | PB | MODEFAIL | SCOPEFAIL | PINFAIL ))
