"""D345 SS FORMAT B: the single-shot assistance (SS) prompt format switch. No em dashes.

FM_SS_FORMAT=letter (default, unset or empty) is today's behaviour, byte for byte: the SS body is the
robot MCQ recall template (bodies.recall_question_text), max_tokens 512, seed 42 (bodies.RECALL_GEN).
FM_SS_FORMAT=B sends every SS request the format-B prompt exactly as profiled by
experiments/fidelity/ss2_prompt_profile.py (harness wrap, format B), for every arm:
  RefSpatial   "Locate {obj} in this image. Reply with only one point, ..." (obj = manifest `object`), max_tokens 24
  RealWorldQA  the manifest question stripped, verbatim (MCQ and free-form alike), max_tokens 16
  temperature 0, seed 0 (the profile's B_SEED; NOT the harness RECALL_GEN seed 42), stream true.
Anything else raises. Only the SS request body changes: the trace, the decisions' inputs and the
estimated token counts (the trace's history_tokens) are untouched.
"""
import os
from typing import Any, Dict, Optional

FORMATS = ("letter", "B")
ENV = "FM_SS_FORMAT"

# Copied VERBATIM from experiments/fidelity/ss2_prompt_profile.py lines 56-60 (B_REFSPATIAL, B_REFSPATIAL_MAX, B_SEED);
# prompt_of(fmt="B") is lines 122-131 of the same file (refspatial: B_REFSPATIAL.format(obj=row["object"].strip());
# realworldqa: K.realworldqa_prompt(question) == question.strip(), ss2_bench_kit.py:205-206,
# max_tokens = manifest gen_max_new_tokens, which is 16 on all 765 RWQ rows).
B_REFSPATIAL = ("Locate {obj} in this image. Reply with only one point, formatted as (x, y), where x and y "
                "are integers from 0 to 1000 giving the point's position normalized to the image width "
                "and height.")
B_REFSPATIAL_MAX = 24
B_SEED = 0

_TABLE: Optional[Dict[str, Dict[str, Any]]] = None


def resolve(value: Optional[str] = None) -> str:
    v = os.environ.get(ENV) if value is None else value
    if v is None or v == "":
        return "letter"
    if v not in FORMATS:
        raise ValueError(f"{ENV} must be one of {FORMATS}, got {v!r}")
    return v


def text_log_on() -> bool:
    return os.environ.get("LIVE2_SS_TEXT_LOG", "0") == "1"


HELDOUT_SEEDS = (1, 2, 3, 8)


def heldout_guard(seed, env=None) -> bool:
    """D345: a HELD-OUT cell (FM_HELDOUT=1, set by the driver for seeds 1, 2, 3, 8, or the seed itself in
    HELDOUT_SEEDS) must run with FM_SS_FORMAT=B and LIVE2_SS_TEXT_LOG=1. Raises SystemExit otherwise; returns
    whether the cell is held-out."""
    e = os.environ if env is None else env
    held = e.get("FM_HELDOUT") == "1" or int(seed) in HELDOUT_SEEDS
    if held and (e.get(ENV) != "B" or e.get("LIVE2_SS_TEXT_LOG") != "1" or e.get("FAIR_TABLE") != "v2"):
        raise SystemExit(f"HELD-OUT GUARD: seed {seed} (FM_HELDOUT={e.get('FM_HELDOUT')!r}) needs {ENV}=B, LIVE2_SS_TEXT_LOG=1 and FAIR_TABLE=v2, "
                         f"got {ENV}={e.get(ENV)!r} LIVE2_SS_TEXT_LOG={e.get('LIVE2_SS_TEXT_LOG')!r} FAIR_TABLE={e.get('FAIR_TABLE')!r}: STOP (D345)")
    return held


def provenance() -> Dict[str, Any]:
    """The format ids and the device-table source (path + sha256) a cell records in header.json and run_meta.json."""
    f = resolve()
    import link_sync as _LS      # the policy-side price table this process loaded (import verifies its sha256 or aborts)
    out = dict(ss_format=f, ss_text_log=text_log_on(), fair_table=_LS.FAIR_TABLE, fair_table_tag=_LS.FAIR_TABLE_TAG,
               fair_table_sha256=_LS.FAIR_TABLE_TAG.rsplit(" ", 1)[-1],
               ss_cloud_format_id=("letter:robot_mcq_recall(study_o_q4.build_messages)+RECALL_GEN(512,seed42)" if f == "letter"
                                   else "B:ss2_prompt_profile B harness wrap (RefSpatial one point (x, y) cap 24; RWQ question verbatim cap 16; temperature 0 seed 0)"))
    if f == "B":
        import sys
        from pathlib import Path
        _f = str(Path(__file__).resolve().parent / "fleet")
        if _f not in sys.path:
            sys.path.insert(0, _f)
        import data_sources as DS
        out["ss_device_format_id"] = ("B:Orin qwen3vl4b harness wrap, identical JPEG: RefSpatial format B, RealWorldQA frames-based format A; "
                                      "score = kit score field, latency = profiler total_s (completion)")
        out["ss_device_table_sources"] = DS.ss2_orin_b_sources()
    else:
        out["ss_device_format_id"] = "letter:StudySS2 Orin offline wrap (study_ss2/*_device.json) + orin_device_latency_tables.json single_shot_total_s"
    return out


def b_spec(row: Dict[str, Any]) -> Dict[str, Any]:
    """The B (text, max_tokens, seed) of one manifest row (profile prompt_of, fmt B)."""
    if row["dataset"] == "refspatial":
        return dict(text=B_REFSPATIAL.format(obj=row["object"].strip()), max_tokens=B_REFSPATIAL_MAX,
                    seed=B_SEED, subset="refspatial")
    return dict(text=row["question"].strip(), max_tokens=int(row["gen_max_new_tokens"]), seed=B_SEED,
                subset="realworldqa")


def table() -> Dict[str, Dict[str, Any]]:
    """qid -> B spec, read from the committed StudySS2 manifests (the same files fleet.data_sources reads)."""
    global _TABLE
    if _TABLE is None:
        import json
        import sys
        from pathlib import Path
        _f = str(Path(__file__).resolve().parent / "fleet")
        if _f not in sys.path:
            sys.path.insert(0, _f)
        import data_sources as DS
        t: Dict[str, Dict[str, Any]] = {}
        for name, man, _dev, n_expect in DS.SS2_SOURCES:
            n = 0
            for ln in man.read_text().splitlines():
                if ln.strip():
                    r = json.loads(ln)
                    t[r["qid"]] = b_spec(r)
                    n += 1
            if n != n_expect:
                raise ValueError(f"StudySS2 {name} manifest has {n} rows, expected {n_expect}")
        _TABLE = t
    return _TABLE


def spec_for(question_id: Optional[str]) -> Dict[str, Any]:
    t = table()
    if question_id not in t:
        raise KeyError(f"FM_SS_FORMAT=B: SS question_id {question_id!r} is not in the StudySS2 manifests: STOP")
    return t[question_id]
