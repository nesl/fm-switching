#!/usr/bin/env python3
"""E43 (R3): `covex-v6-fair-final-cand-tl` with the prediction log on. LOGGING ONLY (run with `_qp`).

Same constructor call and switch table as cand-tl; the one difference is `live2_pred_log`, which
the coordinator reads only to fill the sidecar pred_log.jsonl.gz. No before-versus-after belief
tracker is built.
"""
from __future__ import annotations

from typing import Any, Dict

import arms_v6ablate as AB
import arms_v6loo as LOO
import e43_pred_log as E43

PREDLOG = "covex-v6-fair-final-cand-tl-predlog"


def make_predlog(name: str = PREDLOG, **kw: Any) -> Any:
    AB._refuse(kw, LOO._NOADM_FIXED, name)
    import arms_final_ladder as FL                                         # noqa: PLC0415
    arm = FL.make_rung3(name, **dict(LOO._CAND), **kw)
    AB.verify(arm, "candtl")
    object.__setattr__(arm, E43.PRED_LOG_SWITCH, True)
    if E43.pred_log(arm) is not True:                                       # pragma: no cover
        raise E43.PredLogSwitchError("%s: %s did not take" % (name, E43.PRED_LOG_SWITCH))
    return arm


def _lazy() -> Any:
    def f(**kw: Any) -> Any:
        return make_predlog(PREDLOG, **kw)
    f._is_v6r3_factory = True                                              # type: ignore[attr-defined]
    return f


R3_ARMS: Dict[str, Any] = {PREDLOG: _lazy()}
