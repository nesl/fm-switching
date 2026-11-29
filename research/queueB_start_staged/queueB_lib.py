#!/usr/bin/env python3
"""Helper for queueB_start.sh (second GPU, queue B; GPU-agnostic). Subcommands: plan, verdict, cells.

plan    resolve the GPU, refuse GPU 3 / queue A's GPU / busy / foreign / wrong model / wrong memory, read the NUMA node
        from sysfs (cross-checked with `nvidia-smi topo -m`), derive B's core set, check it against A's, pick a free port.
        Human lines go to stderr, shell assignments (QB_*) to --out. Reads only; writes nothing but --out.
verdict judge a matching cell on scored outcomes against a replicate spread.
cells   build B's own cell list file = ablation keys followed by A's list (deduplicated, order kept).

Hooks for tests (all optional): NVSMI (command), SYSFS (root, default /sys), SSCMD, QB_ME (user name), QB_BUSY_PCPU.
Exit codes: 0 ok; 10 GPU 3; 11 queue A's own GPU; 12 not found / ambiguous; 13 busy; 14 foreign user; 15 model; 16 memory;
17 NUMA; 18 cores; 19 port / state; 21 A result is not the same cell; 2 usage.
"""
import argparse, getpass, importlib.util, json, math, os, re, shlex, subprocess, sys

GPU3_UUID = "GPU-b3c6399e-00c9-2ba7-8bd4-88570c884250"
MODEL = "NVIDIA H100 NVL"
MIN_CPUS = 24
MAX_CORES = 16


