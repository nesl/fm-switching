"""Negative and positive controls for seed_cfg (seed validation, cell census) and fair_guard's held-out rule.
Run: python test_seed_cfg.py  (exit 0 = all pass)."""
import io, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seed_cfg as SC  # noqa: E402
import fair_guard as FG  # noqa: E402


def refuses(fn, needle=""):
    try:
        fn()
    except SystemExit as e:
        return needle in str(e)
    return False


def mk(root, arm, seed, tag="", cj=True):
    d = os.path.join(root, "%s_n16_s%d_1200s_h27_3t%s_L3_epg_rq30" % (arm, seed, tag))
    os.makedirs(d)
    if cj:
        open(os.path.join(d, "cell.json"), "w").write("{}")


def cfg(args, default=SC.DEV, root=None):
    SC.reset()
    argv = list(args) + (["--repo", root, "--results-root", root, "--out-dir", root] if root else [])
    return SC.get(default, argv=argv)


def main():
    res = []
    ok = lambda name, cond: res.append((name, bool(cond)))
    # negatives
    ok("empty set refused", refuses(lambda: cfg(["--seeds", ""]), "empty"))
    ok("empty list refused", refuses(lambda: SC.validate_seeds([]), "empty"))
    ok("seed 9 refused", refuses(lambda: cfg(["--seeds", "9"]), "outside"))
    ok("seed 0 refused", refuses(lambda: cfg(["--seeds", "0"]), "outside"))
    ok("non-integer refused", refuses(lambda: cfg(["--seeds", "4,x"]), "not an integer"))
    ok("duplicate refused", refuses(lambda: cfg(["--seeds", "4,4"]), "duplicate"))
    ok("mixed dev+held refused", refuses(lambda: cfg(["--seeds", "4,1"]), "mixed"))
    ok("mixed allowed with flag", cfg(["--seeds", "4,1", "--allow-mixed"]).seeds == [4, 1])
    ok("bad conditions refused", refuses(lambda: cfg(["--conditions", "2x"]).conditions(), "conditions"))
    # fair_guard: held-out with v1 refused, with v2 accepted, dev with v2 warns
    ok("held-out + v1 refused", refuses(lambda: FG.guard(FG.seed_names([1, 2, 3, 8]), t="v1", allow=False,
                                                      argv=[], out=io.StringIO()), "REFUSED"))
    buf = io.StringIO()
    ok("held-out + v2 accepted", FG.guard(FG.seed_names([1, 2, 3, 8]), t="v2", allow=False, argv=[], out=buf) == "v2")
    buf = io.StringIO()
    FG.guard(FG.seed_names([4, 5, 6, 7]), t="v2", allow=False, argv=[], out=buf)
    ok("dev + v2 warns", "WARNING: v2 table on dev" in buf.getvalue())
    buf = io.StringIO()
    ok("dev + v1 accepted silently", FG.guard(FG.seed_names([4, 5, 6, 7]), t="v1", allow=False, argv=[], out=buf) == "v1"
       and "WARNING" not in buf.getvalue())
    # defaults unchanged
    c = cfg([])
    ok("default seeds 4-7", c.seeds == [4, 5, 6, 7] and c.is_default_run)
    ok("default out name unchanged", c.out_name("oracle_shares.json") == "oracle_shares.json")
    c = cfg(["--seeds", "1,2,3,8"])
    ok("held-out out name suffixed", c.out_name("oracle_shares.json") == "oracle_shares_seeds1-2-3-8.json")
    ok("h05 default [4]", cfg([], default=[4]).seeds == [4])
    ok("h05 given held-out 1 stays valid set", cfg(["--seeds", "1"], default=[4]).seeds == [1])
    # census
    with tempfile.TemporaryDirectory() as t:
        runs = os.path.join(t, "frozen_test/runs")
        os.makedirs(runs)
        for s in (4, 5):
            for a in ("covex-v6-fair-final", "simplestream", "edf"):
                mk(runs, a, s)
        mk(runs, "edf", 6, cj=False)                       # dir without cell.json is not a cell
        mk(runs, "edf", 7)                                 # seed 7 has a cell but no required arm
        req = ("covex-v6-fair-final", "simplestream")
        buf = io.StringIO()
        ok("census passes on complete seeds", cfg(["--seeds", "4,5"], root=t).count_cells(("",), req, out=buf))
        ok("census prints cells per seed and arm", "seed 4" in buf.getvalue() and "simplestream" in buf.getvalue())
        ok("seed with 0 cells refused", refuses(lambda: cfg(["--seeds", "6"], root=t).count_cells(("",), req,
                                                                                                out=io.StringIO()), "0 cells"))
        ok("seed with no dir at all refused", refuses(lambda: cfg(["--seeds", "1"], root=t).count_cells(("",), req,
                                                                                                      out=io.StringIO()), "0 cells"))
        ok("seed lacking required arm refused", refuses(lambda: cfg(["--seeds", "7"], root=t).count_cells(("",), req,
                                                                                                         out=io.StringIO()), "absent"))
        ok("min-cells-per-seed enforced", refuses(lambda: cfg(["--seeds", "4", "--min-cells-per-seed", "4"], root=t)
                                                  .count_cells(("",), (), out=io.StringIO()), "< min 4"))
        ok("min-cells-per-seed 0 still means >=1", refuses(lambda: cfg(["--seeds", "6", "--min-cells-per-seed", "0"],
                                                                      root=t).count_cells(("",), (), out=io.StringIO())))
        ok("held-out seed present passes census", (mk(runs, "covex-v6-fair-final", 1) or mk(runs, "simplestream", 1) or True)
           and cfg(["--seeds", "1"], root=t).count_cells(("",), req, out=io.StringIO()))
    bad = [n for n, v in res if not v]
    for n, v in res:
        print(("PASS " if v else "FAIL ") + n)
    print("%d/%d passed" % (len(res) - len(bad), len(res)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
