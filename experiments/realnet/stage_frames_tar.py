# Runs on the H100 (read only). stdin: frame_ref list (json). stdout: tar of flat-named frames.
# stderr: one json report. Each file's sha256 is checked against combined_manifest.jsonl.
import sys, os, json, hashlib, tarfile
R = "/home/pragya/data/live2/jpeg"
refs = json.load(sys.stdin)
man = {}
for l in open(R + "/combined_manifest.jsonl"):
    r = json.loads(l); man[r["frame_ref"]] = r
def cands(ref):
    a, b = ref.split("|", 1)
    if a.endswith(".mp4"):
        v = a[:-4]
        return [f"{R}/nexar_q90/frames/{v}/{b}.jpg", f"{R}/nexar_q90_sh_ep_view/frames/{v}/{b}.jpg"]
    if b == "img":
        return [f"{R}/ss2_kit/{a}.jpg"]
    return [f"{R}/sember_d2_q88/frames/{a}/{b}.jpg"]
tf = tarfile.open(fileobj=sys.stdout.buffer, mode="w|")
rep = dict(n=0, bytes=0, missing=[], nomanifest=[], shamismatch=[])
for ref in refs:
    m = man.get(ref)
    if m is None:
        rep["nomanifest"].append(ref)
    data = None; used = None
    for p in cands(ref):
        if os.path.isfile(p):
            d = open(p, "rb").read()
            if m is None or hashlib.sha256(d).hexdigest() == m["sha256"]:
                data, used = d, p; break
            rep["shamismatch"].append([ref, p])
    if data is None:
        rep["missing"].append(ref); continue
    ti = tarfile.TarInfo(ref.replace("|", "__")); ti.size = len(data); ti.mtime = 0
    import io; tf.addfile(ti, io.BytesIO(data)); rep["n"] += 1; rep["bytes"] += len(data)
tf.close()
for k in ("missing", "nomanifest", "shamismatch"):
    rep["n_" + k] = len(rep[k]); rep[k] = rep[k][:5]
sys.stderr.write("REPORT " + json.dumps(rep) + "\n")
