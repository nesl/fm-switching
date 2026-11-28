#!/bin/bash
# Installed by sitecustomize.py as the multiprocessing spawn executable of the harness parent.
# Only the live2-coordinator child (multiprocessing.spawn) runs under py-spy; the resource tracker runs plain.
case "$*" in
  *multiprocessing.spawn*) ;;
  *) exec "$DIAG_REAL_PY" "$@" ;;
esac
"$DIAG_PYSPY_BIN" record --gil --threads --nonblocking --rate "${DIAG_PYSPY_RATE:-20}" --format raw \
     -o "$DIAG_PYSPY_OUT/pyspy_gil_child.txt" -- "$DIAG_REAL_PY" "$@" &
SP=$!
# The harness ends a stuck child with SIGTERM (procsplit.py __exit__). py-spy writes its profile only on SIGINT
# or on the child's own exit, so forward TERM as INT and then also stop the traced python.
trap 'kill -INT $SP 2>/dev/null; sleep 2; pkill -TERM -P $SP 2>/dev/null' TERM INT
while kill -0 $SP 2>/dev/null; do wait $SP; rc=$?; done
exit ${rc:-0}
