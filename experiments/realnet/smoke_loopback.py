#!/usr/bin/env python3
"""Real-time loopback of one cell config against live2's StubCoordinator. No GPU, no lab device.

A TRANSPORT TEST, not a measurement (server_kind is 'stub', is_measurement False).
Usage: python3 smoke_loopback.py cells/cell_smoke_loopback.json --out DIR [--speed 1.0]
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cell_config as CC            # noqa: E402
import emulated_fleet_client as FC  # noqa: E402
import net_fleet_server as S        # noqa: E402
import slice_trace as ST            # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--out", required=True)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--port", type=int, default=None)
    a = ap.parse_args(argv)
    cfg = CC.load(Path(a.config))
    devs = [d["device_id"] for d in cfg["devices"]]
    port = a.port or int(cfg["server"]["port"])
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    loaded = ST.load_trace(Path(cfg["trace_dir"]))
    run_s = float(cfg["run_s"])
    loaded = dict(loaded, records=[r for r in loaded["records"] if float(r.get("t", 0.0)) <= run_s])
    parts = ST.split(loaded)
    slices = Path(tempfile.mkdtemp(prefix="realnet_smoke_slices_", dir=str(out)))
    ST.write_slices(parts, loaded, slices)
    srv = S.NetFleetServer(S.build_stub(), len(devs), cfg["run_s"] / a.speed, port,
                           cfg["tick_s"], cfg["drain_s"], 60.0)
    box = {}

    def run_srv():
        try:
            box["summary"] = srv.run(out)
        except Exception as e:
            box["error"] = "%s: %s" % (type(e).__name__, e)

    th = threading.Thread(target=run_srv, daemon=True)
    th.start()
    time.sleep(1.5)
    cl = FC.FleetRunner(slices, devs, "127.0.0.1", port, None, bool(cfg["synthetic_frames"]),
                        a.speed).run(out)
    th.join(timeout=cfg["run_s"] / a.speed + 60)
    res = dict(cell=cfg["name"], speed=a.speed, client=cl, server=box.get("summary"),
               error=box.get("error"))
    (out / "smoke_result.json").write_text(json.dumps(res, indent=2, sort_keys=True, default=str) + "\n")
    s = box.get("summary") or {}
    print(json.dumps(dict(lateness=s.get("lateness"), n_events=s.get("n_events"),
                          n_errors=s.get("n_errors"), n_failed=cl["n_failed"],
                          server_kind=s.get("server_kind"), error=box.get("error")), indent=1))
    return 0 if (s and not box.get("error") and cl["n_failed"] == 0 and s["lateness"]["gate_pass"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
