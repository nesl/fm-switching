#!/usr/bin/env python3
"""E45b switch, read once by the coordinator. Default OFF.

    live2_alert_recheck_excludes_prep   the ALERT release re-check prices its queue input as W minus
                                        the evidence-preparation tokens in W (the background kinds
                                        `share_admission.BACKGROUND_KINDS`: piece, whole, touch).

ONE READER OF W MOVES: the alert re-check. The recall arrival gate (`la_arrival_admission`, over the
published in-flight rows), the recall and assistance re-check, share admission, the D162 charge and W
itself are unchanged. The engine still prefills every preparation token, so an alert admitted by this
switch can be late.

INSTANCE attribute only: a truthy CLASS attribute or a non-bool raises.
"""
from __future__ import annotations

from typing import Any

SWITCH = "live2_alert_recheck_excludes_prep"
LOG_NAME = "e45_prepw.jsonl.gz"
COUNTERS = ("e45_alert_recheck_evals", "e45_alert_recheck_evals_with_prep",
            "e45_alert_recheck_refused", "e45_alert_recheck_flipped",
            "e45_alert_released_old_w_refused", "e45_alert_w_prep_tokens_sum")


class PrepWSwitchError(RuntimeError):
    """The switch was set on a class, is not a bool, or cannot reach a decision."""


def arm_enables(arm: Any) -> bool:
    if any(k.__dict__.get(SWITCH, False) is not False for k in type(arm).__mro__):
        raise PrepWSwitchError("%s is set on a CLASS of %s; it must be an instance attribute"
                               % (SWITCH, type(arm).__name__))
    v = getattr(arm, "__dict__", {}).get(SWITCH, False)
    if type(v) is not bool:
        raise PrepWSwitchError("%s must be a bool, got %r" % (SWITCH, v))
    return v
