#!/usr/bin/env python3
"""E43 prediction-log switch, read once by the coordinator. Default OFF, logging only.

    live2_pred_log   sidecar pred_log.jsonl.gz: predicted first-token time and pre-send residency
                     belief, one row per submitted request.

INSTANCE attribute only, as the other v6 switches: a truthy CLASS attribute raises.
"""
from __future__ import annotations

from typing import Any

PRED_LOG_SWITCH = "live2_pred_log"


class PredLogSwitchError(RuntimeError):
    """The switch was set on a class, or is not a bool."""


def pred_log(arm: Any) -> bool:
    if any(bool(k.__dict__.get(PRED_LOG_SWITCH, False)) for k in type(arm).__mro__):
        raise PredLogSwitchError("%s is set on a CLASS of %s; it must be an instance attribute"
                                 % (PRED_LOG_SWITCH, type(arm).__name__))
    v = getattr(arm, "__dict__", {}).get(PRED_LOG_SWITCH, False)
    if type(v) is not bool:
        raise PredLogSwitchError("%s must be a bool, got %r" % (PRED_LOG_SWITCH, v))
    return v
