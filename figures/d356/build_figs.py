#!/usr/bin/env python3
"""Build the D356 figures from figures/paper/selected/d356_data/ (written by read_cells_dual.py).
Imports the committed figure builder (experiments/analysis/figures/d356_figs.py) unchanged and points its data
folder at the dual-root tables. Outputs stay under figures/paper/selected/."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "experiments/analysis/figures"))
import d356_figs as F  # noqa: E402

F.D356 = REPO / "figures/paper/selected/d356_data"
F.main()
