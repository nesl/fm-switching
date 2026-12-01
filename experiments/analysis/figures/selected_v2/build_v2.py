"""Build figures/paper/selected_v2. usage: python3 -I build_v2.py [--seeds 4] [--only stem,...]"""
import argparse
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figs_v2a as A

ap = argparse.ArgumentParser()
ap.add_argument("--seeds", default="4")
ap.add_argument("--only", default="")
a = ap.parse_args()
sd = [int(x) for x in a.seeds.split(",")]
only = set(x for x in a.only.split(",") if x)
JOBS = [("Fig1_teaser", lambda: A.fig1(sd)), ("S6_2_e2e", lambda: A.s62(sd)), ("S6_3_fleet", lambda: A.s63(sd)), ("S6_4_deadline", lambda: A.s64(sd)),
        ("S6_5_outage", lambda: A.s65(sd)[0]), ("N5_wasted_accelerator", lambda: A.n5(sd)), ("S6_7_live", lambda: A.s67()), ("A1_half_memory", lambda: A.a1(sd))]
try:
    import figs_v2b as B
    JOBS += B.JOBS(sd)
except ImportError:
    pass
fails = []
for name, fn in JOBS:
    if only and name not in only:
        continue
    try:
        fn()
        print("built", name)
    except Exception:
        fails.append(name)
        print("FAILED", name)
        traceback.print_exc()
print("failed:", fails)
