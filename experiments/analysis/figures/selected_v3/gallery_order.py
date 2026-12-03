import os
import re

EXPECT = ["Fig01", "Fig02", "Fig03", "Fig04", "Fig05", "Fig06", "Fig07", "Fig08", "Fig09", "Fig10", "Fig11", "AppB1", "AppB2", "AppB3", "AppB4", "AppC1", "AppC2", "AppC3"]


def report():
    here = os.path.dirname(os.path.abspath(__file__))
    src = open(os.path.join(here, "make_test.py")).read()
    items = re.findall(r'\(\[?(?:"([A-Za-z0-9_]+)"|None)', src.split("ITEMS = [", 1)[1].split("]\nKEYS", 1)[0])
    nums = re.findall(r'\], (\d+|"[A-C]\.\d"), "', src.split("ITEMS = [", 1)[1].split("]\nKEYS", 1)[0]) + re.findall(r'None\], (\d+)', src)
    order = re.findall(r'(?:\["(Fig\d+|App[A-C]\d)[A-Za-z0-9_]*"|\(None, (\d+))', src.split("ITEMS = [", 1)[1].split("\nKEYS", 1)[0])
    got = []
    for a, b in order:
        got.append(a if a else f"Fig{int(b):02d}")
    seen = []
    for x in got:
        if x not in seen:
            seen.append(x)
    ok = seen == EXPECT
    return f"Order of figures in test/main.tex (and so GALLERY.pdf): {seen}\n\nExpected: {EXPECT}\n\nCheck: {'PASS' if ok else 'FAIL'}"
