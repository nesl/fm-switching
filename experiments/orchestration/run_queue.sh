#!/bin/bash
# D351 launcher: run_queue.sh <A|B> [driver]   Pins the whole queue tree to its core set and starts the parametrised driver.
# `exec taskset ... bash driver`: the driver keeps THIS pid, so the pidfile pid the driver registers is the root of the tree.
Q=${1:-}; case "$Q" in A|B) ;; *) echo "usage: $0 A|B [driver]" >&2; exit 2;; esac
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CONF=${QUEUES_CONF:-$HERE/queues.conf}
. "$CONF"
v() { local n=${Q}_$1; echo "${!n}"; }
for k in REPO GPU_UUID PORT CPUS RAW LOGNAME HOLD PILOT_OUT PILOT_WORK; do
  case "$(v $k)" in ''|FILL*) echo "queues.conf: ${Q}_$k is unset or still a FILL placeholder: STOP" >&2; exit 2;; esac
done
case "$(v GPU_UUID)" in GPU-????????-????-????-????-????????????) ;; *) echo "queues.conf: ${Q}_GPU_UUID is not a full GPU-uuid: STOP" >&2; exit 2;; esac
DRIVER=${2:-experiments/orchestration/study_frozen_grid_driver_v49q.sh}
export FM_QUEUE=$Q Q_REPO=$(v REPO) Q_GPU_UUID=$(v GPU_UUID) Q_PORT=$(v PORT) Q_RAW=$(v RAW) Q_LOGNAME=$(v LOGNAME) Q_HOLD=$(v HOLD)
export Q_PILOT_OUT=$(v PILOT_OUT) Q_PILOT_WORK=$(v PILOT_WORK)
[ -n "$(v STOP)" ] && export Q_STOP=$(v STOP)
[ -n "$(v VLLM_CACHE)" ] && export Q_VLLM_CACHE=$(v VLLM_CACHE)
[ -n "$(v CELLS)" ] && export Q_CELLS=$(v CELLS)
[ "${DRY:-0}" = 1 ] && { echo "DRY: cd $Q_REPO && taskset -c $(v CPUS) bash $DRIVER   (FM_QUEUE=$Q port $Q_PORT gpu $Q_GPU_UUID raw $Q_RAW log $Q_LOGNAME hold $Q_HOLD stop ${Q_STOP:-default} cells ${Q_CELLS:-none})"; exit 0; }
cd "$Q_REPO" || exit 1
exec taskset -c "$(v CPUS)" bash "$DRIVER"
