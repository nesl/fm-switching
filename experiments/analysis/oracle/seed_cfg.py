"""Seed set, repo, results-root and out-dir arguments shared by the oracle / FAIR scorers.

  --seeds 4,5,6,7      seed set to score (default = the script's historical dev set). Dev seeds are 4-7,
                       held-out seeds are 1, 2, 3, 8. Refused: empty set, a seed outside 1-8, duplicates, a mix
                       of dev and held-out seeds (unless --allow-mixed), a declared seed with fewer than
                       --min-cells-per-seed (default 1, never below 1) scorable cells, or a declared seed
                       missing a required arm.
  --repo PATH          code and data root (default env FM_REPO or /home/nesl/fm-switching)
  --results-root PATH  dir holding frozen_test/{runs,traces} and oracle/ (default REPO/results/orchestration/live2)
  --out-dir PATH       where outputs go (default RESULTS_ROOT/oracle, the historical location)
  --allow-mixed        permit dev and held-out seeds in one invocation
  --conditions 1x,kv0.5r  memory conditions to score (default: the script's historical set; kv0.5r is retired
                       by D270, so a held-out run should pass --conditions 1x)
  --min-cells-per-seed N

Held-out seeds also need --fair-table v2 (fair_guard.guard). An output written for a non-default seed set
carries a '_seeds<..>' name suffix, so a committed dev file is never overwritten by a held-out run.
"""
import argparse, glob, os, sys
from pathlib import Path

DEV = (4, 5, 6, 7)
HELD = (1, 2, 3, 8)
ALLOWED = tuple(sorted(DEV + HELD))
_DEFAULT_REPO = "/home/nesl/fm-switching"
_OWN = ("--seeds", "--repo", "--results-root", "--out-dir", "--min-cells-per-seed", "--conditions")
_OWN_BOOL = ("--allow-mixed",)

_cache = {}


def add_args(ap):
    ap.add_argument("--seeds", default=None, help="comma list, e.g. 4,5,6,7 (default: the script's dev set)")
    ap.add_argument("--repo", default=None)
    ap.add_argument("--results-root", default=None)
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--allow-mixed", action="store_true")
    ap.add_argument("--conditions", default=None, help="comma list from {1x,kv0.5r}")
    ap.add_argument("--min-cells-per-seed", type=int, default=1)


def strip_argv():
    out, skip = [sys.argv[0]], False
    for a in sys.argv[1:]:
        if skip:
            skip = False
            continue
        if a in _OWN:
            skip = True
            continue
        if any(a.startswith(o + "=") for o in _OWN) or a in _OWN_BOOL:
            continue
        out.append(a)
    sys.argv[:] = out


def parse_seeds(text):
    """'4,5,6,7' -> [4,5,6,7]. Anything that is not a plain integer list is refused."""
    if text is None:
        return None
    parts = [p.strip() for p in str(text).split(",")]
    if not str(text).strip() or any(p == "" for p in parts):
        raise SystemExit("REFUSED: empty or malformed --seeds %r" % (text,))
    out = []
    for p in parts:
        try:
            out.append(int(p))
        except ValueError:
            raise SystemExit("REFUSED: --seeds entry %r is not an integer" % p)
    return out


def validate_seeds(seeds, allow_mixed=False):
    seeds = list(seeds)
    if not seeds:
        raise SystemExit("REFUSED: empty seed set")
    bad = [s for s in seeds if s not in ALLOWED]
    if bad:
        raise SystemExit("REFUSED: seed(s) %s outside the allowed set %s" % (bad, list(ALLOWED)))
    dup = sorted({s for s in seeds if seeds.count(s) > 1})
    if dup:
        raise SystemExit("REFUSED: duplicate seed(s) %s" % dup)
    dev = [s for s in seeds if s in DEV]
    held = [s for s in seeds if s in HELD]
    if dev and held and not allow_mixed:
        raise SystemExit("REFUSED: dev seeds %s mixed with held-out seeds %s in one invocation "
                         "(pass --allow-mixed to override)" % (dev, held))
    return seeds


