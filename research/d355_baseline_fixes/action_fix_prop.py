import subprocess, json, sys, os, random, itertools
from concurrent.futures import ThreadPoolExecutor
D = "/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/d355_action"
PY = "/home/pragya/miniconda3/envs/fmtk/bin/python"
env0 = dict(os.environ, DUMMY_PNG=D + "/../b0_dummy.png")
r = random.Random(355)
cfgs = []
for i in range(int(sys.argv[2])):
    cfgs.append(dict(i=i, ns=r.randint(1, 40), ne=r.randint(2, 8), evr=r.choice([0, 0.02, 0.1, 0.3]), seed=r.randint(1, 10**6),
                     touch=r.choice([0, 1]), perturb=r.choice(["0", "1"])))
trees = sys.argv[1].split(",")
cpus = ["12", "13", "14", "15"]
def run(job):
    c, t = job
    out = f"/dev/shm/d355/p_{t}_{c['i']}"
    env = dict(env0, PERTURB=c["perturb"])
    subprocess.run(["taskset", "-c", cpus[c["i"] % 4], PY, "-I", D + "/replay.py", f"{D}/{t}", out, str(c["ns"]), str(c["ne"]), "0", str(c["evr"]), str(c["seed"]), str(c["touch"])],
                   env=env, cwd="/", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        j = json.load(open(out + ".res.json"))
        return (c["i"], t, j["files"]["decision.jsonl"], j["files"]["request.jsonl"], j["counts"], j["n_dec"], j["final_state"], j["rows"]["decision.jsonl"])
    except Exception as e:
        return (c["i"], t, None, None, None, None, None, repr(e))
jobs = [(c, t) for c in cfgs for t in trees]
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(run, jobs))
by = {}
for x in res: by.setdefault(x[0], {})[x[1]] = x
nbad = {t: 0 for t in trees[1:]}; nrows = 0; ev = 0; err = 0
for i, d in sorted(by.items()):
    b = d[trees[0]]
    if b[2] is None: err += 1; continue
    nrows += b[7]; ev += b[4].get("session_EVICT", 0)
    for t in trees[1:]:
        o = d[t]
        if o[2:7] != b[2:7]: nbad[t] += 1
print("cfgs", len(cfgs), "base-errors", err, "rows(base)", nrows, "EVICTs", ev, "mismatching cfgs per tree", nbad)
