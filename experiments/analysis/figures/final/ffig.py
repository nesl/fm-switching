"""Final paper figure style, palette, saving, provenance rows and wording checks (ACM sigconf, D356 seed data).

Font: Libertinus Serif (the open successor of Linux Libertine, the acmart text face), loaded from FIGS_FONT_DIR and embedded as Type 42.
"""
import json
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import rcParams  # noqa: E402

import fdata  # noqa: E402

OUT = os.environ.get("FIGS_OUT", os.path.join(fdata.REPO, "figures/paper/final"))
SINGLE, DOUBLE = 3.33, 7.0
FS_T, FS_A = 8.0, 9.0
INK = "#1A1A1A"
GRID = "#E3E3E3"

FONT_DIR = os.environ.get("FIGS_FONT_DIR", "/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/figs/fonts/x/Libertinus-7.051/static/OTF")
_FILES = ["LibertinusSerif-Regular.otf", "LibertinusSerif-Italic.otf", "LibertinusSerif-Bold.otf", "LibertinusSerif-BoldItalic.otf",
          "LibertinusSerif-Semibold.otf"]
for _f in _FILES:
    _p = os.path.join(FONT_DIR, _f)
    if not os.path.exists(_p):
        raise RuntimeError(f"Libertinus Serif font file missing: {_p}. Set FIGS_FONT_DIR to the Libertinus static/OTF directory.")
    fm.fontManager.addfont(_p)
FONT = "Libertinus Serif"

# one colour per arm, same everywhere (COVEX and Mooncake fixed by the paper, the rest colour-blind safe)
COLOR = {
    "covex": "#2a6fdb", "mooncake-v3": "#e07b1f", "confidence-cascade": "#009E73", "llf": "#CC79A7",
    "device-only": "#7A4E9C",
    "edf": "#56B4E9", "b7-edf-feasibility": "#0072B2", "always-cloud-fcfs": "#8C8C8C", "mooncake": "#F0A860",
    "mooncake-v2-dedup": "#C06A12", "simplestream": "#B8A400", "streamscout-prompted-uni25": "#8C564B",
    "kvflow-prefetch-livefix-v3": "#4D8F8F", "attentionstore-prefetch-livefix": "#6B6B9C", "lmcache-v3": "#A6A66B",
    "eco-llm-slo": "#D55E00",
}
NAME = {
    "covex": "COVEX", "mooncake-v3": "Mooncake", "confidence-cascade": "Confidence cascade", "llf": "LLF",
    "device-only": "Device only", "edf": "EDF", "b7-edf-feasibility": "EDF with feasibility",
    "always-cloud-fcfs": "Always-cloud FCFS", "mooncake": "Mooncake (v1)", "mooncake-v2-dedup": "Mooncake (v2)",
    "simplestream": "SimpleStream", "streamscout-prompted-uni25": "StreamScout",
    "kvflow-prefetch-livefix-v3": "KVFlow", "attentionstore-prefetch-livefix": "AttentionStore",
    "lmcache-v3": "LMCache", "eco-llm-slo": "ECO-LLM",
}
FAMILY = {  # Fig1 grouping
    "Datacenter serving": ["edf", "b7-edf-feasibility", "llf", "always-cloud-fcfs"],
    "KV cache": ["mooncake", "mooncake-v2-dedup", "mooncake-v3", "kvflow-prefetch-livefix-v3",
                 "attentionstore-prefetch-livefix", "lmcache-v3"],
    "Device-cloud and streaming": ["confidence-cascade", "simplestream", "streamscout-prompted-uni25", "eco-llm-slo"],
}
FORBIDDEN = re.compile(r"\b(robots?|dashcams?|SS|single[- ]shot|assistive|DEV|OLD|PLACEHOLDER|NO DATA)\b", re.I)
SENT_BAD = re.compile(r"[:;—–]")

