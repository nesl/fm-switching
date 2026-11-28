"""D347 per-device HTTP client: unit proofs with httpx.MockTransport. CPU only, no server.
Usage: python test_perdevice_client.py [tree root]; under pytest the root is the checkout this file lives in."""
import hashlib, os, sys, threading
from pathlib import Path

_a = [x for x in sys.argv[1:] if (Path(x) / "experiments/orchestration/live2").is_dir()]
root = Path(_a[0] if _a else os.environ.get("TREE") or Path(__file__).resolve().parents[4]).resolve()
L2 = root / "experiments/orchestration/live2"
for p in (L2, L2 / "fleet", root / "experiments/orchestration/baselines", root / "experiments/lib"):
    sys.path.insert(0, str(p))
import httpx
import asyncbackend as AB
from backend import Live2Submission

SSE_OK = (b'data: {"choices":[{"index":0,"delta":{"content":"B"},"finish_reason":null}]}\n\n'
          b'data: {"choices":[{"index":0,"delta":{"content":""},"finish_reason":"stop"}],'
          b'"usage":{"prompt_tokens":5,"completion_tokens":1,"total_tokens":6}}\n\ndata: [DONE]\n\n')


class Shim:
    """Stands in for the httpx module inside the backend: records every AsyncClient created."""
    Limits, Timeout = httpx.Limits, httpx.Timeout

    def __init__(self, fail_first=0):
        self.created, self.log, self.fail_first, self.lock = [], [], fail_first, threading.Lock()

    def AsyncClient(self, **kw):
        if self.fail_first > 0:
            self.fail_first -= 1
            raise OSError("client creation failed")
        idx = len(self.created)
        def h(request):
            with self.lock:
                self.log.append((idx, hashlib.sha256(request.content).hexdigest()[:16],
                                 tuple(sorted(request.headers.items())), request.method, str(request.url)))
            return httpx.Response(200, content=SSE_OK, headers={"Content-Type": "text/event-stream"})
        c = httpx.AsyncClient(transport=httpx.MockTransport(h), limits=kw["limits"], timeout=kw["timeout"])
        c._kw = kw
        self.created.append(c)
        return c


def sub(dev, i):
    return Live2Submission(request_id=f"r{dev}{i}", decision_id=f"d{i}", kind="recall", device_id=dev,
                           session_id="s0", opportunity_id=f"o{i}",
                           body={"messages": [{"role": "user", "content": [{"type": "text", "text": f"q-{dev}-{i}"}]}],
                                 "max_tokens": 1},
                           est_tokens=5, sent_s=0.0, cache_salt="salt")


def mk(mode, **kw):
    be = AB.AsyncLive2Backend("http://mock.invalid", http_client=mode, limit=777, timeout_s=123.0, **kw)
    sh = Shim()
    if mode == "perdevice":
        be._httpx = sh
    return be, sh


DEVS = ["robo000", "robo001", "dash002", "asst003", None]
STREAM = [(DEVS[(i * 7) % 5], i) for i in range(40)]


def run_seq(mode):
    be, sh = mk(mode)
    if mode == "single":                        # single mode builds its client in the ctor: swap in a mock
        be._client = sh.AsyncClient(limits=be._limits, timeout=be._timeout)
    res = [be.submit_live2(sub(d, i)).result(20) for d, i in STREAM]
    seq = [(s["device_id"], s["wire_sha256_16"]) for s in be.sent]
    wire = [(l[1], l[2], l[3], l[4]) for l in sh.log]
    n_clients = len(sh.created)
    be.close()
    return be, sh, res, seq, wire, n_clients


