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
