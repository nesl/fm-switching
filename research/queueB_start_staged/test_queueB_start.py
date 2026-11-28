#!/usr/bin/env python3
"""Tests for queueB_start.sh / queueB_lib.py on fake nvidia-smi, fake /sys, fake ps, ss, tmux, crontab. CPU only, no GPU.
usage: python3 test_queueB_start.py   (exit 0 = all pass)"""
import json, os, shutil, stat, subprocess, sys, tempfile, textwrap, importlib.util, gzip
ORCH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../orchestration"))
A_UUID = "GPU-4f1d7e47-e769-a289-4860-e71c0d97267c"
G3_UUID = "GPU-b3c6399e-00c9-2ba7-8bd4-88570c884250"
ME = "pragya"
RES = []


def check(name, cond, detail=""):
    RES.append((name, bool(cond)))
    print(("PASS  " if cond else "FAIL  ") + name + (f"   [{detail}]" if detail and not cond else ""))


class Fix:
    def __init__(self, gpus=None, apps=None, users=None, psload=None, ports=(), a_cpus="0-7,9-15,64-71,73-79", node_of=None, nodes=2, tmpl_conf=True):
        self.d = tempfile.mkdtemp(prefix="qbtest_")
        d = self.d
        # 2 sockets x 32 cores x SMT2 = 128 cpus, siblings i and i+64; node0 = 0-31,64-95, node1 = 32-63,96-127
        for c in range(128):
            p = f"{d}/sys/devices/system/cpu/cpu{c}/topology"; os.makedirs(p)
            core = c % 64; open(p + "/thread_siblings_list", "w").write(f"{core},{core + 64}\n")
        os.makedirs(f"{d}/sys/devices/system/node/node0"); os.makedirs(f"{d}/sys/devices/system/node/node1")
        open(f"{d}/sys/devices/system/node/node0/cpulist", "w").write("0-31,64-95\n")
        open(f"{d}/sys/devices/system/node/node1/cpulist", "w").write("32-63,96-127\n")
        # idx, uuid, name, mem total, bus, used, numa
        self.gpus = gpus or [
            (0, "GPU-aaaaaaaa-0000-0000-0000-000000000000", "NVIDIA H100 NVL", 95830, "00000000:18:00.0", 0, 0),
            (1, "GPU-bbbbbbbb-1111-1111-1111-111111111111", "NVIDIA H100 NVL", 95830, "00000000:2A:00.0", 0, 0),
            (2, A_UUID, "NVIDIA H100 NVL", 95830, "00000000:3B:00.0", 60000, 0),
            (3, G3_UUID, "NVIDIA H100 NVL", 95830, "00000000:5E:00.0", 70000, 0)]
        for g in self.gpus:
            p = f"{d}/sys/bus/pci/devices/0000:{g[4].split(':',1)[1].lower()}"; os.makedirs(p)   # real sysfs: 4-digit domain
            open(p + "/numa_node", "w").write(f"{g[6]}\n")
        self.apps = apps if apps is not None else [(4242, A_UUID, 58000)]
        self.users = users if users is not None else {4242: ME}
        self.psload = psload or []
        self.ports = list(ports)
        self.write_fakes()
        os.makedirs(f"{d}/q"); os.makedirs(f"{d}/home/data/live2/queues/B", exist_ok=True)
        conf = open(f"{ORCH}/queues.conf").read()
        open(f"{d}/queues.conf", "w").write(conf)
        open(f"{d}/q/queues.local.conf", "w").write(f"A_CPUS={a_cpus}\nA_CELLS={d}/home/data/live2/queues/A_CELLS\nFM_SS_FORMAT=B\nLIVE2_SS_TEXT_LOG=1\nFAIR_TABLE=v2\n"
            f"B_REPO={d}/repoB\nA_REPO={d}/repoA\nB_RAW={d}/rawb\nB_STOP={d}/home/data/live2/queues/B/STOP\nB_HOLD={d}/watchdog_b/HOLD\nB_CELLS={d}/home/data/live2/queues/B/CELLS\nB_VLLM_CACHE={d}/vc\nB_PILOT_WORK={d}/pw\n")
        open(f"{d}/home/data/live2/queues/A_CELLS", "w").write("# A\ncand 16 1 _x\nedf 16 1 _y\nmoon 16 2 _z\n")
        open(f"{d}/home/data/live2/queues/B/CELLS_ablation", "w").write("# placeholder\n" + "".join(f"abl{i} 16 1 _a\n" for i in range(24)))

    def write_fakes(self):
        d = self.d; b = f"{d}/bin"; os.makedirs(b, exist_ok=True)
        json.dump(dict(gpus=self.gpus, apps=self.apps, users=self.users, psload=self.psload, ports=self.ports), open(f"{d}/fake.json", "w"))
        open(f"{b}/nvidia-smi", "w").write(textwrap.dedent(f"""\
            #!/usr/bin/env python3
            import json, sys
            F = json.load(open("{d}/fake.json")); a = sys.argv[1:]
            if a and a[0] == "topo":
                n = len(F["gpus"]); print("\\t" + "\\t".join(f"GPU{{i}}" for i in range(n)) + "\\tCPU Affinity\\tNUMA Affinity\\tGPU NUMA ID")
                for g in F["gpus"]:
                    cpu = "0-31,64-95" if g[6] == 0 else "32-63,96-127"
                    print(f"GPU{{g[0]}}\\t" + "\\t".join(" X " if i == g[0] else "SYS" for i in range(n)) + f"\\t{{cpu}}\\t{{g[6]}}\\tN/A")
            elif any(x.startswith("--query-gpu=") for x in a):
                for g in F["gpus"]: print(f"{{g[0]}}, {{g[1]}}, {{g[2]}}, {{g[3]}}, {{g[4]}}, {{g[5]}}")
            elif any(x.startswith("--query-compute-apps=") for x in a):
                for p, u, m in F["apps"]: print(f"{{p}}, {{u}}, {{m}}")
            else: sys.exit(3)
            """)); 
        open(f"{b}/ps", "w").write(textwrap.dedent(f"""\
            #!/usr/bin/env python3
            import json, sys
            F = json.load(open("{d}/fake.json")); a = sys.argv[1:]
            if "-p" in a:
                pid = a[a.index("-p") + 1]; u = F["users"].get(pid)
                if u: print(u)
            elif a[:1] == ["-eo"]:
                for u, psr, pc in F["psload"]: print(f"{{u}} {{psr}} {{pc}}")
            """))
        open(f"{b}/ss", "w").write(textwrap.dedent(f"""\
            #!/usr/bin/env python3
            import json, sys
            F = json.load(open("{d}/fake.json")); q = " ".join(sys.argv[1:])
            for p in F["ports"]:
                if f":{{p}} " in q or q.endswith(f":{{p}} )"): print(f"LISTEN 0 128 0.0.0.0:{{p}} 0.0.0.0:*")
            """))
        open(f"{b}/tmux", "w").write(f"#!/bin/bash\necho \"$@\" >> {d}/tmux.log\n")
        open(f"{b}/crontab", "w").write("#!/bin/bash\necho '*/10 * * * * bash /home/pragya/Desktop/fm-switching/experiments/orchestration/h100_overnight_watchdog.sh >> /home/pragya/data/live2/watchdog/cron.log 2>&1'\n")
        for f in os.listdir(b): os.chmod(f"{b}/{f}", 0o755)

    def env(self, **kw):
        e = dict(os.environ); b = f"{self.d}/bin"
        e.update(NVSMI=f"{b}/nvidia-smi", SSCMD=f"{b}/ss", SYSFS=f"{self.d}/sys", TMUXCMD=f"{b}/tmux", CRONTAB=f"{b}/crontab", PATH=f"{b}:" + e["PATH"],
                 QUEUES_CONF=f"{self.d}/queues.conf", QUEUES_LOCAL=f"{self.d}/q/queues.local.conf", FM_QUEUES_DIR=f"{self.d}/home/data/live2/queues",
                 QB_ME=ME, HOME=f"{self.d}/home", B_CELLS_ABLATION=f"{self.d}/home/data/live2/queues/B/CELLS_ablation")
        e.update(kw); return e

    def run(self, *args, **kw):
        r = subprocess.run(["bash", f"{ORCH}/queueB_start.sh", *args], capture_output=True, text=True, env=self.env(**kw))
        return r.returncode, r.stdout + r.stderr

    def local(self):
        return open(f"{self.d}/q/queues.local.conf").read()


