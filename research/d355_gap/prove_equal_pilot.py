import sys, json, asyncio, threading, random, gzip, types
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parent; repo = P/"repo"
sys.path[:0] = [str(P), str(repo/"experiments/sember"), str(repo/"experiments/cost"), str(repo/"experiments/lib"), str(repo/"experiments/orchestration/live2")]
import os; os.chdir(repo)
import study_r1_vllm as R, streamscout_prompted as SSP, orig_marker_pilot as O, marker_pilot as N
got = []
class H(BaseHTTPRequestHandler):
    def log_message(*a): pass
    def do_POST(s):
        got.append((s.path, json.loads(s.rfile.read(int(s.headers["Content-Length"])))))
        s.send_response(200); s.send_header("Content-Type","text/event-stream"); s.end_headers()
        s.wfile.write(b'data: {"choices":[{"delta":{"content":"B"},"finish_reason":"stop"}],"usage":{"prompt_tokens":1,"completion_tokens":1}}\n\ndata: [DONE]\n\n')
    def do_GET(s):
        s.send_response(200); s.end_headers(); s.wfile.write(json.dumps({"data":[{"id":"32BI"}]}).encode())
srv = HTTPServer(("127.0.0.1", 8077), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
rows, order = N._manifest(R)
order = sorted(order); random.Random(0).shuffle(order); order = order[:5]
R.INP = P/"fakeinp"
for q in order:
    for c in ("RECENT","RICH"):
        d = R.INP/c; d.mkdir(parents=True, exist_ok=True)
        rg = np.random.RandomState(abs(hash(q))%2**31)
        np.savez(d/f"{q}.npz", frames=rg.randint(0,255,(3,3,8,8),dtype=np.uint8), frames_indices=np.array([0,5,9]), ids_instruct=np.zeros(1), ids_thinking=np.zeros(1))
X = R.X; X.BASE = "http://127.0.0.1:8077"
res = {}
for cons, line in (("RECENT", True), ("RICH", False)):
    got.clear(); asyncio.run(O._pass(R, X, SSP, rows, order, cons, line, 1)); a = sorted(got, key=lambda t: json.dumps(t[1], sort_keys=True))
    got.clear(); asyncio.run(N._pass(R, "http://127.0.0.1:8077/v1", SSP, rows, order, cons, line, 1)); b = sorted(got, key=lambda t: json.dumps(t[1], sort_keys=True))
    assert len(a) == len(b) == 5
    eq = all(json.dumps(x[1], sort_keys=True) == json.dumps(y[1], sort_keys=True) for x, y in zip(a, b))
    print(cons, "paths", {x[0] for x in a}, {y[0] for y in b}, "bodies_equal", eq, "n", len(a), "line_in_text", all(SSP.PROMPT_LINE in x[1]["messages"][0]["content"][1]["text"] for x in a) == line)
print("endpoint check", N._check_endpoint("http://127.0.0.1:8077/v1", "32BI"))
try: N._check_endpoint("http://127.0.0.1:8077/v1", "other")
except SystemExit as e: print("refusal ok:", e)