rcParams.update({
    "font.family": "serif", "font.serif": [FONT], "font.size": FS_T, "axes.titlesize": FS_A, "axes.labelsize": FS_A,
    "xtick.labelsize": FS_T, "ytick.labelsize": FS_T, "legend.fontsize": FS_T, "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.edgecolor": INK, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.linewidth": 0.6, "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2.5,
    "ytick.major.size": 2.5, "legend.frameon": False, "legend.handlelength": 1.4, "legend.handletextpad": 0.4,
    "legend.borderaxespad": 0.2, "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 1.2,
    "figure.dpi": 100, "savefig.dpi": 300, "mathtext.fontset": "custom", "mathtext.rm": FONT,
    "axes.unicode_minus": False,
})


def style(ax, ygrid=False, xgrid=False):
    ax.set_axisbelow(True)
    if ygrid:
        ax.yaxis.grid(True, color=GRID, lw=0.4)
    if xgrid:
        ax.xaxis.grid(True, color=GRID, lw=0.4)


def stat(vals):
    """mean, min, max over seeds (one value gives a zero-width band)."""
    vals = [v for v in vals if v is not None]
    return (sum(vals) / len(vals), min(vals), max(vals)) if vals else (None, None, None)


class Rows:
    def __init__(self, stem, seeds, sources=None):
        self.stem, self.seeds, self.rows, self.sources = stem, list(seeds), [], set(sources or [])

    def add(self, panel, series, x, value, cell=None, source="cell.json score via figdata.cell_core (canon D209)",
            seed=None, **kw):
        if cell:
            self.sources.add(cell)
        self.rows.append(dict(panel=panel, series=series, x=x, value=value, cell=cell, source=source, seed=seed, **kw))


def panel_label(ax, s, dx=-0.0, dy=1.02):
    ax.text(dx, dy, s, transform=ax.transAxes, fontsize=FS_A, fontweight="bold", va="bottom", ha="left")


def all_text(fig):
    from matplotlib.text import Text
    return [t.get_text() for t in fig.findobj(Text) if t.get_text().strip()]


def save(fig, stem, caption, rows, seeds, width_note=None, notes=None, check=True, dpi=300):
    os.makedirs(OUT, exist_ok=True)
    texts = all_text(fig)
    bad = [t for t in texts if FORBIDDEN.search(t)]
    if bad and check:
        raise RuntimeError(f"forbidden wording in {stem}: {bad}")
    for sentence in re.split(r"(?<=\.)\s+", caption):
        if SENT_BAD.search(sentence):
            raise RuntimeError(f"caption of {stem} has a colon, semicolon or dash: {sentence}")
    if FORBIDDEN.search(caption):
        raise RuntimeError(f"forbidden wording in caption of {stem}")
    for src in rows.sources:
        fdata.guard(src)
    base = os.path.join(OUT, stem)
    fig.savefig(base + ".pdf", transparent=False)
    fig.savefig(base + ".png", dpi=dpi)
    open(base + ".caption.txt", "w").write(caption.strip() + "\n")
    w, h = fig.get_size_inches()
    meta = dict(figure=stem, origin_main_sha=fdata.sha(), seeds=list(seeds), size_in=[round(w, 3), round(h, 3)],
                font=FONT, notes=notes or [], texts=texts,
                rows=rows.rows, source_cells=sorted(rows.sources))
    json.dump(meta, open(base + ".rows.json", "w"), indent=1, default=str)
    plt.close(fig)
    return base


def fig(width, height):
    return plt.figure(figsize=(width, height))


def band(ax, x, vals_by_seed, color, label=None, marker="o", ms=3.0, ls="-", lw=1.2, hollow=False):
    """Line of the seed mean with a min-to-max band when more than one seed is given. vals_by_seed: list per x of lists."""
    import numpy as np
    m = np.array([stat(v)[0] for v in vals_by_seed], float)
    lo = np.array([stat(v)[1] for v in vals_by_seed], float)
    hi = np.array([stat(v)[2] for v in vals_by_seed], float)
    ax.plot(x, m, color=color, marker=marker, ms=ms, lw=lw, ls=ls, label=label,
            mfc="white" if hollow else color, mec=color)
    if (hi - lo).max() > 0:
        ax.fill_between(x, lo, hi, color=color, alpha=0.18, lw=0)
    return m