class Cfg:
    def __init__(self, ns, default_seeds):
        self.default_seeds = list(default_seeds)
        self.repo = Path(ns.repo or os.environ.get("FM_REPO") or _DEFAULT_REPO)
        self.results_root = Path(ns.results_root) if ns.results_root else self.repo / "results/orchestration/live2"
        self.runs = self.results_root / "frozen_test/runs"
        self.oracle_dir = self.results_root / "oracle"
        self.out_dir = Path(ns.out_dir) if ns.out_dir else self.oracle_dir
        self.allow_mixed = bool(ns.allow_mixed)
        self.min_cells = max(1, int(ns.min_cells_per_seed))
        given = parse_seeds(ns.seeds)
        self.seeds_given = given is not None
        self.seeds = validate_seeds(self.default_seeds if given is None else given, self.allow_mixed)
        self._conditions = ns.conditions
        self.is_default_seeds = sorted(self.seeds) == sorted(self.default_seeds)

    def conditions(self, default=("1x", "kv0.5r")):
        """[(tag, mem)] for the requested memory conditions."""
        known = {"1x": "", "kv0.5r": "_kv0.5r"}
        want = list(default) if self._conditions is None else [c.strip() for c in self._conditions.split(",")]
        if not want or any(c not in known for c in want) or len(set(want)) != len(want):
            raise SystemExit("REFUSED: --conditions %r must be a non-empty duplicate-free list from %s"
                             % (self._conditions, list(known)))
        return [(known[c], c) for c in want]

    @property
    def is_default_run(self):
        return self.is_default_seeds and self._conditions is None

    def out_name(self, name):
        """Output file name: unchanged for the script's default seed set, '_seeds<..>' suffix otherwise."""
        if self.is_default_run:
            return name
        stem, dot, ext = name.rpartition(".")
        sfx = "_seeds" + "-".join(str(s) for s in sorted(self.seeds))
        if self._conditions is not None:
            sfx += "_" + "-".join(c.replace(".", "") for c in self._conditions.split(","))
        return stem + sfx + dot + ext

    def out_path(self, name):
        self.out_dir.mkdir(parents=True, exist_ok=True)
        return self.out_dir / self.out_name(name)

    def in_path(self, name, prefer_out=False):
        """Committed or previous-stage input: out_dir copy (a prior stage run here) else results_root/oracle."""
        cands = [self.out_dir / name, self.oracle_dir / name] if prefer_out else [self.oracle_dir / name]
        for c in cands:
            if c.exists():
                return c
        raise SystemExit("REFUSED: required input %s not found in %s" % (name, [str(c) for c in cands]))

    def seed_subset(self, allowed, label):
        """Seeds of this run that a condition covers (e.g. the h0.5 cell exists for seed 4 only)."""
        sub = [s for s in self.seeds if s in allowed]
        if not sub:
            print("NOTE: no declared seed has a %s cell (cells exist for seeds %s); condition skipped"
                  % (label, list(allowed)))
        return sub

    def count_cells(self, tags=("",), required_arms=(), out=None, seeds=None):
        """Per seed, tag and arm: scorable cell dirs (cell.json present). Prints the table. Refuses when a
        declared seed has fewer than min_cells cells under any tag, or lacks a required arm."""
        out = out or sys.stdout
        seeds = self.seeds if seeds is None else seeds
        bad = []
        print("cell census: runs=%s seeds=%s min_cells_per_seed=%d" % (self.runs, seeds, self.min_cells),
              file=out)
        for tag in tags:
            for s in seeds:
                pat = str(self.runs / ("*_n16_s%d_1200s_h27_3t%s_L3_epg_rq30" % (s, tag)))
                sufs = ("", "_rerun") + (("_preD249",) if "h0.5" in tag else ())
                dirs = [d for d in sorted(g for sf in sufs for g in glob.glob(pat + sf))
                        if os.path.exists(os.path.join(d, "cell.json"))]
                arms = {}
                for d in dirs:
                    a = os.path.basename(d).split("_n16_")[0]
                    arms[a] = arms.get(a, 0) + 1
                miss = [a for a in required_arms if a not in arms]
                print("  seed %d tag %-14s cells %4d arms %3d required-missing %s" % (
                    s, repr(tag), len(dirs), len(arms), miss or "none"), file=out)
                for a in sorted(required_arms):
                    print("      %-26s %d" % (a, arms.get(a, 0)), file=out)
                if len(dirs) < self.min_cells:
                    bad.append("seed %d tag %r: %d cells < min %d" % (s, tag, len(dirs), self.min_cells))
                if miss:
                    bad.append("seed %d tag %r: required arm(s) %s absent" % (s, tag, miss))
        if bad:
            raise SystemExit("REFUSED: declared seed(s) lack cells (a seed with no cells is an error, never a "
                             "zero): " + "; ".join(bad))
        return True

    def wire(self, *mods):
        """Point episodic_lib / dashcam_episodic at this repo and results root."""
        for m in mods:
            nm = m.__name__
            if nm == "episodic_lib":
                m.REPO = str(self.repo)
                m.RUNS = str(self.runs)
            elif nm == "dashcam_episodic":
                m.TRACE = str(self.results_root / "frozen_test/traces") + "/" + m.TRACE.split("frozen_test/traces/", 1)[1]


def get(default_seeds=DEV, argv=None):
    """Parse once per process from sys.argv (unknown flags ignored). default_seeds is per caller."""
    if "ns" not in _cache:
        ap = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
        add_args(ap)
        _cache["ns"], _ = ap.parse_known_args(sys.argv[1:] if argv is None else argv)
    return Cfg(_cache["ns"], default_seeds)


def reset():
    _cache.clear()
