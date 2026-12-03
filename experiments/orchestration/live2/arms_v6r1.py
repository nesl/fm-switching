#!/usr/bin/env python3
"""E41 (R1) arms over `covex-v6-fair-final-cand-tl` (run with the `_qp` tag).

PLAN-OFF takes "evidence action = Keep always" LITERALLY (rule warming off too). The user
confirmed that reading on 2026-12-02.

    covex-v6-fair-final-r1-planoff     evidence action = Keep always.
        cand-tl with plan_state=False (the four planner-derived flags kept True, D354 noplan
        recipe) AND warm_ahead=False, so no Refresh, Warm, Reload or Hold can be issued.
    covex-v6-fair-final-r1-simplewarm  the planner replaced by one fixed rule.
        cand-tl with plan_state=False (same four flags True); the warm-ahead channel stays and its
        candidate list (chunk trigger plus just-in-time trigger) is replaced by: every robot
        session with an unbuilt tail whose predicted next query (last question + the arm's own
        gap EWMA, the planner's `_p_question` estimate) lies within HORIZON_WARM_CAP_S.
        No valuation, no margin. Chunking (1024-token slices), the saturation guard, the
        deadline-work yield and the coordinator's budget are unchanged.

`pb_touch_guard` stays declared True on both and is unreachable (no touch is ever asked for).
"""
from __future__ import annotations

import types
from typing import Any, Dict, List

import arms_v6ablate as AB
import arms_v6loo as LOO

PLANOFF = "covex-v6-fair-final-r1-planoff"
SIMPLEWARM = "covex-v6-fair-final-r1-simplewarm"
_FIXED = LOO._NOPLANTL_FIXED + ("warm_ahead",)


class R1SwitchError(AB.AblationSwitchError):
    """A switch of an R1 arm did not read back as declared."""


def horizon_candidates(rules: Any, obs: Any) -> List[str]:
    """Replaces `V5Rules2Arm._candidates` on ONE instance. Reads no future."""
    import cf_cost as CC                                                    # noqa: PLC0415
    r = rules._roster or {}
    devs = r.get("devices") or {}
    sdev = r.get("session_device") or {}
    est = r.get("est_tokens_by_session") or {}
    built = r.get("built_tokens_by_session") or {}
    if not est:
        rules.stats["chunk_roster_missing_est_tokens"] += 1
        return []
    now = float(obs.now_s)
    out = []
    for sid, did in sdev.items():
        if str((devs.get(did) or {}).get("type")) != "robot":
            continue
        if int(est.get(sid, 0)) - int(built.get(sid, 0)) <= 0:
            continue
        gap = rules._expected_gap_s(did)
        last = rules._last_q_t.get(did)
        if gap is None or last is None:
            rules.stats["r1_no_question_estimate"] += 1
            continue
        if max(float(last) + float(gap) - now, 0.0) <= float(CC.HORIZON_WARM_CAP_S):
            rules.stats["r1_horizon_candidates"] += 1
            out.append(sid)
        else:
            rules.stats["r1_beyond_horizon"] += 1
    return sorted(set(out))


def _build(name: str, kind: str, **kw: Any) -> Any:
    AB._refuse(kw, _FIXED, name)
    import arms_final_ladder as FL                                         # noqa: PLC0415
    warm = kind == "simplewarm"
    arm = FL.make_rung3(name, **dict(LOO._CAND), plan_state=False, offload_controls=True,
                        touch_requests=True, state_priced_costs=True, belief_apply=True,
                        warm_ahead=warm, **kw)
    got = AB.read_switches(arm)
    want = LOO.EXPECT["noplantl"]
    bad = ["%s read %r, expected %r" % (k, got[k], want[k]) for k in AB.SWITCHES
           if type(got[k]) is not bool or got[k] is not want[k]]
    rules = arm._rules
    if rules.warm_ahead is not warm:
        bad.append("warm_ahead read %r, expected %r" % (rules.warm_ahead, warm))
    if bad:
        raise R1SwitchError("%s switch read-back mismatch: %s" % (name, "; ".join(bad)))
    if warm:
        object.__setattr__(rules, "_candidates", types.MethodType(horizon_candidates, rules))
        AB._seed(rules.stats, ("r1_horizon_candidates", "r1_beyond_horizon",
                               "r1_no_question_estimate"), "rules.stats")
    AB._seed(arm.stats, LOO.NOPLANTL_SEED_ARM, "arm.stats")
    inner = arm.live2_describe

    def live2_describe() -> Dict[str, Any]:
        d = dict(inner())
        d["r1"] = dict(reference="covex-v6-fair-final-cand-tl", kind=kind, warm_ahead=warm,
                       rule=("horizon rule replaces chunk/JIT triggers" if warm else
                             "evidence action = Keep always"))
        return d

    object.__setattr__(arm, "live2_describe", live2_describe)
    return arm


def _lazy(kind: str, name: str) -> Any:
    def f(**kw: Any) -> Any:
        return _build(name, kind, **kw)
    f._is_v6r1_factory = True                                              # type: ignore[attr-defined]
    return f


R1_ARMS: Dict[str, Any] = {PLANOFF: _lazy("planoff", PLANOFF),
                           SIMPLEWARM: _lazy("simplewarm", SIMPLEWARM)}
