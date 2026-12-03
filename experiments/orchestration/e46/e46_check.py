#!/usr/bin/env python3
"""E46 per-cell checker (CPU, read-only): three sanity checks. Exit 0 only if all three pass.

usage: python3 -I e46_check.py CELL_DIR --ref REF_CELL_DIR --key kap0|kap1|kap4|mu0|mu0p5|mu2
                [--stdout FILE] [--queue-log FILE] [--watchdog-log FILE]
CELL_DIR is a frozen_test/runs/<name> directory; REF_CELL_DIR is the same-seed
covex-v6-fair-final-cand-tl ..._qp_d356 cell. --stdout defaults to CELL_DIR.stdout.
No em dashes.
"""
import argparse
import gzip
import json
import os
import re
import sys

SET = {"kap0": (0.0, 1.0), "kap1": (1.0, 1.0), "kap4": (4.0, 1.0),
       "mu0": (2.0, 0.0), "mu0p5": (2.0, 0.5), "mu2": (2.0, 2.0)}
MU_DEFAULT = 0.16456 / 0.250
RHO = {"alert": 0.25, "recall": 0.90, "assistance": 0.90}
ARM = "covex-v6-fair-final-cand-tl"

ap = argparse.ArgumentParser()
ap.add_argument("cell")
ap.add_argument("--ref", required=True)
ap.add_argument("--key", required=True, choices=sorted(SET))
ap.add_argument("--stdout")
ap.add_argument("--queue-log")
ap.add_argument("--watchdog-log")
a = ap.parse_args()
cell = a.cell.rstrip("/")
name = os.path.basename(cell)
kappa, mu_scale = SET[a.key]


def load(d, f):
    p = os.path.join(d, f)
    if os.path.exists(p):
        return json.load(open(p))
    return json.loads(gzip.open(p + ".gz", "rt").read())


fails = {1: [], 2: [], 3: []}
c, r = load(cell, "cell.json"), load(a.ref, "cell.json")
h, hr = load(cell, "header.json"), load(a.ref, "header.json")

print("== check 1: switch record and header against", os.path.basename(a.ref.rstrip("/")))
if c.get("switches") != r.get("switches") or h.get("switches") != hr.get("switches"):
    fails[1].append("switch record differs")
print("  cell.json switches equal:", c.get("switches") == r.get("switches"),
      "| header switches equal:", h.get("switches") == hr.get("switches"))
VOLATILE = {"label", "git_commit", "git_working_tree", "source_agreement"}
EXPECTED = {"arm", "e46"}


def norm(k, v):
    if k == "server_url":
        return re.sub(r":\d+$", ":PORT", str(v))
    if k == "server":
        v = dict(v or {})
        cmd = list(v.get("command") or [])
        if "--port" in cmd:
            cmd[cmd.index("--port") + 1] = "PORT"
        return cmd
    if k == "trace_dir":
        return os.path.basename(str(v))
    if k == "frames_preflight":
        v = dict(v or {})
        v["trace_dir"] = os.path.basename(str(v.get("trace_dir")))
        return v
    return v


for k in sorted(set(h) | set(hr)):
    x, y = norm(k, hr.get(k)), norm(k, h.get(k))
    if x != y:
        tag = "expected" if k in EXPECTED else "volatile" if k in VOLATILE else "UNEXPECTED"
        print("  diff [%s] %s: ref=%s new=%s" % (tag, k, json.dumps(x)[:160], json.dumps(y)[:160]))
        if tag == "UNEXPECTED":
            fails[1].append("header key %s differs" % k)
    elif hr.get(k) != h.get(k):
        print("  diff [lane only] %s" % k)
if h.get("arm") != "%s-e46-%s" % (ARM, a.key):
    fails[1].append("arm is %r" % h.get("arm"))
sa = c.get("source_agreement") or {}
if sa.get("verdict") != "OK" or sa.get("runner_child_mismatch") or sa.get("tree_files_changed_during_cell"):
    fails[1].append("source agreement not OK")
print("  source agreement:", sa.get("verdict"))
for k in ("seed", "n_devices", "run_s", "mode", "robot_upload"):
    if c.get(k) != r.get(k):
        fails[1].append("cell.json %s differs" % k)
try:
    env = load(cell, "harness.json")["harness_pid_env"]
    want = {"FM_SS_FORMAT": "B", "FAIR_TABLE": "v2", "LIVE2_SS_TEXT_LOG": "1"}
    bad = [k for k, v in want.items() if env.get(k) != v]
    bad += [k for k in ("LIVE2_BELIEF_MEMO", "LIVE2_DECISION_BUF") if "unset" not in str(env.get(k))]
    bad += ["FM_HELDOUT"] if env.get("FM_HELDOUT") not in ("", None) else []
    print("  harness env:", "OK" if not bad else "BAD %s" % bad, "queue", env.get("FM_QUEUE"))
    if bad:
        fails[1].append("harness env %s" % bad)
except (OSError, KeyError) as exc:
    fails[1].append("harness.json env not captured (%s)" % type(exc).__name__)

print("== check 2: swept value took effect (kappa=%r, mu x %r)" % (kappa, mu_scale))
try:
    L = [json.loads(x) for x in gzip.open(os.path.join(cell, "e46_planner.jsonl.gz"), "rt")]
except OSError:
    L = None
    fails[2].append("no e46_planner.jsonl.gz")
