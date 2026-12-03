"""Shared setup for the selected_v2 figures: output folder, wording rules, outside legends, PGF writer.
Imports the final/ modules read-only. TeX for the .pgf is looked up in TEX_BIN (user-space TinyTeX)."""
import os
import re
import sys

REPO = os.environ.get("FIGS_REPO", "/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/figs/repo")
os.environ.setdefault("FIGS_OUT", os.path.join(REPO, "figures/paper/selected_v2"))
TEX_BIN = os.environ.get("TEX_BIN", "/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/figs/tex/.TinyTeX/bin/x86_64-linux")
if os.path.isdir(TEX_BIN):
    os.environ["PATH"] = TEX_BIN + os.pathsep + os.environ["PATH"]
sys.path.insert(0, os.path.join(REPO, "experiments/analysis/figures/final"))

import matplotlib  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import common as K  # noqa: E402,F401
import dlog  # noqa: E402,F401
import fdata  # noqa: E402,F401
import ffig as F  # noqa: E402

F.NAME = dict(F.NAME)
F.NAME["covex"] = "COVEX (ours)"
F.FORBIDDEN = re.compile(F.FORBIDDEN.pattern.replace("NO DATA)", "NO DATA|answers?)"), re.I)
NAME, COLOR = F.NAME, F.COLOR
OURS = "COVEX (ours)"
ARMS4 = ["covex", "mooncake-v3", "confidence-cascade", "llf"]


def bold_ours(texts):
    for t in texts:
        if t.get_text() == OURS:
            t.set_fontweight("bold")


def out_legend(fg, handles, labels, x, y=0.5, fs=None, anchor="center left", title=None):
    lg = fg.legend(handles, labels, loc=anchor, bbox_to_anchor=(x, y), fontsize=fs or F.FS_T - 0.5, frameon=False,
                   labelspacing=0.35, handlelength=1.6, borderaxespad=0.0, title=title)
    bold_ours(lg.get_texts())
    return lg


def arm_handles(order, marker="o", kind="line"):
    hs = []
    for a in order:
        if kind == "line":
            hs.append(Line2D([0], [0], color=COLOR[a], lw=1.3, marker=marker, ms=3))
        else:
            hs.append(Patch(color=COLOR[a]))
    return hs, [NAME[a] for a in order]


def tick_bold(ax, which="y"):
    bold_ours(ax.get_yticklabels() if which == "y" else ax.get_xticklabels())


def order_by(values, desc=True):
    """arm keys ordered by value (a dict arm -> number)."""
    return sorted(values, key=lambda a: -values[a] if desc else values[a])


def pgf_save(fg, stem):
    """Write fg to OUT/stem.pgf with the pdflatex backend, then make right-aligned labels independent of citation width."""
    with matplotlib.rc_context({"pgf.texsystem": "pdflatex", "pgf.rcfonts": False,
                                "pgf.preamble": r"\usepackage[T1]{fontenc}\usepackage{libertine}\providecommand{\cite}[1]{[#1]}"}):
        path = os.path.join(F.OUT, stem + ".pgf")
        fg.savefig(path, backend="pgf")
    src = open(path).read()
    src, n = re.subn(r"\\pgftext\[x=([-\d.]+in),y=([-\d.]+in),right,\]\{(.*)\}%",
                     lambda m: "\\pgftext[x=%s,y=%s,left,]{\\makebox[0pt][r]{%s}}%%" % (m.group(1), m.group(2), m.group(3)), src)
    open(path, "w").write(src)
    plt.close(fg)
    return n


import json as _jj
_LC = os.path.join(F.OUT, "_legend_check.json")
LEGEND_RESULTS = _jj.load(open(_LC)) if os.path.exists(_LC) else {}
_orig_save = F.save


def _checked_save(fig, stem, caption, rows, seeds, **kw):
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    fb = fig.bbox
    res = {"legend_overlaps": [], "outside_figure": [], "bold_ours_ok": True, "ours_texts": 0}
    legs = list(fig.legends) + [a.get_legend() for a in fig.axes if a.get_legend()]
    for i, lg in enumerate(legs):
        lb = lg.get_window_extent(rend)
        if lb.x0 < fb.x0 - 1 or lb.x1 > fb.x1 + 1 or lb.y0 < fb.y0 - 1 or lb.y1 > fb.y1 + 1:
            res["outside_figure"].append(i)
        for j, ax in enumerate(fig.axes):
            if lb.overlaps(ax.get_window_extent(rend)):
                res["legend_overlaps"].append(f"legend {i} with axes {j}")
        for k, other in enumerate(legs):
            if k > i and lb.overlaps(other.get_window_extent(rend)):
                res["legend_overlaps"].append(f"legend {i} with legend {k}")
    from matplotlib.text import Text
    for t in fig.findobj(Text):
        if t.get_text() == OURS and t.get_visible():
            res["ours_texts"] += 1
            if t.get_fontweight() not in ("bold", 700, "semibold", 600):
                res["bold_ours_ok"] = False
    LEGEND_RESULTS[stem] = res
    import json as _j
    _j.dump(LEGEND_RESULTS, open(os.path.join(F.OUT, "_legend_check.json"), "w"), indent=1)
    return _orig_save(fig, stem, caption, rows, seeds, **kw)


F.save = _checked_save
