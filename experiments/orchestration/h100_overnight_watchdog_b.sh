#!/bin/bash
# QUEUE B copy (D351 second GPU) of h100_overnight_watchdog.sh. Differences, all of them: own state dir (ST watchdog_b: lock, HOLD,
# orphan_seen, watchdog.log), own tmux session, own STOP (queues/B/STOP) and log (frozen_grid_b.log), the driver is started through
# run_queue.sh B (core pinning + per-queue variables), the driver-present test is the tmux session OR a live root pid in queues/B.pids (never a process-name match, so queue A's
# study_frozen_grid_driver_v<N>.sh cannot satisfy it), GPU prefix and the harness pattern are queue B's (the pattern includes B's port), the handover
# chain test and item 3 (Claude resume) are removed. Reads GPU / port / repo from queues.conf. DRY=1 logs and changes nothing.
# D187 OVERNIGHT watchdog (user brief 2026-11-22 ~18:10), run by cron every 10 min and @reboot. Bash only, no host
# Python. DRY=1 logs what it would do and changes nothing.
#   1. Driver: if neither the tmux session "frozengrid" nor a driver process exists (and no handover chain is running),
#      restart the latest driver in tmux. The driver skips finished cells (cell.json present and valid), so this resumes
#      from the last committed state. A STOP file younger than 30 min is an operator stop and is respected; an older one
#      with no driver is stale and is removed (logged), so GPU B never idles on a forgotten STOP.
#   2. Server: the harness starts its own vLLM server per cell (--start-server, committed launch config) and passes the
#      preflight before each cell, so "restart the server" means "restart the driver". What can block it is an ORPHANED
#      server (ours, on GPU B, no harness process): the driver waits for GPU B to be free before each cell, so an orphan
#      deadlocks it. An orphan seen on two consecutive passes is stopped with SIGINT, then SIGKILL after 30 s.
#      A process on GPU B that is not ours is NEVER touched; it is logged.
#   3. Claude: if no claude process of this user exists and none was launched in the last 20 min, resume this
#      conversation non-interactively in tmux "claudeh100" with --permission-mode auto, the mode the interactive
#      session runs in (user ruling ~19:00, after the test showed the default mode refuses tmux, ps, git and writes).
#      It runs from /home/pragya/Desktop because that is the project directory of the conversation being continued.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
. ${QUEUES_CONF:-$HERE/queues.conf}
case "$B_GPU_UUID" in GPU-????????-????-????-????-????????????) ;; *) echo "queues.conf: B_GPU_UUID not filled: STOP" >&2; exit 1;; esac
cd ${WD_REPO:-$B_REPO} || exit 1
export PATH=/home/pragya/.local/bin:/usr/local/bin:/usr/bin:/bin
ST=${WD_ST:-$HOME/data/live2/watchdog_b}; mkdir -p $ST
exec 9>$ST/lock; flock -n 9 || exit 0
OUT=results/orchestration/live2/frozen_test/runs
LOG=results/orchestration/live2/frozen_test/$B_LOGNAME
BSTOP=${B_STOP:-$OUT/STOP}
WL=$ST/watchdog.log
LAUNCH=experiments/orchestration/run_queue.sh
GPU=${B_GPU_UUID:4:8}
HP="^/home/pragya/.venvs/fm-switching-vllm/bin/python[0-9.]* experiments/orchestration/live2/(run_live2_real|offload_verify)\.py .*--server http://127.0.0.1:$B_PORT( |\$)"
DRY=${DRY:-0}
# test overrides (DRY tests only): names the checks look for
SESS=${SESS:-$B_SESSION}
QPIDS=${FM_QUEUES_DIR:-$HOME/data/live2/queues}/B.pids   # written by queue B's driver ($$ = the run_queue.sh pid after exec); queue A's driver never writes it
bq_alive() { local p; for p in $(grep -oE '^[0-9]+' $QPIDS 2>/dev/null); do [ -d /proc/$p ] && return 0; done; return 1; }
w() { echo "[$(date '+%F %T')] $*" >> $WL; }
act() { if [ "$DRY" = 1 ]; then w "DRY, would: $*"; else w "DO: $*"; eval "$*"; fi; }

# 1. driver
if tmux has-session -t $SESS 2>/dev/null || bq_alive; then
  w "driver: running"
else
  restart=1
  if [ -f $ST/HOLD ]; then w "driver: absent, HOLD file present (operator hold, e.g. a broken import on origin), not restarting"; restart=0; fi
  if [ $restart = 1 ] && [ -f $BSTOP ]; then
    age=$(( $(date +%s) - $(stat -c %Y $BSTOP) ))
    if [ $age -lt 1800 ]; then w "driver: absent, STOP is ${age}s old (operator stop), not restarting"; restart=0
    else act "rm -f $BSTOP"; [ "$DRY" = 1 ] || echo "[$(date '+%F %T')] WATCHDOG (D187): stale STOP (${age}s, no driver) removed" >> $LOG; fi
  fi
  if [ $restart = 1 ]; then
    act "tmux new-session -d -s $SESS 'bash $LAUNCH B'"
    [ "$DRY" = 1 ] || echo "[$(date '+%F %T')] WATCHDOG (D187): driver was not running; restarted queue B ($LAUNCH B) in tmux $SESS (finished cells are skipped; each cell starts its own server and preflight)" >> $LOG
  fi
fi

# 2. orphaned server (ours, on GPU B, no harness), confirmed on two consecutive passes
pids=$(${NVSMI:-nvidia-smi} --query-compute-apps=pid,gpu_uuid --format=csv,noheader 2>/dev/null | grep $GPU | cut -d, -f1 | tr -d ' ')
ours=""
for p in $pids; do
  u=$(ps -o user= -p $p 2>/dev/null | tr -d ' ')
  if [ "$u" = pragya ]; then ours="$ours $p"; else w "FOREIGN process on GPU B: pid $p user $u (not touched)"; fi
done
if [ -n "$ours" ] && ! pgrep -u pragya -f "$HP" >/dev/null; then
  if [ -f $ST/orphan_seen ]; then
    for p in $ours; do act "kill -INT $p"; done
    [ "$DRY" = 1 ] || { sleep 30; for p in $ours; do kill -0 $p 2>/dev/null && { w "DO: kill -9 $p"; kill -9 $p; }; done
      echo "[$(date '+%F %T')] WATCHDOG (D187): orphaned server on GPU B (pids$ours, no harness on two passes) stopped: SIGINT, then SIGKILL" >> $LOG; }
    rm -f $ST/orphan_seen
  else w "server: GPU B held by ours (pids$ours) with no harness; confirming on the next pass"; touch $ST/orphan_seen; fi
else
  rm -f $ST/orphan_seen
  if [ -n "$ours" ]; then w "server: held by a harness run (pids$ours)"; else w "server: GPU B free"; fi
fi
# 3. (Claude resume removed in the queue B copy.)
