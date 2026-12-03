#!/usr/bin/env python3
"""E46: parameter sweeps of `covex-v6-fair-final-cand-tl` (run with the `_qp` tag token).

New names only; cand-tl is built by the same constructor call and is unchanged.

    covex-v6-fair-final-cand-tl-e46-kap0 / -kap1 / -kap4   deficit gain kappa 0, 1, 4 (default 2)
    covex-v6-fair-final-cand-tl-e46-mu0 / -mu0p5 / -mu2    planner margin mu x 0, 0.5, 2
    covex-v6-fair-final-cand-tl-e46-log                    default values, logging on (proof only)

kappa reaches `DeficitFeed(gain=...)` through the existing `make_rung3(gain=...)` keyword and is
read by `DeficitFeed.weight_device` (ordering key, planner value, planner harm, planner bar).
mu is the planner bar before the device weight (`cf_planner.Counterfactual._margin`, 0.65824 in
on-time units); only this instance's `_margin` is scaled; `cf_margin.MARGIN_CF` is not touched.

There is no lookahead arm: `cf_cost.HORIZON_WARM_CAP_S` reaches no decision of cand-tl.

LOGGING ONLY (nothing reads it back): `live2_e46` collects one row per planner evaluation and one
row per distinct deficit-feed state at which a weight was read; the coordinator writes them to the
sidecar `e46_planner.jsonl.gz` at the end of the run.
"""
from __future__ import annotations

from typing import Any, Dict, List

import arms_v6ablate as AB
import arms_v6loo as LOO

PREFIX = "covex-v6-fair-final-cand-tl-e46-"
SETTINGS: Dict[str, Dict[str, float]] = {
    "kap0": dict(kappa=0.0, mu_scale=1.0),
    "kap1": dict(kappa=1.0, mu_scale=1.0),
    "kap4": dict(kappa=4.0, mu_scale=1.0),
    "mu0": dict(kappa=2.0, mu_scale=0.0),
    "mu0p5": dict(kappa=2.0, mu_scale=0.5),
    "mu2": dict(kappa=2.0, mu_scale=2.0),
    "log": dict(kappa=2.0, mu_scale=1.0),
}
PLANNER_COLS = ("t", "device", "w", "shortfall", "p_question", "V", "mu", "mu_w",
                "horizon_s", "chosen", "best")
WEIGHT_COLS = ("device", "type", "offered", "on_time", "episodes_closed", "last_episode_on_time",
               "shortfall", "w")


class E46SwitchError(AB.AblationSwitchError):
    """A swept value did not read back as declared."""


class E46Log:
    def __init__(self, meta: Dict[str, Any]) -> None:
        self.meta = meta
        self.planner: List[list] = []
        self.weights: List[list] = []
        self.weight_reads = 0
        self._seen: set = set()

    def rows(self):
        yield dict(self.meta, planner_cols=PLANNER_COLS, weight_cols=WEIGHT_COLS,
                   n_planner=len(self.planner), n_weight_states=len(self.weights),
                   n_weight_reads=self.weight_reads)
        for r in self.weights:
            yield ["w"] + r
        for r in self.planner:
            yield ["p"] + r


def _wrap_weights(arm: Any, log: E46Log) -> None:
    feed = arm._feed
    inner = feed.weight_device

    def weight_device(device_id: Any) -> float:
        w = inner(device_id)
        log.weight_reads += 1
        did = str(device_id or "")
        t = feed.type_of(did)
        if t is None:
            return w
        if t == "alert":
            st = feed._alert.get(did)
            n = len(st.closed) if st else 0
            state = (None, None, n, (st.closed[-1] if n else None))
        else:
            u = feed._dev.get(did)
            state = (u.offered if u else 0, u.on_time if u else 0, None, None)
        key = (did,) + state
        if key not in log._seen:
            log._seen.add(key)
            log.weights.append([did, t, *state, feed.shortfall_device(did), w])
        return w

    feed.weight_device = weight_device


def _wrap_planner(arm: Any, cf: Any, log: E46Log, mu_scale: float) -> None:
    import cf_cost as CC                                                    # noqa: PLC0415
    import cf_margin as CM                                                  # noqa: PLC0415
    if mu_scale != 1.0:
        base_margin = cf._margin

        def _margin():
            m = base_margin()
            return CM.Margin(m.value * mu_scale, "%s x %r (E46)" % (m.source, mu_scale),
                             m.scorable)

        cf._margin = _margin
    inner = cf.plan_state

    def plan_state(**kw: Any):
        d = inner(**kw)
        did = arm._fairfeed_resolve_device(kw["device_id"], None)
        log.planner.append([
            round(float(kw["now_s"]), 3), kw["device_id"], d.trace["weight"],
            round(arm._feed.shortfall_device(did), 9) if did else None,
            round(float(kw["p_question"]), 6),
            None if d.delta is None else round(float(d.delta), 7),
            round(float(d.margin), 7), round(float(d.margin_effective), 7),
            d.trace["horizon_s"], d.chosen, d.cf_choice])
        log.meta["horizon_cap_s"] = float(CC.HORIZON_WARM_CAP_S)
        return d

    cf.plan_state = plan_state


def make_e46(key: str, **kw: Any) -> Any:
    name = PREFIX + key
    s = SETTINGS[key]
    kappa, mu_scale = s["kappa"], s["mu_scale"]
    AB._refuse(kw, LOO._NOADM_FIXED + ("gain",), name)
    import arms_final_ladder as FL                                          # noqa: PLC0415
    arm = FL.make_rung3(name, **dict(LOO._CAND), gain=kappa, **kw)
    AB.verify(arm, "candtl")
    cf = arm._cf_engine()
    base_mu = float(cf._margin().value)
    import cf_cost as CC                                                    # noqa: PLC0415
    import deficit_feed as DF                                               # noqa: PLC0415
    meta = dict(arm=name, reference="covex-v6-fair-final-cand-tl", kappa=kappa,
                mu_default=base_mu, mu_scale=mu_scale, mu_set=base_mu * mu_scale,
                horizon_cap_s=float(CC.HORIZON_WARM_CAP_S), targets=dict(DF.TARGETS))
    log = E46Log(meta)
    _wrap_weights(arm, log)
    _wrap_planner(arm, cf, log, mu_scale)
    got_mu = float(cf._margin().value)
    if type(arm._feed.gain) is not float or arm._feed.gain != kappa:
        raise E46SwitchError("%s kappa read back %r, expected %r" % (name, arm._feed.gain, kappa))
    if abs(got_mu - base_mu * mu_scale) > 1e-12:
        raise E46SwitchError("%s mu read back %r, expected %r" % (name, got_mu, base_mu * mu_scale))
    object.__setattr__(arm, "live2_e46", log)
    inner = arm.live2_describe

    def live2_describe() -> Dict[str, Any]:
        d = dict(inner())
        d["e46"] = dict(meta)
        return d

    object.__setattr__(arm, "live2_describe", live2_describe)
    return arm


def _lazy(key: str) -> Any:
    def f(**kw: Any) -> Any:
        return make_e46(key, **kw)
    f._is_v6e46_factory = True                                              # type: ignore[attr-defined]
    return f


E46_ARMS: Dict[str, Any] = {PREFIX + k: _lazy(k) for k in SETTINGS}