def test_perdevice_client():
    # default and env switch
    os.environ.pop("FM_HTTP_CLIENT", None)
    be = AB.AsyncLive2Backend("http://mock.invalid"); assert be.http_client_mode == "perdevice" and be._client is None; be.close()
    os.environ["FM_HTTP_CLIENT"] = "single"
    be = AB.AsyncLive2Backend("http://mock.invalid"); assert be.http_client_mode == "single" and be._client is not None; be.close()
    os.environ["FM_HTTP_CLIENT"] = "bogus"
    try:
        AB.AsyncLive2Backend("http://mock.invalid"); raise SystemExit("bogus mode accepted")
    except ValueError:
        pass
    os.environ.pop("FM_HTTP_CLIENT", None)

    # lazy creation, routing, None key, limits, shutdown
    be, sh = mk("perdevice")
    assert len(sh.created) == 0 and be.metrics()["n_http_clients"] == 0 if hasattr(be, "metrics") else True
    owner = {}
    for d, i in STREAM:
        r = be.submit_live2(sub(d, i)).result(20)
        assert r["http_status"] == 200 and not r.get("error"), r
        idx = [l[0] for l in sh.log if True][-1]
        owner.setdefault(d, set()).add(idx)
    assert all(len(v) == 1 for v in owner.values()), owner            # one client per device, reused
    assert len({next(iter(v)) for v in owner.values()}) == len(DEVS) == len(sh.created)   # distinct, incl. None key
    for c in sh.created:
        lim = c._kw["limits"]
        assert lim.max_connections == 777 and lim.max_keepalive_connections == 777 and c._kw["timeout"].read == 123.0
    assert set(be._clients) == set(DEVS) and be._client is None
    be.close()
    assert all(c.is_closed for c in sh.created), "shutdown must close every client"
    r = be.submit_live2(sub("robo000", 99))                              # loop stopped: no new client is created
    assert len(sh.created) == len(DEVS)

    # concurrency: different devices use different clients, same device reuses one
    be, sh = mk("perdevice")
    futs = [be.submit_live2(sub(d, i)) for d, i in STREAM * 3]
    assert all(f.result(30)["http_status"] == 200 for f in futs)
    per = {}
    for (d, i), l in zip(STREAM * 3, sorted(sh.log, key=lambda x: x[1])):
        pass
    by_dev = {}
    for s_ in be.sent:
        by_dev.setdefault(s_["device_id"], set()).add(s_["wire_sha256_16"])
    cl_of_digest = {}
    for l in sh.log:
        cl_of_digest.setdefault(l[1], set()).add(l[0])
    dev_clients = {d: {c for h in hs for c in cl_of_digest[h]} for d, hs in by_dev.items()}
    assert all(len(v) == 1 for v in dev_clients.values()) and len({next(iter(v)) for v in dev_clients.values()}) == len(DEVS)
    be.close()

    # creation failure is a request error, not a crash, and is not cached
    be = AB.AsyncLive2Backend("http://mock.invalid", http_client="perdevice"); sh = Shim(fail_first=1); be._httpx = sh
    r1 = be.submit_live2(sub("robo000", 1)).result(20)
    r2 = be.submit_live2(sub("robo000", 2)).result(20)
    assert (r1.get("error") or r1.get("exc_type")) and r2["http_status"] == 200 and len(sh.created) == 1, (r1, r2)
    be.close()

    # injected client wins (held k2 proof sets be._client)
    be = AB.AsyncLive2Backend("http://mock.invalid", http_client="perdevice"); sh = Shim()
    be._client = sh.AsyncClient(limits=be._limits, timeout=be._timeout)
    assert be.submit_live2(sub("x", 1)).result(20)["http_status"] == 200 and len(sh.created) == 1 and not be._clients
    be.close()

    # IDENTICAL request streams: per-device (device, body digest) sequences, bodies, headers, method, url
    _, _, rs, seq_s, wire_s, n_s = run_seq("single")
    _, _, rp, seq_p, wire_p, n_p = run_seq("perdevice")
    assert n_s == 1 and n_p == len(DEVS)
    assert seq_s == seq_p, "recorded (device, body digest) sequence differs"
    assert wire_s == wire_p, "wire (body digest, headers, method, url) sequence differs"
    for d in DEVS:
        assert [x for x in seq_s if x[0] == d] == [x for x in seq_p if x[0] == d]
    keep = ("http_status", "error", "usage", "text", "exc_type", "exc_repr")
    assert [{k: r.get(k) for k in keep} for r in rs] == [{k: r.get(k) for k in keep} for r in rp]
    print("PASS test_perdevice_client", dict(n_requests=len(seq_s), devices=len(DEVS), distinct_bodies=len({x[1] for x in seq_s})))


if __name__ == "__main__":
    test_perdevice_client()
