#!/usr/bin/env python3
"""E46 CPU dry cell (seed, n32, 1200 s, 40:40:20, forced uplink question priority). Not a measurement.

usage: FM_SS_FORMAT=B FAIR_TABLE=v2 LIVE2_SS_TEXT_LOG=1 python e46_dry.py REPO --arm A --out PREFIX
       [--horizon-cap S]   (--horizon-cap overrides cf_cost.HORIZON_WARM_CAP_S in this process only)
The planner wall-clock budget is disabled so decisions do not depend on host load.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("repo")
ap.add_argument("--arm", required=True)
ap.add_argument("--seed", type=int, default=4)
ap.add_argument("--n", type=int, default=32)
ap.add_argument("--run-s", type=float, default=1200.0)
ap.add_argument("--out", required=True)
ap.add_argument("--horizon-cap", type=float, default=None)
a = ap.parse_args()
L = Path(a.repo) / "experiments/orchestration/live2"
for p in (L, L / "fleet", L / "v5", L / "hybrid", L.parent / "baselines"):
    sys.path.insert(0, str(p))
import arms as A                                                            # noqa: E402,F401
import arms_v6c5 as VC                                                      # noqa: E402
import arms_v6state as VS                                                   # noqa: E402
VS.register()
VC.register()
import cf_instrument as CI                                                  # noqa: E402
for _n in dir(CI):
    _o = getattr(CI, _n)
    if isinstance(_o, type) and hasattr(_o, "over_budget"):
        _o.over_budget = lambda self, budget_ms=None: False
import cf_cost as CC                                                        # noqa: E402
if a.horizon_cap is not None:
    CC.HORIZON_WARM_CAP_S = float(a.horizon_cap)
import test_hybrid as TH                                                    # noqa: E402
import emulator as EMX                                                      # noqa: E402
_oi = EMX.FleetEmulator.__init__


def _ni(self, *a_, **k_):
    k_["uplink_question_priority"] = True
    return _oi(self, *a_, **k_)


EMX.FleetEmulator.__init__ = _ni
rows, st = TH.dry(a.arm, a.seed, a.n, run_s=a.run_s, ratio="40:40:20", robot_question_set="lh_req",
                  ss_question_set="ss2", dashcam_format="epg", robot_upload="per-frame",
                  robot_reask_mean_s=30.0)
STRIP = ("arm", "arm_version", "decision_latency_ms", "decision_id")
rr = [{k: v for k, v in r.items() if k not in STRIP} for r in rows]
digest = hashlib.sha256(json.dumps(rr, sort_keys=True, separators=(",", ":"),
                                   default=float).encode()).hexdigest()[:16]
co, arm = TH.dry.last["co"], TH.dry.last["arm"]


class _Logs:
    out_dir = a.out + ".d"


Path(_Logs.out_dir).mkdir(parents=True, exist_ok=True)
if hasattr(co, "write_e46_log"):
    keep = co.logs
    co.logs = _Logs()
    co.write_e46_log()
    co.logs = keep
st_ = {}
for k, v in dict(arm.stats).items():
    if isinstance(v, (int, float, str)):
        st_[k] = v
res = dict(arm=a.arm, seed=a.seed, digest=digest, rows=len(rr), horizon_cap=CC.HORIZON_WARM_CAP_S,
           arm_stats=st_, counts={str(k): v for k, v in dict(co.counts).items()
                                  if isinstance(v, (int, float))})
Path(a.out + ".rows.json").write_text(json.dumps(rr, default=float))
Path(a.out + ".stats.json").write_text(json.dumps(res, default=float, indent=1))
print(json.dumps(dict(arm=a.arm, digest=digest, rows=len(rr), horizon_cap=CC.HORIZON_WARM_CAP_S)))
