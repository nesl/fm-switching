"""Measures the empty margin (inches) between the ink and the box of each .pgf, by compiling the figure alone on a page of exactly its size."""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image
import numpy as np

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../figures/paper/selected_v4"))
STEMS = ["Fig01_teaser", "Fig02_accuracy_ttft", "Fig05_row_e2e_scale_deadline", "Fig08_row_outage_efficiency_ablation", "Fig11_live", "AppB_characterization", "AppB3_ap_time", "AppC_all_baselines", "AppC1_half_memory", "AppC2_policy_timeline"]
PRE = r"\usepackage[T1]{fontenc}\usepackage{libertine}\usepackage[libertine]{newtxmath}\renewcommand{\cite}[1]{[00]}\providecommand\mathdefault[1]{#1}"


def gaps(stem, size=None, path=None):
    w, h = size if size else json.load(open(f"{OUT}/{stem}.rows.json"))["size_in"]
    path = path or f"{OUT}/{stem}.pgf"
    d = tempfile.mkdtemp()
    open(f"{d}/m.tex", "w").write("\\documentclass{article}\n\\usepackage{pgf}\n" + PRE + "\n\\usepackage[paperwidth=%.4fin,paperheight=%.4fin,margin=0pt]{geometry}\n\\pagestyle{empty}\\setlength{\\parindent}{0pt}\\begin{document}\\input{%s}\\end{document}\n" % (w, h, path))
    subprocess.run(["pdflatex", "-interaction=batchmode", "-output-directory", d, f"{d}/m.tex"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=d)
    subprocess.run(["pdftoppm", "-r", "200", "-png", f"{d}/m.pdf", f"{d}/m"], check=True)
    f = [x for x in os.listdir(d) if x.endswith(".png")][0]
    a = np.array(Image.open(f"{d}/{f}").convert("L"))
    ys, xs = np.where(a < 250)
    H, W = a.shape
    return dict(size=(w, h), left=xs.min() / 200, right=(W - 1 - xs.max()) / 200, top=ys.min() / 200, bottom=(H - 1 - ys.max()) / 200)


def panels(update):
    lay = json.load(open(f"{OUT}/panels/_layout.json"))
    pf = f"{OUT}/_panel_pads.json"
    pads = json.load(open(pf)) if os.path.exists(pf) else {}
    for stem, d in lay.items():
        for name, box in d.items():
            if name == "row_size":
                continue
            r = gaps(name, size=(box[2], box[3]), path=f"{OUT}/panels/{name}.pgf")
            print(name, (round(box[2], 3), round(box[3], 3)), {k: round(float(v), 3) for k, v in r.items() if k != "size"})
            if update:
                old = pads.get(name, [0.03] * 4)
                pads[name] = [round(float(x), 4) for x in (old[0] - (r["left"] - 0.03), old[1] - (r["right"] - 0.03), old[2] - (r["bottom"] - 0.03), old[3])]
    if update:
        json.dump(pads, open(pf, "w"), indent=1)


if __name__ == "__main__":
    if "--panels" in sys.argv:
        panels("--update" in sys.argv)
        sys.exit()
    res = {s: gaps(s) for s in STEMS}
    for s, g in res.items():
        print(s, {k: (round(v, 3) if not isinstance(v, tuple) else v) for k, v in g.items()})
    json.dump({s: {k: (list(v) if isinstance(v, tuple) else float(v)) for k, v in r.items()} for s, r in res.items()}, open(f"{OUT}/_gaps.json", "w"), indent=1)
    if "--update" in sys.argv:
        pf = f"{OUT}/_pads.json"
        pads = json.load(open(pf)) if os.path.exists(pf) else {}
        for s, r in res.items():
            old = pads.get(s, [0.03] * 4)
            keep = old[0]
            new = [old[0] - (r["left"] - 0.03), old[1] - (r["right"] - 0.03), old[2] - (r["bottom"] - 0.03), old[3] - (r["top"] - 0.03)]
            pads[s] = [round(float(x), 4) for x in new]
            if s == "Fig01_teaser":
                pads[s][0] = keep
        json.dump(pads, open(pf, "w"), indent=1)
