#!/bin/bash
# queue B result push loop: ONE writer for origin/overnight-results-b (HEAD:overnight-results-b, fast-forward only), ~every 60 s. Never touches main, never merges, never rebases.
REPO=/home/pragya/Desktop/fm-switching-b; OV=$HOME/data/live2/queues/overnight; LOG=$OV/push_b.log; ALERTS=$OV/ALERTS.log
cd $REPO || exit 1; fails=0
while true; do
  git fetch -q origin overnight-results-b 2>>$LOG
  h=$(git rev-parse HEAD); r=$(git rev-parse origin/overnight-results-b 2>/dev/null)
  if [ "$h" != "$r" ] && ! git diff --quiet HEAD -- experiments 2>/dev/null; then echo "[$(date '+%F %T')] experiments/ dirty: not pushing" >> $LOG
  elif [ "$h" != "$r" ] && git merge-base --is-ancestor "$r" "$h" 2>/dev/null; then
    if git push -q origin HEAD:overnight-results-b 2>>$LOG; then echo "[$(date '+%F %T')] pushed $(git rev-parse --short HEAD)" >> $LOG; fails=0
    else fails=$((fails+1)); echo "[$(date '+%F %T')] push FAILED ($fails)" >> $LOG; [ $fails = 3 ] && echo "[$(date '+%F %T')] ALERT queue B push loop: 3 consecutive push failures (see push_b.log)" >> $ALERTS; fi
  elif [ "$h" != "$r" ]; then echo "[$(date '+%F %T')] HEAD is not a fast-forward of origin/overnight-results-b: not pushing" >> $LOG; echo "[$(date '+%F %T')] ALERT queue B push loop: non-fast-forward, manual look needed" >> $ALERTS; sleep 600
  fi
  sleep 60
done
