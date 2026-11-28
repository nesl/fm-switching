#!/bin/bash
# D351: asserts (1) the two core sets are disjoint, (2) every pid in each queue's tree (root = the pid in ~/data/live2/queues/<Q>.pids)
# has Cpus_allowed_list inside that queue's set. Exit 0 = PASS. A queue with no live root is reported and skipped (not a failure).
# usage: check_pinning.sh [A B]      env QUEUES_CONF, FM_QUEUES_DIR (test hooks)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); . ${QUEUES_CONF:-$HERE/queues.conf}
QD=${FM_QUEUES_DIR:-$HOME/data/live2/queues}
expand() { local s=$1 p a b; for p in ${s//,/ }; do case $p in *-*) a=${p%-*}; b=${p#*-}; seq $a $b;; *) echo $p;; esac; done | sort -n | uniq; }
rc=0
case "$A_CPUS" in FILL*|"") echo "FAIL  A_CPUS is unset / FILL in queues.conf (fill it in queues.local.conf)"; exit 1;; esac
case "$B_CPUS" in FILL*|"") echo "WARN  B_CPUS is unset / FILL: only queue A is checked"; B_CPUS=;; esac
sa=$(expand $A_CPUS); sb=$(expand $B_CPUS)
common=$(grep -Fxf <(echo "$sa") <(echo "$sb") | tr '\n' ' ')
[ -z "$common" ] && echo "PASS  core sets disjoint (A $A_CPUS, B $B_CPUS)" || { echo "FAIL  core sets overlap: $common"; rc=1; }
allp=$(echo "$sa $sb" | tr ' ' '\n' | sort -n | uniq | tr '\n' ' '); online=$(expand $(cat /sys/devices/system/cpu/online 2>/dev/null || echo 0))
for c in $allp; do echo "$online" | grep -qx $c || { echo "WARN  cpu $c is not online on this host"; }; done
descend() { local p c; for p in "$@"; do echo $p; for c in $(pgrep -P $p 2>/dev/null); do descend $c; done; done; }
for Q in ${@:-A B}; do
  set_=$([ $Q = A ] && echo "$sa" || echo "$sb")
  f=$QD/$Q.pids
  roots=$(grep -oE '^[0-9]+' $f 2>/dev/null | while read p; do [ -d /proc/$p ] && echo $p; done)
  if [ -z "$roots" ]; then echo "SKIP  queue $Q: no live root in $f"; continue; fi
  n=0; bad=0
  for p in $(descend $roots | sort -un); do
    [ -r /proc/$p/status ] || continue
    al=$(awk '/^Cpus_allowed_list/ {print $2}' /proc/$p/status); n=$((n+1))
    out=$(grep -Fxvf <(echo "$set_") <(expand $al))
    if [ -n "$out" ]; then echo "FAIL  queue $Q pid $p ($(tr '\0' ' ' < /proc/$p/cmdline | cut -c1-60)) allowed [$al] outside its set"; bad=$((bad+1)); fi
  done
  [ $bad = 0 ] && echo "PASS  queue $Q: all $n pids in the tree have Cpus_allowed_list inside the set" || rc=1
done
exit $rc
