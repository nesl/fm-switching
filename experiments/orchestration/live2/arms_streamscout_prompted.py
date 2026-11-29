#!/usr/bin/env python3
"""D355: `streamscout-prompted`, the StreamScout-style PROMPTED stop rule (arXiv 2609.00291).

Zero-shot stand-in for the paper's distilled / RL stop rule: every recall goes to the cloud as
RECENT (the committed 467-token window, no fitted window). The arm cannot see answer text
(`RecallQuery` has only `device_answer_confidence`), so the stop rule lives in the coordinator:
for a ROBOT recall the cloud model is asked to answer or emit `<need_more_context/>`; on the marker
the coordinator re-asks with D2 (`coordinator._ssp_on_marker`). The switch the coordinator reads
is `live2_streamscout_marker` (plain attribute, False on every other arm).

SCOPE (declared, not hidden):
  * SS (assistance) recalls are ANSWER-ONLY: a session is one image, RECENT = D2, escalation is
    vacuous, so no marker line is sent for SS.
  * Dashcam is not a recall; the episodic stream takes `DEFAULTS["episodic_mode"]`.
  * The harness has no 8-frames-at-32-s-stride view and no query-salient view 3: view 2 = D2 = the
    whole history, a documented departure from the paper.

`streamscout-prompted-nomarker` is the NEGATIVE CONTROL: the identical arm with the switch off, so
it is answer-only RECENT (no marker line, no parse, no re-ask).
"""
from __future__ import annotations

from typing import Any, Dict

from arms import Live2ArmMixin
from interface import Action, DEFAULTS, Observation, Policy, RecallAction, StreamAction

SSP_VERSION = "streamscout-prompted-1.0"


class StreamScoutPromptedArm(Live2ArmMixin, Policy):
    name = "streamscout-prompted"
    case = "D"
    paper = ("StreamScout: Learning When to Look Deeper for Streaming Video Understanding, "
             "arXiv:2609.00291 (prompted zero-shot stop rule; not the distilled / RL one)")
    experiments = ("B-recall",)
    decides = ("recall_decision", "representation", "episodic_mode")
    defaults_used = ("cadence_s", "frame_count", "session_action", "order")
    arm_version = SSP_VERSION
    live2_source = "live2/arms_streamscout_prompted.py (D355)"
    live2_streamscout_marker = True

    def __init__(self, **kw: Any) -> None:
        if kw:
            raise TypeError("streamscout-prompted takes no parameters, got %s" % sorted(kw))
        self.stats: Dict[str, int] = dict(ssp_recall_decisions=0)

    def decide(self, obs: Observation) -> Action:
        rec = [RecallAction(q.query_id, "CLOUD", representation="RECENT") for q in obs.recall]
        self.stats["ssp_recall_decisions"] += len(rec)
        return Action(streams=[StreamAction(s.stream_id, DEFAULTS["episodic_mode"])
                               for s in obs.streams], recall=rec)


class StreamScoutPromptedNoMarkerArm(StreamScoutPromptedArm):
    name = "streamscout-prompted-nomarker"
    live2_streamscout_marker = False


class StreamScoutPromptedUni25Arm(StreamScoutPromptedArm):
    """D356 item 3: identical first pass; on the marker the re-ask carries the UNIFORM 25 percent
    subsample of the whole history (the paper's look-back view, `SSP.uniform_indices`) instead of
    the full D2 history. Read by `coordinator._submit_recall` through `live2_streamscout_reask_uni25`."""
    name = "streamscout-prompted-uni25"
    live2_streamscout_reask_uni25 = True


SSP_ARMS = {
    "streamscout-prompted": StreamScoutPromptedArm,
    "streamscout-prompted-nomarker": StreamScoutPromptedNoMarkerArm,
    "streamscout-prompted-uni25": StreamScoutPromptedUni25Arm,
}
