"""Build figures/paper/selected_v3. usage: python3 -I build_v3.py [--seeds 4] [--only stem,...]"""
import argparse
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figs_v3a as A
import figs_v3b as B
import v3lib as V

ap = argparse.ArgumentParser()
ap.add_argument("--seeds", default="4")
ap.add_argument("--only", default="")
a = ap.parse_args()
sd = [int(x) for x in a.seeds.split(",")]
only = set(x for x in a.only.split(",") if x)


def extras(fn, name):
    def run():
        old = V.F.OUT
        V.F.OUT = os.path.join(old, "extras")
        os.makedirs(V.F.OUT, exist_ok=True)
        try:
            fn()
        finally:
            V.F.OUT = old
    return run


JOBS = [("Fig01_teaser", lambda: A.fig01(sd)), ("Fig02a_accuracy_by_type", lambda: A.fig02a()), ("Fig02b_ttft_by_residency", lambda: A.fig02b()), ("Fig03_rebuild_trace", lambda: A.fig03()),
        ("Fig05_e2e", lambda: A.fig05(sd)), ("Fig06_fleet", lambda: A.fig06(sd)), ("Fig07_deadline", lambda: A.fig07(sd)), ("Fig08_outage", lambda: A.fig08(sd)),
        ("Fig09_useful_work", lambda: A.fig09()), ("AppC3_redundant_requests", lambda: A.appc3(sd)), ("Fig11_live", lambda: A.fig11()), ("Fig11_live_7in", lambda: A.fig11(stem="Fig11_live_7in", width=7.0))]
JOBS += B.JOBS(sd)
JOBS += [("extras_Fig08_outage_cumulative_alt", extras(lambda: A.fig08(sd, stem="Fig08_outage_cumulative_alt", cumulative=True), "x")),
         ("extras_Fig02a_alt_alert_early1", extras(lambda: A.fig02a(stem="Fig02a_alt_alert_early1", alert="early1"), "x"))]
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
