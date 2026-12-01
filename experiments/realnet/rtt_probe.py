#!/usr/bin/env python3
"""Application-level RTT probe through the SAME delayed send path the device client uses.

  server:  python3 rtt_probe.py serve --port 47911 [--max-conns 8]      (echoes every message back as 'pong')
  client:  python3 rtt_probe.py probe --server HOST:PORT --n 200 [--added-delay-up-ms D --added-delay-down-ms D2]
Prints one JSON line: the RTT of each ping from its OFFER (before the delay line) to its pong
(plus added_down). Pings are spaced so they never overlap. Floor = run with both delays at 0.
"""
import argparse, json, socket, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wire as W
import device_agent as DA


def serve(port, max_conns, idle_s):
    ls = W.listener(port)
    ls.settimeout(idle_s)
    print(json.dumps(dict(serving=port, pid=__import__("os").getpid())), flush=True)
    n = 0

    def one(conn):
        w = W.Wire(conn)
        try:
            while True:
                msg, _ = w.recv()
                w.send(dict(kind="pong", i=msg.get("i")))
        except Exception:
            pass
    try:
        while n < max_conns:
            c, _ = ls.accept()
            n += 1
            threading.Thread(target=one, args=(c,), daemon=True).start()
    except socket.timeout:
        pass
    time.sleep(1.0)


def probe(server, n, up_ms, down_ms, gap_s):
    host, _, port = server.rpartition(":")
    w = W.connect(host, int(port))
    w.sock.settimeout(None)
    t0 = time.monotonic()
    clock = lambda: time.monotonic() - t0
    up = DA.UplinkSender(w, clock, delay_s=up_ms / 1000.0)
    up.start()
    rtts = []
    for i in range(n):
        t_off = up.offer("ping", str(i), dict(kind="ping", i=i), None)
        msg, _ = w.recv()
        assert msg.get("kind") in ("pong", "ping") and msg.get("i") == i      # a plain `cat` echo returns the ping
        rtts.append((clock() + down_ms / 1000.0 - t_off) * 1000.0)
        time.sleep(gap_s)
    up.drain_and_stop(5.0)
    x = sorted(rtts)
    pc = lambda p: x[min(len(x) - 1, int(round(p * (len(x) - 1))))]
    return dict(n=n, up_ms=up_ms, down_ms=down_ms, p50_ms=round(pc(.5), 3), p90_ms=round(pc(.9), 3),
                p99_ms=round(pc(.99), 3), min_ms=round(x[0], 3), max_ms=round(x[-1], 3))


def _measure(w, t0, n, up_ms, down_ms, gap_s):
    clock = lambda: time.monotonic() - t0
    up = DA.UplinkSender(w, clock, delay_s=up_ms / 1000.0)
    up.start()
    rtts = []
    for i in range(n):
        t_off = up.offer("ping", str(i), dict(kind="ping", i=i), None)
        msg, _ = w.recv()
        assert msg.get("kind") in ("pong", "ping") and msg.get("i") == i
        rtts.append((clock() + down_ms / 1000.0 - t_off) * 1000.0)
        time.sleep(gap_s)
    up.drain_and_stop(5.0)
    x = sorted(rtts)
    pc = lambda p: x[min(len(x) - 1, int(round(p * (len(x) - 1))))]
    return dict(n=n, up_ms=up_ms, down_ms=down_ms, p50_ms=round(pc(.5), 3), p90_ms=round(pc(.9), 3),
                p99_ms=round(pc(.99), 3), min_ms=round(x[0], 3), max_ms=round(x[-1], 3))


def calibrate(server, n, target_ms, tol, gap_s):
    """Floor (no delay), then d_up = target - floor p50 (all on the uplink, d_down 0), then verify."""
    host, _, port = server.rpartition(":")
    w = None
    for attempt in range(12):           # the echo listener on the H100 may still be starting
        try:
            w = W.connect(host, int(port))
            break
        except OSError:
            time.sleep(1.0)
    if w is None:
        raise OSError("could not connect to the echo server %s after 12 tries" % server)
    w.sock.settimeout(None)
    t0 = time.monotonic()
    floor = _measure(w, t0, n, 0.0, 0.0, gap_s)
    d_up = max(0.0, target_ms - floor["p50_ms"])
    ver = _measure(w, t0, n, d_up, 0.0, gap_s)
    rounds = [dict(d_up_ms=round(d_up, 3), p50_ms=ver["p50_ms"])]
    # The host's timer can add a little to every release. If the measured p50 is off by more than 2 %,
    # take the excess off d_up (at most four times) and re-measure; every round is reported.
    for _ in range(4):
        if abs(ver["p50_ms"] - target_ms) <= 0.02 * target_ms:
            break
        d_up = max(0.0, d_up - (ver["p50_ms"] - target_ms))
        ver = _measure(w, t0, n, d_up, 0.0, gap_s)
        rounds.append(dict(d_up_ms=round(d_up, 3), p50_ms=ver["p50_ms"]))
    ok = abs(ver["p50_ms"] - target_ms) <= tol * target_ms
    return dict(target_ms=target_ms, tol=tol, floor=floor, d_up_ms=round(d_up, 3), d_down_ms=0.0,
                verify=ver, rounds=rounds, within_tol=bool(ok),
                err_pct=round(100.0 * (ver["p50_ms"] - target_ms) / target_ms, 2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve"); s.add_argument("--port", type=int, required=True)
    s.add_argument("--max-conns", type=int, default=8); s.add_argument("--idle-s", type=float, default=90.0)
    p = sub.add_parser("probe"); p.add_argument("--server", required=True); p.add_argument("--n", type=int, default=200)
    p.add_argument("--added-delay-up-ms", type=float, default=0.0); p.add_argument("--added-delay-down-ms", type=float, default=0.0)
    p.add_argument("--gap-s", type=float, default=0.02)
    c = sub.add_parser("calibrate"); c.add_argument("--server", required=True); c.add_argument("--n", type=int, default=200)
    c.add_argument("--target-ms", type=float, default=44.8); c.add_argument("--tol", type=float, default=0.05)
    c.add_argument("--gap-s", type=float, default=0.02)
    a = ap.parse_args()
    if a.cmd == "serve":
        serve(a.port, a.max_conns, a.idle_s)
    elif a.cmd == "calibrate":
        print(json.dumps(calibrate(a.server, a.n, a.target_ms, a.tol, a.gap_s)))
    else:
        print(json.dumps(probe(a.server, a.n, a.added_delay_up_ms, a.added_delay_down_ms, a.gap_s)))
