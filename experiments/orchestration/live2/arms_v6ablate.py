#!/usr/bin/env python3
"""D354 ablation arms: two NEW entries, built from `arms_final_ladder.make_rung3` and nothing else.

    covex-v6-fair-final-noplan  STEP 1 BASE = rung 3 MINUS ONLY THE PLANNER LIMB.
        make_rung3(name, plan_state=False, offload_controls=True, touch_requests=True,
                   state_priced_costs=True, belief_apply=True)
    covex-v6-fair-final-p0b     STEP 3 = rung 3 + predictive belief (P: engine resync, wire-token
        and host-engine models) + booking (0b); NO la_arrival, NO pb_touch_guard.
        make_rung3(name, predictive_belief=True, book_belief=True, engine_resync=True,
                   pb_wire_tokens=True, pb_host_engine_model=True)

Step 2 is `covex-v6-fair-final` (rung 3, as registered) and step 4 is `covex-v6-fair-final-cand-tl`
(= step 3 + la_arrival + pb_touch_guard, run with the `_qp` tag). Neither is touched.

WHY A NEW MODULE. `arms_v6stateoff.py` is the existing one-component ablation, and it is NOT this
base: `plan_state=False` alone derives FOUR more flags to False through `V6StateArm._d` (host
retention per type, touch requests, state-priced build costs, engine-telemetry belief correction),
so `-stateoff` removes five things. Passing the four flags explicitly as True is accepted by
`V6StateArm.__init__` (`_d(v)` returns `bool(v)` when v is not None) and by every class between it
and rung 3 (`**kw` chain), and no assertion in the tree couples them to `plan_state`.

WHAT "touch_requests KEPT ON" MEANS WITH THE PLANNER OFF. `KEEP_GPU_WARM` has ONE producer on the
rung-3 chain, `arms_v6state.V6StateArm.decide` (the `d.chosen == "TOUCH"` branch), and it sits
BELOW the `if not self.plan_state: return act` early return. The coordinator reads
`_touch_requests` only inside its `KEEP_GPU_WARM` handler (`coordinator.py` `_enact`). So with the
planner off the flag is DECLARED, READ BACK True and is DEAD: no touch request can be issued, and
`submitted_touch` stays 0. It is kept True so the declaration matches rung 3 exactly and the only
declared difference between the two arms is `plan_state`. The other three flags are LIVE with the
planner off (host retention is read at the offload call site for every kind; state-priced costs at
the build charge; belief apply at the telemetry handler), which is the point of option B.

`planner_reads_feed` is left at the make_rung3 default (True) on BOTH arms: the planner engine is
wired to the deficit feed at construction, and with `plan_state=False` nothing ever reads it. It is
therefore the same declared value on both sides and appears in no diff.

READ-BACK. Both constructors read EVERY switch of the table below back through the strict readers
the coordinator itself uses (`OP.arm_enables`, `TP.arm_enables`, `TP.arm_enables_state_pricing`,
`DP.arm_enables`, `RR.arm_enables`, `VS.qcache_key_fix_enabled`, `PBL.*_enables`, `BB.arm_enables`,
`LAA.arm_enables`, `CUP.arm_enables`) and RAISE `AblationSwitchError` naming each mismatch. A kwarg
that `make_rung3` silently dropped therefore cannot survive construction.

PUBLISHED ZEROS. Counters that a switched-off component would write are seeded to 0 on the object
that would hold them, so a reader sees a published zero and not an absent key:
  noplan: state_decisions, state_deviations, state_touch_emitted, state_hold_back_enacted,
          state_slice_enacted (arm.stats, written after the early return), submitted_touch
          (coordinator-mirrored slot, ASSIGNED over by `_mirror_d179_stats` if it ever counts).
  p0b:    la_arrival_evals, la_est_isolated_milli_sum, la_est_loadaware_milli_sum,
          la_queued_ahead_tokens_sum, la_queued_ahead_positive, la_est_greater,
          la_decision_changed_vs_isolated (the base HybridArm's `stats`, where `_la_gate_est`
          writes them).
NOT SEEDED, AND SAID SO: the pb_touch_guard counters `touch_guard_p_consulted / _allowed /
_kept_cold` are COORDINATOR counts (`coordinator.py` `_submit_touch`, inside `if
self._pb_touch_guard`). `_mirror_d179_stats` does not mirror that prefix, so a seed on the arm would
be an unconnected constant. For p0b the guard's zero is read from the switch read-back
(`PBL.touch_guard_enables` False) and from the ABSENCE of those keys in `coordinator_result.json`
`counts`; for `-cand-tl` they are present and non-zero.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

HERE = Path(__file__).resolve().parent
for _p in (str(HERE), str(HERE / "v5"), str(HERE / "fleet"), str(HERE / "hybrid"),
           str(HERE.parent / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

NOPLAN = "covex-v6-fair-final-noplan"
P0B = "covex-v6-fair-final-p0b"

# every name below belongs to the ladder; this module must never shadow one
_REFERENCE = {"rung3": "covex-v6-fair-final", "candtl": "covex-v6-fair-final-cand-tl"}

# kwargs each constructor fixes itself: passing one would let a caller rebuild the component
_NOPLAN_FIXED: Tuple[str, ...] = ("plan_state", "offload_controls", "touch_requests",
                                  "state_priced_costs", "belief_apply")
_P0B_FIXED: Tuple[str, ...] = ("predictive_belief", "book_belief", "engine_resync",
                               "pb_wire_tokens", "pb_host_engine_model", "pb_touch_guard",
                               "la_arrival", "catchup_prefill", "catchup_pace", "catchup_busyx",
                               "catchup_value")

NOPLAN_SEED_ARM: Tuple[str, ...] = ("state_decisions", "state_deviations", "state_touch_emitted",
                                    "state_hold_back_enacted", "state_slice_enacted")
NOPLAN_SEED_MIRRORED: Tuple[str, ...] = ("submitted_touch",)
P0B_SEED_HYBRID: Tuple[str, ...] = ("la_arrival_evals", "la_est_isolated_milli_sum",
                                    "la_est_loadaware_milli_sum", "la_queued_ahead_tokens_sum",
                                    "la_queued_ahead_positive", "la_est_greater",
                                    "la_decision_changed_vs_isolated")

# The table. ROW ORDER is the order of the proof's printed table.
SWITCHES: Tuple[str, ...] = (
    "plan_state", "offload_controls", "touch_requests", "state_priced_costs", "belief_apply",
    "deficit_feed", "ordering", "split", "release_recheck", "planner_reads_feed",
    "qcache_key_fix", "d162_pricing",
    "predictive_belief", "engine_resync", "pb_wire_tokens", "pb_host_engine_model",
    "book_belief", "la_arrival", "pb_touch_guard", "catchup_prefill")

_RUNG3 = dict(plan_state=True, offload_controls=True, touch_requests=True, state_priced_costs=True,
              belief_apply=True, deficit_feed=True, ordering=True, split=True,
              release_recheck=True, planner_reads_feed=True, qcache_key_fix=True,
              d162_pricing=True, predictive_belief=False, engine_resync=False,
              pb_wire_tokens=False, pb_host_engine_model=False, book_belief=False,
              la_arrival=False, pb_touch_guard=False, catchup_prefill=False)


def _with(**over: Any) -> Dict[str, Any]:
    d = dict(_RUNG3)
    d.update(over)
    return d


EXPECT: Dict[str, Dict[str, Any]] = {
    "rung3": _with(),
    "noplan": _with(plan_state=False),
    "p0b": _with(predictive_belief=True, engine_resync=True, pb_wire_tokens=True,
                 pb_host_engine_model=True, book_belief=True),
    "candtl": _with(predictive_belief=True, engine_resync=True, pb_wire_tokens=True,
                    pb_host_engine_model=True, book_belief=True, la_arrival=True,
                    pb_touch_guard=True),
}


class AblationSwitchError(RuntimeError):
    """A switch of an ablation arm did not read back as declared."""


def read_switches(arm: Any) -> Dict[str, Any]:
    """Every switch of `SWITCHES`, read through the strict reader the consumer uses."""
    import arms_v6state as VS                                              # noqa: PLC0415
    import release_recheck as RR                                           # noqa: PLC0415
    import predictive_belief as PBL                                        # noqa: PLC0415
    import book_belief_uncached as BB                                      # noqa: PLC0415
    import la_arrival_admission as LAA                                     # noqa: PLC0415
    import offload_policy as OP                                            # noqa: PLC0415
    import touch_policy as TP                                              # noqa: PLC0415
    import d162_price as DP                                                # noqa: PLC0415
    import catchup_prefill as CUP                                          # noqa: PLC0415
    own = vars(arm)
    rules = own.get("_rules")
    la = [LAA.arm_enables(o) for o in (arm, rules, getattr(rules, "_base", None)) if o is not None]
    if len(set(la)) != 1:
        raise AblationSwitchError("la_arrival disagrees across the delegation chain: %r" % (la,))
    src = getattr(arm, "_planner_w_source", None)
    return dict(
        plan_state=own.get("plan_state"),
        offload_controls=OP.arm_enables(arm),
        touch_requests=TP.arm_enables(arm),
        state_priced_costs=TP.arm_enables_state_pricing(arm),
        belief_apply=own.get("live2_belief_apply"),
        deficit_feed=getattr(arm, "_feed_on", None),
        ordering=getattr(arm, "_feed_ordering", None),
        split=getattr(arm, "_feed_split", None),
        release_recheck=RR.arm_enables(arm),
        planner_reads_feed=(bool(getattr(arm, "_planner_reads_feed_declared", False))
                            and src is not None and not getattr(src, "IS_DECLARED_CONSTANT", True)),
        qcache_key_fix=VS.qcache_key_fix_enabled(arm),
        d162_pricing=DP.arm_enables(arm),
        predictive_belief=PBL.arm_enables(arm),
        engine_resync=PBL.engine_resync_enables(arm),
        pb_wire_tokens=PBL.wire_tokens_enables(arm),
        pb_host_engine_model=PBL.host_engine_enables(arm),
        book_belief=BB.arm_enables(arm),
        la_arrival=la[0],
        pb_touch_guard=PBL.touch_guard_enables(arm),
        catchup_prefill=(CUP.arm_enables(rules) if rules is not None else None))


def verify(arm: Any, kind: str) -> Dict[str, Any]:
    """Read every switch back and RAISE on any difference from EXPECT[kind]; type-strict (bool)."""
    got = read_switches(arm)
    want = EXPECT[kind]
    bad: List[str] = []
    for k in SWITCHES:
        if type(got[k]) is not bool or got[k] is not want[k]:
            bad.append("%s read %r (%s), expected %r" % (k, got[k], type(got[k]).__name__, want[k]))
    if bad:
        raise AblationSwitchError("%s (%s) switch read-back mismatch: %s"
                                  % (getattr(arm, "name", "?"), kind, "; ".join(bad)))
    return got


def _seed(store: Any, keys: Tuple[str, ...], what: str) -> None:
    if not isinstance(store, dict):
        raise AblationSwitchError("%s is %s, not a dict/Counter, so counters cannot be published"
                                  % (what, type(store).__name__))
    for k in keys:
        if k in store:
            raise AblationSwitchError("%r is ALREADY in %s at construction (value %r); seeding "
                                      "would overwrite a real count" % (k, what, store[k]))
        store[k] = 0
        v = store.get(k)
        if v != 0 or not isinstance(v, int) or isinstance(v, bool):
            raise AblationSwitchError("%r did not take as the int 0 in %s; reads %r" % (k, what, v))


def _refuse(kw: Dict[str, Any], fixed: Tuple[str, ...], name: str) -> None:
    hit = [k for k in fixed if k in kw]
    if hit:
        raise AblationSwitchError("%s fixes %s itself; a caller passing %s could silently rebuild "
                                  "a component under this name" % (name, list(fixed), hit))


def make_noplan(name: str = NOPLAN, **kw: Any) -> Any:
    _refuse(kw, _NOPLAN_FIXED, NOPLAN)
    import arms_final_ladder as FL                                         # noqa: PLC0415
    arm = FL.make_rung3(name, plan_state=False, offload_controls=True, touch_requests=True,
                        state_priced_costs=True, belief_apply=True, **kw)
    own = vars(arm)
    for f in ("plan_state", "live2_offload_controls", "live2_touch_requests",
              "live2_state_priced_costs", "live2_belief_apply"):
        if f not in own:
            raise AblationSwitchError("%s is absent from the instance of %s" % (f, name))
    verify(arm, "noplan")
    _seed(arm.stats, NOPLAN_SEED_ARM + NOPLAN_SEED_MIRRORED, "arm.stats")
    return arm


def make_p0b(name: str = P0B, **kw: Any) -> Any:
    _refuse(kw, _P0B_FIXED, P0B)
    import arms_final_ladder as FL                                         # noqa: PLC0415
    arm = FL.make_rung3(name, predictive_belief=True, book_belief=True, engine_resync=True,
                        pb_wire_tokens=True, pb_host_engine_model=True, **kw)
    verify(arm, "p0b")
    _seed(arm._rules._base.stats, P0B_SEED_HYBRID, "the base HybridArm stats")
    return arm


def published_zero_report(arm: Any) -> Dict[str, Any]:
    """Per counter: present or absent, and the value, never collapsed."""
    seeds = [("arm.stats", getattr(arm, "stats", {}), NOPLAN_SEED_ARM + NOPLAN_SEED_MIRRORED),
             ("hybrid.stats", getattr(getattr(arm._rules, "_base", None), "stats", {}),
              P0B_SEED_HYBRID)]
    out: Dict[str, Any] = {"arm": getattr(arm, "name", None)}
    for where, st, keys in seeds:
        for k in keys:
            out["%s:%s" % (where, k)] = {"present": k in st, "value": st.get(k)}
    return out


def _lazy(maker: Any, name: str) -> Any:
    def f(**kw: Any) -> Any:
        return maker(name, **kw)
    f._is_v6ablate_factory = True                                          # type: ignore[attr-defined]
    return f


V6ABLATE_ARMS: Dict[str, Any] = {NOPLAN: _lazy(make_noplan, NOPLAN), P0B: _lazy(make_p0b, P0B)}
ARMS = V6ABLATE_ARMS
