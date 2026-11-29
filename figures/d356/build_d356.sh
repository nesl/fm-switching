#!/usr/bin/env bash
# One command, both roots: origin/main and origin/overnight-results (read-only extraction). OFFLINE, CPU only.
# Writes figures/paper/selected/ and figures/paper/selected/d356_data/ only.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO"
git fetch -q origin
export PATH="$HOME/texlive/2026/bin/aarch64-linux:$PATH"
python3 -I figures/d356/read_cells_dual.py
python3 -I figures/d356/build_figs.py
echo "built from origin/main and origin/overnight-results; data: figures/paper/selected/d356_data/"
