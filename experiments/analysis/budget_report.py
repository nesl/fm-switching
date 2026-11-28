#!/usr/bin/env python3
"""Per-cell and per-arm accelerator-budget report (read-only).

usage: budget_report.py CELL_OR_ROOT [CELL_OR_ROOT ...] [--json OUT]

A cell is any directory holding coordinator_result.json, directly or in run/. A root is walked.
Exact quantities come from coordinator_result.json (budget_gpu_s, budget_spent_gpu_s, counts.*,
and budget_log.* when the cell was run with the logging patch). Everything else is a PROXY and is
labelled as such; a quantity that is not recorded prints 'not recorded', never a guess.
"""
import gzip, json, os, statistics, sys
from collections import defaultdict

PATHS = ("monitor", "build", "recall", "touch")
KIND2PATH = {"release_monitor": "monitor", "release_piece": "build", "release_recall": "recall", "touch": "touch"}
NR = "not recorded"


def _open(d, base):
    for n in (base + ".gz", base):
        p = os.path.join(d, n)
        if os.path.exists(p):
            return gzip.open(p, "rt") if n.endswith(".gz") else open(p)
    return None


def _jsonl(d, base):
    f = _open(d, base)
    if f is None:
        return None
    with f:
        return [json.loads(l) for l in f if l.strip()]


def find_cells(args):
    out = []
    for a in args:
        for root, dirs, files in os.walk(a):
            if "coordinator_result.json" in files:
                out.append(root)
                dirs[:] = []
    return sorted(set(out))


def cell_report(d):
    res = json.load(open(os.path.join(d, "coordinator_result.json")))
    cj = os.path.join(d, "cell.json")
    if not os.path.exists(cj):
        cj = os.path.join(os.path.dirname(d), "cell.json")
    cell = json.load(open(cj)) if os.path.exists(cj) else {}
    c = res.get("counts", {})
    bl = res.get("budget_log")
    win = float(res.get("window_s") or cell.get("run_s") or 0) or None
    bud, spent = res.get("budget_gpu_s"), res.get("budget_spent_gpu_s")
    r = dict(cell=d, arm=res.get("arm"), seed=cell.get("seed"), n=res.get("n_devices"),
             window_s=win, budget=bud, spent=spent,
             spent_frac=(spent / bud if bud else None))
    r["refusals"] = {"monitor": c.get("budget_refusal_monitor", 0), "build": c.get("budget_refusal_build", 0),
                     "recall": c.get("budget_refusal_recall", 0), "touch": c.get("touch_refused_budget", 0)}
    r["refusals_total"] = sum(r["refusals"].values())
    r["budget_refusal_counter"] = c.get("budget_refusal", 0)
    dec = _jsonl(d, "decision.jsonl")
    last = {}
    if dec:
        for x in dec:
            p = KIND2PATH.get(x["kind"])
            if p:
                last[p] = max(last.get(p, 0.0), x["t"])
    r["last_charged_decision_t"] = last or NR
    if bl:
        r["spend_by_path_gpu_s"] = {p: bl["spent_by_path"].get(p, 0.0) for p in PATHS}
        r["spend_source"] = "budget_log (exact)"
        r["first_refusal_t_by_path"] = bl["first_refusal_t"]
        r["first_refusal_t"] = min(bl["first_refusal_t"].values()) if bl["first_refusal_t"] else None
        r["first_refusal_source"] = "budget_log (exact)"
    else:
        r["spend_by_path_gpu_s"] = NR
        r["spend_source"] = NR
        r["first_refusal_t_by_path"] = NR
        proxy = {}
        bk = _jsonl(d, "booking.jsonl")
        if bk:
            tok = defaultdict(float)
            for x in bk:
                tok[{"piece": "build"}.get(x["kind"], x["kind"])] += x.get("booked_uncached") or 0
            tm = c.get("touch_price_milli_sum")
            if tm is not None:
                tok["touch_gpu_s_exact"] = tm / 1000.0
            proxy = dict(tok)
        r["booked_uncached_tokens_by_path_PROXY"] = proxy or NR
        if r["refusals_total"] and last:
            r["first_refusal_t"] = None
            r["first_refusal_source"] = ("not recorded; last charged decision t (PROXY, neither a bound nor "
                                         "the first refusal) = %.2f" % max(last.values()))
            r["last_charged_t_any"] = max(last.values())
        elif not r["refusals_total"]:
            r["first_refusal_t"] = "never (0 refusals)"
            r["first_refusal_source"] = "counts"
        else:
            r["first_refusal_t"] = NR
            r["first_refusal_source"] = NR
    ft = r.get("first_refusal_t")
    tproxy = ft if isinstance(ft, (int, float)) else r.get("last_charged_t_any")
    r["frac_window_after_first_refusal"] = (
        (win - ft) / win if (win and isinstance(ft, (int, float))) else
        (0.0 if ft == "never (0 refusals)" else NR))
    r["frac_window_after_last_charge_PROXY"] = ((win - tproxy) / win if (win and tproxy is not None) else NR)
    return r


def _fmt(v):
    return "%.3f" % v if isinstance(v, float) else str(v)


def _agg(vals):
    v = [x for x in vals if isinstance(x, (int, float))]
    if not v:
        return NR
    return "med %s  min %s  max %s  (k=%d/%d)" % (_fmt(statistics.median(v)), _fmt(min(v)), _fmt(max(v)), len(v), len(vals))


def main():
    a = sys.argv[1:]
    jo = None
    if "--json" in a:
        i = a.index("--json"); jo = a[i + 1]; del a[i:i + 2]
    cells = find_cells(a)
    reps = [cell_report(d) for d in cells]
    for r in reps:
        print("== %s\n   arm=%s seed=%s n=%s window_s=%s" % (r["cell"], r["arm"], r["seed"], r["n"], r["window_s"]))
        print("   spent/budget = %s / %s (%s)" % (r["spent"], r["budget"], _fmt(r["spent_frac"])))
        print("   spend by path: %s [%s]" % (r["spend_by_path_gpu_s"], r["spend_source"]))
        if "booked_uncached_tokens_by_path_PROXY" in r:
            print("   booked uncached tokens by path (PROXY for share, not GPU-s): %s" % r["booked_uncached_tokens_by_path_PROXY"])
        print("   refusals by path: %s total=%d (counter budget_refusal=%s)" % (r["refusals"], r["refusals_total"], r["budget_refusal_counter"]))
        print("   first refusal t: %s [%s]" % (r["first_refusal_t"], r["first_refusal_source"]))
        print("   last charged decision t by path: %s" % r["last_charged_decision_t"])
        print("   frac window after first refusal: %s ; after last charge (PROXY): %s" % (_fmt(r["frac_window_after_first_refusal"]), _fmt(r["frac_window_after_last_charge_PROXY"])))
    by = defaultdict(list)
    for r in reps:
        by[r["arm"]].append(r)
    print("\n== per-arm (over cells)")
    for arm, rs in sorted(by.items(), key=lambda kv: str(kv[0])):
        print(" %s  cells=%d" % (arm, len(rs)))
        print("   spent_frac      %s" % _agg([x["spent_frac"] for x in rs]))
        print("   refusals_total  %s" % _agg([x["refusals_total"] for x in rs]))
        print("   first_refusal_t %s" % _agg([x["first_refusal_t"] for x in rs]))
        print("   frac_after_last_charge_PROXY %s" % _agg([x["frac_window_after_last_charge_PROXY"] for x in rs]))
    if jo:
        json.dump(reps, open(jo, "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
