"""Build figures/paper/selected_v4. usage: python3 -I build_v4.py [--only stem,...]"""
import argparse
import json
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figs_v4 as G
import figs_v3a as A3
import figs_v3b as B3

ap = argparse.ArgumentParser()
ap.add_argument("--seeds", default="4")
ap.add_argument("--only", default="")
a = ap.parse_args()
sd = [int(x) for x in a.seeds.split(",")]
only = set(x for x in a.only.split(",") if x)
def old_rc(fn):
    with G.matplotlib.rc_context(G.RC_OLD):
        return fn()


JOBS = [("Fig01_teaser", lambda: G.fig01(sd)), ("Fig02_accuracy_ttft", lambda: G.fig02()), ("Fig05_row_e2e_scale_deadline", lambda: G.row1(sd)),
        ("Fig08_row_outage_efficiency_ablation", lambda: G.row2(ablation=True, outage_bars=True)), ("Fig11_live", lambda: G.fig11()), ("AppB_characterization", lambda: G.appb()),
        ("AppB3_ap_time", lambda: old_rc(B3.appb3)), ("AppC_all_baselines", lambda: G.appc_all()), ("AppC1_half_memory", lambda: G.appc1()), ("AppC2_policy_timeline", lambda: G.appc2()), ("Fig06_d_memory", lambda: G.fig06_d_job()), ("AppB_d", lambda: G.appb_d_job())]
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
json.dump({k: list(v) for k, v in G.HEIGHT_LOG.items()}, open(os.path.join(G.F.OUT, "_heights.json"), "w"))
print("failed:", fails, G.HEIGHT_LOG)
