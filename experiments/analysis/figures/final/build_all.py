"""Build the final paper figures. usage: python3 -I build_all.py [--seeds 4] [--only stem,stem]
--seeds 4,5,7 gives seed means with min-to-max bands for the aggregate figures; the single-run figures (timelines, heatmap,
flow, per-device, prediction, belief) use the first seed given."""
import argparse
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figs_a as A
import figs_b as B
import figs_c as C
import figs_m as M

ap = argparse.ArgumentParser()
ap.add_argument("--seeds", default="4")
ap.add_argument("--only", default="")
a = ap.parse_args()
sd = [int(x) for x in a.seeds.split(",")]
only = set(x for x in a.only.split(",") if x)
JOBS = [
    ("Fig1_teaser", lambda: A.fig1_teaser(sd)), ("S6_2_e2e", lambda: A.s62_e2e(sd)), ("S6_3_fleet", lambda: A.s63_fleet(sd)),
    ("S6_4_deadline", lambda: A.s64_deadline(sd)), ("S6_5_outage", lambda: A.s65_outage(sd)[0]), ("S6_6_ablation", lambda: A.s66_ablation(sd)),
    ("S6_7_live", lambda: A.s67_live()), ("A1_half_memory", lambda: A.a1_half_memory(sd)),
    ("E1_headline_by_workload", lambda: B.e1_headline(sd)), ("E2_ablation_ladder", lambda: B.e2_ladder(sd)),
    ("E3_mechanism_over_time", lambda: B.e3_timeline(sd)), ("E4_capacity_knee", lambda: B.e4_capacity(sd)),
    ("E5_memory_sweep", lambda: A.a1_half_memory(sd, stem="E5_memory_sweep")), ("E6_deadline_sweep", lambda: A.s64_deadline(sd, stem="E6_deadline_sweep")),
    ("E7_per_device_attainment", lambda: B.e7_per_device(sd)), ("E8_decision_latency", lambda: B.e8_decision(sd)),
    ("F1_headline", lambda: B.e1_headline(sd, stem="F1_headline")), ("F2_ontime_vs_correct", lambda: B.f2_ontime_correct(sd)),
    ("F3_latency_cdf", lambda: B.f3_cdf(sd)), ("F4_per_device", lambda: B.e7_per_device(sd, stem="F4_per_device")),
    ("F5_ablation_ladder", lambda: B.e2_ladder(sd, stem="F5_ablation_ladder")), ("F6_timeline", lambda: B.e3_timeline(sd, stem="F6_timeline")),
    ("F7_planner_decisions", lambda: B.f7_planner(sd)), ("F8_memory", lambda: A.a1_half_memory(sd, stem="F8_memory")),
    ("F9_fleet_load", lambda: B.f9_fleet_load(sd)), ("F10_robot_deadline", lambda: A.s64_deadline(sd, stem="F10_robot_deadline")),
    ("F11_composition", lambda: B.f11_composition(sd)), ("F12_network", lambda: A.s65_outage(sd, stem="F12_network")[0]),
    ("F13_gpu_efficiency", lambda: B.f13_gpu(sd)), ("F14_decision_latency", lambda: B.e8_decision(sd, stem="F14_decision_latency", fleet=True)),
    ("F15_ap_vs_time_to_event", lambda: B.f15_early1()), ("F17_real_deployment", lambda: A.s67_live(stem="F17_real_deployment")),
    ("P1_teaser", lambda: A.fig1_teaser(sd, stem="P1_teaser")), ("P4_normal_operation", lambda: B.p4_normal(sd)),
    ("M1_lhreq_accuracy_by_tier_rep", lambda: M.m1()), ("M2_ttft_vs_history_cold_warm", lambda: M.m2()), ("M3_accuracy_vs_latency", lambda: M.m3()),
    ("M4_imposed_delay_by_rebuild_shape", lambda: M.m4()), ("M7_shep_detection_and_cost", lambda: M.m7()), ("M8_ss2_accuracy_gap_by_dataset", lambda: M.m8()),
    ("F16_history_and_warm", lambda: M.f16()), ("P2_motivation", lambda: M.p2()),
    ("F_collapse_timeline", lambda: A.s62_e2e(sd, stem="F_collapse_timeline", panel_a_only=True)),
    ("N1_day_in_the_life", lambda: C.n1_day(sd)), ("N2_fleet_heatmap", lambda: C.n2_heatmap(sd)), ("N3_decision_flow", lambda: C.n3_flow(sd)),
    ("N4_prediction_accuracy", lambda: C.n4_prediction(sd)), ("N5_wasted_accelerator", lambda: C.n5_wasted(sd)),
    ("N6_belief_accuracy", lambda: C.n6_belief(sd)), ("N7_tradeoff", lambda: C.n7_tradeoff(sd)),
]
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
