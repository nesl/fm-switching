"""Writes figures/paper/selected_v3/test/main.tex, compiles it (pdflatex, bibtex, pdflatex x2) and copies main.pdf to GALLERY.pdf.
usage: python3 -I make_test.py"""
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v3lib as V
from v3lib import F

OUT = F.OUT
TEST = os.path.join(OUT, "test")
os.makedirs(TEST, exist_ok=True)
# (stem or None, label number, section, env width, kind)
ITEMS = [(["Fig01_teaser"], 1, "§1", "single"), (["Fig02a_accuracy_by_type", "Fig02b_ttft_by_residency"], 2, "§2.2", "double"), (["Fig03_rebuild_trace"], 3, "§2.4", "single"),
         (None, 4, "system figure, drawn by the authors", "placeholder"), (["Fig05_e2e"], 5, "§5.2", "double"), (["Fig06_fleet"], 6, "§5.3", "double"),
         (["Fig07_deadline"], 7, "§5.4", "single"), (["Fig08_outage"], 8, "§5.5", "double"), (["Fig09_useful_work"], 9, "§5.3", "double"),
         (None, 10, "ablation, in design", "placeholder"), (["Fig11_live"], 11, "§5.7", "photo"), (["Fig11_live_7in"], 11, "§5.7, 7.0 in variant", "double"),
         (["AppB1_history"], "B.1", "Appendix B", "single"), (["AppB2_accuracy_latency"], "B.2", "Appendix B", "single"), (["AppB3_ap_time"], "B.3", "Appendix B", "single"),
         (["AppB4_rebuild_shape"], "B.4", "Appendix B", "single"), (["AppC1_half_memory"], "C.1", "Appendix C", "single"), (["AppC2_policy_timeline"], "C.2", "Appendix C", "double"),
         (["AppC3_redundant_requests"], "C.3", "Appendix C", "single")]
KEYS = "qin2025mooncake patidar2025ecollm chen2024frugalgpt aggarwal2024automix shen2026simplestream zhang2026streamscout mok1983llf liu1973edf liu2025lmcache pan2025kvflow gao2024cachedattention".split()


def esc(t):
    t = t.replace("\\", "\\textbackslash{}")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"), ("$", r"\$")):
        t = t.replace(a, b)
    return t.replace("§", r"\S{}")


body = []
for stems, num, sec, kind in ITEMS:
    app = isinstance(num, str)
    lab = f"Figure {num}" if not app else f"Figure {num}"
    if app:
        grp = num[0]
        n = int(num.split(".")[1])
        body.append(r"\renewcommand\thefigure{%s.\arabic{figure}}\setcounter{figure}{%d}" % (grp, n - 1))
    else:
        body.append(r"\renewcommand\thefigure{\arabic{figure}}\setcounter{figure}{%d}" % (num - 1))
    env = "figure" if kind == "single" else "figure*"
    if stems is None:
        body.append(r"\begin{figure*}[!t]\centering\fbox{\parbox[c][1.2in][c]{6.8in}{\centering not in this build}}\caption{(%s) Placeholder.}\end{figure*}" % esc(sec))
    else:
        cap = " ".join(open(os.path.join(OUT, s + ".caption.txt")).read().strip() for s in stems) if len(stems) == 1 else \
            "(a) " + open(os.path.join(OUT, stems[0] + ".caption.txt")).read().strip() + " (b) " + open(os.path.join(OUT, stems[1] + ".caption.txt")).read().strip()
        body.append(r"\begin{%s}[!t]\centering" % env)
        if kind == "photo":
            body.append(r"\fbox{\parbox[c][2.4in][c]{2.2in}{\centering testbed photo (a), added by the authors}}\hfill")
        for k, s in enumerate(stems):
            body.append(r"\input{../%s.pgf}" % s + (r"\hfill" if k < len(stems) - 1 else ""))
        body.append(r"\caption{(%s) %s}\end{%s}" % (esc(sec), esc(cap), env))
    body.append(r"\clearpage")
tex = r"""\documentclass[sigconf,10pt]{acmart}
\usepackage{pgf}
\providecommand\mathdefault[1]{#1}
\graphicspath{{../}}
\settopmatter{printacmref=false}
\setcopyright{none}
\renewcommand\footnotetextcopyrightpermission[1]{}
\pagestyle{plain}
\begin{document}
\title{Figure test document}
\author{Test}
\affiliation{\institution{Test}\country{USA}}
\maketitle
""" + "\n".join(body) + r"""
\nocite{%s}
\bibliographystyle{ACM-Reference-Format}
\bibliography{refs}
\end{document}
""" % ",".join(KEYS)
open(os.path.join(TEST, "main.tex"), "w").write(tex)
open(os.path.join(TEST, "refs.bib"), "w").write("\n".join("@misc{%s,title={%s},author={Author, A.},year={2025}}" % (k, k) for k in KEYS) + "\n")
env = dict(os.environ)
log = []
for cmd in (["pdflatex", "-interaction=nonstopmode", "main.tex"], ["bibtex", "main"], ["pdflatex", "-interaction=nonstopmode", "main.tex"], ["pdflatex", "-interaction=nonstopmode", "main.tex"]):
    r = subprocess.run(cmd, cwd=TEST, capture_output=True, text=True, env=env)
    log.append((cmd[0], r.returncode))
txt = open(os.path.join(TEST, "main.log"), errors="replace").read()
errs = re.findall(r"^! .*$", txt, flags=re.M)
over = re.findall(r"^Overfull .*$", txt, flags=re.M)
und = re.findall(r"Citation .* undefined", txt)
print("return codes", log)
print("errors", errs[:5], "overfull", over[:5], "undefined citations", und[:3])
if os.path.exists(os.path.join(TEST, "main.pdf")):
    shutil.copy(os.path.join(TEST, "main.pdf"), os.path.join(OUT, "GALLERY.pdf"))
    print("GALLERY.pdf", os.path.getsize(os.path.join(OUT, "GALLERY.pdf")) / 1e6, "MB")
open(os.path.join(TEST, "compile_report.txt"), "w").write(f"errors: {errs}\noverfull boxes: {over}\nundefined citations: {und}\nreturn codes: {log}\n")
