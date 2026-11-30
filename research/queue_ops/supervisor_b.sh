#!/bin/bash
# QUEUE B SUPERVISOR (host-side, outside the repo tree). Mirror of A's supervisor.sh, parameterised for queue B (GPU 3, B clone). Poll every 60 s.
# (a) per finished cell: valid / flag / stub diagnostics (local files only); 2 consecutive invalid (after their rerun) -> STOP.
# (b) HOLD: INFRASTRUCTURE-FAILURE HOLD with the foreign-process start-failure signature -> wait 10 min, rename HOLD and STOP aside, up to 12 attempts (2 h), then ALERT; other HOLD -> log + ALERT only.
# (c) df $HOME < 60 GB -> STOP (fires before the driver's own 50 GB skip would start burning cells).  (d) the four tree hashes + clean experiments/ of the B clone every poll; mismatch -> STOP.
# NO pushing (push_b.sh owns overnight-results-b). NEVER touches queue B while a cell is in flight except to set STOP. Never acts on a process: it only reads nvidia-smi / ps.
# STOP set by this script is kept fresh: clear by removing $OVB/sup_stop (then rm the STOP). All overridable by SUPB_* for the sleeper test.
REPO=${SUPB_REPO:-/home/pragya/Desktop/fm-switching-b}; OUTREL=results/orchestration/live2/frozen_test/runs; OUT=$REPO/$OUTREL
RAW=${SUPB_RAW:-$HOME/data/live2/frozen_grid_b/runs}; OV=${SUPB_OV:-$HOME/data/live2/queues/overnight}; OVB=${SUPB_STATE:-$OV/b}
HOLD=${SUPB_HOLD:-$HOME/data/live2/watchdog_b/HOLD}; STOP=${SUPB_STOP:-$HOME/data/live2/queues/B/STOP}
LOG=$OV/supervisor_b.log; ALERTS=${SUPB_ALERTS:-$OV/ALERTS.log}; RC=$OVB/RERUN_CANDIDATES_B
G3=${SUPB_GPU:-GPU-b3c6399e-00c9-2ba7-8bd4-88570c884250}; RETRY_S=${SUPB_RETRY_S:-600}; POLL=${SUPB_POLL:-60}; DFMIN=${SUPB_DFMIN:-60}
EXP_ORCH=${SUPB_EXP_ORCH:-b9a0fbf434c9ce8c46f110d2c084d9c558354a08}; EXP_LIVE2=${SUPB_EXP_LIVE2:-70188991fd77ae40b4d5fa8c6d2061f39987626b}
EXP_BASE=${SUPB_EXP_BASE:-d166641d8461bfb0b4120d517c633c2ee8f70dc0}; EXP_FIX=${SUPB_EXP_FIX:-8c8fa88d7dee42f64cf34e0a3e0cc94323206e10}
mkdir -p $OVB; touch $OVB/seen $RC; LOG=${SUPB_LOG:-$LOG}
ts() { date '+%F %T'; }
log() { echo "[$(ts)] B $*" >> $LOG; }
alert() { echo "[$(ts)] ALERT B $*" | tee -a $ALERTS >> $LOG; }
do_stop() { echo "$1" > $OVB/sup_stop; mkdir -p $(dirname $STOP); touch $STOP; }
cell_valid() { jq -r '(.err==null) and (.run_valid==true) and (.digests_equal==true)' $1 2>/dev/null; }
dfgb() { if [ -n "${SUPB_DF:-}" ]; then echo $SUPB_DF; else df -BG --output=avail $HOME | tail -1 | tr -dc 0-9; fi; }
diag() {  # $1 cell $2 reason: local diagnostics only (never committed or pushed)
  local c=$1 why=$2 d=$OVB/diag/$1 r=$OUT/$1 w=$RAW/$1
  mkdir -p $d
  { sed -n 1,20p $w.stdout; } > $d/stdout_first20.txt 2>/dev/null; tail -300 $w.stdout > $d/stdout_last300.txt 2>/dev/null
  { echo "cell $c reason $why"; echo "result_status: $(zcat -f $r/coordinator_result.json 2>/dev/null | jq -r '.result_status // "none"' 2>/dev/null)   flag_result: $(jq -r '.flag_result // "none"' $r/cell.json 2>/dev/null)"
    echo "rows: $(zcat -f $r/request.jsonl* 2>/dev/null | wc -l) flags in stdout: REQLOG $(grep -c REQUEST_LOG_INCOMPLETE $w.stdout 2>/dev/null) COORD $(grep -c COORDINATOR_RESULT_MISSING $w.stdout 2>/dev/null) exc-thread $(grep -c 'Exception in thread' $w.stdout 2>/dev/null)"; } > $d/info.txt 2>&1
  echo "$(ts) $c $why $d" >> $RC
  alert "flagged/invalid cell $c: $why (local diag $d)"
}
check_hashes() {
  cd $REPO || return 0
  local o=$(git rev-parse HEAD:experiments/orchestration) l=$(git rev-parse HEAD:experiments/orchestration/live2) b=$(git rev-parse HEAD:experiments/orchestration/baselines) f=$(git rev-parse HEAD:experiments/analysis/fixcheck)
  if [ "$o" != $EXP_ORCH ] || [ "$l" != $EXP_LIVE2 ] || [ "$b" != $EXP_BASE ] || [ "$f" != $EXP_FIX ]; then
    do_stop "tree hash mismatch"; alert "TREE HASH MISMATCH orch $o live2 $l base $b fixcheck $f: STOP"; return 1; fi
  git diff --quiet HEAD -- experiments || { do_stop "experiments dirty"; alert "working tree under experiments/ differs from HEAD: STOP"; return 1; }
  return 0
}
foreign_detail() { nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader 2>/dev/null | grep "$G3" | while IFS=, read p u m; do echo "pid $p user $(ps -o user= -p $p 2>/dev/null | tr -d ' ') mem$m cmd $(ps -o args= -p $p 2>/dev/null | cut -c1-80)"; done | tr '\n' ';'; }
handle_hold() {
  [ -f $HOLD ] || { rm -f $OVB/hold_seen; return; }
  local c=$(cat $HOLD 2>/dev/null); log "HOLD present: $c"
  if echo "$c" | grep -q '^infrastructure failure'; then
    local arm=$(echo "$c" | sed -E 's/.* on ([^ ]+) s([0-9]+)$/\1/') seed=$(echo "$c" | sed -E 's/.* on ([^ ]+) s([0-9]+)$/\2/')
    local so=$(ls -t $RAW/${arm}_n*_s${seed}_*.stdout 2>/dev/null | head -1)
    if [ -n "$so" ] && grep -qE "not exclusive|foreign process" "$so"; then
      local n=$(cat $OVB/foreign_attempts 2>/dev/null || echo 0); local last=$(cat $OVB/foreign_last 2>/dev/null || echo 0); local now=$(date +%s)
      if [ $n -ge 12 ]; then [ -f $OVB/foreign_alerted ] || { alert "foreign process on GPU 3 for 2 h ($n attempts): HOLD stays. $(foreign_detail)"; touch $OVB/foreign_alerted; }; return; fi
      if [ $last -eq 0 ]; then echo $now > $OVB/foreign_last; log "foreign-process HOLD first seen ($(basename $so)): $(foreign_detail) ; retry in $((RETRY_S/60)) min"; return; fi
      [ $(( now - last )) -lt $RETRY_S ] && return
      n=$((n+1)); echo $n > $OVB/foreign_attempts; echo $now > $OVB/foreign_last
      log "foreign retry $n/12: GPU 3 now: $(foreign_detail)"
      mv $HOLD $HOLD.foreign_$(date +%H%M%S); [ -f $STOP ] && [ ! -f $OVB/sup_stop ] && mv $STOP $STOP.foreign_$(date +%H%M%S)
      return
    fi
  fi
  local h=$(echo "$c" | md5sum | cut -c1-8); [ "$(cat $OVB/hold_seen 2>/dev/null)" = "$h" ] || { echo $h > $OVB/hold_seen; alert "HOLD with other content (left in place): $c"; }
}
[ -s $OVB/seen ] || ls -d $OUT/*/ 2>/dev/null | while read d; do [ -f $d/cell.json ] && basename $d; done > $OVB/seen
echo $$ > $OVB/supervisor_b.pid; log "supervisor B start, seen $(wc -l < $OVB/seen) cells, GPU $G3"
[ -n "${SUPB_ONCE:-}" ] && ONCE=1
while true; do
  if [ $(( $(date +%s) - $(cat $OVB/hb_last 2>/dev/null || echo 0) )) -ge 600 ]; then echo $(date +%s) > $OVB/hb_last
    cur=$(ls -dt $RAW/*/ 2>/dev/null | head -1 | xargs -r basename); fgb=$(dfgb); hok=OK; check_hashes >/dev/null 2>&1 || hok=MISMATCH
    echo "[$(ts)] HEARTBEAT B alive, $(grep -c . $OVB/seen) cells finished (seen), running $cur, df ${fgb} GB, hashes $hok, consec_bad $(cat $OVB/consec 2>/dev/null || echo 0), foreign_attempts $(cat $OVB/foreign_attempts 2>/dev/null || echo 0), sup_stop $([ -f $OVB/sup_stop ] && echo yes || echo no)" >> $ALERTS
  fi
  fg=$(dfgb); [ "${fg:-999}" -lt $DFMIN ] && { do_stop "disk $fg GB"; [ -f $OVB/disk_alerted ] || { alert "df \$HOME $fg GB < $DFMIN: STOP queue B (before the driver's 50 GB skip)"; touch $OVB/disk_alerted; }; }
  check_hashes
  [ -f $OVB/sup_stop ] && touch $STOP
  for d in $(ls -d $OUT/*/ 2>/dev/null); do c=$(basename $d); [ -f $d/cell.json ] || continue; grep -qxF "$c" $OVB/seen && continue
    [ $(( $(date +%s) - $(stat -c %Y $d/cell.json) )) -lt ${SUPB_SETTLE:-90} ] && continue
    echo "$c" >> $OVB/seen
    [ -f $RAW/$c/harness.json ] && cp -n $RAW/$c/harness.json $d/harness.json
    v=$(cell_valid $d/cell.json); fr=$(jq -r '.flag_result // empty' $d/cell.json 2>/dev/null); rs=$(zcat -f $d/coordinator_result.json 2>/dev/null | jq -r '.result_status // empty' 2>/dev/null)
    if [ "$v" != true ]; then
      case "$c" in
        *_rerun) n=$(( $(cat $OVB/consec 2>/dev/null || echo 0) + 1 )); echo $n > $OVB/consec; diag $c "INVALID after its rerun (bad cell; consecutive distinct bad cells $n)"
                 [ $n -ge 2 ] && { do_stop "two consecutive bad cells"; alert "TWO CONSECUTIVE DISTINCT CELLS INVALID AFTER RERUN: STOP (last $c)"; };;
        *) diag $c "INVALID first run (valid=$v); the driver reruns it once (counted only if its rerun ends invalid too)";;
      esac
    else echo 0 > $OVB/consec; echo 0 > $OVB/foreign_attempts; echo 0 > $OVB/foreign_last; rm -f $OVB/foreign_alerted
      if [ -n "$fr" ] || [ "$(stat -c %s $d/coordinator_result.json 2>/dev/null || echo 0)" -lt 1000 ] || { [ -n "$rs" ] && [ "$rs" != received ]; }; then diag $c "flagged valid cell (flag_result=[$fr] result_status=[$rs])"; fi
    fi
    log "cell $c valid=$v flag=[$fr] status=[$rs]"
  done
  handle_hold
  [ -n "${ONCE:-}" ] && exit 0
  sleep $POLL
done
