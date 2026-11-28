#!/usr/bin/env python3
"""Build figures/paper/selected/SELECTED.pdf: the selected paper figures, teaser first, one per page.

OFFLINE, CPU only. Reads figures/paper/selected/F*.pgf and .caption.txt, writes the LaTeX to
figures/paper/selected/preview/ and copies the PDF to figures/paper/selected/SELECTED.pdf.
Needs pdflatex and bibtex on PATH (export PATH=$HOME/texlive/2026/bin/aarch64-linux:$PATH).
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paperstyle as P  # noqa: E402

SEL = P.OUTDIR / "selected"
ORDER = ["F01_intro_teaser", "F1_headline", "F8_memory", "F9_fleet_load", "F10_robot_deadline",
         "F12_network", "F05_ablation_ladder", "F17_real_deployment"]
PREAMBLE = r"""\documentclass[sigconf]{acmart}
\usepackage{pgf}
\usepackage[T1]{fontenc}
\usepackage{libertine}
\settopmatter{printacmref=false}
\pagestyle{plain}
\begin{document}
\title{Selected paper figures (placeholder data)}
\author{fm-switching}
\maketitle
\noindent One figure per page, true size. Each caption starts with its status tag (DEV, OLD, or none for planned).
\clearpage
"""


def pgf_width(path):
    m = re.search(r"pgfqpoint\{([\d.]+)in\}", path.read_text(errors="ignore"))
    return float(m.group(1)) if m else P.SINGLE_IN


def main():
    preview = SEL / "preview"
    preview.mkdir(parents=True, exist_ok=True)
    parts = [PREAMBLE]
    for stem in ORDER:
        pgf, cap = SEL / f"{stem}.pgf", SEL / f"{stem}.caption.txt"
        if not pgf.exists():
            raise SystemExit(f"missing {pgf}")
        env = "figure*" if pgf_width(pgf) > 5 else "figure"
        body = cap.read_text().strip().replace("\n", " ")
        parts.append("\\begin{%s}[t]\n\\centering\n{\\fontfamily{LinuxBiolinumT}\\selectfont\n"
                     "\\input{../%s.pgf}}\n\\caption{%s}\n\\label{fig:%s}\n\\end{%s}\n\\clearpage\n"
                     % (env, stem, body, stem, env))
    parts.append("\\bibliographystyle{ACM-Reference-Format}\n\\bibliography{refs_stub}\n\\end{document}\n")
    (preview / "refs_stub.bib").write_text(P.STUB_BIB)
    (preview / "SELECTED.tex").write_text("".join(parts))
    for cmd in (["pdflatex", "-interaction=nonstopmode", "SELECTED.tex"], ["bibtex", "SELECTED"],
                ["pdflatex", "-interaction=nonstopmode", "SELECTED.tex"],
                ["pdflatex", "-interaction=nonstopmode", "SELECTED.tex"]):
        subprocess.run(cmd, cwd=preview, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    pdf = preview / "SELECTED.pdf"
    if not pdf.exists():
        raise SystemExit(f"did not compile: see {preview / 'SELECTED.log'}")
    (SEL / "SELECTED.pdf").write_bytes(pdf.read_bytes())
    print("pages-ready:", len(ORDER), "->", SEL / "SELECTED.pdf")


if __name__ == "__main__":
    main()
