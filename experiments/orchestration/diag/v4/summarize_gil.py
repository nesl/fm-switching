"""Summarise a py-spy raw (--gil --threads) profile: usage summarize_gil.py PROFILE.txt [TOP=15].
Line format: 'thread (0x..): NAME;frame (file:line);...;leaf (file:line) COUNT'. Every sample is a moment in which the
sampled thread HELD the GIL, so shares are shares of GIL-holding samples (not of wall time)."""
import re, sys, collections
p = sys.argv[1]; top = int(sys.argv[2]) if len(sys.argv) > 2 else 15
tot = 0; by_thread = collections.Counter(); leaf = collections.Counter(); has = collections.Counter(); func_incl = collections.Counter()
KEYS = ("_collect", "done (concurrent/futures/_base.py", "_d249_inflight_rows", "_released_prefills", "_epoch", "_ingest", "_expire",
        "_maybe_decide", "_settle", "write", "_post", "recv_msg", "_send_replies", "observation", "ewma")
for line in open(p):
    line = line.rstrip("\n")
    if not line: continue
    stack, n = line.rsplit(" ", 1); n = int(n); tot += n
    frames = stack.split(";")
    m = re.match(r"thread \(0x[0-9A-Fa-f]+\):? ?(.*)", frames[0])
    th = (m.group(1) if m else frames[0]) or "?"
    by_thread[th] += n; leaf[frames[-1]] += n
    seen = set()
    for f in frames:
        fn = f.split(" (")[0]
        if fn not in seen: seen.add(fn); func_incl[fn] += n
    for k in KEYS:
        if any(k in f for f in frames): has[k] += n
print(f"{p}: {tot} GIL-holding samples")
print("by thread:", ", ".join(f"{k} {v} ({100*v/tot:.1f}%)" for k, v in by_thread.most_common(8)))
print("share of samples with a frame matching:")
for k in KEYS:
    if has[k]: print(f"  {k:36s} {has[k]:7d} {100*has[k]/tot:5.1f}%")
print(f"top {top} leaf frames:")
for f, v in leaf.most_common(top): print(f"  {v:7d} {100*v/tot:5.1f}%  {f}")
print(f"top {top} inclusive functions:")
for f, v in func_incl.most_common(top): print(f"  {v:7d} {100*v/tot:5.1f}%  {f}")
