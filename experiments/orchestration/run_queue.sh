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
# D345 SS format: plain assignments in queues.local.conf (FM_SS_FORMAT=B, LIVE2_SS_TEXT_LOG=1, FAIR_TABLE=v2) are EXPORTED here, so the driver, the
# harness and the split child inherit them (os.environ); an unknown value is refused here and again at import in live2/ss_format.py.
case "${FM_SS_FORMAT:-}" in ''|letter|B) ;; *) echo "queues.conf: FM_SS_FORMAT must be letter or B, got [$FM_SS_FORMAT]: STOP" >&2; exit 2;; esac
case "${LIVE2_SS_TEXT_LOG:-}" in ''|0|1) ;; *) echo "queues.conf: LIVE2_SS_TEXT_LOG must be 0 or 1, got [$LIVE2_SS_TEXT_LOG]: STOP" >&2; exit 2;; esac
case "${FAIR_TABLE:-}" in ''|v1|v2) ;; *) echo "queues.conf: FAIR_TABLE must be v1 or v2, got [$FAIR_TABLE]: STOP" >&2; exit 2;; esac
[ -n "${FM_SS_FORMAT:-}" ] && export FM_SS_FORMAT
[ -n "${FAIR_TABLE:-}" ] && export FAIR_TABLE
[ -n "${LIVE2_SS_TEXT_LOG:-}" ] && export LIVE2_SS_TEXT_LOG
# D345 held-out guard: refuse to start a queue whose own cells list names a held-out seed (1, 2, 3, 8) unless B and 1 are set (the driver and the harness re-check every cell).
if [ -n "$(v CELLS)" ] && [ -f "$(v CELLS)" ] && grep -v '^#' "$(v CELLS)" | awk '$3==1||$3==2||$3==3||$3==8 {f=1} END {exit !f}'; then
  [ "${FM_SS_FORMAT:-}" = B ] && [ "${LIVE2_SS_TEXT_LOG:-}" = 1 ] && [ "${FAIR_TABLE:-}" = v2 ] || { echo "queues.conf: $(v CELLS) names a held-out seed (1, 2, 3, 8) and FM_SS_FORMAT=[${FM_SS_FORMAT:-}] LIVE2_SS_TEXT_LOG=[${LIVE2_SS_TEXT_LOG:-}] FAIR_TABLE=[${FAIR_TABLE:-}] (need B, 1 and v2 in queues.local.conf): STOP" >&2; exit 2; }
fi
[ -n "$(v STOP)" ] && export Q_STOP=$(v STOP)
[ -n "$(v VLLM_CACHE)" ] && export Q_VLLM_CACHE=$(v VLLM_CACHE)
[ -n "$(v CELLS)" ] && export Q_CELLS=$(v CELLS)
[ "${DRY:-0}" = 1 ] && { echo "DRY: cd $Q_REPO && taskset -c $(v CPUS) bash $DRIVER   (FM_QUEUE=$Q port $Q_PORT gpu $Q_GPU_UUID raw $Q_RAW log $Q_LOGNAME hold $Q_HOLD stop ${Q_STOP:-default} cells ${Q_CELLS:-none} ss_format ${FM_SS_FORMAT:-letter} ss_text_log ${LIVE2_SS_TEXT_LOG:-0} fair_table ${FAIR_TABLE:-v1})"; exit 0; }
cd "$Q_REPO" || exit 1
exec taskset -c "$(v CPUS)" bash "$DRIVER"
