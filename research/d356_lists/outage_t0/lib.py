import sys, os, json, gzip, statistics as st
T = os.path.dirname(os.path.abspath(__file__)) + "/tree"
sys.path.insert(0, T + "/experiments/orchestration/live2/fleet")
import trace as TR, data_sources as DS, links as LK
DS.ROBOT_DEADLINE_S = 3.0
KW = dict(n_devices=20, ratio="3:11:2", run_s=1200.0, mode="A", robot_question_set="lh_req",
          ss_question_set="ss2", dashcam_format="epg", dashcam_min_frames=3, robot_upload="per-frame",
          robot_reask_mean_s=30.0)

def gen(seed, t0, d, k=14):
    return TR.generate_trace(seed=seed, outage_robots_k=k, outage_duration_s=float(d), outage_seed_offset=0,
                             outage_placement="evidence", outage_t0_s=float(t0),
                             outage_t0_derivation="ruleA_e2_window_rule_a", outage_link_marks=True, **KW)

def base(seed):
    return TR.generate_trace(seed=seed, **KW)

def summarise(b):
    om = b["meta"]["outage"]
    vic = set(om["robots"]); t0 = om["t_start"]; R = om["t_end"]
    dpr = om.get("deferred_per_robot") or om.get("per_robot")
    return om, vic, t0, R
