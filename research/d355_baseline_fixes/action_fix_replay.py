"""D355 item 3 replay: a synthetic session-action stream with cell 9's shape driven through the REAL
Live2Coordinator._enact / _log_decision / _belief_prefix_record / JsonlWriter (dry_run=False, real Logs).
usage: replay.py TREE OUTDIR N_SESS N_EPOCHS CONTEND(0|1) [EVICT_RATE] [SEED] [TOUCH(0|1)]"""
import sys, os, time, json, random, threading, hashlib, types, gzip
from pathlib import Path
tree, outdir, NS, NE, CONTEND = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
EVR = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
SEED = int(sys.argv[7]) if len(sys.argv) > 7 else 1
TOUCH = int(sys.argv[8]) if len(sys.argv) > 8 else 1
T = Path(tree).resolve()
L = T / "experiments/orchestration/live2"
for q in (L, L / "hybrid", L / "fleet", L / "v5", T / "experiments/orchestration/baselines",
          T / "experiments/orchestration/baselines/reconstructed", T / "experiments/orchestration/sim",
          T / "experiments/lib", T / "experiments/dashcam"):
    sys.path.insert(0, str(q))
import arms as A, cstate as CS, schema as SC
import coordinator as CO
from coordinator import Live2Coordinator, Logs
GPU_KV, HOST_GIB, HOST_TOK = 62_944, 27.0, 48_000
DUMMY = os.environ["DUMMY_PNG"]
CO.Live2Coordinator._path = lambda self, ref: (Path(DUMMY) if ref is not None else None)

class _Fut:
    def result(self, *a): return {}
class FakeBE:
    def submit_live2(self, sub): return _Fut()
    def close(self): pass

outdir.mkdir(parents=True, exist_ok=True)
arm = A.make_arm("covex-v6-fair-final-cand-tl")
arm.live2_configure(gpu_kv_tokens=GPU_KV, host_tier_gib=HOST_GIB, host_tier_tokens=HOST_TOK, targets=CS.TARGETS)
logs = Logs(outdir).open()
co = Live2Coordinator(arm, FakeBE(), [], gpu_kv_tokens=GPU_KV, host_tier_gib=HOST_GIB, host_tier_tokens=HOST_TOK,
                      upload_mode="A", window_s=60.0, drain_s=5.0, seed=4, logs=logs, run_tag="x", dry_run=False)
co._touch_requests = bool(TOUCH)
if os.environ.get("PERTURB") == "1":
    _ctr = [0]
    def _mut(co_, tag):
        _ctr[0] += 1
        k = sorted(co_.st.sessions)[(_ctr[0] * 7 + len(tag)) % len(co_.st.sessions)]
        x = co_.st.sessions[k]
        x.built_tokens = (x.built_tokens + 500 + _ctr[0]) % (x.est_tokens + 1)
        tier = ("gpu", "host", "cold")[_ctr[0] % 3]
        x.belief = {"gpu": 0.0, "host": 0.0, "cold": 0.0}; x.belief[tier] = 1.0
    _st0 = CO.Live2Coordinator._submit_touch
    def _st(self, *a, **k):
        r = _st0(self, *a, **k); _mut(self, "touch"); return r
    CO.Live2Coordinator._submit_touch = _st
    _ab0 = CO.Live2Coordinator._advance_build
    def _ab(self, *a, **k):
        r = _ab0(self, *a, **k); _mut(self, "build"); return r
    CO.Live2Coordinator._advance_build = _ab
co.st.budget.gpu_seconds = 1e9
rng = random.Random(SEED)
ND = 16
for i in range(ND):
    co.st.devices["rob%02d" % i] = CS.DeviceRec(device_id="rob%02d" % i, type="robot", uplink_mbps=20.0, rtt_ms=40.0,
                                                start_t=0.0, salt="salt%02d" % i)
