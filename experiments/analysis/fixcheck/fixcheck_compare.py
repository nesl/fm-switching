#!/usr/bin/env python3
"""CPU-only fixcheck comparison.
  fixcheck_compare.py policy  REF_CELL_DIR NEW_CELL_DIR [--calib A_DIR B_DIR]   (A,B = a same-code pair, e.g. covex n16 s4 and its _rep2)   per-metric table + decision-log match
  fixcheck_compare.py crashed CELL_DIR                                     'completes, not saturated' check
Cell dir = a committed-style run dir (cell.json, coordinator_result.json, request.jsonl[.gz], decision.jsonl[.gz]).
Exit 0 on overall PASS, 1 on FAIL."""
import json, gzip, os, sys, collections

# stated noise floor = the spread of the covex n16 s4 / rep2 pair, so that pair sits ON the edge (cbd 0.01515, AP@1 0.00072, n_requests 0.131%).
# SLACK (10%) is applied so the calibration pair itself passes (positive control). ap@0.5 / ap@1.5 have no stated band: 0.0014 assumed (pair delta 0.00126).
BAND = dict(acc=0.015, ontime=0.008, ap0=0.0027, ap1=0.0007, ap_mid=0.0014, nreq_rel=0.0013)
SLACK = 1.10
# live runs are not byte-reproducible; counters compared at this relative band (calibrated from the covex n16 s4 / rep2 pair, see report)
CNT_REL = 0.05
LAG_MAX_S, FT2_P99_MAX_S = 5.0, 10.0

def op(p):
    for q in (p, p + ".gz"):
        if os.path.exists(q): return gzip.open(q, "rt") if q.endswith(".gz") else open(q)
def rows(p):
    f = op(p)
    if f is None: return None
    out = []
    for l in f:
        l = l.strip()
        if l:
            try: out.append(json.loads(l))
            except Exception: pass
    return out
def jload(p):
    try: return json.load(open(p))
    except Exception: return {}
def q(v, p):
    v = sorted(v); return v[min(len(v) - 1, int(p * len(v)))] if v else None
def g(d, *ks):
    for k in ks:
        if not isinstance(d, dict): return None
        d = d.get(k)
    return d

def metrics(d):
    cj = jload(d + "/cell.json"); cr = jload(d + "/coordinator_result.json")
    s = g(cj, "score", "score") or {}
    m = {}
    m["robot_acc_on_served"] = g(s, "robot_value", "cloud_accuracy_on_served")
    m["robot_cbd"] = g(s, "robot_headline", "correct_answers_delivered_by_deadline")
    m["robot_cloud_ontime"] = g(s, "robot_headline", "on_time_beside_it", "robot_pool_fraction")
    ap = g(s, "dashcam_value", "ap") or {}
    for k in ("0.0", "0.5", "1.0", "1.5"): m["ap@" + k] = ap.get(k)
    m["assistive_ontime"] = g(s, "assistive_value", "on_time_fraction")
    m["n_requests"] = cj.get("n_requests")
    m["n_errors"] = cj.get("n_errors")
    oc = rows(d + "/outcomes.jsonl")
    if oc:
        mon = [r for r in oc if r.get("kind") == "monitor" and "within_L" in r]
        m["dashcam_within_L"] = (sum(1 for r in mon if r["within_L"]) / len(mon)) if mon else None
    else: m["dashcam_within_L"] = None
    c = cr.get("counts") or {}
    ast = cr.get("arm_stats") or {}
    for k in ("submitted_touch", "completed_touch", "touch_issued", "touch_considered"): m["cnt." + k] = c.get(k)
    for k in ("state_chosen_TOUCH", "state_touch_emitted", "gain_TOUCH_over_margin"): m["arm." + k] = ast.get(k)
    bk = g(s, "diagnostics", "decisions", "by_kind") or {}
    m["_by_kind"] = dict(bk)
    return m

def decisions_by_opp(d):
    dec = rows(d + "/decision.jsonl")
    if dec is None: return None, None
    by = collections.defaultdict(list); kinds = collections.Counter()
    for r in dec:
        kinds[r.get("kind")] += 1
        for o in (r.get("opportunity_ids") or []): by[o].append(r.get("kind"))
    return kinds, {o: tuple(sorted(v)) for o, v in by.items()}

def agreement(da, db):
    ka, oa = da; kb, ob = db
    if oa is None or ob is None: return None
    keys = set(oa) | set(ob)
    same = sum(1 for k in keys if oa.get(k) == ob.get(k))
    return same / len(keys) if keys else None, len(keys)

def judge(name, a, b):
    if a is None or b is None: return "N/A"
    diff = abs(a - b)
    if name == "n_requests": return "PASS" if diff <= SLACK * BAND["nreq_rel"] * max(abs(a), 1) else "FAIL"
    if name == "n_errors": return "PASS" if b <= a else "FAIL"
    if name in ("robot_acc_on_served", "robot_cbd"): band = BAND["acc"]
    elif name in ("robot_cloud_ontime", "assistive_ontime", "dashcam_within_L"): band = BAND["ontime"]
    elif name == "ap@0.0": band = BAND["ap0"]
    elif name in ("ap@0.5", "ap@1.5"): band = BAND["ap_mid"]
    elif name.startswith("ap@"): band = BAND["ap1"]
    else:
        return "PASS" if diff <= CNT_REL * max(abs(a), 1) else "FAIL"
    return "PASS" if diff <= SLACK * band else "FAIL"

