#!/usr/bin/env python3
"""The DEVICE answer's confidence, per question, read from committed tables only.

StudyB-baselines amendment 2 (2026-11-13), item 3. CPU only; nothing here runs a model and
NOTHING IS SYNTHESIZED: a question with no committed device-answer probability returns None and
every policy that reads it must handle None.

WHICH TABLE, AND WHY. The harness scores a DEVICE recall answer as `4B-D2` (StudyE7 Job A, the
DEVICE PROXY of `recall_profiles.py`), so the confidence that belongs to that answer is StudyE7's
own per-question `letter_probs`: the probability mass on the letter the 4B actually emitted.

  primary    StudyE7 Job A  results/sember/study_e7/e7_requests_h100nvl.jsonl
             `letter_probs.mass[first_token]` - the same configuration the harness answers with
  secondary  StudyF4 Part A results/device/study_f4/partA_accuracy.jsonl
             `answer_logprob.logprob` on the real Jetson Orin, N = 1 (a last-3-s window, not D2)

The secondary table is the TRUE DEVICE measurement but a different representation, so it is used
only as a cross-check (`agreement()`), never as the value a policy reads. StudyD15 Part A
rejected the H100-for-Orin proxy as an exact numerical stand-in; both tables are therefore valid
for ordering and first-order value, not as exact device numbers.

LIMITATION, declared here and in the report: a policy that reads this confidence is assuming the
device answered BEFORE the decision epoch. The harness does not charge that device answer's
latency (StudyD8's 0.567 s) to an arm that then escalates to the cloud.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict, Optional

ROOT = Path(__file__).resolve().parents[3]
E7 = ROOT / "results/sember/study_e7/e7_requests_h100nvl.jsonl"
F4 = ROOT / "results/device/study_f4/partA_accuracy.jsonl"
# Single-shot confidences, written by experiments/casestudy/ss2_device_confidence.py from a
# re-recorded Orin 4B pass with logprobs (user ruling 2026-11-20). Absent until that pass runs, and
# absence is NOT an error: StudySS1 and StudySS2 recorded no probabilities, so None is the honest
# value for a single-shot question until it does.
SS2 = ROOT / "results/casestudy/study_ss2/ss2_device_confidence.json"

# D345 format B: under FM_SS_FORMAT=B the single-shot confidences come from the Orin format-B table instead
# (same schema as SS2; written by experiments/fidelity/ss2_b_device_confidence.py). FM_SS_CONF_B_PATH overrides the path.
# While the file is absent, a confidence-reading arm under B raises (letter is untouched, arms that do not read SS
# confidence never reach this).
SS2_B_PLACEHOLDER = ROOT / "results/casestudy/study_ss2/ss2_device_confidence_B.json"

_PRIMARY: Optional[Dict[str, float]] = None
_SECONDARY: Optional[Dict[str, float]] = None

SOURCE = dict(
    primary="StudyE7 Job A (4BI on StudyRH4's D2 input), per-question letter_probs mass on the "
            "emitted letter; the harness's own DEVICE answer configuration (4B-D2)",
    secondary="StudyF4 Part A (Jetson Orin, N = 1 last-3-s window), exp(answer_logprob); the "
              "true device but a different representation, used only as a cross-check",
    rule="committed values only; a question with no committed probability returns None")


def _load_primary() -> Dict[str, float]:
    global _PRIMARY
    if _PRIMARY is None:
        out: Dict[str, float] = {}
        if E7.exists():
            for line in E7.open():
                r = json.loads(line)
                lp = r.get("letter_probs") or {}
                mass, tok = lp.get("mass"), lp.get("first_token")
                if not mass or tok is None or tok not in mass:
                    continue
                v = float(mass[tok])
                q = r["question_id"]
                # several rows exist per question (retries); the LAST committed one wins, which
                # is the row `recall_profiles` also counts
                out[q] = max(0.0, min(v, 1.0))
        _PRIMARY = out
    return _PRIMARY


def _load_secondary() -> Dict[str, float]:
    global _SECONDARY
    if _SECONDARY is None:
        out: Dict[str, float] = {}
        if F4.exists():
            for line in F4.open():
                r = json.loads(line)
                if r.get("N") != 1:
                    continue
                al = r.get("answer_logprob") or {}
                if not isinstance(al, dict) or al.get("logprob") is None:
                    continue
                out[r["question_id"]] = float(math.exp(al["logprob"]))
        _SECONDARY = out
    return _SECONDARY


_SS2: Optional[Dict[str, float]] = None


def _load_ss2() -> Dict[str, float]:
    """Single-shot confidences, keyed by the SS2 qid (e.g. "realworldqa/0122").

    Kept in a SEPARATE table from the robot one on purpose. The mcq rule is byte-identical to the
    robot rule, the committed `letter_probs` mass on the emitted letter, but the free-form and
    point rules are a geometric mean token probability, and the point case is declared a WEAK
    signal. Merging them into one dict without that provenance would make two different notions of
    confidence indistinguishable at the point of use, which is the kind of thing `source_of()`
    exists to keep answerable.
    """
    global _SS2
    if _SS2 is None:
        out: Dict[str, float] = {}
        import os
        src = SS2
        if os.environ.get("FM_SS_FORMAT") == "B":
            src = Path(os.environ.get("FM_SS_CONF_B_PATH") or SS2_B_PLACEHOLDER)
            if not src.exists():
                raise RuntimeError(
                    "FM_SS_FORMAT=B: the format-B single-shot device-confidence table is absent (%s; set FM_SS_CONF_B_PATH "
                    "to the committed Orin B table). A confidence-reading arm must not fall back to the letter-era "
                    "table under B." % src)
        if src.exists():
            doc = json.loads(src.read_text())
            for q, v in (doc.get("confidence") or {}).items():
                out[str(q)] = max(0.0, min(float(v), 1.0))
        _SS2 = out
    return _SS2


def confidence(question_id: str) -> Optional[float]:
    """The committed device-answer confidence for one question, or None. Never synthesized.

    Robot questions come from StudyE7 Job A; single-shot questions from the re-recorded SS2 pass
    when it exists. The two key spaces are disjoint (a 64-hex digest against "<dataset>/<id>"), so
    the lookup order cannot mask one with the other.
    """
    v = _load_primary().get(question_id)
    if v is None:
        v = _load_ss2().get(question_id)
    return v


def source_of(question_id: str) -> Optional[str]:
    """Which table a value came from, so a report never has to guess."""
    if question_id in _load_primary():
        return "StudyE7 Job A letter_probs (robot)"
    if question_id in _load_ss2():
        return "StudySS2 re-record (single shot)"
    return None


def dev_median() -> Optional[float]:
    """The median committed device confidence over S-EMBER DEV questions ONLY.

    StudyB-baselines amendment 2 (2026-11-13): any constant fitted from S-EMBER data is fitted on
    the pre-registered DEV split (`sember_split.py`) and never on the questions a recall metric
    is reported over.
    """
    import statistics
    import sember_split as SS
    v = [c for q, c in _load_primary().items() if SS.is_dev(q)]
    return float(statistics.median(v)) if v else None


def coverage() -> Dict[str, object]:
    p, s = _load_primary(), _load_secondary()
    both = sorted(set(p) & set(s))
    import statistics
    d = [p[q] - s[q] for q in both]
    return dict(
        n_primary=len(p), n_secondary=len(s), n_both=len(both),
        primary_median=(statistics.median(p.values()) if p else None),
        secondary_median=(statistics.median(s.values()) if s else None),
        median_difference=(statistics.median(d) if d else None),
        spearman_like_agreement_rank=(_rank_agreement([p[q] for q in both],
                                                      [s[q] for q in both]) if both else None),
        source=SOURCE)


def _rank_agreement(a, b) -> float:
    """Spearman rho, written out so this module needs no scipy."""
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for k, i in enumerate(order):
            r[i] = float(k)
        return r
    ra, rb = ranks(a), ranks(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return float(num / den) if den else 0.0


if __name__ == "__main__":
    print(json.dumps(coverage(), indent=1, default=str))


# ---------------------------------------------------------------- per confidence type (D164)
# The ruling of 2026-11-22 item 2 and D164: a single threshold across confidence types is wrong,
# so a policy fits one per type and must be able to ask which type a question carries. The type
# and the value come from THE SAME committed row; handing a policy the value without its rule is
# exactly what `source_of` exists to prevent, and a floor fitted on mcq letter-mass applied to a
# geometric-mean token probability is the fault it prevents in practice.
_SS2_RULES: Optional[Dict[str, Dict[str, str]]] = None

CALIBRATION = ROOT / "results/orchestration/live2/cascade_calibration/cascade_thresholds.json"
# D345 format B: the SS floors refitted by the SAME committed procedure (cascade_threshold_calibration.py fit, median of the
# DEV rows per type) on the Orin format-B table; the robot floor and the episodic tau are carried unchanged.
CALIBRATION_B = ROOT / "results/orchestration/live2/cascade_calibration/cascade_thresholds_B.json"
_FLOORS: Optional[Dict[str, float]] = None
_FLOORS_PATH: Optional[Path] = None


def floors_path() -> Path:
    import os
    return CALIBRATION_B if os.environ.get("FM_SS_FORMAT") == "B" else CALIBRATION


def _load_ss2_rules() -> Dict[str, Dict[str, str]]:
    global _SS2_RULES
    if _SS2_RULES is None:
        out: Dict[str, Dict[str, str]] = {}
        if SS2.exists():
            for r in (json.loads(SS2.read_text()).get("rows") or []):
                out[str(r["qid"])] = dict(rule=str(r.get("rule")),
                                          signal_strength=str(r.get("signal_strength")),
                                          dataset=str(r.get("dataset")))
        _SS2_RULES = out
    return _SS2_RULES


def kind_of(question_id: Optional[str]) -> Optional[str]:
    """The CONFIDENCE TYPE of one question: robot | ss_mcq | ss_free_form | ss_point, or None.

    None means "no committed confidence of any type", which is the same condition every policy
    reading this module already handles. Nothing is synthesized and nothing is guessed from the
    shape of the id: the answer comes from the committed tables.
    """
    if question_id is None:
        return None
    q = str(question_id)
    if q in _load_primary() or q.lower() in _load_primary():
        return "robot"
    r = _load_ss2_rules().get(q) or _load_ss2_rules().get(q.lower())
    if r is None:
        return None
    if r["rule"] == "mcq_chosen_letter_mass":
        return "ss_mcq"
    return "ss_point" if r["signal_strength"] == "weak" else "ss_free_form"


def fitted_floors() -> Dict[str, float]:
    """The DEV-fitted per-type confidence floors, READ FROM THE COMMITTED FILE.

    Written by `live2/cascade_threshold_calibration.py fit` under the pre-registration in
    `research/prereg_cascade_calibration.md`, and never re-derived at use time: the LH-REQ work
    established that two independently written derivations of one partition differ somewhere and
    nothing catches it. Absence RAISES rather than falling back to a scalar, because a silent
    fallback to one threshold across types is the defect the calibration exists to remove.
    """
    global _FLOORS, _FLOORS_PATH
    path = floors_path()
    if _FLOORS is None or _FLOORS_PATH != path:
        if not path.exists():
            raise RuntimeError(
                "the DEV calibration file is missing: %s. Run "
                "`experiments/orchestration/live2/cascade_threshold_calibration.py fit` (format B: the same fit with "
                "SS2_CONF pointed at the B table, written to cascade_thresholds_B.json). A "
                "cascade arm may not fall back to one floor across confidence types, nor to the letter-era "
                "floors under FM_SS_FORMAT=B." % path)
        d = json.loads(path.read_text())
        _FLOORS = {str(k): (None if v is None else float(v))
                   for k, v in (d.get("confidence_floors") or {}).items()}
        if not _FLOORS:
            raise RuntimeError("the DEV calibration file carries no confidence_floors: %s"
                               % path)
        if path != CALIBRATION:
            base = {str(k): v for k, v in (json.loads(CALIBRATION.read_text()).get("confidence_floors") or {}).items()}
            if _FLOORS.get("robot") != base.get("robot"):
                raise RuntimeError("%s: the robot floor %r differs from the committed %r; only the single-shot floors may move under B"
                                   % (path, _FLOORS.get("robot"), base.get("robot")))
        _FLOORS_PATH = path
    return dict(_FLOORS)
