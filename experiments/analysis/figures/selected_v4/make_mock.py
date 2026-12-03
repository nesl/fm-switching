"""Writes figures/paper/selected_v4/test/mock.tex (acmart sigconf 10pt, the panels placed as in the paper, row legends in TikZ), compiles it and renders the figure pages."""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v4lib as V
from v4lib import F

OUT = F.OUT
TEST = os.path.join(OUT, "test")
P = "../panels/"
KEYS = "qin2025mooncake patidar2025ecollm chen2024frugalgpt aggarwal2024automix shen2026simplestream zhang2026streamscout mok1983llf liu1973edf liu2025lmcache pan2025kvflow gao2024cachedattention".split()
COL = r"""\definecolor{covex}{rgb}{0.164706,0.435294,0.858824}
\definecolor{moon}{rgb}{0.878431,0.482353,0.121569}
\definecolor{cascade}{rgb}{0.000000,0.619608,0.450980}
\definecolor{llfc}{rgb}{0.800000,0.474510,0.654902}
\definecolor{devc}{rgb}{0.478431,0.305882,0.611765}
\definecolor{cloudc}{rgb}{0.301961,0.301961,0.301961}
\definecolor{fullgrey}{rgb}{0.431373,0.431373,0.431373}"""


def mp(width, name):
    return r"\begin{minipage}[t]{%s\textwidth}\vspace{0pt}\centering\input{%s%s.pgf}\end{minipage}" % (width, P, name)


def tz(draw):
    return r"\tikz[x=1in,y=1in,baseline=-0.6ex]{%s}" % draw


def line(color, style="solid", dot=True):
    d = r"\fill[%s] (0.11,0) circle (1.3pt);" % color if dot else ""
    return r"\draw[%s,%s,line width=1pt] (0,0)--(0.22,0);%s" % (color, style, d)


def box(color):
    return r"\fill[%s] (0,-0.04) rectangle (0.16,0.06);" % color


def hbox(color):
    return r"\draw[%s,line width=0.4pt,pattern=north east lines,pattern color=%s] (0,-0.04) rectangle (0.16,0.06);" % (color, color)


def legend(entries):
    """entries: (drawing, text) pairs set on one centred line of normal-size text."""
    items = [r"\mbox{%s\,%s}" % (tz(d), t) for d, t in entries]
    return r"{\centering\normalsize " + r"\hspace{0.9em}".join(items) + r"\par}\vspace{-4pt}"


L5 = legend([(line("covex"), r"\textbf{COVEX (ours)}"), (line("moon"), "Mooncake"), (line("cascade"), "Confidence cascade"), (line("llfc"), "LLF"),
             (line("black!70", "dashed", False), "1 s alert deadline"), (line("black!70", "dotted", False), "3 s recall deadline")])
L6 = legend([(box("covex"), r"\textbf{COVEX (ours)}"), (box("moon"), "Mooncake"), (box("cascade"), "Confidence cascade"), (box("llfc"), "LLF")])
L7 = legend([(line("covex"), r"\textbf{COVEX (ours)}"), (line("moon"), "Mooncake"), (box("fullgrey"), "Full memory"), (hbox("fullgrey"), "Half memory"),
             (line("black!70", "solid", False), "Live"), (line("black!70", "dashed", False), "Emulated")])
LB = legend([(box("devc"), "Device"), (box("cloudc"), "Cloud"), (r"\draw[black!70,line width=0.6pt] (0,-0.035)--(0.055,0.06)--(0.11,-0.035)--cycle;", "Full history"),
             (r"\draw[black!70,line width=0.6pt] (0.05,0) circle (2pt);", "Recent window"), (r"\fill[black!70] (0.05,0) circle (2pt);", "Warm (filled)")])

