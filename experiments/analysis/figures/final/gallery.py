"""GALLERY.pdf: Part A in paper order, then B, then C, each figure with its caption. usage: python3 -I gallery.py"""
import os
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image

import ffig as F

A = ["Fig1_teaser", "S6_2_e2e", "S6_3_fleet", "S6_4_deadline", "S6_5_outage", "S6_6_ablation", "S6_7_live", "A1_half_memory"]
B = ["E1_headline_by_workload", "E2_ablation_ladder", "E3_mechanism_over_time", "E4_capacity_knee", "E5_memory_sweep", "E6_deadline_sweep",
     "E7_per_device_attainment", "E8_decision_latency", "F1_headline", "F2_ontime_vs_correct", "F3_latency_cdf", "F4_per_device", "F5_ablation_ladder",
     "F6_timeline", "F7_planner_decisions", "F8_memory", "F9_fleet_load", "F10_robot_deadline", "F11_composition", "F12_network", "F13_gpu_efficiency",
     "F14_decision_latency", "F15_ap_vs_time_to_event", "F16_history_and_warm", "F17_real_deployment", "P1_teaser", "P2_motivation", "P4_normal_operation", "F_collapse_timeline",
     "M1_lhreq_accuracy_by_tier_rep", "M2_ttft_vs_history_cold_warm", "M3_accuracy_vs_latency", "M4_imposed_delay_by_rebuild_shape", "M7_shep_detection_and_cost", "M8_ss2_accuracy_gap_by_dataset"]
C = ["N1_day_in_the_life", "N2_fleet_heatmap", "N3_decision_flow", "N4_prediction_accuracy", "N5_wasted_accelerator", "N7_tradeoff"]
pages = []
if True:
    for part, stems in (("Part A", A), ("Part B", B), ("Part C", C)):
        for i, s in enumerate(stems):
            im = Image.open(f"{F.OUT}/{s}.png").convert("RGB")
            im.thumbnail((1400, 1400))
            fg = plt.figure(figsize=(8.5, 11), dpi=110)
            fg.text(0.06, 0.96, f"{part}, {s}", fontsize=11, fontweight="bold", va="top")
            ax = fg.add_axes([0.06, 0.40, 0.88, 0.52])
            ax.imshow(im)
            ax.axis("off")
            cap = open(f"{F.OUT}/{s}.caption.txt").read().strip()
            fg.text(0.06, 0.37, "\n".join(textwrap.wrap(cap, 95)), fontsize=9, va="top")
            fg.canvas.draw()
            pages.append(Image.fromarray(__import__("numpy").asarray(fg.canvas.buffer_rgba())[:, :, :3].copy()))
            plt.close(fg)
pages[0].save(f"{F.OUT}/GALLERY.pdf", save_all=True, append_images=pages[1:], resolution=110, quality=80)
print(os.path.getsize(f"{F.OUT}/GALLERY.pdf") / 1e6, "MB")
