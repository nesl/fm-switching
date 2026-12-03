"""Compares the rows.json values of v4.13 (scratchpad/before_v413) with the current ones, per stem and panel."""
import glob
import json
import os
import sys

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../figures/paper/selected_v4"))
BEFORE = sys.argv[1]


def key(r):
    return (r["panel"], str(r["series"]), str(r["x"]), str(r.get("seed")))


def load(p, skip=("summary", "summary_a", "summary_d", "extra", "events")):
    d = json.load(open(p))
    return {key(r): r["value"] for r in d["rows"] if r["panel"] not in skip and r.get("kind") != "mean"}


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < 1e-9
    return a == b


for p in sorted(glob.glob(BEFORE + "/*.rows.json")):
    stem = os.path.basename(p)[:-len(".rows.json")]
    new = os.path.join(OUT, stem + ".rows.json")
    if not os.path.exists(new):
        print(stem, "NOT PRESENT NOW")
        continue
    a, b = load(p), load(new)
    common = [k for k in a if k in b]
    diff = [k for k in common if not same(a[k], b[k])]
    gone = [k for k in a if k not in b]
    added = [k for k in b if k not in a]
    panels = sorted({k[0] for k in diff + gone + added})
    print(f"{stem}: before {len(a)} rows, now {len(b)}, matching keys {len(common)}, changed values {len(diff)}, rows no longer present {len(gone)}, new rows {len(added)}, panels with differences {panels}")
