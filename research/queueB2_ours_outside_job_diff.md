# `ours_outside_job` exemption: the diff to review BEFORE it is applied

Base: origin/main d2e5cc68 (orchestration tree 45706220, per-device client included). The three files below are byte-identical to the earlier
queue-B patch: none of them changed on origin since d71771cc, so the rebase moved nothing here. Nothing is applied anywhere yet.

## What it does, in plain language
1. The pre-start / monitor check in `study_e10b_mixed.py` (and its copy in `study_f3_latency.py`) lists every process of the same user that looks like ours (OURS_PAT match or pcpu > 20) and is not in the harness's own process tree: `ours_outside_job`. Any entry makes the start refuse / flag.
2. With two queues (A, B) running side by side, B's processes would land in that list for A and the reverse. The change exempts exactly one thing: a process that is a DESCENDANT of a root pid registered in the OTHER queue's pidfile (`~/data/live2/queues/<Q>.pids`, written by that queue's driver / launcher, optionally `pid:starttime`).
3. A second guard: the process's `/proc/<pid>/environ` must carry `FM_QUEUE` equal to that other queue, or no `FM_QUEUE` at all. A process inside the other queue's tree whose environ names a DIFFERENT queue is still flagged.
4. Still flagged: any stray not under a registered root (for example `python -c "import time;time.sleep(900)"`), any process of a dead or pid-reused root (the recorded starttime must match field 22 of `/proc/<pid>/stat`), and everything when the other queue has no pidfile.
5. With `FM_QUEUE` unset or empty, `other_queue_pids` returns the empty set before touching the file system, and the e10b/f3 code takes the branch `else set()`: the check is byte-for-byte today's check (proved by a 1,000-case property test on random process tables, re-run on this tree).
6. Own queue's tree is unchanged: it is still excluded through the existing `mine = tree(os.getpid())`.
7. Not touched: the GPU-level check `foreign_on_gpu` (by GPU uuid), the CPU-by-user table, SAFE_CMDS, OURS_PAT. Only the `ours_outside_job` list shrinks, and only by the other queue's registered tree.
8. When FM_QUEUE is set the monitor record gains a key `exempt_other_queue` (sorted pids exempted), so every exemption is visible in `pilot_monitor.jsonl`.
9. Known leniency: if a process's environ is unreadable (permission, race) it is exempted when it sits in the other queue's tree (it is not a stray, by the tree test).
10. For queue A alone (B not yet running, no `B.pids`), the exempt set is empty: A's check behaves as today, plus the `exempt_other_queue: []` key.

## study_e10b_mixed.py
```diff
--- a/experiments/cost/study_e10b_mixed.py	2026-11-25 12:28:57.000000000 -0800
+++ b/experiments/cost/study_e10b_mixed.py	2026-11-28 11:04:23.873977413 -0800
@@ -56,6 +56,7 @@
 import study_rh7_eager_lazy as R7  # noqa: E402  (-> RH6, RH5, RH2, R5 fleet)
 import d3_infer_vllm as D3  # noqa: E402
 import study_f_common as F  # noqa: E402  (last: port 8031, GPU from F_GPU_UUID)
+import queue_scope as QS  # noqa: E402  (experiments/lib, on sys.path via study_f_common)
 
 X, R6, H, R5, FL = F.X, R7.R6, R7.H, R7.R5, R7.F
 GPU_SHORT = F.GPU_UUID[:12]
@@ -120,6 +121,16 @@
     return seen
 
 
+def kids_map():
+    out = subprocess.run(["ps", "-eo", "pid=,ppid="], capture_output=True, text=True).stdout.split("\n")
+    kids = {}
+    for l in out:
+        if l.strip():
+            p, pp = map(int, l.split())
+            kids.setdefault(pp, []).append(p)
+    return kids
+
+
 def snapshot(tg):
     procs = subprocess.run(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader"],
                            capture_output=True, text=True).stdout.strip().splitlines()
@@ -131,13 +142,14 @@
     ps = subprocess.run(["ps", "-eo", "user=,pid=,pcpu=,args="], capture_output=True, text=True).stdout.splitlines()
     cpu_by_user, ours = {}, []
     mine = tree(os.getpid())
+    other = QS.other_queue_pids(kids_map()) if QS.own_queue() else set()   # FM_QUEUE unset: empty, check unchanged
     for l in ps:
         parts = l.split(None, 3)
         if len(parts) < 4:
             continue
         user, pid, pcpu, args = parts[0], int(parts[1]), float(parts[2]), parts[3]
         cpu_by_user[user] = round(cpu_by_user.get(user, 0.0) + pcpu, 1)
-        if user == F.ME and pid not in mine and "<defunct>" not in args:   # zombies use no CPU (pcpu = lifetime avg)
+        if user == F.ME and pid not in mine and pid not in other and "<defunct>" not in args:   # zombies use no CPU (pcpu = lifetime avg)
             low = args.lower()
             if (any(k in low for k in OURS_PAT) or pcpu > 20) and not any(low.startswith(s) or f"/{s}" in low.split()[0]
                                                                           for s in SAFE_CMDS):
@@ -145,6 +157,8 @@
     rec = dict(tag=tg, at=F.now(), gpu_uuid=F.GPU_UUID, gpu_sm_util_mem=F.sm_clock(), gpu_procs=gpu,
                cpu_pct_by_user=dict(sorted(cpu_by_user.items(), key=lambda kv: -kv[1])[:8]),
                ours_outside_job=ours, foreign_on_gpu=F.foreign())
+    if QS.own_queue():
+        rec["exempt_other_queue"] = sorted(other)
     with open(MON, "a") as f:
         f.write(json.dumps(rec) + "\n")
     return rec
```
## study_f3_latency.py (same change, the copy)
```diff
--- a/experiments/cost/study_f3_latency.py	2026-11-25 12:28:57.000000000 -0800
+++ b/experiments/cost/study_f3_latency.py	2026-11-28 11:04:23.873977413 -0800
@@ -46,6 +46,7 @@
 import study_d11_vllm as D  # noqa: E402  (imports study_clean_vllm -> study_r1_vllm, study_rh3_warmable)
 import study_rh4_fixed_stride as RH  # noqa: E402
 import study_f_common as F  # noqa: E402  (sets port 8031, GPU 1 checks; imported last so its X settings win)
+import queue_scope as QS  # noqa: E402  (experiments/lib, on sys.path via study_f_common)
 import study_f1_infer_vllm as F1  # noqa: E402
 import study_f2_infer_vllm as F2  # noqa: E402
 
@@ -90,6 +91,16 @@
     return seen
 
 
+def kids_map():
+    out = subprocess.run(["ps", "-eo", "pid=,ppid="], capture_output=True, text=True).stdout.split("\n")
+    kids = {}
+    for l in out:
+        if l.strip():
+            p, pp = map(int, l.split())
+            kids.setdefault(pp, []).append(p)
+    return kids
+
+
 def snapshot(tag):
     procs = subprocess.run(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_memory", "--format=csv,noheader"],
                            capture_output=True, text=True).stdout.strip().splitlines()
@@ -104,13 +115,14 @@
     ps = subprocess.run(["ps", "-eo", "user=,pid=,pcpu=,args="], capture_output=True, text=True).stdout.splitlines()
     cpu_by_user, ours_outside = {}, []
     mine = tree(os.getpid())
+    other = QS.other_queue_pids(kids_map()) if QS.own_queue() else set()   # FM_QUEUE unset: empty, check unchanged
     for l in ps:
         parts = l.split(None, 3)
         if len(parts) < 4:
             continue
         user, pid, pcpu, args = parts[0], int(parts[1]), float(parts[2]), parts[3]
         cpu_by_user[user] = round(cpu_by_user.get(user, 0.0) + pcpu, 1)
-        if user == F.ME and pid not in mine:
+        if user == F.ME and pid not in mine and pid not in other:
             low = args.lower()
             if (any(k in low for k in OURS_PAT) or pcpu > 20) and not any(low.startswith(s) or f"/{s}" in low.split()[0]
                                                                           for s in SAFE_CMDS):
@@ -118,6 +130,8 @@
     rec = dict(tag=tag, at=F.now(), gpu1_uuid=F.GPU_UUID, gpu1=F.sm_clock(), gpu_procs=gpu,
                cpu_pct_by_user=dict(sorted(cpu_by_user.items(), key=lambda kv: -kv[1])[:8]),
                ours_outside_job=ours_outside, foreign_on_gpu1=F.foreign())
+    if QS.own_queue():
+        rec["exempt_other_queue"] = sorted(other)
     with open(MON, "a") as f:
         f.write(json.dumps(rec) + "\n")
     return rec
```
## experiments/lib/queue_scope.py (new file, in full)
```python
"""Two-queue scoping for the pre-start / monitor exclusivity check (D351 second GPU).

Queue membership of a process = it is a DESCENDANT of a root pid registered in <queues dir>/<queue>.pids by that queue's
launcher or driver (one pid per line, optionally "pid:starttime" where starttime is field 22 of /proc/<pid>/stat). The
FM_QUEUE value in /proc/<pid>/environ is only a CROSS-CHECK: a process whose environ names a DIFFERENT queue than the one
whose tree it sits in is not exempted. A process in no registered tree (a stray) is never exempted.

With own queue unset (FM_QUEUE unset or empty) `other_queue_pids` returns the empty set without touching the file system,
so every caller behaves exactly as before this module existed.
"""
import os
from pathlib import Path


def queues_dir():
    return Path(os.environ.get("FM_QUEUES_DIR") or (Path.home() / "data/live2/queues"))


def own_queue():
    return os.environ.get("FM_QUEUE") or None


def _alive(pid):
    return os.path.exists(f"/proc/{pid}")


def _starttime(pid):
    try:
        return open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[19]
    except (OSError, IndexError):
        return None


def read_environ_queue(pid):
    """FM_QUEUE of a process, '' if the variable is absent, None if environ is unreadable."""
    try:
        raw = open(f"/proc/{pid}/environ", "rb").read()
    except OSError:
        return None
    for kv in raw.split(b"\0"):
        if kv.startswith(b"FM_QUEUE="):
            return kv[9:].decode(errors="replace")
    return ""


def registered_roots(queue, alive=None, starttime=None):
    """Live root pids of `queue` from its pidfile. A root with a recorded starttime that no longer matches is dropped
    (pid reuse), a dead root is dropped."""
    alive = alive or _alive
    starttime = starttime or _starttime
    f = queues_dir() / f"{queue}.pids"
    roots = []
    try:
        lines = f.read_text().split()
    except OSError:
        return roots
    for tok in lines:
        pid_s, _, st = tok.partition(":")
        if not pid_s.isdigit():
            continue
        pid = int(pid_s)
        if not alive(pid):
            continue
        if st and starttime(pid) != st:
            continue
        roots.append(pid)
    return roots


def known_queues():
    try:
        return sorted(p.stem for p in queues_dir().glob("*.pids"))
    except OSError:
        return []


def descendants(roots, kids):
    seen, st = set(), list(roots)
    while st:
        p = st.pop()
        if p not in seen:
            seen.add(p)
            st += kids.get(p, [])
    return seen


def other_queue_pids(kids, own=None, environ_queue=None, alive=None, starttime=None):
    """pids belonging to a registered queue other than `own`, from a ppid -> [child pids] map. Empty when own is unset."""
    environ_queue = environ_queue or read_environ_queue
    own = own if own is not None else own_queue()
    if not own:
        return set()
    out = set()
    for q in known_queues():
        if q == own:
            continue
        roots = registered_roots(q, alive=alive, starttime=starttime)
        for p in descendants(roots, kids):
            e = environ_queue(p)
            if e is None or e == "" or e == q:
                out.add(p)
    return out
```
