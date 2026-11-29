#!/usr/bin/env python3
"""StreamScout-style prompted stop rule (D355): marker constants, parse, synthetic switch, counters.

Zero-shot stand-in for the paper's distilled / RL stop rule (arXiv 2609.00291). A ROBOT recall goes
to the cloud with the RECENT window and a prompt line that allows the marker `<need_more_context/>`
in place of a letter. On the marker the coordinator RE-ASKS the same question with D2 (the whole
history, the committed prompt WITHOUT the marker line, so it cannot loop). Every behaviour here is
reached only when the arm declares `live2_streamscout_marker = True`; no other arm touches it.

Imports nothing, so `bodies.py` and `coordinator.py` can both import it without a cycle.
"""
import hashlib
import os

MARKER = "<need_more_context/>"
PROMPT_LINE = ("If the frames shown are not enough to answer confidently, reply with exactly "
               "<need_more_context/> and nothing else.")
SYNTH_ENV = "LIVE2_SSP_SYNTH_RATE"
LOG_FILE = "streamscout_marker.jsonl"
COUNTERS = ("streamscout_marker", "streamscout_reask", "streamscout_reask_refused",
            "streamscout_marker_late", "streamscout_marker_vacuous", "streamscout_answered",
            "streamscout_reask_answered", "streamscout_suppressed_first")


def marker_state(text, final):
    """'marker' | 'prefix' | 'none' for the text of a robot-recall answer.

    marker  the stripped text starts with the marker (exact match, or the marker followed by more).
    prefix  NOT FINAL ONLY: the stripped text is empty or a proper prefix of the marker ('<',
            '<need', ...). A first streamed token can be any of these, so the answer is withheld
            until the stream ends.
    none    anything else, including a final text that is a truncated marker.
    """
    s = (text or "").lstrip()
    if s.startswith(MARKER):
        return "marker"
    if not final and (s == "" or MARKER.startswith(s)):
        return "prefix"
    return "none"


def synth_rate():
    try:
        return max(0.0, min(1.0, float(os.environ.get(SYNTH_ENV, "0") or 0.0)))
    except ValueError:
        return 0.0


def synth_marker(opportunity_id, rate=None):
    """Deterministic synthetic-marker switch for a DRY run (the dry future has no model text)."""
    r = synth_rate() if rate is None else float(rate)
    if r <= 0.0 or not opportunity_id:
        return False
    h = int(hashlib.sha1(str(opportunity_id).encode()).hexdigest()[:8], 16) / float(0xFFFFFFFF)
    return h < r
