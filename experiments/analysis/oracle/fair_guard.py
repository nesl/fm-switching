"""FAIR table selector and held-out guard (D345). Reads fair_const (frozen; not edited here).

  --fair-table v1|v2   (default v1, or env FAIR_TABLE); v1 is the committed dev table, v2 the D345 format-B table.
  --allow-v1-heldout   only way a held-out cell (seed 1-3 or 8 in the cell name, or a held-out marker in
                       run_meta.json / cell.json) may be scored with v1.
Every scorer prints tag(): '[TABLE=vN] sha256 ...'. A v2 run over a dev cell warns; v2 outputs get a
'_fairv2' filename suffix (out_name) so a committed v1 result file is never overwritten.
"""
import hashlib, json, os, re, sys
_D = os.path.dirname(os.path.abspath(__file__))
if _D not in sys.path:
    sys.path.insert(0, _D)
import fair_const as FC  # noqa: E402

_HELD_SEED = re.compile(r"(?:^|[_/-])s(?:1|2|3|8)(?:_|$|/)")
_HELD_WORD = re.compile(r"held[-_]?out", re.I)


def _flag_val(argv, name):
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return None


def selected(argv=None, arg=None):
    argv = sys.argv[1:] if argv is None else argv
    return FC.table_choice(arg or _flag_val(argv, "--fair-table"))


def allow_v1_heldout(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    return "--allow-v1-heldout" in argv


def strip_argv():
    """Remove the two flags from sys.argv (for scripts with their own argv handling)."""
    out, skip = [sys.argv[0]], False
    for a in sys.argv[1:]:
        if skip:
            skip = False
            continue
        if a == "--fair-table":
            skip = True
            continue
        if a.startswith("--fair-table=") or a == "--allow-v1-heldout":
            continue
        out.append(a)
    sys.argv[:] = out


def add_args(ap):
    ap.add_argument("--fair-table", choices=("v1", "v2"), default=None,
                    help="FAIR constants table (default v1, or env FAIR_TABLE)")
    ap.add_argument("--allow-v1-heldout", action="store_true",
                    help="permit v1 on a held-out cell (never for held-out headline scoring)")


def table_path(t):
    return FC.PATH_V2 if t == "v2" else FC.PATH


def table_sha(t):
    return hashlib.sha256(open(table_path(t), "rb").read()).hexdigest()


def verify(path, t=None):
    """sha256 of an explicit table path (oracle_bootstrap reads under its own REPO) against the frozen value."""
    t = selected(arg=t)
    want = FC.SHA256_V2 if t == "v2" else FC.SHA256
    got = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if got != want:
        raise SystemExit("FAIR TABLE %s MISMATCH: %s sha256 %s (want %s). ABORT." % (t, path, got, want))
    return got


def consts(t=None):
    return FC.load_sel(t)


def tag(t=None):
    t = selected(arg=t)
    return "[TABLE=%s] sha256 %s" % (t, table_sha(t))


def out_name(name, t=None):
    t = selected(arg=t)
    return name if t == "v1" else re.sub(r"(\.[A-Za-z0-9]+)$", r"_fairv2\1", name)


def is_heldout(cell):
    s = str(cell)
    if _HELD_SEED.search(os.path.basename(s.rstrip("/"))) or _HELD_WORD.search(s):
        return True
    for f in ("run_meta.json", "cell.json"):
        p = os.path.join(s, f)
        if os.path.isfile(p):
            try:
                m = json.load(open(p))
            except Exception:
                continue
            for k in ("held_out", "heldout", "held-out"):
                if m.get(k):
                    return True
    return False


def seed_names(seeds):
    return ["_s%d_" % s for s in seeds]


def guard(cells, t=None, allow=None, argv=None, out=None):
    """Print the table tag; refuse v1 on a held-out cell; warn on v2 over a dev cell. Returns the table id."""
    out = out or sys.stdout
    t = selected(argv, t)
    allow = allow_v1_heldout(argv) if allow is None else allow
    cells = [str(c) for c in cells]
    held = [c for c in cells if is_heldout(c)]
    print(tag(t), file=out)
    if t == "v1" and held:
        if not allow:
            raise SystemExit("REFUSED: held-out cell(s) %s scored with --fair-table v1; pass --fair-table v2 "
                             "(or --allow-v1-heldout to override)" % held[:3])
        print("WARNING: v1 table on held-out cell(s) %s (--allow-v1-heldout)" % held[:3], file=out)
    if t == "v2" and cells and len(held) < len(cells):
        dev = [c for c in cells if c not in held]
        print("WARNING: v2 table on dev cell(s) %s (v2 is the held-out table)" % dev[:3], file=out)
    return t


def banner(t, robot_rows, ss_rows, label=""):
    """tag line + the committed fair_const banner for table t (v1 banner text unchanged)."""
    return tag(t) + "\n" + FC.banner_sel(robot_rows, ss_rows, label, arg=t)
