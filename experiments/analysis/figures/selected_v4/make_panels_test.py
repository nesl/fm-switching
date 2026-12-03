"""Rebuilds the Fig05 and Fig08 rows from the standalone panel pgfs and compares them with the single-pgf rows."""
import json
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../figures/paper/selected_v4"))
PRE = r"\usepackage[T1]{fontenc}\usepackage{libertine}\usepackage[libertine]{newtxmath}\renewcommand{\cite}[1]{[00]}\providecommand\mathdefault[1]{#1}"
ROWS = ["Fig05_row_e2e_scale_deadline", "Fig08_row_outage_efficiency_ablation", "AppC2_policy_timeline"]
lay = json.load(open(f"{OUT}/panels/_layout.json"))


def composed(stem, base):
    W, H = lay[stem]["row_size"]
    parts = []
    for name, box in lay[stem].items():
        if name == "row_size":
            continue
        x, y, w, h = box
        parts.append(r"\put(%.4f,%.4f){\makebox(0,0)[bl]{\input{%s/panels/%s.pgf}}}" % (x, y, base, name))
    return W, H, "\\setlength{\\unitlength}{1in}\\begin{picture}(%.4f,%.4f)\n%s\n\\end{picture}" % (W, H, "\n".join(parts))


def raster(body, W, H):
    d = tempfile.mkdtemp()
    open(f"{d}/m.tex", "w").write("\\documentclass{article}\n\\usepackage{pgf}\n" + PRE + "\n\\usepackage[paperwidth=%.4fin,paperheight=%.4fin,margin=0pt]{geometry}\n\\pagestyle{empty}\\setlength{\\parindent}{0pt}\\begin{document}%s\\end{document}\n" % (W, H, body))
    subprocess.run(["pdflatex", "-interaction=batchmode", "-output-directory", d, f"{d}/m.tex"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=d)
    subprocess.run(["pdftoppm", "-r", "300", "-png", f"{d}/m.pdf", f"{d}/m"], check=True)
    f = [x for x in os.listdir(d) if x.endswith(".png")][0]
    return np.array(Image.open(f"{d}/{f}").convert("L")).astype(int)


doc = [r"\documentclass{article}", r"\usepackage{pgf}", PRE, r"\usepackage[margin=0.5in]{geometry}", r"\pagestyle{empty}\setlength{\parindent}{0pt}", r"\begin{document}"]
rep = {}
for stem in ROWS:
    W, H, body = composed(stem, OUT)
    a = raster(body, W, H)
    b = raster(r"\input{%s/%s.pgf}" % (OUT, stem), W, H)
    d = np.abs(a - b)
    ia = np.where((a < 250).any(axis=0))[0], np.where((a < 250).any(axis=1))[0]
    ib = np.where((b < 250).any(axis=0))[0], np.where((b < 250).any(axis=1))[0]
    rep[stem] = dict(size=(W, H), ink_w_diff_in=abs((ia[0].max() - ia[0].min()) - (ib[0].max() - ib[0].min())) / 300, ink_h_diff_in=abs((ia[1].max() - ia[1].min()) - (ib[1].max() - ib[1].min())) / 300,
                     ink_x0_shift_in=abs(int(ia[0].min()) - int(ib[0].min())) / 300, ink_y0_shift_in=abs(int(ia[1].min()) - int(ib[1].min())) / 300,
                     pixels_differing_pct=float((d > 40).mean() * 100), max_pixel_diff=int(d.max()))
    c = composed(stem, "..")[2]
    doc += [r"\noindent", c.replace("%s/panels" % "..", "../panels"), r"\par\medskip", r"\noindent\input{../%s.pgf}\par\bigskip" % stem]
doc.append(r"\end{document}")
open(f"{OUT}/test/panels_test.tex", "w").write("\n".join(doc) + "\n")
json.dump(rep, open(f"{OUT}/test/panels_test_report.json", "w"), indent=1)
print(json.dumps(rep, indent=1))
