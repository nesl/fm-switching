#!/bin/bash
# E46 setup on the H100 host. Creates two lane clones and one push clone; starts nothing.
# usage: bash e46_setup.sh <existing clone> <param-sweeps bundle or remote>
set -eu
SRC=$(cd "$1" && pwd); FROM=$2
GH=git@github.com:nesl/FM-switching.git
Q=$HOME/data/live2/queues; mkdir -p $Q
for g in g2 g3 push; do
  d=$HOME/Desktop/fm-switching-e46-$g
  [ -e $d ] && { echo "$d exists: STOP" >&2; exit 1; }
  git clone -q --shared --no-checkout "$SRC" $d
  git -C $d fetch -q "$FROM" param-sweeps
  if [ $g = push ]; then git -C $d sparse-checkout set experiments/orchestration/e46 research; git -C $d checkout -q -b param-sweeps FETCH_HEAD; git -C $d remote set-url origin $GH
  else git -C $d checkout -q -b e46-lane-$g FETCH_HEAD; git -C $d remote remove origin; fi
done
for g in g2 g3; do
  d=$HOME/Desktop/fm-switching-e46-$g; OUT=$d/results/orchestration/live2/frozen_test/runs; U=${g^^}
  cp "$SRC/hf-token.txt" $d/hf-token.txt
  : > $OUT/V6_GATE_OK; : > $Q/e46_$g.CELLS
  for l in A C; do
    f=E46${U}_${l}_CELLS
    awk -v g=$g -v l=$l '$1==g && $2==l {print "covex-v6-fair-final-cand-tl-e46-" $3, 32, $4, "_L3_epg_rq30_qp_" $3}' \
      $d/experiments/orchestration/e46/e46_cells.txt > $OUT/$f
    cat $OUT/$f >> $Q/e46_$g.CELLS
    echo "$f $(sha256sum $OUT/$f | cut -c1-64)" >> $OUT/V6_GATE_OK
  done
  echo "lane $g:"; cat $Q/e46_$g.CELLS
done