class Refuse(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code, self.msg = code, msg


def say(m):
    print(m, file=sys.stderr)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise Refuse(12, f"{' '.join(cmd)} failed rc={r.returncode}: {r.stderr.strip()[:200]}")
    return r.stdout


def cpulist(s):
    out = set()
    for p in s.replace("\n", "").split(","):
        p = p.strip()
        if not p:
            continue
        if "-" in p:
            a, b = p.split("-")
            out |= set(range(int(a), int(b) + 1))
        else:
            out.add(int(p))
    return out


def fmt_cpus(cs):
    cs = sorted(cs)
    out, i = [], 0
    while i < len(cs):
        j = i
        while j + 1 < len(cs) and cs[j + 1] == cs[j] + 1:
            j += 1
        out.append(str(cs[i]) if i == j else f"{cs[i]}-{cs[j]}")
        i = j + 1
    return ",".join(out)


def read(p):
    with open(p) as f:
        return f.read().strip()


# ---------------------------------------------------------------- GPU
def list_gpus(nv):
    rows = run(nv + ["--query-gpu=index,uuid,name,memory.total,pci.bus_id,memory.used", "--format=csv,noheader,nounits"])
    g = []
    for l in rows.strip().splitlines():
        f = [x.strip() for x in l.split(",")]
        if len(f) < 6:
            continue
        g.append(dict(index=int(f[0]), uuid=f[1], name=f[2], mem_total=float(f[3]), bus=f[4], mem_used=float(f[5])))
    return g


def compute_apps(nv):
    r = subprocess.run(nv + ["--query-compute-apps=pid,gpu_uuid,used_memory", "--format=csv,noheader,nounits"], capture_output=True, text=True)
    if r.returncode != 0:
        raise Refuse(12, f"query-compute-apps failed rc={r.returncode}: cannot prove the GPU is free")
    out = []
    for l in r.stdout.strip().splitlines():
        f = [x.strip() for x in l.split(",")]
        if len(f) >= 2 and f[0].isdigit():
            out.append((int(f[0]), f[1]))
    return out


def proc_user(pid):
    r = subprocess.run(["ps", "-o", "user=", "-p", str(pid)], capture_output=True, text=True)
    return r.stdout.strip() or "?"


def resolve(gpus, arg):
    a = arg.strip()
    if re.fullmatch(r"\d+", a):
        if int(a) == 3:
            raise Refuse(10, "GPU 3 is occupied by another user and is never used by queue B")
        m = [g for g in gpus if g["index"] == int(a)]
    else:
        if a == GPU3_UUID:
            raise Refuse(10, "GPU 3 (by UUID) is occupied by another user and is never used by queue B")
        if not a.startswith("GPU-"):
            a = "GPU-" + a
        m = [g for g in gpus if g["uuid"] == a or (len(a) >= 12 and g["uuid"].startswith(a))]
    if len(m) != 1:
        raise Refuse(12, f"GPU [{arg}] matches {len(m)} devices")
    g = m[0]
    if g["uuid"] == GPU3_UUID or g["index"] == 3:
        raise Refuse(10, f"GPU {g['index']} resolves to GPU 3 (occupied by another user): refused")
    return g


# ---------------------------------------------------------------- NUMA / cores
def sysfs_numa(sysfs, bus):
    b = bus.lower()
    cands = [b]
    m = re.fullmatch(r"([0-9a-f]{8}):(.*)", b)
    if m:
        cands.append(m.group(1)[-4:] + ":" + m.group(2))
    for c in cands:
        p = f"{sysfs}/bus/pci/devices/{c}/numa_node"
        if os.path.exists(p):
            return int(read(p)), p
    return None, None


def topo_numa(nv, idx):
    r = subprocess.run(nv + ["topo", "-m"], capture_output=True, text=True)
    if r.returncode != 0:
        return None, None
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    hdr = next((l for l in lines if re.match(r"\s*GPU0\b", l) and "NUMA" in l), None) or next((l for l in lines if "NUMA Affinity" in l), None)
    if not hdr:
        return None, None
    cols = re.split(r"\t+", hdr.strip("\n"))
    cols = [c.strip() for c in cols if c.strip()]
    try:
        ni = cols.index("NUMA Affinity")
        ci = cols.index("CPU Affinity")
    except ValueError:
        return None, None
    for l in lines:
        if l is hdr:
            continue
        f = [c.strip() for c in re.split(r"\t+", l.strip()) if c.strip()]
        if f and f[0] == f"GPU{idx}" and len(f) > ni + 1:
            try:
                return int(f[ni + 1]), f[ci + 1]
            except ValueError:
                return None, f[ci + 1]
    return None, None


def topology(sysfs):
    cpus = sorted(int(m.group(1)) for d in os.listdir(f"{sysfs}/devices/system/cpu") if (m := re.fullmatch(r"cpu(\d+)", d)))
    sib = {}
    for c in cpus:
        p = f"{sysfs}/devices/system/cpu/cpu{c}/topology/thread_siblings_list"
        sib[c] = frozenset(cpulist(read(p))) if os.path.exists(p) else frozenset([c])
    return sib


def cores_of(cpuset, sib):
    return sorted({sib[c] for c in cpuset if c in sib}, key=min)


def busy_foreign_cpus(me):
    thr = float(os.environ.get("QB_BUSY_PCPU", "20"))
    r = subprocess.run(["ps", "-eo", "user=,psr=,pcpu="], capture_output=True, text=True)
    out = {}
    for l in r.stdout.splitlines():
        f = l.split()
        if len(f) == 3 and f[0] != me and f[1].isdigit():
            try:
                if float(f[2]) >= thr:
                    out.setdefault(int(f[1]), []).append(f"{f[0]}:{f[2]}%")
            except ValueError:
                pass
    return out


def derive_cores(node_cpus, a_cpus, sib, me, override=None):
    warn = []
    node_cores = [c for c in cores_of(node_cpus, sib) if c <= node_cpus]
    for c in cores_of(node_cpus, sib):
        if not c <= node_cpus:
            warn.append(f"core {fmt_cpus(c)} has a sibling outside the node: dropped")
    a_cores = {c for c in cores_of(a_cpus, sib)}
    a_touch = {c for c in node_cores if c & a_cpus}
    for c in a_cores:
        if c & a_cpus != c:
            warn.append(f"A's set splits the core {fmt_cpus(c)}: the whole core is kept out of B")
    if override is not None:
        ov = cpulist(override)
        bad = [c for c in cores_of(ov, sib) if not c <= ov]
        if bad:
            raise Refuse(18, f"--cpus {override} splits SMT sibling pairs {[fmt_cpus(b) for b in bad]}")
        if not ov <= node_cpus:
            raise Refuse(18, f"--cpus {override} has CPUs {fmt_cpus(ov - node_cpus)} outside the GPU's NUMA node")
        if ov & a_cpus:
            raise Refuse(18, f"B cores {fmt_cpus(ov)} overlap queue A's set on {fmt_cpus(ov & a_cpus)}")
        return ov, warn, []
    holes = set()
    if a_cores:
        ids = [min(c) for c in node_cores]
        lo = min(min(c) for c in a_cores if c in node_cores) if any(c in node_cores for c in a_cores) else None
        hi = max(min(c) for c in a_cores if c in node_cores) if lo is not None else None
        if lo is not None:
            holes = {c for c in node_cores if c not in a_touch and lo < min(c) < hi}
    free = [c for c in node_cores if c not in a_touch and c not in holes]
    note = []
    if holes:
        note.append(f"cores inside A's span that A left out (somebody else's job): {fmt_cpus(set().union(*holes))}: kept out of B")
    busy = busy_foreign_cpus(me)
    soft = [c for c in free if any(x in busy for x in c)]
    if soft:
        warn.append("other users' jobs seen on " + ", ".join(f"cpu{x} {'/'.join(busy[x])}" for x in sorted(busy) if any(x in c for c in soft)))
        keep = [c for c in free if c not in soft]
        if len(set().union(*keep)) >= MIN_CPUS if keep else False:
            free = keep
            note.append(f"cores with foreign load kept out of B (soft, they wander): {fmt_cpus(set().union(*soft))}")
        else:
            warn.append("not enough cores left after the soft exclusion: foreign-loaded cores kept in B")
    free = free[:MAX_CORES]
    b = set().union(*free) if free else set()
    if len(b) < MIN_CPUS:
        raise Refuse(18, f"only {len(b)} CPUs ({fmt_cpus(b)}) left for B on this node after excluding A's set; need {MIN_CPUS}")
    if b & a_cpus:
        raise Refuse(18, f"B cores overlap A on {fmt_cpus(b & a_cpus)}")
    return b, warn, note


# ---------------------------------------------------------------- plan
def sh_conf(conf, local):
    """Values of the queue variables as the scripts see them (queues.conf then queues.local.conf)."""
    names = "A_GPU_UUID A_CPUS A_CELLS A_REPO A_PORT B_REPO B_GPU_UUID B_PORT B_CPUS B_RAW B_LOGNAME B_HOLD B_STOP B_PILOT_OUT B_PILOT_WORK B_VLLM_CACHE B_CELLS B_SESSION FM_SS_FORMAT LIVE2_SS_TEXT_LOG FAIR_TABLE".split()
    script = f'. {shlex.quote(conf)} >/dev/null 2>&1; ' + "; ".join(f'echo "{n}=${{{n}:-}}"' for n in names)
    env = dict(os.environ)
    env["QUEUES_LOCAL"] = local
    out = subprocess.run(["bash", "-c", script], capture_output=True, text=True, env=env).stdout
    d = {}
    for l in out.splitlines():
        k, _, v = l.partition("=")
        d[k] = v
    return d


def free_port(ss, want, avoid):
    def used(p):
        r = subprocess.run(ss + ["-ltn", f"( sport = :{p} )"], capture_output=True, text=True)
        return f":{p} " in r.stdout or f":{p}\n" in r.stdout
    for p in [want] + list(range(8033, 8100)):
        if p in avoid:
            continue
        if not used(p):
            return p
    raise Refuse(19, "no free port in 8032, 8033-8099")


def cmd_plan(a):
    nv = shlex.split(os.environ.get("NVSMI", "nvidia-smi"))
    ss = shlex.split(os.environ.get("SSCMD", "ss"))
    sysfs = os.environ.get("SYSFS", "/sys")
    me = os.environ.get("QB_ME") or getpass.getuser()
    conf = os.environ["QUEUES_CONF"]
    local = os.environ.get("QUEUES_LOCAL", os.path.expanduser("~/data/live2/queues/queues.local.conf"))
    c = sh_conf(conf, local)
    out = {}
    if re.fullmatch(r"\d+", a.gpu.strip()) and int(a.gpu) == 3:
        raise Refuse(10, "GPU 3 is occupied by another user and is never used by queue B")
    gpus = list_gpus(nv)
    a_uuid = c["A_GPU_UUID"]
    ga = next((g for g in gpus if g["uuid"] == a_uuid), None)
    if ga is None:
        raise Refuse(12, f"queue A's GPU {a_uuid} is not in nvidia-smi: cannot compare model and memory")
    g = resolve(gpus, a.gpu)
    is_a = g["uuid"] == a_uuid
    if is_a and not a.as_gpu2:
        raise Refuse(11, f"GPU {g['index']} is queue A's own GPU ({a_uuid}): refused (proof mode is --dry-run --as-gpu2)")
    if a.as_gpu2 and not (is_a and a.dry_run):
        raise Refuse(11, "--as-gpu2 is only valid together with --dry-run and queue A's own GPU")
    say(f"gpu: index {g['index']} {g['uuid']} {g['name']} {g['mem_total']:.0f} MiB bus {g['bus']} used {g['mem_used']:.0f} MiB" + ("  [PROOF MODE: queue A's GPU, no GPU use]" if is_a else ""))
    apps = [(p, u) for p, u in compute_apps(nv) if u == g["uuid"]]
    foreign = [(p, proc_user(p)) for p, _ in apps]
    foreign = [(p, u) for p, u in foreign if u != me]
    if foreign:
        raise Refuse(14, f"GPU {g['index']} is used by another user: {', '.join(f'pid {p} user {u}' for p, u in foreign)}")
    if not is_a:
        if apps:
            raise Refuse(13, f"GPU {g['index']} has compute processes (ours): pids {[p for p, _ in apps]}")
        lim = float(os.environ.get("MEM_FREE_MAX_MIB", "32"))
        if g["mem_used"] >= lim:
            raise Refuse(13, f"GPU {g['index']} holds {g['mem_used']:.0f} MiB (limit {lim:.0f} MiB) with no visible process: busy")
        say(f"free: 0 compute processes, {g['mem_used']:.0f} MiB used (< {lim:.0f})")
    else:
        say(f"proof mode: {len(apps)} of our own queue-A processes on this GPU are not foreign; 0 foreign; busy test skipped")
    if g["name"] != MODEL or g["name"] != ga["name"]:
        raise Refuse(15, f"model [{g['name']}] differs from queue A's [{ga['name']}] / required [{MODEL}]")
    if abs(g["mem_total"] - ga["mem_total"]) > 0.01 * ga["mem_total"]:
        raise Refuse(16, f"memory.total {g['mem_total']:.0f} MiB differs from queue A's {ga['mem_total']:.0f} MiB by more than 1%")
    say(f"same model and memory as queue A's GPU ({ga['name']}, {ga['mem_total']:.0f} vs {g['mem_total']:.0f} MiB)")
    node, path = sysfs_numa(sysfs, g["bus"])
    tnode, tcpu = topo_numa(nv, g["index"])
    if node is None:
        raise Refuse(17, f"no numa_node file under {sysfs}/bus/pci/devices for bus {g['bus']}")
    if node < 0:
        if tnode is None or tnode < 0:
            raise Refuse(17, f"sysfs numa_node is -1 and `nvidia-smi topo -m` gives no NUMA affinity: cannot place B")
        say(f"WARN sysfs numa_node = -1 ({path}); using topo -m NUMA {tnode}")
        node = tnode
    elif tnode is not None and tnode != node:
        raise Refuse(17, f"NUMA mismatch: sysfs {path} says {node}, `nvidia-smi topo -m` says {tnode}")
    elif tnode is None:
        say("WARN `nvidia-smi topo -m` gave no NUMA affinity for this GPU: sysfs alone")
    node_cpus = cpulist(read(f"{sysfs}/devices/system/node/node{node}/cpulist"))
    if tcpu and cpulist(tcpu) != node_cpus:
        say(f"WARN topo CPU affinity {tcpu} differs from node{node} cpulist {fmt_cpus(node_cpus)}")
    say(f"numa: node {node} ({path}); topo -m {tnode}; node CPUs {fmt_cpus(node_cpus)}")
    a_cpus = cpulist(c["A_CPUS"]) if re.fullmatch(r"[0-9,\-]+", c["A_CPUS"] or "") else None
    if not a_cpus:
        raise Refuse(18, f"A_CPUS is unset / FILL [{c['A_CPUS']}]: fill it in queues.local.conf first")
    sib = topology(sysfs)
    b_cpus, warn, note = derive_cores(node_cpus, a_cpus, sib, me, a.cpus)
    for w in warn:
        say("WARN " + w)
    for n in note:
        say("note: " + n)
    say(f"cores: A {fmt_cpus(a_cpus)} (node {'same' if a_cpus <= node_cpus else 'other/partly other'}) ; B {fmt_cpus(b_cpus)} ({len(b_cpus)} CPUs, {len(cores_of(b_cpus, sib))} cores, sibling pairs together, disjoint from A)")
    default_port = int(c["B_PORT"] or 8032)
    port = free_port(ss, default_port, {int(c["A_PORT"] or 8031)})
    say(f"port: {port}" + ("" if port == default_port else f" (queues.conf default {default_port} is in use)"))
    out.update(QB_GPU_INDEX=g["index"], QB_GPU_UUID=g["uuid"], QB_BUS=g["bus"], QB_NODE=node, QB_B_CPUS=fmt_cpus(b_cpus), QB_A_CPUS=fmt_cpus(a_cpus), QB_PORT=port, QB_DEFAULT_PORT=default_port)
    with open(a.out, "w") as f:
        for k, v in out.items():
            f.write(f"{k}={shlex.quote(str(v))}\n")
    return 0


# ---------------------------------------------------------------- verdict
REQUIRED_TWO_SIDED = ["robot_cbd", "robot_cloud_ontime", "assistive_ontime", "dashcam_within_L"]
REQUIRED_UPPER = ["lag_med_max", "ft2_p99", "n_errors"]
LAG_MAX_S, FT2_MAX_S = 5.0, 10.0


def judge(new, a, repeats, req2=REQUIRED_TWO_SIDED, reqU=REQUIRED_UPPER):
    """Rule (user amendment): CENTRE = queue A's own result `a` for the SAME cell; WIDTH = half = (max - min) / 2 of the same-code
    replicate values `repeats` per metric (width only, never the centre); band = [a - half, a + half].
    Two-sided (must lie in the band): robot_cbd, robot_cloud_ontime, assistive_ontime, dashcam_within_L.
    One-sided (upper side of the same A-centred band, lower is better): lag_med_max (also < 5 s absolute), ft2_p99 (also < 10 s
    absolute), n_errors (+ 0.1 percent of B's n_requests of room).  A missing value in B or A, or fewer than 2 repeat values, FAILS.
    Returns (ok, rows)."""
    rows, ok = [], True
    for m in req2 + reqU:
        reps = [r.get(m) for r in repeats if r.get(m) is not None]
        A, b = a.get(m), new.get(m)
        if b is None or A is None or len(reps) < 2:
            why = "unjudged: missing in B" if b is None else "unjudged: missing in A" if A is None else f"unjudged: {len(reps)} repeat value(s), need 2"
            rows.append((m, b, A, reps, None, "FAIL", why)); ok = False; continue
        half = (max(reps) - min(reps)) / 2.0
        if m in reqU:
            hi = A + half + (0.001 * (new.get("n_requests") or 0) if m == "n_errors" else 0.0)
            passed = b <= hi
            lim = {"lag_med_max": LAG_MAX_S, "ft2_p99": FT2_MAX_S}.get(m)
            if lim is not None and not b < lim:
                passed = False
            rows.append((m, b, A, reps, (None, hi), "PASS" if passed else "FAIL", "upper side of A-centred band" + (f", absolute < {lim}" if lim else "")))
        else:
            lo, hi = A - half, A + half
            passed = lo <= b <= hi
            rows.append((m, b, A, reps, (lo, hi), "PASS" if passed else "FAIL", "A +- half-range of repeats"))
        ok = ok and passed
    return ok, rows


def lag_ft2(d, fc):
    rq = fc.rows(d + "/request.jsonl") or []
    dec = fc.rows(d + "/decision.jsonl") or []
    t0 = {}
    for r in dec:
        t0.setdefault(r.get("decision_id"), r.get("t"))
    lag, ft = {}, []
    for r in rq:
        ts, td, tf = r.get("t_submit"), r.get("t_done"), r.get("t_first_token")
        if tf is not None and td is not None and (r.get("output_tokens") or 99) <= 2 and not r.get("abandoned"):
            ft.append(td - tf)
        t = t0.get(r.get("decision_id"))
        if t is not None and ts is not None:
            lag.setdefault(int(ts // 60), []).append(ts - t)
    med = [fc.q(v, .5) for _, v in sorted(lag.items())]
    return (max(med) if med else None), fc.q(ft, .99)


def load_fc(path):
    spec = importlib.util.spec_from_file_location("fixcheck_compare", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cell_metrics(d, fc):
    m = fc.metrics(d)
    m.pop("_by_kind", None)
    m["lag_med_max"], m["ft2_p99"] = lag_ft2(d, fc)
    return m


def check_identity(cell, a_dir):
    """The A result must be the SAME cell: directory name equals the cell name, and header.json (if present) agrees on arm / seed / n."""
    if os.path.basename(a_dir.rstrip("/")) != cell:
        raise Refuse(21, f"A run dir [{a_dir}] is not the cell [{cell}] (different arm / seed / format / tag): refused")
    m = re.fullmatch(r"(.+)_n(\d+)_s(\d+)_1200s_h27_3t(_.*)", cell)
    hp = os.path.join(a_dir, "header.json")
    if m and os.path.exists(hp):
        try:
            h = json.load(open(hp))
        except Exception:
            raise Refuse(21, f"{hp} unreadable")
        for k, v in (("arm", m.group(1)), ("seed", int(m.group(3))), ("n_devices", int(m.group(2)))):
            if k in h and h[k] != v:
                raise Refuse(21, f"A header.json {k}={h[k]} != cell {k}={v}: refused")
        want = "B" if int(m.group(3)) in (1, 2, 3, 8) else None
        for k in ("ss_format", "fm_ss_format"):
            if want and k in h and h[k] not in (want, "B"):
                raise Refuse(21, f"A header.json {k}={h[k]} is not format {want}: refused")


def cmd_verdict(a):
    check_identity(a.cell, a.a_run_dir)
    fc = load_fc(a.compare)
    new = cell_metrics(a.new, fc)
    A = cell_metrics(a.a_run_dir, fc)
    reps = [cell_metrics(r, fc) for r in a.repeats if os.path.isdir(r)]
    missing = [r for r in a.repeats if not os.path.isdir(r)]
    ok, rows = judge(new, A, reps)
    print(f"matching-cell verdict on SCORED OUTCOMES (not decision-log agreement)\n  cell            : {a.cell}\n  A result (centre): {a.a_run_dir}\n  NEW (GPU-B)     : {a.new}\n  repeats (width only): {len(reps)} ({', '.join(a.repeats)})" + (f"\n  repeats MISSING : {missing}" if missing else ""))
    print("  rule: band = A +- half, half = (max-min)/2 of the same-code repeats per metric; upper side only for lag_med_max (<5 s), ft2_p99 (<10 s), n_errors (+0.1% of n_requests)")
    for m, b, Av, reps_, iv, v, why in rows:
        ivs = "" if iv is None else (f"<= {iv[1]:.4g}" if iv[0] is None else f"[{iv[0]:.4g}, {iv[1]:.4g}]")
        print(f"  {v:4s} {m:20s} B={b} A={Av} repeats={[round(x, 4) if isinstance(x, float) else x for x in reps_]} {ivs} ({why})")
    print(f"VERDICT: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


# ---------------------------------------------------------------- cells
def cmd_cells(a):
    seen, out = set(), []
    for f in (a.ablation, a.a_cells):
        if not f or not os.path.exists(f):
            continue
        for l in open(f):
            k = " ".join(l.split()[:4])
            if not l.strip() or l.lstrip().startswith("#") or k in seen:
                continue
            seen.add(k)
            out.append(k)
    tmp = a.out + ".tmp"
    with open(tmp, "w") as f:
        f.write("\n".join(out) + ("\n" if out else ""))
    os.replace(tmp, a.out)
    n_abl = sum(1 for l in open(a.ablation) if l.strip() and not l.lstrip().startswith("#")) if a.ablation and os.path.exists(a.ablation) else 0
    print(f"{a.out}: {len(out)} keys ({n_abl} ablation first, then A's list {a.a_cells})")
    return 0


def main():
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("plan"); q.add_argument("--gpu", required=True); q.add_argument("--dry-run", action="store_true"); q.add_argument("--as-gpu2", action="store_true"); q.add_argument("--cpus"); q.add_argument("--out", required=True)
    v = s.add_parser("verdict"); v.add_argument("--cell", required=True); v.add_argument("--a-run-dir", required=True); v.add_argument("--new", required=True); v.add_argument("--repeats", nargs="*", default=[]); v.add_argument("--compare", required=True)
    c = s.add_parser("cells"); c.add_argument("--ablation"); c.add_argument("--a-cells"); c.add_argument("--out", required=True)
    a = p.parse_args()
    try:
        return {"plan": cmd_plan, "verdict": cmd_verdict, "cells": cmd_cells}[a.cmd](a)
    except Refuse as e:
        print(f"REFUSE: {e.msg}")
        return e.code


if __name__ == "__main__":
    sys.exit(main())
