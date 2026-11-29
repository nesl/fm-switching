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

# P1 and P4 use the standard grid only (n16, 1x, 3.0 s, rq30, no outage, no kv). The device-only floor is checked
# across these cells only: n20 or 3:11:2 cells have their own device population and must not enter the check.
_orig_load_cells = F.load_cells


def _standard_only():
    keep = []
    for r in _orig_load_cells():
        tag = r.get("tag", "")
        if r.get("n_devices") != "16" or "c3-11-2" in tag or "kv0" in tag or "out-k" in tag:
            continue
        if not (tag.endswith("L3_epg_rq30") or tag.endswith("L3_epg_rq30_qp") or tag.endswith("L3_epg_rq30_qp_actionfix")):
            continue
        keep.append(r)
    return keep


F.load_cells = _standard_only
F.main()
