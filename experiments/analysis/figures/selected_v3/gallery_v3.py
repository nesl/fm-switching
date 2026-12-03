"""selected_v3 GALLERY.pdf in paper order with placeholder pages for Figures 4 and 10. usage: python3 -I gallery_v3.py"""
import os
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import v3lib as V
from v3lib import F

ORDER = [("Fig01_teaser", "Figure 1 (§1 Introduction)"), ("Fig02a_accuracy_by_type", "Figure 2a (§2.2 Background)"), ("Fig02b_ttft_by_residency", "Figure 2b (§2.2 Background)"),
         ("Fig03_rebuild_trace", "Figure 3 (§2.3 Background)"), (None, "Figure 4 (system overview)"), ("Fig05_e2e", "Figure 5 (§5.2 End-to-End Performance)"),
         ("Fig06_fleet", "Figure 6 (§5.3 Scaling the Fleet)"), ("Fig07_deadline", "Figure 7 (§5.4 Deadlines)"), ("Fig08_outage", "Figure 8 (§5.5 Network Outage)"),
         ("Fig09_useful_work", "Figure 9 (§5.3 Useful Work)"), (None, "Figure 10 (ablation)"), ("Fig11_live", "Figure 11 (live deployment, panels b and c)"),
         ("AppB1_history", "Appendix B.1"), ("AppB2_accuracy_latency", "Appendix B.2"), ("AppB3_ap_time", "Appendix B.3"), ("AppB4_rebuild_shape", "Appendix B.4"),
         ("AppC1_half_memory", "Appendix C.1"), ("AppC2_policy_timeline", "Appendix C.2"), ("AppC3_redundant_requests", "Appendix C.3")]
pages = []
for stem, head in ORDER:
    fg = plt.figure(figsize=(8.5, 11), dpi=110)
    fg.text(0.06, 0.96, head, fontsize=11, fontweight="bold", va="top")
    if stem is None:
        fg.text(0.5, 0.6, "not in this build", fontsize=14, ha="center")
    else:
        im = Image.open(f"{F.OUT}/{stem}.png").convert("RGB")
        im.thumbnail((1400, 1400))
        ax = fg.add_axes([0.06, 0.40, 0.88, 0.52])
        ax.imshow(im)
        ax.axis("off")
        fg.text(0.06, 0.37, "\n".join(textwrap.wrap(open(f"{F.OUT}/{stem}.caption.txt").read().strip(), 95)), fontsize=9, va="top")
        fg.text(0.06, 0.03, stem, fontsize=8, color="#555")
    fg.canvas.draw()
    pages.append(Image.fromarray(np.asarray(fg.canvas.buffer_rgba())[:, :, :3].copy()))
    plt.close(fg)
pages[0].save(f"{F.OUT}/GALLERY.pdf", save_all=True, append_images=pages[1:], resolution=110, quality=80)
print(os.path.getsize(f"{F.OUT}/GALLERY.pdf") / 1e6, "MB", len(pages), "pages")