def policy(ref, new, calib=None):
    A, B = metrics(ref), metrics(new)
    print(f"ref: {ref}\nnew: {new}\n")
    print(f"{'metric':26s} {'ref':>12s} {'new':>12s} {'delta':>11s}  verdict")
    fails = 0
    for k in A:
        if k == "_by_kind": continue
        a, b = A[k], B.get(k); v = judge(k, a, b)
        fails += v == "FAIL"
        dl = "" if a is None or b is None else f"{b - a:+.5f}"
        print(f"{k:26s} {str(a):>12s} {str(b):>12s} {dl:>11s}  {v}")
    print("\ndecision counts by kind (cell.json score.diagnostics.decisions.by_kind):")
    kinds = sorted(set(A["_by_kind"]) | set(B["_by_kind"]))
    for k in kinds:
        a, b = A["_by_kind"].get(k, 0), B["_by_kind"].get(k, 0)
        v = judge("cnt", a, b); fails += v == "FAIL"
        print(f"  {k:22s} {a:>8d} {b:>8d}  {v} (band {CNT_REL:.0%} rel)")
    print("\nDECISION-LOG MATCH (live runs are not byte-reproducible: compared = per-kind counts and per-opportunity kind-multiset agreement; N opportunities = union)")
    dr, dn = decisions_by_opp(ref), decisions_by_opp(new)
    ag = agreement(dr, dn)
    print(f"  new vs ref : agreement {ag[0]:.4f} over {ag[1]} opportunities" if ag and ag[0] is not None else "  new vs ref : decision logs missing")
    ag2 = None
    if calib:
        ag2 = agreement(decisions_by_opp(calib[0]), decisions_by_opp(calib[1]))
        print(f"  calibration pair (same code, two runs) A vs B: agreement {ag2[0]:.4f} over {ag2[1]} opportunities = expected band")
        if ag and ag[0] is not None and ag2[0] is not None:
            ok = ag[0] >= ag2[0] - 0.01
            print(f"  decision-log agreement vs calibration floor: {'PASS' if ok else 'FAIL'} (new >= calibration - 0.01)")
            fails += not ok
    print(f"\nOVERALL: {'PASS' if fails == 0 else 'FAIL'} ({fails} failing checks)")
    return fails == 0

def crashed(d):
    cj = jload(d + "/cell.json"); crp = d + "/coordinator_result.json"
    cr = jload(crp); sz = os.path.getsize(crp) if os.path.exists(crp) else 0
    rq = rows(d + "/request.jsonl") or []
    dec = rows(d + "/decision.jsonl") or []
    flags = json.dumps(cj.get("flag")) + json.dumps(cj.get("flags")) + json.dumps(cr)[:0]
    ft = []; lag = collections.defaultdict(list); t0 = {}
    for r in dec: t0.setdefault(r.get("decision_id"), r.get("t"))
    for r in rq:
        ts, td, tf = r.get("t_submit"), r.get("t_done"), r.get("t_first_token")
        if tf is not None and td is not None and (r.get("output_tokens") or 99) <= 2 and not r.get("abandoned"): ft.append(td - tf)
        t = t0.get(r.get("decision_id"))
        if t is not None and ts is not None: lag[int(ts // 60)].append(ts - t)
    med = [q(v, .5) for _, v in sorted(lag.items())]
    lag_med_max = max(med) if med else None
    ft2 = q(ft, .99)
    nsub = g(cj, "request_log", "n_requests") or cj.get("n_requests")
    nab = sum(1 for r in rq if r.get("abandoned"))
    rl = cj.get("request_log") or {}
    chk = [
        ("coordinator_result.json > 1 KB", sz > 1024, f"{sz} B"),
        ("result_status == received", cr.get("result_status") == "received" and cj.get("result_status", "received") == "received", f"coord={cr.get('result_status')} cell={cj.get('result_status')}"),
        ("rows == submitted (abandoned rows counted)", bool(rq) and (len(rq) == nsub or rl.get("rows_match_submitted") is True), f"rows={len(rq)} submitted={nsub} abandoned_rows={nab} rows_match_submitted={rl.get('rows_match_submitted')}"),
        ("no REQUEST_LOG_INCOMPLETE / COORDINATOR_RESULT_MISSING flag", "REQUEST_LOG_INCOMPLETE" not in flags and "COORDINATOR_RESULT_MISSING" not in flags and rl.get("request_log_complete", True) is not False, f"flag={cj.get('flag')} request_log_complete={rl.get('request_log_complete')}"),
        (f"lag_med_max < {LAG_MAX_S} s", lag_med_max is not None and lag_med_max < LAG_MAX_S, f"{lag_med_max}"),
        (f"ft2_p99 < {FT2_P99_MAX_S} s", ft2 is not None and ft2 < FT2_P99_MAX_S, f"{ft2}"),
    ]
    print(f"cell: {d}")
    for n, ok, ev in chk: print(f"  {'PASS' if ok else 'FAIL'}  {n:58s} {ev}")
    ok = all(c[1] for c in chk)
    print(f"CRASHED-CELL RERUN CHECK ('completes, not saturated'): {'PASS' if ok else 'FAIL'}")
    return ok

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "policy":
        calib = (a[a.index("--calib") + 1], a[a.index("--calib") + 2]) if "--calib" in a else None
        sys.exit(0 if policy(a[1], a[2], calib) else 1)
    if len(a) == 2 and a[0] == "crashed": sys.exit(0 if crashed(a[1]) else 1)
    print(__doc__); sys.exit(2)
