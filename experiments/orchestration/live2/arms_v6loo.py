#!/usr/bin/env python3
"""Leave-one-out arms over `covex-v6-fair-final-cand-tl`: TWO NEW entries, no harness change.

Reference (cand-tl, run with the `_qp` tag) = rung 3 + P (predictive_belief, engine_resync,
pb_wire_tokens, pb_host_engine_model) + 0b (book_belief) + B (la_arrival) + the touch guard
(pb_touch_guard). Each arm below is cand-tl with ONE component removed and everything else equal.

    covex-v6-fair-final-loo-noadm      cand-tl MINUS B (la_arrival=False)
        make_rung3(<cand-tl flags>, la_arrival=False). Read sites: hybrid/hybrid_arm.py `_la_gate_est`
        (the load-aware admission estimate) and coordinator.py (`self._la_on`). P, 0b and the touch guard
        stay ON.
    covex-v6-fair-final-loo-noplantl   cand-tl MINUS THE PLANNER AND tl ("planner and tl off")
        make_rung3(<cand-tl flags>, plan_state=False, offload_controls=True, touch_requests=True,
                   state_priced_costs=True, belief_apply=True)
        WHY ONE ARM FOR TWO COMPONENTS. The touch-latch fix (tl, `pb_touch_guard`) acts inside
        `coordinator._submit_touch`, which is reached only from the `KEEP_GPU_WARM` handler, and
        `KEEP_GPU_WARM` has ONE producer on this chain: `arms_v6state.V6StateArm.decide`, below its
        `if not self.plan_state: return act` early return. Removing the planner therefore removes
        the only path to tl. `pb_touch_guard` is still DECLARED True and read back True (so the
        declared difference from cand-tl stays `plan_state` alone, as in `-noplan`); it is
        UNREACHABLE. The D354 `-noplan` recipe keeps the other four planner-derived flags True so
        host retention, state-priced build costs and belief apply stay live. P, 0b and B stay ON.

The switch-group arms are built from `arms_final_ladder.make_rung3` and nothing else; no kwarg of
the cand-tl recipe is accepted from the caller. Every switch is READ BACK through the strict readers
the coordinator uses (`arms_v6ablate.read_switches`) and a mismatch raises `LooSwitchError`.

PUBLISHED ZEROS (so the characteristic counters exist in cell.json even at 0), via the
arms_v6ablate seeding pattern, refusing to overwrite a real count:
  -noadm:     la_arrival_evals, la_est_isolated_milli_sum, la_est_loadaware_milli_sum,
              la_queued_ahead_tokens_sum, la_queued_ahead_positive, la_est_greater,
              la_decision_changed_vs_isolated (base HybridArm stats).
  -noplantl:  state_decisions, state_deviations, state_touch_emitted, state_hold_back_enacted,
              state_slice_enacted, submitted_touch (arm.stats).
NOT SEEDED: the coordinator counts `session_KEEP_GPU_WARM`, `touch_considered`, `touch_refused_*`,
`touch_issued`, `touch_guard_p_*` live in `Live2Coordinator.counts`; a seed would be an unconnected
constant (arms_v6ablate.py says the same). For -noplantl their zero is read from their ABSENCE in
`coordinator_result.json` `counts` together with the seeded `state_touch_emitted` = 0.
"""
from __future__ import annotations

from typing import Any, Dict, Tuple

import arms_v6ablate as AB

NOADM = "covex-v6-fair-final-loo-noadm"
NOPLANTL = "covex-v6-fair-final-loo-noplantl"

_CAND = dict(predictive_belief=True, book_belief=True, la_arrival=True, engine_resync=True,
             pb_wire_tokens=True, pb_host_engine_model=True, pb_touch_guard=True)
_NOADM_FIXED: Tuple[str, ...] = tuple(_CAND)
_NOPLANTL_FIXED: Tuple[str, ...] = tuple(_CAND) + AB._NOPLAN_FIXED

NOADM_SEED_HYBRID: Tuple[str, ...] = AB.P0B_SEED_HYBRID
NOPLANTL_SEED_ARM: Tuple[str, ...] = AB.NOPLAN_SEED_ARM + AB.NOPLAN_SEED_MIRRORED

EXPECT: Dict[str, Dict[str, Any]] = {
    "noadm": dict(AB.EXPECT["candtl"], la_arrival=False),
    "noplantl": dict(AB.EXPECT["candtl"], plan_state=False),
}


class LooSwitchError(AB.AblationSwitchError):
    """A switch of a leave-one-out arm did not read back as declared."""


def _verify(arm: Any, kind: str) -> Dict[str, Any]:
    got = AB.read_switches(arm)
    bad = ["%s read %r (%s), expected %r" % (k, got[k], type(got[k]).__name__, EXPECT[kind][k])
           for k in AB.SWITCHES
           if type(got[k]) is not bool or got[k] is not EXPECT[kind][k]]
    if bad:
        raise LooSwitchError("%s (%s) switch read-back mismatch: %s"
                             % (getattr(arm, "name", "?"), kind, "; ".join(bad)))
    return got


def _label(arm: Any, removed: str, kept: str) -> None:
    """`live2_describe()` carries the label; the original describe is called first and kept."""
    inner = arm.live2_describe

    def live2_describe() -> Dict[str, Any]:
        d = dict(inner())
        d["loo"] = dict(reference="covex-v6-fair-final-cand-tl", removed=removed, kept=kept)
        return d

    object.__setattr__(arm, "live2_describe", live2_describe)


def make_loo_noadm(name: str = NOADM, **kw: Any) -> Any:
    AB._refuse(kw, _NOADM_FIXED, NOADM)
    import arms_final_ladder as FL                                         # noqa: PLC0415
    arm = FL.make_rung3(name, **dict(_CAND, la_arrival=False), **kw)
    _verify(arm, "noadm")
    AB._seed(arm._rules._base.stats, NOADM_SEED_HYBRID, "the base HybridArm stats")
    _label(arm, "B (load-aware admission, la_arrival)", "rung 3, P, 0b, planner, touch guard (tl)")
    return arm


def make_loo_noplantl(name: str = NOPLANTL, **kw: Any) -> Any:
    AB._refuse(kw, _NOPLANTL_FIXED, NOPLANTL)
    import arms_final_ladder as FL                                         # noqa: PLC0415
    arm = FL.make_rung3(name, **dict(_CAND), plan_state=False, offload_controls=True,
                        touch_requests=True, state_priced_costs=True, belief_apply=True, **kw)
    own = vars(arm)
    for f in ("plan_state", "live2_offload_controls", "live2_touch_requests",
              "live2_state_priced_costs", "live2_belief_apply"):
        if f not in own:
            raise LooSwitchError("%s is absent from the instance of %s" % (f, name))
    _verify(arm, "noplantl")
    AB._seed(arm.stats, NOPLANTL_SEED_ARM, "arm.stats")
    _label(arm, "planner and tl (planner off; tl is reachable only from a planner touch)",
           "rung 3, P, 0b, B, the four planner-derived flags (D354 noplan recipe)")
    return arm


def _lazy(maker: Any, name: str) -> Any:
    def f(**kw: Any) -> Any:
        return maker(name, **kw)
    f._is_v6loo_factory = True                                             # type: ignore[attr-defined]
    return f


LOO_ARMS: Dict[str, Any] = {NOADM: _lazy(make_loo_noadm, NOADM),
                            NOPLANTL: _lazy(make_loo_noplantl, NOPLANTL)}
ARMS = LOO_ARMS
