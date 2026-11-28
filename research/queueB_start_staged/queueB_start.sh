#!/bin/bash
# queueB_start.sh <GPU index or UUID> [--dry-run [--as-gpu2]] [--cpus LIST] [--cell NAME] [--no-ablation]
# One command to bring queue B up on a second GPU, whatever it is. Order: resolve + refuse checks -> NUMA + cores -> config -> paths ->
# matching cell (judged on scored outcomes) -> start B's list. Every refusal prints one REFUSE line and exits non-zero.
# --dry-run does everything except: the queues.local.conf write, the cells-file write, the matching cell, the start, any cron edit.
# --as-gpu2 (only with --dry-run) runs the plan against queue A's own GPU as a proof: no GPU use, nothing written.
# Never edits the crontab (prints the line). Never uses GPU 3. Test hooks: QUEUES_CONF QUEUES_LOCAL FM_QUEUES_DIR NVSMI SSCMD SYSFS TMUXCMD CRONTAB QB_ME.
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
LIB=$HERE/queueB_lib.py
export QUEUES_CONF=${QUEUES_CONF:-$HERE/queues.conf}
export QUEUES_LOCAL=${QUEUES_LOCAL:-$HOME/data/live2/queues/queues.local.conf}
QD=${FM_QUEUES_DIR:-$HOME/data/live2/queues}
GPU=""; DRY=0; ASG2=0; CPUS=""; CELL=${CELL:-covex-v6-fair-final-cand-tl_n16_s1_1200s_h27_3t_L3_epg_rq30_qp}; NOABL=0
while [ $# -gt 0 ]; do case "$1" in
  --dry-run) DRY=1;; --as-gpu2) ASG2=1;; --no-ablation) NOABL=1;;
  --cpus) CPUS=${2:-}; shift;; --cell) CELL=${2:-}; shift;;
  -h|--help) sed -n 2,9p "$0"; exit 0;;
  -*) echo "REFUSE: unknown option $1"; exit 2;;
  *) [ -z "$GPU" ] && GPU=$1 || { echo "REFUSE: two GPU arguments"; exit 2; };;
