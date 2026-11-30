#!/usr/bin/env python3
"""Can ONE host carry N virtual Jetsons? Loopback capacity check, no GPU, no lab device, no H100.

Runs the given per-device slices (one thread per device, as emulated_fleet_client does) against
live2's StubCoordinator on 127.0.0.1, with synthetic frames of the exact charged size, for the
first --window-s seconds of trace, optionally sped up (--speed) to leave a margin. It samples this
process's CPU, RSS, threads and fds, and reports per-device uplink queue_s and the whole-fleet
outcome count. A TRANSPORT / HOST-LOAD TEST, not a measurement. Default OFF everywhere else.

Usage: python3 flash_capacity.py --slice-root DIR --devices a,b,c --window-s 120 --speed 1 --out DIR
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import emulated_fleet_client as FC  # noqa: E402
import net_fleet_server as S        # noqa: E402


def _proc():
    try:
        with open("/proc/self/status") as fh:
            kv = dict(l.split(":", 1) for l in fh if ":" in l)
        rss = int(kv["VmRSS"].split()[0]) / 1024.0
        thr = int(kv["Threads"].split()[0])
    except Exception:
        rss, thr = float("nan"), -1
    try:
        fds = len(os.listdir("/proc/self/fd"))
    except Exception:
        fds = -1
    t = os.times()
    return t.user + t.system, rss, thr, fds


def _pct(xs, q):
    xs = sorted(xs)
    return None if not xs else xs[min(len(xs) - 1, int(q * len(xs)))]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--slice-root", required=True)
    ap.add_argument("--devices", required=True)
    ap.add_argument("--window-s", type=float, default=120.0)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--port", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    devs = [d for d in a.devices.split(",") if d]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="cap_slices_", dir=str(out)))
    for d in devs:                                   # trimmed copies, the originals stay untouched
        src, dst = Path(a.slice_root) / d, work / d
        shutil.copytree(src, dst)
        recs = [json.loads(l) for l in open(src / "trace.jsonl") if l.strip()]
        keep = [r for r in recs if float(r.get("t", 0.0)) <= a.window_s]
        with open(dst / "trace.jsonl", "w") as fh:
            for r in keep:
                fh.write(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n")
        m = json.loads((dst / "slice_meta.json").read_text())
        m["n_records"] = len(keep)
        (dst / "slice_meta.json").write_text(json.dumps(m, sort_keys=True))
    import socket
    s = socket.socket(); s.bind(("127.0.0.1", a.port)); port = s.getsockname()[1]; s.close()
    run_s = a.window_s / a.speed
    srv = S.NetFleetServer(S.build_stub(), len(devs), run_s, port, 0.01, 2.0, 60.0)
    box = {}
    th = threading.Thread(target=lambda: box.update(summary=srv.run(out)), daemon=True)
    th.start()
    time.sleep(1.5)
    samples, stop = [], threading.Event()

    def sample():
        c0, w0 = _proc()[0], time.time()
        while not stop.wait(1.0):
            c, rss, thr, fds = _proc()
            samples.append(dict(t=round(time.time() - w0, 1), cpu_cores=round((c - c0) / max(1e-9, time.time() - w0), 3),
                                rss_mb=round(rss, 1), threads=thr, fds=fds))

    sm = threading.Thread(target=sample, daemon=True); sm.start()
    t0 = time.time()
    cl = FC.FleetRunner(work, devs, "127.0.0.1", port, None, True, a.speed).run(out)
    wall = time.time() - t0
    stop.set(); th.join(timeout=run_s + 60)
    q = {}
    for d in devs:
        p = out / ("uplink_%s.jsonl" % d)
        xs = [float(json.loads(l)["queue_s"]) for l in open(p) if l.strip()] if p.exists() else []
        q[d] = dict(n=len(xs), p50=_pct(xs, .5), p99=_pct(xs, .99), max=max(xs) if xs else None)
    srvs = box.get("summary") or {}
    res = dict(is_measurement=False, devices=len(devs), window_s=a.window_s, speed=a.speed,
               wall_s=round(wall, 1), n_resolved=cl["n_resolved"], n_failed=cl["n_failed"],
               failures=cl["failures"], cpu_cores_peak=max([s_["cpu_cores"] for s_ in samples] or [0]),
               rss_mb_peak=max([s_["rss_mb"] for s_ in samples] or [0]),
               threads_peak=max([s_["threads"] for s_ in samples] or [0]),
               fds_peak=max([s_["fds"] for s_ in samples] or [0]),
               queue_s=q, server_lateness=srvs.get('lateness'), server_errors=srvs.get('n_errors'))
    (out / "capacity_result.json").write_text(json.dumps(res, indent=2, sort_keys=True, default=str) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "queue_s"}, sort_keys=True, default=str))
    worst = max([v["max"] for v in q.values() if v["max"] is not None] or [0.0])
    p99 = max([v["p99"] for v in q.values() if v["p99"] is not None] or [0.0])
    print("queue_s: worst p99 %.4f s, worst max %.4f s over %d devices" % (p99, worst, len(devs)))
    return 0 if not cl["n_failed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
