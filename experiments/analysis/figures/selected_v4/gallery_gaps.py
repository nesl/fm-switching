"""Measures, in the compiled GALLERY.pdf, the empty space (inches) between the lowest ink of each figure and the top of its caption."""
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

PDF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../figures/paper/selected_v4/GALLERY.pdf"))
R = 200


def run():
    d = tempfile.mkdtemp()
    subprocess.run(["pdftoppm", "-r", str(R), "-png", PDF, f"{d}/p"], check=True)
    bbox = subprocess.run(["pdftotext", "-bbox", PDF, "-"], capture_output=True, text=True).stdout
    pages = re.split(r"<page ", bbox)[1:]
    out = []
    for pi, pg in enumerate(pages, 1):
        pw = float(re.search(r'width="([\d.]+)"', pg).group(1))
        words = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', pg)
        f = sorted(x for x in os.listdir(d) if x.startswith("p-"))[pi - 1]
        a = np.array(Image.open(f"{d}/{f}").convert("L"))
        for i, w in enumerate(words[:-1]):
            if w[4] in ("Figure",) and re.match(r"^[A-Z0-9.]+:$", words[i + 1][4]):
                x0, y0 = float(w[0]), float(w[1])
                ytop = int(y0 / 72 * R) - 1
                xl, xr = max(0, int(x0 / 72 * R) - 5), a.shape[1]
                col = a[:ytop, int(x0 / 72 * R) : int((x0 + 3.2 * 72) / 72 * R)]
                rows = np.where((col < 250).any(axis=1))[0]
                gap = (ytop - rows.max()) / R if len(rows) else None
                out.append((pi, w[4] + " " + words[i + 1][4], round(gap, 3)))
    return out


if __name__ == "__main__":
    for r in run():
        print(r)