esac; shift; done
[ -n "$GPU" ] || { echo "REFUSE: usage: queueB_start.sh <GPU index|UUID> [--dry-run [--as-gpu2]]"; exit 2; }
[ $ASG2 = 1 ] && [ $DRY = 0 ] && { echo "REFUSE: --as-gpu2 needs --dry-run (it is the proof mode, no GPU use)"; exit 11; }
[ -f "$QUEUES_CONF" ] || { echo "REFUSE: no queues.conf at $QUEUES_CONF"; exit 2; }
refuse() { echo "REFUSE: $2"; exit $1; }
T=$(mktemp -d); trap 'rm -rf $T' EXIT
args=(plan --gpu "$GPU" --out $T/plan.env); [ $DRY = 1 ] && args+=(--dry-run); [ $ASG2 = 1 ] && args+=(--as-gpu2); [ -n "$CPUS" ] && args+=(--cpus "$CPUS")
python3 "$LIB" "${args[@]}"; rc=$?; [ $rc = 0 ] || exit $rc
. $T/plan.env
. "$QUEUES_CONF"
B_CPUS=$QB_B_CPUS; B_GPU_UUID=$QB_GPU_UUID; B_PORT=$QB_PORT
mode=$([ $DRY = 1 ] && echo DRY-RUN || echo REAL)
echo "== queue B plan ($mode) for GPU $QB_GPU_INDEX $QB_GPU_UUID, NUMA node $QB_NODE"
# (b) config
echo "-- queues.local.conf ($QUEUES_LOCAL): lines $([ $DRY = 1 ] && echo 'WOULD be written' || echo 'written')"
printf '   B_CPUS=%s\n   B_GPU_UUID=%s\n' "$B_CPUS" "$B_GPU_UUID"; [ $ASG2 = 1 ] && echo "   (PROOF MODE: B_GPU_UUID above is queue A's own GPU; nothing is written, and a real run refuses it)"; [ "$B_PORT" != "$QB_DEFAULT_PORT" ] && echo "   B_PORT=$B_PORT"
# (c) paths
OUTD=results/orchestration/live2/frozen_test/runs; CLAIMS=${Q_CLAIM_DIR:-$HOME/data/live2/claims}
echo "-- per-queue resources (all from queues.conf, B column)"
echo "   repo          $B_REPO"
echo "   port          $B_PORT   pidfile $QD/B.pids   tmux session $B_SESSION"
echo "   raw / runs    $B_RAW/runs   (committed copies $B_REPO/$OUTD)"
echo "   log           $B_REPO/results/orchestration/live2/frozen_test/$B_LOGNAME"
echo "   monitor log   $B_REPO/$B_PILOT_OUT/pilot_monitor.jsonl   pilot work $B_PILOT_WORK (FM_PILOT_OUT / FM_PILOT_WORK)"
echo "   STOP / HOLD   $B_STOP   $B_HOLD"
echo "   vLLM cache    $B_VLLM_CACHE (+ triton, inductor)"
echo "   cells file    $B_CELLS   claim dir (SHARED with A) $CLAIMS"
echo "   CUDA_VISIBLE_DEVICES / F_GPU_UUID / CLEAN_GPU_UUID = $B_GPU_UUID (set by the driver from Q_GPU_UUID); watchdog B reads B_GPU_UUID from the same conf"
ABL=${B_CELLS_ABLATION:-$QD/B/CELLS_ablation}
nabl=$(grep -vcE '^\s*(#|$)' "$ABL" 2>/dev/null || true); nabl=${nabl:-0}
echo "   ablation file $ABL: $nabl cells (expected 24)  | A's list: ${A_CELLS:-<unset>}"
fail=0; warn() { echo "   WARN $*"; }; need() { if [ $DRY = 1 ]; then warn "$*"; else echo "REFUSE: $*"; fail=1; fi; }
alive=0; for p in $(grep -oE '^[0-9]+' $QD/B.pids 2>/dev/null); do [ -d /proc/$p ] && alive=1; done
[ $alive = 1 ] && refuse 19 "queue B already has a live root in $QD/B.pids"
[ -f "$B_STOP" ] && need "B STOP file exists: $B_STOP"
[ -f "$B_HOLD" ] && need "B HOLD file exists: $B_HOLD"
[ -d "$B_REPO" ] || need "B_REPO $B_REPO does not exist (clone origin there first)"
[ "${FM_SS_FORMAT:-}" = B ] && [ "${LIVE2_SS_TEXT_LOG:-}" = 1 ] && [ "${FAIR_TABLE:-}" = v2 ] || need "queues.local.conf needs FM_SS_FORMAT=B LIVE2_SS_TEXT_LOG=1 FAIR_TABLE=v2 for held-out cells (have [${FM_SS_FORMAT:-}] [${LIVE2_SS_TEXT_LOG:-}] [${FAIR_TABLE:-}])"
[ -f "${A_CELLS:-/nonexistent}" ] || need "A_CELLS [${A_CELLS:-}] is not a file: B cannot follow A's staged list"
if [ "$nabl" = 0 ] && [ $NOABL = 0 ]; then need "ablation file empty or missing (define $ABL, or pass --no-ablation to share A's list only)"; fi
if [ -d "$B_REPO" ] && [ -d "${A_REPO:-/nonexistent}" ]; then
  ta=$(git -C "$A_REPO" rev-parse HEAD:experiments 2>/dev/null); tb=$(git -C "$B_REPO" rev-parse HEAD:experiments 2>/dev/null)
  [ -n "$ta" ] && [ "$ta" = "$tb" ] && echo "   experiments tree A = B = ${ta:0:12}" || need "experiments tree differs: A [${ta:0:12}] B [${tb:0:12}] (B must run A's code)"
  git -C "$B_REPO" diff --quiet HEAD -- experiments 2>/dev/null || need "B working tree differs from HEAD under experiments/"
