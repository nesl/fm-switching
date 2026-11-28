"""DIAG v4 sampler. Usage: sampler.py HARNESS_PID OUT.tsv [PERIOD_S=5] [SERVER_PORT=8031].
Reads /proc only (plus `ss`). Child = the descendant of the harness parent whose cmdline has multiprocessing.spawn
(under py-spy it is a grandchild: parent -> wrapper bash -> py-spy -> python). Per-thread CPU is the delta of
utime+stime in /proc/<child>/task/*/stat over the real elapsed time between samples (CLK_TCK from sysconf)."""
import os, subprocess, sys, time

TICK = os.sysconf("SC_CLK_TCK")


def cmdline(pid):
    try:
        return open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace")
    except OSError:
        return ""


def ppid_map():
    m = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                s = open(f"/proc/{d}/stat").read()
                m[int(d)] = int(s[s.rindex(")") + 2:].split()[1])
            except OSError:
                pass
    return m


def descendants(root, pm):
    kids = {}
    for p, pp in pm.items():
        kids.setdefault(pp, []).append(p)
    out, st = [], [root]
    while st:
        x = st.pop()
        for k in kids.get(x, []):
            out.append(k)
            st.append(k)
    return out


def find_child(root):
    pm = ppid_map()
    for p in descendants(root, pm):
        c = cmdline(p)
        try:
            exe = os.path.basename(os.readlink(f"/proc/{p}/exe"))
        except OSError:
            continue
        if "multiprocessing.spawn" in c and "resource_tracker" not in c and exe.startswith("python"):
            return p
    return None


def threads(pid):
    out = {}
    try:
        for t in os.listdir(f"/proc/{pid}/task"):
            try:
                s = open(f"/proc/{pid}/task/{t}/stat").read()
                f = s[s.rindex(")") + 2:].split()
                comm = s[s.index("(") + 1:s.rindex(")")]
                out[int(t)] = (comm, int(f[11]) + int(f[12]))
            except OSError:
                pass
    except OSError:
        pass
    return out


def nfds(pid):
    try:
        return len(os.listdir(f"/proc/{pid}/fd"))
    except OSError:
        return ""


def rss_kb(pid):
    try:
        for l in open(f"/proc/{pid}/status"):
            if l.startswith("VmRSS"):
                return int(l.split()[1])
    except OSError:
        pass
    return ""


def ss_lines(*args):
    try:
        return subprocess.run(["ss", "-H", *args], capture_output=True, text=True, timeout=5).stdout.splitlines()
    except Exception:
        return []


def main():
    hp, outp = int(sys.argv[1]), sys.argv[2]
    per = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
    port = sys.argv[4] if len(sys.argv) > 4 else "8031"
    t0 = time.time()
    prev, prev_t = {}, None
    hdr = ["wall_s", "harness_pid", "child_pid", "fds_child", "rss_child_kb", "n_threads", "top_tid", "top_comm",
           "top_tid_cpu_pct", "child_sum_cpu_pct", "parent_cpu_pct", "http_estab", "child_unix_recvq",
           "parent_unix_sendq", "parent_unix_recvq"]
    with open(outp, "w") as f:
        f.write("\t".join(hdr) + "\n")
        pprev = None
        while os.path.exists(f"/proc/{hp}"):
            now = time.time()
            cp = find_child(hp)
            row = {k: "" for k in hdr}
            row.update(wall_s=round(now - t0, 1), harness_pid=hp, child_pid=cp or "")
            ptk = threads(hp)
            ptot = sum(v[1] for v in ptk.values())
            if pprev is not None and prev_t:
                row["parent_cpu_pct"] = round((ptot - pprev) * 100.0 / TICK / (now - prev_t), 1)
            pprev = ptot
            if cp:
                th = threads(cp)
                row.update(fds_child=nfds(cp), rss_child_kb=rss_kb(cp), n_threads=len(th))
                if prev_t and prev.get("pid") == cp:
                    dt = now - prev_t
                    d = {t: (v[0], v[1] - prev["th"].get(t, (v[0], v[1]))[1]) for t, v in th.items()}
                    top = max(d.items(), key=lambda kv: kv[1][1]) if d else None
                    if top:
                        row.update(top_tid=top[0], top_comm=top[1][0], top_tid_cpu_pct=round(top[1][1] * 100.0 / TICK / dt, 1))
                    row["child_sum_cpu_pct"] = round(sum(v[1] for v in d.values()) * 100.0 / TICK / dt, 1)
                prev = dict(pid=cp, th=th)
                est = ss_lines("-tn", "state", "established", f"( dport = :{port} )")
                row["http_estab"] = len(est)
                rq = sq = pr = 0
                for l in ss_lines("-xp"):
                    p = l.split()
                    if len(p) < 7 or "users:" not in l:
                        continue
                    try:
                        rcv, snd = int(p[2]), int(p[3])
                    except ValueError:
                        continue
                    if f"pid={cp}," in l:
                        rq = max(rq, rcv)
                    if f"pid={hp}," in l and p[1] != "LISTEN":
                        sq = max(sq, snd)
                        pr = max(pr, rcv)
                row.update(child_unix_recvq=rq, parent_unix_sendq=sq, parent_unix_recvq=pr)
            prev_t = now
            f.write("\t".join(str(row[k]) for k in hdr) + "\n")
            f.flush()
            time.sleep(max(0.0, per - (time.time() - now)))


main()
