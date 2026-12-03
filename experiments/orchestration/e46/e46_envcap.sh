#!/bin/bash
# E46: write <run dir>/harness.json from the harness process's own environment while a cell runs (read-only on the
# process). usage: bash e46_envcap.sh <lane repo> <lane raw dir>
REPO=$1; RAW=$2
while true; do
  for hp in $RAW/runs/*.hpid; do
    [ -f "$hp" ] || continue
    d=${hp%.hpid}; [ -f $d/harness.json ] && continue; [ -e $d.cellend ] && continue
    p=$(cat $hp); [ -r /proc/$p/environ ] && [ -d $d ] || continue
    tr '\0' ' ' < /proc/$p/cmdline | grep -q run_live2_real.py || continue
    env=$(tr '\0' '\n' < /proc/$p/environ)
    g() { echo "$env" | sed -n "s/^$1=//p" | head -1; }
    has() { echo "$env" | grep -q "^$1=" && g $1 || echo "unset (default ON)"; }
    jq -n --arg c "$(basename $d)" --arg t "$(date '+%F %T')" --arg b "$(has LIVE2_DECISION_BUF)" --arg m "$(has LIVE2_BELIEF_MEMO)" \
      --arg s "$(g FM_SS_FORMAT)" --arg l "$(g LIVE2_SS_TEXT_LOG)" --arg f "$(g FAIR_TABLE)" --arg h "$(g FM_HELDOUT)" --arg q "$(g FM_QUEUE)" \
      --arg gpu "$(g CUDA_VISIBLE_DEVICES)" --arg head "$(git -C $REPO rev-parse HEAD)" \
      --arg o "$(git -C $REPO rev-parse HEAD:experiments/orchestration)" --arg lv "$(git -C $REPO rev-parse HEAD:experiments/orchestration/live2)" \
      '{cell:$c, written_at:$t, harness_pid_env:{LIVE2_DECISION_BUF:$b, LIVE2_BELIEF_MEMO:$m, FM_SS_FORMAT:$s, LIVE2_SS_TEXT_LOG:$l, FAIR_TABLE:$f, FM_HELDOUT:$h, FM_QUEUE:$q}, gpu_uuid:$gpu, trees:{orchestration:$o, live2:$lv}, head_commit:$head}' > $d/harness.json
  done
  sleep 10
done
