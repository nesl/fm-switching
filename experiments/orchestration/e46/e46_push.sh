#!/bin/bash
# E46 single pusher. Merges both lane branches into param-sweeps in the push clone and pushes param-sweeps only.
set -eu
P=$HOME/Desktop/fm-switching-e46-push
cd $P
[ "$(git symbolic-ref --short HEAD)" = param-sweeps ] || { echo "push clone is not on param-sweeps: STOP" >&2; exit 1; }
git ls-remote --exit-code origin refs/heads/param-sweeps >/dev/null 2>&1 && git pull --no-rebase --no-edit -q origin param-sweeps
for g in g2 g3; do
  git fetch -q $HOME/Desktop/fm-switching-e46-$g e46-lane-$g
  git merge --no-edit -q FETCH_HEAD
done
git push -q origin refs/heads/param-sweeps:refs/heads/param-sweeps
git fetch -q origin param-sweeps
echo "local $(git rev-parse --short HEAD) origin/param-sweeps $(git rev-parse --short FETCH_HEAD)"
