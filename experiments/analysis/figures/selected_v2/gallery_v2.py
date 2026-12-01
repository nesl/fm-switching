"""selected_v2 GALLERY.pdf, paper order. usage: python3 -I gallery_v2.py"""
import os
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import v2lib as V
from v2lib import F

ORDER = ["Fig1_teaser", "S6_2_e2e", "S6_3_fleet", "S6_4_deadline", "S6_5_outage", "N5_wasted_accelerator", "S6_7_live", "A1_half_memory", "A2_policy_timeline",
         "BG1_accuracy_by_type", "BG2_ttft_by_residency", "BG3_blocking_and_eviction", "M4_imposed_delay_by_rebuild_shape", "M3_accuracy_vs_latency", "F15_ap_vs_time_to_event"]
pages = []
for s in ORDER:
    im = Image.open(f"{F.OUT}/{s}.png").convert("RGB")
    im.thumbnail((1400, 1400))
    fg = plt.figure(figsize=(8.5, 11), dpi=110)
    fg.text(0.06, 0.96, s, fontsize=11, fontweight="bold", va="top")
    ax = fg.add_axes([0.06, 0.40, 0.88, 0.52])
    ax.imshow(im)
    ax.axis("off")
    fg.text(0.06, 0.37, "\n".join(textwrap.wrap(open(f"{F.OUT}/{s}.caption.txt").read().strip(), 95)), fontsize=9, va="top")
    fg.canvas.draw()
    pages.append(Image.fromarray(np.asarray(fg.canvas.buffer_rgba())[:, :, :3].copy()))
    plt.close(fg)
pages[0].save(f"{F.OUT}/GALLERY.pdf", save_all=True, append_images=pages[1:], resolution=110, quality=80)
print(os.path.getsize(f"{F.OUT}/GALLERY.pdf") / 1e6, "MB")
