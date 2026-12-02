"""Writes figures/paper/selected_v4/test/main.tex (figures placed as in the paper with lorem ipsum body text), compiles it, measures each
figure with its caption at its true size and copies main.pdf to GALLERY.pdf. usage: python3 -I make_test.py"""
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v4lib as V
from v4lib import F

OUT = F.OUT
TEST = os.path.join(OUT, "test")
os.makedirs(TEST, exist_ok=True)
# stem, label, section text, env
ITEMS = [("Fig01_teaser", "1", "§1", "figure"), ("Fig02_accuracy_ttft", "2", "§2.2", "figure"), ("Fig05_row_e2e_scale_deadline", "5", "§5.2 to §5.4", "figure*"),
         ("Fig08_row_outage_efficiency_ablation", "8", "§5.5 and §5.3", "figure*"), ("Fig11_live", "11", "§5.7", "figure"),
         ("AppB_characterization", "B.1", "Appendix B", "figure*"), ("AppB3_ap_time", "B.2", "Appendix B", "figure"), ("AppC_all_baselines", "C.1", "Appendix C", "figure"), ("AppC1_half_memory", "C.2", "Appendix C", "figure"), ("AppC2_policy_timeline", "C.3", "Appendix C", "figure*")]
KEYS = "qin2025mooncake patidar2025ecollm chen2024frugalgpt aggarwal2024automix shen2026simplestream zhang2026streamscout mok1983llf liu1973edf liu2025lmcache pan2025kvflow gao2024cachedattention".split()
MAIN_TEXT = ["Fig01_teaser", "Fig02_accuracy_ttft", "Fig05_row_e2e_scale_deadline", "Fig08_row_outage_efficiency_ablation", "Fig11_live"]


def esc(t):
    t = t.replace("\\", "\\textbackslash{}")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"), ("$", r"\$")):
        t = t.replace(a, b)
    return t.replace("§", r"\S{}")


def cap_of(stem, sec):
    return "(%s) %s" % (esc(sec), esc(open(os.path.join(OUT, stem + ".caption.txt")).read().strip()))


meas = []
body = []
lip = 1
for stem, lab, sec, env in ITEMS:
    app = lab[0] in "BC"
    if app and not any(r"\appendix" in b for b in body):
        body.append(r"\clearpage\appendix\section{Appendix}")
    if app:
        body.append(r"\renewcommand\thefigure{%s.\arabic{figure}}\setcounter{figure}{%d}" % (lab[0], int(lab.split(".")[1]) - 1))
    else:
        body.append(r"\renewcommand\thefigure{\arabic{figure}}\setcounter{figure}{%d}" % (int(lab) - 1))
    if not (app and env == "figure*"):
        body.append((r"\lipsum[%d]" % lip) if app else (r"\lipsum[%d-%d]" % (lip, lip + 1)))
    lip += 2
    body.append(r"\begin{%s}[!t]\centering\input{../%s.pgf}\caption{%s}\end{%s}" % (env, stem, cap_of(stem, sec), env))
    if app:
        body.append(r"\clearpage")
    width = r"\textwidth" if env == "figure*" else r"\columnwidth"
    meas.append(r"\measfig{%s}{%s}{%s}" % (stem, cap_of(stem, sec), width))
body.append(r"\lipsum[%d]" % lip)
tex = r"""\documentclass[sigconf,10pt]{acmart}
\usepackage{pgf}
\providecommand\mathdefault[1]{#1}
\usepackage{lipsum}
\usepackage{capt-of}
\graphicspath{{../}}
\settopmatter{printacmref=false}
\setcopyright{none}
\renewcommand\footnotetextcopyrightpermission[1]{}
\pagestyle{plain}
\newsavebox{\measbox}
\newcommand{\measfig}[3]{\sbox{\measbox}{\begin{minipage}{#3}\centering\input{../#1.pgf}\par\captionof{figure}{#2}\end{minipage}}\typeout{MEAS #1 \the\dimexpr\ht\measbox+\dp\measbox\relax}\addtocounter{figure}{-1}}
\begin{document}
\title{Figure layout test}
\author{Test}
\affiliation{\institution{Test}\country{USA}}
\maketitle
\section{Introduction}
""" + "\n".join(meas) + "\n" + "\n".join(body) + r"""
\nocite{%s}
\bibliographystyle{ACM-Reference-Format}
\bibliography{refs}
\end{document}
""" % ",".join(KEYS)
open(os.path.join(TEST, "main.tex"), "w").write(tex)
open(os.path.join(TEST, "refs.bib"), "w").write("\n".join("@misc{%s,title={%s},author={Author, A.},year={2025}}" % (k, k) for k in KEYS) + "\n")
log = []
for cmd in (["pdflatex", "-interaction=nonstopmode", "main.tex"], ["bibtex", "main"], ["pdflatex", "-interaction=nonstopmode", "main.tex"], ["pdflatex", "-interaction=nonstopmode", "main.tex"]):
    r = subprocess.run(cmd, cwd=TEST, capture_output=True, text=True)
    log.append((cmd[0], r.returncode))
txt = open(os.path.join(TEST, "main.log"), errors="replace").read()
errs = re.findall(r"^! .*$", txt, flags=re.M)
over = re.findall(r"^Overfull .*$", txt, flags=re.M)
und = re.findall(r"Citation .* undefined", txt)
heights = {m[0]: float(m[1]) / 72.27 for m in re.findall(r"MEAS (\S+) ([0-9.]+)pt", txt)}
json.dump(heights, open(os.path.join(TEST, "heights_in.json"), "w"), indent=1)
print("return codes", log, "errors", errs[:4], "overfull", over[:4], "undefined", und[:2])
print({k: round(v, 3) for k, v in heights.items()})
if os.path.exists(os.path.join(TEST, "main.pdf")):
    shutil.copy(os.path.join(TEST, "main.pdf"), os.path.join(OUT, "GALLERY.pdf"))
open(os.path.join(TEST, "compile_report.txt"), "w").write(f"errors: {errs}\noverfull boxes: {over}\nundefined citations: {und}\nreturn codes: {log}\n")
