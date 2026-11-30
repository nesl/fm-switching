"""Show that run_live2_real.py with --uniform-link-rtt-ms OFF is unchanged.

Usage: python3 prove_twin_flag_off.py <old run_live2_real.py (pre-change copy)> <tdir with trace.jsonl>
Compares (1) every parsed argument of the committed D356 launch line under the old and new parser,
(2) the keyword arguments handed to FleetEmulator by the old and new `_emulator`, flag off; then checks
the flag ON gives every device of the trace RTT 44.8 ms and 1e6 Mbit/s, and that a clash is refused.
"""
import importlib.util, sys, types, json
from pathlib import Path
HERE = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(HERE / "orchestration/live2"), str(HERE / "orchestration/live2/fleet"),
                str(HERE / "orchestration/baselines"), str(HERE / "lib")]

def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

old = load(sys.argv[1], "rlr_old")
new = load(str(HERE / "orchestration/live2/run_live2_real.py"), "rlr_new")
tdir = Path(sys.argv[2])
ARGV = ("--arm covex-v6-fair-final-cand-tl --n-devices 16 --run-s 1200 --host-tier-gib 27 --seed 4 "
        "--ratio 40:40:20 --robot-question-set lh_req --kv-capacity-enforced --ss-question-set ss2 "
        "--robot-deadline-s 3 --dashcam-format epg --robot-upload per-frame --robot-reask-mean-s 30 "
        "--uplink-question-priority --mode A --decision-period-s 0.1 --mu-mode ewma --h-s 0.5 "
        "--out /tmp/x").split()
ao = vars(old.build_parser().parse_args(ARGV)); an = vars(new.build_parser().parse_args(ARGV))
extra = set(an) - set(ao)
print("new parser keys not in old:", sorted(extra), "| values:", {k: an[k] for k in extra})
same = all(ao[k] == an[k] for k in ao)
print("every old argument has the same value under the new parser:", same, "(%d arguments)" % len(ao))
EM = types.SimpleNamespace(FleetEmulator=lambda *a, **k: ("FE", a[1:], k))
def kw(mod, ns):
    return mod._emulator(EM, tdir, None, ns)
ro = kw(old, types.SimpleNamespace(**ao)); rn = kw(new, types.SimpleNamespace(**an))
print("FleetEmulator call, flag OFF, old vs new identical:", ro == rn, "| kwargs:", ro[2])
on = types.SimpleNamespace(**dict(an, uniform_link_rtt_ms=44.8))
k = kw(new, on)[2]["link_by_device"]
devs = sorted({json.loads(l).get("device_id") for l in open(tdir / "trace.jsonl")} - {None})
print("flag ON: %d of %d devices, all rtt 44.8:" % (len(k), len(devs)),
      all(v.rtt_ms == 44.8 and v.uplink_mbps == 1e6 and v.downlink_mbps == 1e6 for v in k.values()))
try:
    kw(new, types.SimpleNamespace(**dict(an, uniform_link_rtt_ms=44.8, robot_uplink_mbps=5.0)))
    print("clash with --robot-uplink-mbps refused: False")
except SystemExit as e:
    print("clash with --robot-uplink-mbps refused:", True)
