"""D355 item 3 writer tests. usage: tests_writer.py WORKTREE"""
import sys, os, json, random, subprocess, signal, time, tempfile, textwrap
from pathlib import Path
T = Path(sys.argv[1]).resolve(); L = T / "experiments/orchestration/live2"
sys.path.insert(0, str(L))
import schema as SC
PY = sys.executable
ok = True
def chk(name, cond, extra=""):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name, extra)
tmp = Path(tempfile.mkdtemp(prefix="d355w_", dir="/dev/shm"))
rng = random.Random(3)
def rnd_belief():
    return {f: {"s%d_é\"\\" % i: rng.randint(0, 40000) for i in range(rng.randint(0, 6))}
            for f in ("gpu_tokens_by_session", "host_tokens_by_session", "cold_tokens_by_session")}
# a) spliced bytes == plain bytes
w1 = SC.JsonlWriter(tmp / "a.jsonl"); w2 = SC.JsonlWriter(tmp / "b.jsonl", buffering=SC.DECISION_BUF)
for i in range(500):
    b = rnd_belief()
    rec = SC.DecisionRecord(t=round(rng.random() * 100, 6), arm="xé", arm_version="v", decision_id="d%d" % i, kind="state_action",
                            belief=b, traffic_mix={"b": 1, "a": rng.randint(0, 9)}, note=rng.choice([None, "session=s1", "@@d355_splice@@", "☃"]),
                            mu=rng.choice([None, 0.1, 1e-7, 3.0]), desired_tier=rng.choice(["gpu", "host", None]))
    w1.write(rec)
    w2.write_spliced(SC.DecisionRecord(**{**SC.as_dict(rec), "belief": None}), "belief", SC.dumps_field(b))
w1.close(); w2.close()
chk("a) 500 random rows: write_spliced bytes == write bytes (incl. unicode, quotes, marker-collision note)",
    (tmp / "a.jsonl").read_bytes() == (tmp / "b.jsonl").read_bytes(), "bytes=%d" % (tmp / "a.jsonl").stat().st_size)
# b) buffering semantics
w = SC.JsonlWriter(tmp / "c.jsonl", buffering=SC.DECISION_BUF); row = {"k": "x" * 5000}
sizes = []
for i in range(5):
    w.write(row); sizes.append((tmp / "c.jsonl").stat().st_size)
chk("b1) default buffer: 5 x 5 KB rows not yet on disk (size 0 until 1 MiB or close)", sizes == [0] * 5, str(sizes))
w.close(); chk("b2) close() flushes all rows", (tmp / "c.jsonl").stat().st_size == 5 * len(json.dumps(row, sort_keys=True) + "\n"))
w = SC.JsonlWriter(tmp / "d.jsonl", buffering=1); w.write(row)
chk("b3) buffering=1 (LIVE2_DECISION_BUF=0 path) writes each row immediately", (tmp / "d.jsonl").stat().st_size > 5000); w.close()
r = subprocess.run([PY, "-I", "-c", "import sys; sys.path.insert(0, %r); import schema as S; print(S.DECISION_BUF)" % str(L)], env=dict(os.environ, LIVE2_DECISION_BUF="0"), capture_output=True, text=True)
chk("b4) env LIVE2_DECISION_BUF=0 -> DECISION_BUF 1 (line buffering; text I/O cannot be unbuffered)", r.stdout.strip() == "1", r.stdout.strip())
for v in ("0", "1", "-5", "4096"):
    r = subprocess.run([PY, "-I", "-c", "import sys; sys.path.insert(0, %r); import schema as S; w = S.JsonlWriter(%r, buffering=S.DECISION_BUF); print(S.DECISION_BUF)" % (str(L), str(tmp / "z.jsonl"))], env=dict(os.environ, LIVE2_DECISION_BUF=v), capture_output=True, text=True)
    chk("b5) LIVE2_DECISION_BUF=%s opens a writer without error" % v, r.returncode == 0, r.stdout.strip() + r.stderr.strip()[-80:])
# c) signals
child = textwrap.dedent('''
    import sys, os, time
    sys.path.insert(0, %r)
    import schema as S
    w = S.JsonlWriter(%r, buffering=S.DECISION_BUF)
    for i in range(300): w.write({"i": i, "pad": "p" * 1000})
    open(%r, "w").write("ready")
    mode = sys.argv[1]
    if mode == "normal": pass
    elif mode == "exc": raise RuntimeError("boom")
    elif mode == "sysexit": sys.exit(3)
    else: time.sleep(60)
''')
def run_mode(mode, sig=None):
    tag = "%s_%s" % (mode, sig.name if sig else "none"); f = tmp / ("s_%s.jsonl" % tag); rd = tmp / ("ready_%s" % tag)
    p = subprocess.Popen([PY, "-I", "-c", child % (str(L), str(f), str(rd)), mode], stderr=subprocess.DEVNULL)
    if sig is not None:
        for _ in range(200):
            if rd.exists(): break
            time.sleep(0.05)
        p.send_signal(sig)
    p.wait()
    lines = f.read_bytes().split(b"\n")
    full = [x for x in lines[:-1]]
    ok_json = all(json.loads(x)["i"] == k for k, x in enumerate(full))
    return len(full), ok_json, lines[-1] == b""
for mode, sig in (("normal", None), ("exc", None), ("sysexit", None), ("sleep", signal.SIGINT), ("sleep", signal.SIGTERM), ("sleep", signal.SIGKILL)):
    n, okj, endnl = run_mode(mode, sig)
    exp = 300 if sig != signal.SIGKILL else None
    chk("c) child %s%s: %d/300 rows on disk, every row complete json, ends with newline=%s" % (mode, "" if sig is None else " + " + sig.name, n, endnl),
        (n == 300 and okj and endnl) if sig != signal.SIGKILL else (okj and n < 300), "(SIGKILL: loss by design, <= one buffer)" if sig == signal.SIGKILL else "")
# d) multiprocessing spawn child terminated by parent terminate() (procsplit path)
mp_script = textwrap.dedent('''
    import sys, time, multiprocessing as mp
    sys.path.insert(0, %r)
    def target(path, rd):
        import schema as S
        w = S.JsonlWriter(path, buffering=S.DECISION_BUF)
        for i in range(300): w.write({"i": i, "pad": "p" * 1000})
        open(rd, "w").write("ready"); time.sleep(60)
    if __name__ == "__main__":
        import os
        ctx = mp.get_context("spawn"); p = ctx.Process(target=target, args=(%r, %r), daemon=True); p.start()
        while not os.path.exists(%r): time.sleep(0.05)
        p.terminate(); p.join(10); print("exitcode", p.exitcode)
''')
f = tmp / "mp.jsonl"; rd = tmp / "mp_ready"
(tmp / "mpmain.py").write_text(mp_script % (str(L), str(f), str(rd), str(rd)))
r = subprocess.run([PY, "-I", str(tmp / "mpmain.py")], capture_output=True, text=True, timeout=60)
n = len(f.read_bytes().split(b"\n")) - 1
chk("d) spawn child + proc.terminate() (procsplit __exit__ path): %d/300 rows, %s" % (n, r.stdout.strip()), n == 300)
print("ALL PASS" if ok else "SOME FAIL"); sys.exit(0 if ok else 1)
