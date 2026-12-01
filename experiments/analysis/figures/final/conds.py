"""Condition table: which cell is which (arm x condition), built from the committed cell lists in cells/."""
import fdata

ARMS4 = ["covex", "mooncake-v3", "confidence-cascade", "llf"]
LABEL = {"covex": "COVEX", "mooncake-v3": "Mooncake", "confidence-cascade": "Confidence cascade", "llf": "LLF"}


def arm_key(name):
    a = name.split("_n")[0]
    return "covex" if a == "covex-v6-fair-final-cand-tl" else a


def _by_arm(fn, seed, keep=None):
    out = {}
    for lab, name, role in fdata.read_cells(fn):
        if keep and not keep(name):
            continue
        out[arm_key(name)] = fdata.for_seed(name, seed)
    return out


def conditions(seed=4):
    C = {}
    b1 = _by_arm("b1_seed4_full.cells.txt", seed)
    C["n16"] = {a: b1[a] for a in ARMS4}
    for n in (20, 24, 32):
        C[f"n{n}"] = _by_arm(f"b3_n{n}.cells.txt", seed)
    C["n32_main"] = _by_arm("n32main_s4.cells.txt", seed)
    C["half"] = _by_arm("b4_s4.cells.txt", seed)
    C["outage"] = _by_arm("b5_s4.cells.txt", seed)
    for tag, fn in (("comp_mixed", "b6_c3"), ("comp_recall", "b6_c010"), ("comp_alert", "b6_c100"),
                    ("comp_assist", "b6_c001")):
        C[tag] = _by_arm(fn + ".cells.txt", seed)
    for L, L_s in ((1.5, "L1.5"), (2.5, "L2.5"), (4, "L4"), (5, "L5")):
        C[f"L{L}"] = _by_arm("b7_s4.cells.txt", seed, keep=lambda n, s=L_s: f"_{s}_epg" in n)
    C["L3"] = C["n16"]
    for tag, fn in (("abl16", "abl16"), ("abl20", "abl20"), ("ablhalf", "abl_kv")):
        C[tag] = _by_arm(fn + ".cells.txt", seed)
    # ablation rung names collide on arm_key only for rung3 vs covex; rebuild by label
    for tag, fn in (("abl16", "abl16"), ("abl20", "abl20"), ("ablhalf", "abl_kv")):
        C[tag] = {lab: fdata.for_seed(name, seed) for lab, name, role in fdata.read_cells(fn + ".cells.txt")}
    C["loo"] = {lab: fdata.for_seed(name, seed) for lab, name, role in fdata.read_cells("loo_s4.cells.txt")}
    return C
