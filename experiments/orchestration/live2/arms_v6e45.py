#!/usr/bin/env python3
"""E45b: `covex-v6-fair-final-cand-tl` with preparation tokens left out of the ALERT re-check's W
(run with `_qp`). A new name; cand-tl is unchanged.

Same constructor call and switch table as cand-tl; the one difference is
`live2_alert_recheck_excludes_prep` (see `e45_prep_w`).
"""
from __future__ import annotations

from typing import Any, Dict

import arms_v6ablate as AB
import arms_v6loo as LOO
import e45_prep_w as E45

NOPREPW = "covex-v6-fair-final-cand-tl-noprepw"


def make_noprepw(name: str = NOPREPW, **kw: Any) -> Any:
    AB._refuse(kw, LOO._NOADM_FIXED + (E45.SWITCH,), name)
    import arms_final_ladder as FL                                         # noqa: PLC0415
    arm = FL.make_rung3(name, **dict(LOO._CAND), **kw)
    AB.verify(arm, "candtl")
    object.__setattr__(arm, E45.SWITCH, True)
    if E45.arm_enables(arm) is not True:                                    # pragma: no cover
        raise E45.PrepWSwitchError("%s: %s did not take" % (name, E45.SWITCH))
    inner = arm.live2_describe

    def live2_describe() -> Dict[str, Any]:
        d = dict(inner())
        d["e45"] = {"reference": "covex-v6-fair-final-cand-tl", E45.SWITCH: True}
        return d

    object.__setattr__(arm, "live2_describe", live2_describe)
    return arm


def _lazy() -> Any:
    def f(**kw: Any) -> Any:
        return make_noprepw(NOPREPW, **kw)
    f._is_v6e45_factory = True                                             # type: ignore[attr-defined]
    return f


E45_ARMS: Dict[str, Any] = {NOPREPW: _lazy()}