if L:
    meta = L[0]
    W = [dict(zip(meta["weight_cols"], x[1:])) for x in L[1:] if x[0] == "w"]
    P = [dict(zip(meta["planner_cols"], x[1:])) for x in L[1:] if x[0] == "p"]
    mu_set = MU_DEFAULT * mu_scale
    if meta["kappa"] != kappa or abs(meta["mu_set"] - mu_set) > 1e-9 or meta["horizon_cap_s"] != 120.0:
        fails[2].append("sidecar meta %s" % {k: meta[k] for k in ("kappa", "mu_set", "horizon_cap_s")})
    bad_w = bad_s = 0
    for x in W:
        t = x["type"]
        exp = 1.0 + kappa * min(1.0, max(0.0, x["shortfall"] / RHO[t]))
        bad_w += abs(exp - x["w"]) > 1e-9
        if t != "alert":
            s = max(0.0, RHO[t] - x["on_time"] / x["offered"]) if x["offered"] else 0.0
            bad_s += abs(s - x["shortfall"]) > 1e-9
    bad_mu = sum(abs(p["mu"] - mu_set) > 1e-6 or abs(p["mu_w"] - p["mu"] * p["w"]) > 2e-6 for p in P)
    bad_test = 0
    for p in P:
        if p["V"] is None:
            continue
        if p["chosen"] != "KEEP":
            bad_test += not p["V"] > p["mu_w"] - 2e-7
        elif p["best"] not in (None, "KEEP"):
            bad_test += p["V"] > p["mu_w"] + 2e-7
    ws = [x["w"] for x in W]
    pw = [p["w"] for p in P]
    pe = sum(abs(p["w"] - (1.0)) > 1e-12 for p in P)
    print("  weight states %d (w != 1: %d, max %.4f); formula mismatches %d; recall/assist shortfall mismatches %d"
          % (len(W), sum(abs(x - 1) > 1e-12 for x in ws), max(ws or [0]), bad_w, bad_s))
    print("  planner evaluations %d (w != 1: %d, max %.4f); mu or mu*w mismatches %d (mu set %.5f); test inconsistencies %d"
          % (len(P), pe, max(pw or [0]), bad_mu, mu_set, bad_test))
    st = load(cell, "coordinator_result.json")["arm_stats"]
    print("  arm_stats state_decisions %s, sidecar planner rows %d" % (st.get("state_decisions"), len(P)))
    if not W or not P:
        fails[2].append("empty sidecar")
    if bad_w or bad_s or bad_mu or bad_test:
        fails[2].append("mismatches w=%d s=%d mu=%d test=%d" % (bad_w, bad_s, bad_mu, bad_test))
    if kappa == 0.0 and (any(abs(x - 1) > 1e-12 for x in ws) or pe):
        fails[2].append("kappa 0 but a weight differs from 1")
    if kappa > 0 and not any(x > 1 for x in ws):
        fails[2].append("kappa > 0 but no weight above 1")
    if st.get("state_decisions") != len(P):
        fails[2].append("planner row count differs from state_decisions")

print("== check 3: completion, engine restart, watchdog")
co = load(cell, "coordinator_result.json")
vals = dict(err=c.get("err"), run_valid=c.get("run_valid"), digests_equal=c.get("digests_equal"),
            run_s=c.get("run_s"), wall_s=c.get("wall_s"), n_requests=c.get("n_requests"),
            n_errors=c.get("n_errors"), wall_guard_hit=co.get("wall_guard_hit"))
print(" ", json.dumps(vals), "| reference n_errors", r.get("n_errors"))
if not (c.get("err") in (None, "") and c.get("run_valid") is True and c.get("digests_equal") is True
        and c.get("run_s") == 1200 and (c.get("wall_s") or 0) >= 1195 and co.get("wall_guard_hit") is False):
    fails[3].append("cell invalid or short")
voids = [f for f in os.listdir(cell) if "VOID" in f]
if voids:
    fails[3].append("void markers %s" % voids)
so = a.stdout or cell + ".stdout"
try:
    s = open(so, errors="replace").read()
    n = dict(starting=s.count("starting vLLM server"), up=s.count("server up:"),
             stopped=len(re.findall(r"server \S+ stopped", s)), traceback=s.count("Traceback"))
    print("  stdout:", n)
    if n != dict(starting=1, up=1, stopped=1, traceback=0):
        fails[3].append("server start/stop count %s" % n)
except OSError:
    fails[3].append("no stdout file")
times = []
if a.queue_log:
    on = False
    for line in open(a.queue_log, errors="replace"):
        if " start %s " % name in line:
            on = True
            times = [line[1:20]]
        if on and re.search(r"VOID|NOT LIVE|ABANDONED|SIGINT|MISMATCH|WATCHDOG|DISK below|ALERT", line):
            print("  queue log:", line.rstrip()[:200])
            fails[3].append("queue log event")
        if on and " end %s " % name in line:
            on = False
            times.append(line[1:20])
    print("  queue log window:", times)
    if len(times) != 2:
        fails[3].append("no single start/end pair in the queue log")
else:
    print("  queue log: not given (NOT CHECKED)")
if a.watchdog_log and len(times) == 2:
    ev = [x.rstrip() for x in open(a.watchdog_log, errors="replace")
          if times[0] <= x[1:20] <= times[1] and re.search(r"DO:|orphan|confirming|FOREIGN", x)]
    print("  watchdog events in window:", len(ev))
    for x in ev[:10]:
        print("   ", x[:200])
    if any("DO:" in x or "confirming" in x for x in ev):
        fails[3].append("watchdog action in window")
else:
    print("  watchdog log: not checked")
if name.endswith("_rerun"):
    print("  NOTE: this is the one permitted rerun")

for k in (1, 2, 3):
    print("CHECK %d: %s %s" % (k, "PASS" if not fails[k] else "FAIL", "; ".join(sorted(set(fails[k])))))
sys.exit(1 if any(fails.values()) else 0)
