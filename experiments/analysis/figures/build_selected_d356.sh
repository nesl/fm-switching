#!/usr/bin/env bash
# One command: pull origin, rebuild the D356 data layer and every D356 figure, write outputs to figures/paper/selected/.
# OFFLINE, CPU only. Run after each H100 block push. Usage (from anywhere): bash experiments/analysis/figures/build_selected_d356.sh [--no-pull]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$REPO"
if [ "${1:-}" != "--no-pull" ]; then
  git fetch -q origin
  git rebase origin/main
fi
export PATH="$HOME/texlive/2026/bin/aarch64-linux:$PATH"
# 1. scored D356 cells (fails loudly by listing missing or invalid cells in planned.csv; never falls back)
python3 -I experiments/analysis/figdata/figdata_d356.py
# 2. figures (each figure states its seed coverage and missing cells in its caption and rows.json)
python3 -I experiments/analysis/figures/d356_figs.py
echo "D356 outputs: figures/paper/selected/  data: reports/figdata/d356/  missing cells: reports/figdata/d356/planned.csv"