NFIG2 = int(os.environ.get("NFIG2", "9"))
body = []
filler = r"\lipsum[1-%d]"
body.append(r"\section{Introduction}\lipsum[1-2]")
body.append(r"\begin{figure}[t]\centering\input{../Fig01_teaser.pgf}\caption{Fig 1 teaser (placeholder caption).}\end{figure}")
body.append(r"\lipsum[3-%d]" % NFIG2)
body.append(r"\begin{figure}[t]\centering" + mp(0.5, "Fig02_a").replace(r"{0.5\textwidth}", r"{0.505\columnwidth}") + r"\hfill" + mp(0.5, "Fig02_b").replace(r"{0.5\textwidth}", r"{0.475\columnwidth}") + r"\caption{Fig 2 (a) and (b) as separate panels.}\end{figure}")
body.append(r"\lipsum[6-9]")
body.append(r"\clearpage")
body.append(r"\begin{figure*}[t]" + L5 + mp(0.245, "Fig05_a") + r"\hfill" + mp(0.245, "Fig05_b") + r"\hfill" + mp(0.245, "Fig05_c") + r"\hfill" + mp(0.245, "Fig05_d") + r"\caption{Fig 5 row.}\end{figure*}")
body.append(r"\begin{figure*}[t]" + L6 + mp(0.245, "Fig08_a") + r"\hfill" + mp(0.245, "Fig08_b") + r"\hfill" + mp(0.245, "Fig08_c") + r"\hfill" + mp(0.245, "Fig06_d_memory") + r"\caption{Fig 6 row.}\end{figure*}")
tb = r"\begin{minipage}[t]{0.49\textwidth}\vspace{0pt}\centering\fbox{\parbox[c][1.3in][c]{0.9\linewidth}{\centering testbed image (not in the repo)}}\end{minipage}"
body.append(r"\begin{figure*}[t]" + L7 + mp(0.25, "Fig08_d") + r"\hfill" + mp(0.23, "Fig11_b") + r"\hfill" + tb + r"\caption{Fig 7 row.}\end{figure*}")
body.append(r"\lipsum[10-12]")
body.append(r"\clearpage")
import json as _j
_lay = _j.load(open(os.path.join(OUT, "panels", "_layout.json")))["AppB_characterization"]
_wd = {n: _lay[n][2] for n in ("AppB_a", "AppB_b", "AppB_c")}
_wd["AppB_d"] = _j.load(open(os.path.join(OUT, "panels", "AppB_d.rows.json")))["size_in"][0]
_fr = {n: round(w / 7.0 + 0.003, 3) for n, w in _wd.items()}
body.append(r"\begin{figure*}[t]" + LB + mp(_fr["AppB_a"], "AppB_a") + r"\hfill" + mp(_fr["AppB_b"], "AppB_b") + r"\hfill" + mp(_fr["AppB_c"], "AppB_c") + r"\hfill" + mp(_fr["AppB_d"], "AppB_d") + r"\caption{Appendix B row.}\end{figure*}")
body.append(r"\begin{figure*}[b]\centering\input{../AppC2_policy_timeline.pgf}\caption{Appendix C timeline.}\end{figure*}")
body.append(r"\lipsum[13]")
tex = r"""\documentclass[sigconf,10pt]{acmart}
\usepackage{pgf}
\usepackage{tikz}
\usetikzlibrary{patterns}
\providecommand\mathdefault[1]{#1}
\usepackage{lipsum}
\graphicspath{{../}}
\settopmatter{printacmref=false}
\setcopyright{none}
\renewcommand\footnotetextcopyrightpermission[1]{}
\pagestyle{plain}
""" + COL + r"""
\begin{document}
\title{Figure mock}
\author{Test}
\affiliation{\institution{Test}\country{USA}}
\maketitle
""" + "\n".join(body) + r"""
\nocite{%s}
\bibliographystyle{ACM-Reference-Format}
\bibliography{refs}
\end{document}
""" % ",".join(KEYS)
open(os.path.join(TEST, "mock.tex"), "w").write(tex)
log = []
for cmd in (["pdflatex", "-interaction=nonstopmode", "mock.tex"], ["bibtex", "mock"], ["pdflatex", "-interaction=nonstopmode", "mock.tex"], ["pdflatex", "-interaction=nonstopmode", "mock.tex"]):
    p = subprocess.run(cmd, cwd=TEST, capture_output=True, text=True)
    log.append((cmd[0], p.returncode))
txt = open(os.path.join(TEST, "mock.log")).read()
over = re.findall(r"(Overfull \\[hv]box \([^)]*\)[^\n]*)", txt)
errs = [l for l in txt.splitlines() if l.startswith("!")]
print("codes", log)
print("errors", errs[:6])
print("overfull", len(over))
for o in over:
    print("  ", o[:150])
