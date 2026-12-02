"""Checks the RGB values used by every panel pgf against the brand colours (exact to 6 decimals) and lists near misses."""
import glob
import os
import re

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../figures/paper/selected_v4"))
BRAND = {"COVEX": (0.164706, 0.435294, 0.858824), "Mooncake": (0.878431, 0.482353, 0.121569), "Confidence cascade": (0.0, 0.619608, 0.450980), "LLF": (0.8, 0.474510, 0.654902),
         "Device purple": (0.478431, 0.305882, 0.611765), "Cloud grey": (0.301961, 0.301961, 0.301961), "Full-memory grey": (0.431373, 0.431373, 0.431373)}
pat = re.compile(r"\\definecolor\{([^}]+)\}\{rgb\}\{([\d.]+),([\d.]+),([\d.]+)\}")
files = sorted(glob.glob(OUT + "/panels/*.pgf")) + sorted(glob.glob(OUT + "/*.pgf"))
bad = []
rep = {}
for f in files:
    s = open(f).read()
    cols = {tuple(float(x) for x in m.groups()[1:]) for m in pat.finditer(s)}
    used = []
    for c in cols:
        hit = [k for k, v in BRAND.items() if all(abs(a - b) < 5e-7 for a, b in zip(c, v))]
        if hit:
            used.append(hit[0])
            continue
        near = [k for k, v in BRAND.items() if max(abs(a - b) for a, b in zip(c, v)) < 0.03]
        if near:
            bad.append((os.path.relpath(f, OUT), c, near))
    rep[os.path.relpath(f, OUT)] = sorted(used)
for f, u in rep.items():
    print(f, u)
print("NEAR MISSES (not exact)", bad)