sids = []
for i in range(NS):
    sid = "s%03d" % i
    est = rng.randint(2000, 30000)
    tier = rng.choice(["gpu", "host", "cold"])
    belief = {"gpu": 0.0, "host": 0.0, "cold": 0.0}; belief[tier] = 1.0
    nfr = max(est // 90, 4)
    co.st.sessions[sid] = CS.SessionRec(session_id=sid, device_id="rob%02d" % (i % ND), est_tokens=est,
                                        built_tokens=rng.choice([0, 1024, est]), belief=belief,
                                        frames=["%s_f%d" % (sid, k) for k in range(nfr)])
    sids.append(sid)
# cell 9 mix: OFFLOAD 1,166,775 / KEEP 47,232 / MATERIALIZE 14,404 of 1,228,411
W = (("OFFLOAD_TO_HOST", 1166775), ("KEEP_GPU_WARM", 47232), ("MATERIALIZE", 14404))
if os.environ.get("MIX") == "cell10":
    W = (("OFFLOAD_TO_HOST", 972976), ("KEEP_GPU_WARM", 42174), ("MATERIALIZE", 456))
acts, wts = [w[0] for w in W], [w[1] for w in W]
stream = []
for e in range(NE):
    ep = []
    for sid in sids:
        a = "EVICT" if rng.random() < EVR else rng.choices(acts, wts)[0]
        ep.append(types.SimpleNamespace(session_id=sid, action=a, target_tokens=None, slice_tokens=1024))
    stream.append(ep)
n_act = NE * NS

stop = [False]
def spin():
    x = 0
    while not stop[0]:
        x += 1
if CONTEND:
    th = threading.Thread(target=spin, daemon=True); th.start()
    time.sleep(0.2)
w0 = time.perf_counter(); c0 = time.thread_time(); p0 = time.process_time()
for e, ep in enumerate(stream):
    t = round(e * 0.1, 6)
    co.st.now = t
    act = types.SimpleNamespace(streams=[], sessions=ep, recall=[], notes={})
    co._enact(act, t, 1.234)
wall = time.perf_counter() - w0; cpu = time.thread_time() - c0; pcpu = time.process_time() - p0
stop[0] = True
n_aband = co.write_abandoned_requests({})
t_close0 = time.perf_counter()
logs.close()
close_s = time.perf_counter() - t_close0
files = {}
for f in sorted(outdir.iterdir()):
    h = hashlib.sha256(); n = 0
    with open(f, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk); n += len(chunk)
    files[f.name] = [h.hexdigest(), n]
nrows = {f.name: sum(1 for _ in open(f, "rb")) for f in outdir.iterdir()}
res = dict(tree=str(T.name), buf=getattr(SC, "DECISION_BUF", 1), memo=getattr(SC, "BELIEF_MEMO", False), n_sessions=NS,
           n_epochs=NE, n_actions=n_act, contend=CONTEND, wall_s=round(wall, 4), thread_cpu_s=round(cpu, 4),
           process_cpu_s=round(pcpu, 4), wall_us_per_action=round(1e6 * wall / n_act, 2),
           thread_cpu_us_per_action=round(1e6 * cpu / n_act, 2), close_s=round(close_s, 4),
           counts={k: v for k, v in sorted(co.counts.items())}, n_dec=co.n_dec, n_req=co.n_req, abandoned=n_aband,
           files=files, rows=nrows,
           final_state=hashlib.sha256(json.dumps({k: [s.est_tokens, s.built_tokens, s.belief, s.desired_tier, sorted(s.sent_bytes_for)]
                                                  for k, s in co.st.sessions.items()}, sort_keys=True).encode()).hexdigest()[:16],
           budget=round(co.st.budget.spent_gpu_seconds, 6))
(outdir.parent / (outdir.name + ".res.json")).write_text(json.dumps(res, indent=1))
print(json.dumps({k: v for k, v in res.items() if k not in ("files", "counts")}))