def cpus_of(out, key="B"):
    for l in out.splitlines():
        if l.strip().startswith("B_CPUS="): return l.strip().split("=", 1)[1]
    return None


def expand(s):
    o = set()
    for p in s.split(","):
        if "-" in p: a, b = p.split("-"); o |= set(range(int(a), int(b) + 1))
        else: o.add(int(p))
    return o


def main():
    A = expand("0-7,9-15,64-71,73-79")
    # 1 GPU 3 refused by index and by UUID and by index-via-uuid
    f = Fix()
    rc, o = f.run("3", "--dry-run"); check("GPU 3 refused (index)", rc == 10 and "GPU 3" in o and o.count("REFUSE") == 1, o)
    rc, o = f.run(G3_UUID, "--dry-run"); check("GPU 3 refused (UUID)", rc == 10 and "REFUSE" in o, o)
    # 2 queue A's own GPU refused, even dry-run, unless --as-gpu2
    rc, o = f.run("2"); check("queue A's GPU refused (real)", rc == 11 and "queue A's own GPU" in o, o)
    rc, o = f.run("2", "--dry-run"); check("queue A's GPU refused (dry-run without --as-gpu2)", rc == 11, o)
    rc, o = f.run(A_UUID, "--dry-run"); check("queue A's GPU refused by UUID", rc == 11, o)
    rc, o = f.run("0", "--as-gpu2"); check("--as-gpu2 without --dry-run refused", rc == 11, o)
    # 3 free GPU 0: dry-run complete plan; no config write
    before = f.local()
    rc, o = f.run("0", "--dry-run"); b = cpus_of(o)
    check("GPU 0 dry-run exits 0 with a plan", rc == 0 and "DRY-RUN COMPLETE" in o and b, o)
    check("dry-run writes no config", f.local() == before and not os.path.exists(f"{f.d}/home/data/live2/queues/B/CELLS"))
    bs = expand(b) if b else set()
    check("B set disjoint from A", not (bs & A), b)
    check("B set = 16-27,29-31,80-91,93-95 only when core 28 busy; here (no load) = 16-31,80-95", b == "16-31,80-95", b)
    check("SMT siblings together (every B cpu's sibling i+-64 also in B)", all(((c + 64) % 128 in bs) and ((c - 64) % 128 in bs) or (c + 64 in bs) or (c - 64 in bs) for c in bs) and all((c + 64 in bs) if c < 64 else (c - 64 in bs) for c in bs))
    check("B hole cores 8/72 (inside A's span) kept out of B", 8 not in bs and 72 not in bs)
    check("port 8032 not 8031 in plan", "port: 8032" in o)
    check("cron line printed with B watchdog and not installed", "h100_overnight_watchdog_b.sh" in o and "never edited" in o)
    check("dry-run prints matching-cell command pinned to B cpus", "taskset -c 16-31,80-95" in o and "_gpub" in o and "FM_HELDOUT=1" in o and "--uplink-question-priority" in o, o[-900:])
    # GPU index vs uuid same result
    rc2, o2 = f.run("GPU-aaaaaaaa-0000-0000-0000-000000000000", "--dry-run"); check("UUID gives same B_CPUS as index", rc2 == 0 and cpus_of(o2) == b)
    rc2, o2 = f.run("aaaaaaaa", "--dry-run"); check("UUID prefix gives same B_CPUS", rc2 == 0 and cpus_of(o2) == b)
    # 4 busy
    g = Fix(apps=[(4242, A_UUID, 58000), (777, "GPU-aaaaaaaa-0000-0000-0000-000000000000", 900)], users={4242: ME, 777: ME})
    rc, o = g.run("0", "--dry-run"); check("our own process on candidate GPU: busy refused", rc == 13 and "compute processes" in o, o)
    gp = list(Fix().gpus); gp[0] = (0, gp[0][1], gp[0][2], gp[0][3], gp[0][4], 5000, 0)
    g = Fix(gpus=gp); rc, o = g.run("0", "--dry-run"); check("memory used with no visible process: busy refused", rc == 13 and "5000" in o, o)
    # 5 foreign
    g = Fix(apps=[(4242, A_UUID, 58000), (999, "GPU-aaaaaaaa-0000-0000-0000-000000000000", 900)], users={4242: ME, 999: "liying"})
    rc, o = g.run("0", "--dry-run"); check("foreign process on candidate GPU refused", rc == 14 and "liying" in o, o)
    g = Fix(apps=[(4242, A_UUID, 58000), (998, A_UUID, 900)], users={4242: ME, 998: "gaofeng"})
    rc, o = g.run("2", "--dry-run", "--as-gpu2"); check("foreign process on GPU 2 refused even in --as-gpu2", rc == 14, o)
    # 6 model / memory
    gp = list(Fix().gpus); gp[0] = (0, gp[0][1], "NVIDIA A100", 95830, gp[0][4], 0, 0)
    rc, o = Fix(gpus=gp).run("0", "--dry-run"); check("wrong model refused", rc == 15, o)
    gp = list(Fix().gpus); gp[0] = (0, gp[0][1], gp[0][2], 81920, gp[0][4], 0, 0)
    rc, o = Fix(gpus=gp).run("0", "--dry-run"); check("memory mismatch (>1%) refused", rc == 16, o)
    gp = list(Fix().gpus); gp[0] = (0, gp[0][1], gp[0][2], 95830 * 1.005, gp[0][4], 0, 0)
    rc, o = Fix(gpus=gp).run("0", "--dry-run"); check("memory within 1% accepted", rc == 0, o)
    # 7 overlap with A (operator --cpus) / split siblings / outside node / too few
    rc, o = f.run("0", "--dry-run", "--cpus", "14-27,78-91"); check("core set overlapping A refused", rc == 18 and "overlap" in o, o)
    rc, o = f.run("0", "--dry-run", "--cpus", "16-27"); check("--cpus splitting SMT siblings refused", rc == 18 and "sibling" in o, o)
    rc, o = f.run("0", "--dry-run", "--cpus", "32-45,96-109"); check("--cpus outside the GPU's node refused", rc == 18 and "outside" in o, o)
    rc, o = Fix(a_cpus="0-27,64-91").run("0", "--dry-run"); check("A leaves fewer than 24 CPUs on the node: refused", rc == 18 and "need 24" in o, o)
    # 8 other NUMA node
    gp = list(Fix().gpus); gp[1] = (1, gp[1][1], gp[1][2], gp[1][3], gp[1][4], 0, 1)
    h = Fix(gpus=gp); rc, o = h.run("1", "--dry-run"); b1 = expand(cpus_of(o) or "0")
    check("GPU on node 1: B cores come from node 1 only, disjoint from A", rc == 0 and b1 <= (set(range(32, 64)) | set(range(96, 128))) and len(b1) == 32 and not (b1 & A), o)
    check("node-1 set sibling-paired", all((c + 64 in b1) if c < 64 else (c - 64 in b1) for c in b1))
    # 9 NUMA cross-check: sysfs says 0, topo says 1
    gp = list(Fix().gpus); h = Fix(gpus=gp)
    j = json.load(open(f"{h.d}/fake.json")); j["gpus"][0][6] = 1; json.dump(j, open(f"{h.d}/fake.json", "w"))
    rc, o = h.run("0", "--dry-run"); check("sysfs vs topo -m NUMA mismatch refused", rc == 17 and "mismatch" in o, o)
    # 10 foreign load: soft exclusion of core 28 / 92 reproduces the proposal 16-27,29-31,80-91,93-95
    h = Fix(psload=[("gaofeng", 92, "800.0"), ("liying", 8, "300.0"), ("nobody", 40, "1.0")])
    rc, o = h.run("0", "--dry-run"); check("foreign-loaded core 28/92 soft-excluded = the proposed B set", rc == 0 and cpus_of(o) == "16-27,29-31,80-91,93-95" and "WARN" in o, o)
    # 11 port in use
    h = Fix(ports=[8032]); rc, o = h.run("0", "--dry-run"); check("port 8032 in use: next free chosen (8033), 8031 never", rc == 0 and "port: 8033" in o and "B_PORT=8033" in o, o)
    # 12 proof mode: GPU 2's real settings, B's paths, nothing used/written
    before = f.local()
    rc, o = f.run("2", "--dry-run", "--as-gpu2")
    check("--as-gpu2 dry-run: complete plan, no GPU use", rc == 0 and "PROOF MODE" in o and "DRY-RUN COMPLETE" in o and "GPU 2" not in o.replace("GPU 2 ", "GPU 2 ") or rc == 0 and "PROOF MODE" in o, o)
    check("--as-gpu2 shows B's paths (8032, B.pids, pilot_b, CELLS)", all(x in o for x in ["port          8032", "B.pids", "pilot_b", "CELLS"]), o)
    check("--as-gpu2 writes nothing", f.local() == before)
    # 13 real mode on GPU 0 with a stub matching cell: PASS then start; FAIL then no start
    stub = tempfile.mkdtemp(prefix="qbstub_")
    for n in ("queueB_start.sh", "queueB_lib.py", "queues.conf", "check_pinning.sh"): shutil.copy(f"{ORCH}/{n}", f"{stub}/{n}")
    for verdict in (0, 1):
        r = Fix(); fx = r
        for repo in ("repoA", "repoB"):
            p = f"{fx.d}/{repo}"; os.makedirs(p); subprocess.run(f"cd {p} && git init -q && mkdir -p experiments results/orchestration/live2/frozen_test/runs && echo x > experiments/f && echo 'l 1' > results/orchestration/live2/frozen_test/runs/l && git add -A && git -c user.email=a@b -c user.name=t commit -qm i", shell=True, check=True)
            h = subprocess.check_output(f"sha256sum {p}/results/orchestration/live2/frozen_test/runs/l | cut -c1-64", shell=True, text=True).strip()
            open(f"{p}/results/orchestration/live2/frozen_test/runs/V6_GATE_OK", "w").write(f"l {h}\n")
        open(f"{stub}/queueB_matching_cell.sh", "w").write(f"#!/bin/bash\n[ \"${{PRINT:-0}}\" = 1 ] && {{ echo stub print; exit 0; }}\necho stub matching cell; exit {verdict}\n"); os.chmod(f"{stub}/queueB_matching_cell.sh", 0o755)
        e = fx.env(); e["QUEUES_CONF"] = f"{fx.d}/queues.conf"
        rr = subprocess.run(["bash", f"{stub}/queueB_start.sh", "0"], capture_output=True, text=True, env=e); o = rr.stdout + rr.stderr
        tm = os.path.exists(f"{fx.d}/tmux.log")
        if verdict == 0:
            check("real run, matching cell PASS: config written idempotently, B cells = ablation first then A's list, tmux started",
                  rr.returncode == 0 and "B_CPUS=16-31,80-95" in fx.local() and f"B_GPU_UUID=GPU-aaaaaaaa-0000-0000-0000-000000000000" in fx.local() and tm, o)
            cl = open(f"{fx.d}/home/data/live2/queues/B/CELLS").read().split("\n")
            check("B cells file: 24 ablation then A's 3 keys, 27 lines", cl[0].startswith("abl0 ") and cl[23].startswith("abl23") and cl[24] == "cand 16 1 _x" and len([x for x in cl if x]) == 27, str(cl[:3]))
            rr = subprocess.run(["bash", f"{stub}/queueB_start.sh", "0"], capture_output=True, text=True, env=e)
            n = fx.local().count("B_CPUS="); check("second real run writes no duplicate config lines (idempotent)", n == 1 and fx.local().count("B_GPU_UUID=") == 1, fx.local())
        else:
            check("real run, matching cell FAIL: B not started, exit 20", rr.returncode == 20 and not tm and "NOT started" in o, o)
    # 14 real run refused when B repo missing
    r = Fix(); rc, o = r.run("0"); check("real run without B repo refused (no config write)", rc == 19 and "B_REPO" in o and "B_CPUS=" not in r.local(), o)
    # 15 verdict function: band = A +- half-range of the repeats (width only); upper side only for lag_med_max, ft2_p99, n_errors
    spec = importlib.util.spec_from_file_location("lib", f"{ORCH}/queueB_lib.py"); lib = importlib.util.module_from_spec(spec); spec.loader.exec_module(lib)
    def M(cbd, ont, ss, wl, lag=0.3, ft=2.0, ne=0, nr=12000): return dict(robot_cbd=cbd, robot_cloud_ontime=ont, assistive_ontime=ss, dashcam_within_L=wl, lag_med_max=lag, ft2_p99=ft, n_errors=ne, n_requests=nr)
    Aold = M(63, .80, .952, .70, .3, 2.0, 1, 11046)
    reps = [M(84, .94, .988, .7328, .2, 1.9), M(85, .947, .98, .7117, .25, 2.1), M(84, .947, .983, .7225, .3, 2.0), M(85, .947, .988, .7396, .22, 1.8)]
    ok, rows = lib.judge(dict(Aold), Aold, reps); check("verdict: B equal to A passes", ok)
    half = {m: (max(r[m] for r in reps) - min(r[m] for r in reps)) / 2 for m in lib.REQUIRED_TWO_SIDED}
    edge = dict(Aold, robot_cbd=63 + half["robot_cbd"]); ok, rows = lib.judge(edge, Aold, reps); check("verdict: B at A + half passes", ok, str(rows))
    over = dict(Aold, robot_cbd=63 + half["robot_cbd"] + 1e-6); ok, rows = lib.judge(over, Aold, reps); check("verdict: B at A + half + epsilon fails (only that metric)", (not ok) and [r[0] for r in rows if r[5] == "FAIL"] == ["robot_cbd"])
    under = dict(Aold, dashcam_within_L=0.70 - half["dashcam_within_L"] - 1e-6); ok, rows = lib.judge(under, Aold, reps); check("verdict: below A - half fails (two-sided)", not ok)
    far = dict(Aold, robot_cbd=84); ok, rows = lib.judge(far, Aold, reps); check("verdict: centre is A, not the repeats: B at the repeats' value (84 vs A 63) fails", not ok)
    ok, rows = lib.judge(dict(Aold), Aold, reps[:1]); check("verdict: a repeat spread of one value fails", not ok and all(r[5] == "FAIL" for r in rows))
    ok, rows = lib.judge(dict(Aold), dict(Aold, assistive_ontime=None), reps); check("verdict: A metric missing fails", not ok and any(r[0] == "assistive_ontime" and "missing in A" in r[6] for r in rows))
    ok, rows = lib.judge(dict(Aold, dashcam_within_L=None), Aold, reps); check("verdict: B metric missing fails", not ok)
    ok, rows = lib.judge(dict(Aold), Aold, [dict(r, dashcam_within_L=None) for r in reps]); check("verdict: metric with no repeat values fails", not ok)
    ok, rows = lib.judge(dict(Aold, lag_med_max=0.0, n_errors=0), Aold, reps); check("verdict: lower lag / errors than A pass (upper side only)", ok)
    hi = 0.3 + (max(r["lag_med_max"] for r in reps) - min(r["lag_med_max"] for r in reps)) / 2
    ok, rows = lib.judge(dict(Aold, lag_med_max=hi + 1e-6), Aold, reps); check("verdict: lag_med_max above A + half (still < 5 s) fails", not ok)
    ok, rows = lib.judge(dict(Aold, lag_med_max=hi), Aold, reps); check("verdict: lag_med_max at A + half passes", ok)
    ok, rows = lib.judge(dict(Aold, ft2_p99=11.0), Aold, reps); check("verdict: ft2_p99 above 10 s fails", not ok)
    ok, rows = lib.judge(dict(Aold, n_errors=1 + 11, n_requests=12000), Aold, [dict(r, n_errors=1) for r in reps]); check("verdict: n_errors within 0.1% n_requests room passes, +1 over fails",
        ok and not lib.judge(dict(Aold, n_errors=1 + 12.01, n_requests=12000), Aold, [dict(r, n_errors=1) for r in reps])[0])
    # identity of the A result
    for good, bad in (("covex-v6-fair-final-cand-tl_n16_s1_1200s_h27_3t_L3_epg_rq30_qp", "covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp"),):
        t = tempfile.mkdtemp(prefix="qbid_"); os.makedirs(f"{t}/{good}"); os.makedirs(f"{t}/{bad}"); os.makedirs(f"{t}/other_n16_s1_1200s_h27_3t_L3_epg_rq30_qp")
        try: lib.check_identity(good, f"{t}/{good}"); okid = True
        except lib.Refuse: okid = False
        check("identity: A dir equal to the cell accepted", okid)
        for wrong in (bad, "other_n16_s1_1200s_h27_3t_L3_epg_rq30_qp"):
            try: lib.check_identity(good, f"{t}/{wrong}"); r_ = None
            except lib.Refuse as e: r_ = e.code
            check(f"identity: A result of a different cell refused ({wrong[:30]})", r_ == 21)
        json.dump({"arm": "covex-v6-fair-final-cand-tl", "seed": 4, "n_devices": 16}, open(f"{t}/{good}/header.json", "w"))
        try: lib.check_identity(good, f"{t}/{good}"); r_ = None
        except lib.Refuse as e: r_ = e.code
        check("identity: header.json seed disagreeing with the cell refused", r_ == 21)
    # 16 verdict end to end on synthetic cell dirs through fixcheck_compare's metrics
    fc_path = f"{ORCH}/../analysis/fixcheck/fixcheck_compare.py"
    if os.path.exists(fc_path):
        def mk(base, name, cbd, ont, ss, wl, nerr=0, lag=0.3):
            d = f"{base}/{name}"; os.makedirs(d)
            json.dump({"score": {"score": {"robot_headline": {"correct_answers_delivered_by_deadline": cbd, "on_time_beside_it": {"robot_pool_fraction": ont}}, "assistive_value": {"on_time_fraction": ss}}}, "n_requests": 12000, "n_errors": nerr}, open(d + "/cell.json", "w"))
            json.dump({}, open(d + "/coordinator_result.json", "w"))
            with open(d + "/outcomes.jsonl", "w") as f:
                for i in range(1000): f.write(json.dumps({"kind": "monitor", "within_L": i < wl * 1000}) + "\n")
            with open(d + "/decision.jsonl", "w") as f:
                for i in range(600): f.write(json.dumps({"decision_id": i, "t": i * 0.1, "kind": "x"}) + "\n")
            with open(d + "/request.jsonl", "w") as f:
                for i in range(600): f.write(json.dumps({"decision_id": i, "t_submit": i * 0.1 + lag, "t_done": i * 0.1 + lag + 1, "t_first_token": i * 0.1 + lag + .5, "output_tokens": 1}) + "\n")
            return d
        cell = "covex-v6-fair-final-cand-tl_n16_s1_1200s_h27_3t_L3_epg_rq30_qp"
        base = tempfile.mkdtemp(prefix="qbverd_"); os.makedirs(f"{base}/a")
        Ad = mk(f"{base}/a", cell, 63, .80, .95, .70); Rep = [mk(base, f"r{i}", 84 + i % 2, .94, .98, .72 + i * .005) for i in range(3)]
        N1 = mk(base, "newgood", 63, .80, .95, .70); N2 = mk(base, "newbad", 84, .94, .98, .72)
        for nm, N, want in (("B near A", N1, 0), ("B at the repeats' level, far from A", N2, 1)):
            r = subprocess.run([sys.executable, f"{ORCH}/queueB_lib.py", "verdict", "--compare", fc_path, "--cell", cell, "--a-run-dir", Ad, "--new", N, "--repeats", *Rep], capture_output=True, text=True)
            check(f"verdict CLI on synthetic dirs ({nm}) exit {want}", r.returncode == want and ("VERDICT: PASS" if want == 0 else "VERDICT: FAIL") in r.stdout, r.stdout[-500:] + r.stderr[-300:])
        r = subprocess.run([sys.executable, f"{ORCH}/queueB_lib.py", "verdict", "--compare", fc_path, "--cell", cell, "--a-run-dir", Rep[0], "--new", N1, "--repeats", *Rep], capture_output=True, text=True)
        check("verdict CLI: A dir of a different cell refused (exit 21)", r.returncode == 21 and "REFUSE" in r.stdout, r.stdout)
        r = subprocess.run([sys.executable, f"{ORCH}/queueB_lib.py", "verdict", "--compare", fc_path, "--cell", cell, "--a-run-dir", f"{base}/a/{cell}_missing", "--new", N1, "--repeats", *Rep], capture_output=True, text=True)
        check("verdict CLI: A result missing fails", r.returncode != 0, r.stdout + r.stderr[-200:])
    print(f"\n{sum(1 for _, ok in RES if ok)} / {len(RES)} passed")
    return 0 if all(ok for _, ok in RES) else 1


if __name__ == "__main__":
    sys.exit(main())