fi
GATE=$B_REPO/$OUTD/V6_GATE_OK; AG=$A_REPO/$OUTD/V6_GATE_OK
if [ -f "$GATE" ] && [ -f "$AG" ]; then
  miss=$(awk '{print $1}' "$AG" | grep -vxFf <(awk '{print $1}' "$GATE") | tr '\n' ' ')
  [ -z "$miss" ] && echo "   B's V6_GATE_OK names every list A's does (B's own order: ablation line FIRST)" || need "B's V6_GATE_OK lacks A's lists: $miss"
  while read f h; do [ -n "$f" ] && [ "$(sha256sum "$B_REPO/$OUTD/$f" 2>/dev/null | cut -c1-64)" = "$h" ] || { need "B gate line $f does not match its file's sha256"; }; done < "$GATE"
else need "V6_GATE_OK missing in A or B: build B's from A's with the ablation list's line first"; fi
[ $fail = 1 ] && exit 19
# cron line (printed, never installed)
cl=$(${CRONTAB:-crontab} -l 2>/dev/null | grep -F h100_overnight_watchdog.sh | grep -v '^#' | head -1)
if [ -n "$cl" ]; then bl=$(echo "$cl" | sed -E 's#h100_overnight_watchdog\.sh#h100_overnight_watchdog_b.sh#; s#/fm-switching/#/fm-switching-b/#g; s#watchdog\.log#watchdog_b.log#g'); else bl="*/10 * * * * bash $B_REPO/experiments/orchestration/h100_overnight_watchdog_b.sh >> $HOME/data/live2/watchdog_b/cron.log 2>&1"; fi
echo "-- cron line to ADD for B (printed only; the crontab is never edited here):"; echo "   $bl"
echo "-- matching cell on B first ($CELL), judged on scored outcomes:"
B_CPUS_OVERRIDE=$B_CPUS B_GPU_UUID_OVERRIDE=$B_GPU_UUID B_PORT_OVERRIDE=$B_PORT PRINT=1 bash "$HERE/queueB_matching_cell.sh" "$CELL" | sed 's/^/   /'
echo "-- start (after a PASS): tmux new-session -d -s $B_SESSION \"cd $B_REPO && bash experiments/orchestration/run_queue.sh B experiments/orchestration/study_frozen_grid_driver_v50q.sh\"   with Q_CELLS=$B_CELLS"
if [ $DRY = 1 ]; then echo "DRY-RUN COMPLETE: no GPU used, no config written, no cells file written, no matching cell, no start, no cron edit"; exit 0; fi
# ---- real run
mkdir -p "$(dirname "$QUEUES_LOCAL")" "$QD" "$(dirname "$B_CELLS")"
[ -f "$QUEUES_LOCAL" ] && cp -p "$QUEUES_LOCAL" "$QUEUES_LOCAL.bak_$(date +%Y%m%d_%H%M%S)"
setkv() { local k=$1 v=$2; touch "$QUEUES_LOCAL"; if grep -q "^$k=" "$QUEUES_LOCAL"; then sed -i "s|^$k=.*|$k=$v|" "$QUEUES_LOCAL"; else echo "$k=$v" >> "$QUEUES_LOCAL"; fi; }
setkv B_CPUS "$B_CPUS"; setkv B_GPU_UUID "$B_GPU_UUID"; [ "$B_PORT" != "$QB_DEFAULT_PORT" ] && setkv B_PORT "$B_PORT"
echo "config written to $QUEUES_LOCAL (backup kept beside it)"
python3 "$LIB" cells --ablation "$ABL" --a-cells "$A_CELLS" --out "$B_CELLS" || exit 19
bash "$B_REPO/experiments/orchestration/check_pinning.sh" B 2>&1 | sed 's/^/   /'
bash "$HERE/queueB_matching_cell.sh" "$CELL"; mrc=$?
[ $mrc = 0 ] || { echo "MATCHING CELL FAILED (rc $mrc): queue B NOT started. Report the verdict above; B_CPUS / B_GPU_UUID stay in queues.local.conf."; exit 20; }
${TMUXCMD:-tmux} new-session -d -s "$B_SESSION" "cd $B_REPO && bash experiments/orchestration/run_queue.sh B experiments/orchestration/study_frozen_grid_driver_v50q.sh" || refuse 19 "tmux could not start session $B_SESSION"
echo "queue B started in tmux $B_SESSION. Add the cron line above yourself. Check: bash $B_REPO/experiments/orchestration/check_pinning.sh"
