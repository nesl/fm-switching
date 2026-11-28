#!/usr/bin/env python3
"""Grade completed cloud SS answers from a cell's ss_text.jsonl with each dataset's OWN scorer (D345, SS format B).

Scoring is NOT reimplemented: experiments/fidelity/ss2_prompt_profile.py `score` (:249-270; RefSpatial point-in-mask
via ss2_bench_kit.refspatial_parse_points / refspatial_point_accuracy, RWQ via ss2_bench_kit.realworldqa_score,
correct = kit score >= 0.5, the FAIR definition) and `load_questions` / `_read_pq` / `setup_imports` are imported.
The RefSpatial point is read on Qwen3-VL's 0..1000 grid and scaled to the image size by the kit (COORD_MODE).

  cell mode:      ss_text_grade.py --cell CELLDIR --repo REPO --data-root SS2_DATA --out OUTDIR
  validate mode:  ss_text_grade.py --validate PERQ.jsonl [...] --repo REPO [--data-root SS2_DATA]

A held-out/any cell with no ss_text.jsonl RAISES. A completed SS request (request.jsonl, http 200, assistance
device) with no ss_text row, a missing mask, or an unreadable question id is a counted SCORER FAILURE
(summary.scorer_failures, exit code 2), never a silent wrong answer.
"""
import argparse, collections, gzip, json, re, sys
from pathlib import Path

_REFUSE = re.compile(r"\b(i('m| am)? (sorry|unable|cannot|can't)|cannot (help|assist|locate|find)|can't (help|assist|locate|find)|unable to)\b", re.I)


def _lines(p):
    p = Path(p)
    if p.suffix == ".gz":
        return [json.loads(l) for l in gzip.open(p, "rt") if l.strip()]
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def _find(d, name):
    for n in (name + ".gz", name):
        if (Path(d) / n).exists():
            return Path(d) / n
    return None


def load_profiler(repo):
    repo = Path(repo)
    sys.path.insert(0, str(repo / "experiments/fidelity"))
    import ss2_prompt_profile as P
    K, BD, CK, S2, header = P.setup_imports(repo)
    rows = {r["qid"]: r for r in P.load_questions(repo, K)}
    return P, K, S2, rows


def grade_text(P, K, S2, row, text, data_root, fmt="B", http_status=200):
    """-> dict(correct, score, parser_status, n_points, points). correct is None only when a mask is missing."""
    sub = row["_subset"]
    if http_status != 200:
        return dict(correct=False, score=0.0, parser_status="http_error", n_points=None, points=None)
    if text is None or not str(text).strip():
        return dict(correct=False, score=0.0, parser_status="empty_text", n_points=None, points=None)
    try:
        s = P.score(fmt, row, text, K, S2, Path(data_root) if data_root else None)
    except FileNotFoundError:
        return dict(correct=None, score=None, parser_status="mask_missing", n_points=None, points=None)
    if s.get("scorable") is None:
        return dict(correct=None, score=None, parser_status="mask_missing", n_points=None, points=None)
    if sub == "refspatial":
        st = "ok"
        if s["n_points"] == 0:
            st = "refused" if _REFUSE.search(text) else "no_point_parsed"
        return dict(correct=s["correct"], score=s["point_accuracy"], parser_status=st,
                    n_points=s["n_points"], points=s["points"])
    st = "ok"
    if sub == "rwq_mcq" and K.extract_mcq_answer(text, ("A", "B", "C", "D")) == "":
        st = "refused" if _REFUSE.search(text) else "no_letter"
    return dict(correct=s["correct"], score=s["exact_match"], parser_status=st, n_points=None, points=None)


def grade_cell(cell, repo, data_root, out=None, fmt="B"):
    cell = Path(cell)
    p = cell / "ss_text.jsonl"
    if not p.exists():
        raise SystemExit("SCORER FAILURE: %s has no ss_text.jsonl (SS answer text was not logged; the cloud SS "
                         "answers of this cell cannot be graded)" % cell)
    P, K, S2, qrows = load_profiler(repo)
    texts = _lines(p)
    by_rid = {t["request_id"]: t for t in texts}
    cj = json.load(open(cell / "cell.json"))
    arows = {r["opportunity_id"]: r for r in cj["score"]["score"]["assistive_rows"]}
    rq = _find(cell, "request.jsonl")
    completed = []
    if rq is not None:
        completed = [r for r in _lines(rq) if str(r.get("device_id", "")).startswith("asst") and r.get("http_status") == 200
                     and r.get("opportunity_id") in arows]
    fails = collections.Counter()
    graded = []
    for t in texts:
        qid = t.get("question_id") or (arows.get(t.get("opportunity_id")) or {}).get("question_id")
        row = qrows.get(qid)
        if row is None:
            fails["unknown_question_id"] += 1
            continue
        g = grade_text(P, K, S2, row, t.get("answer_text", t.get("text")), data_root, fmt, t.get("http_status", 200))
        if g["correct"] is None:
            fails["mask_missing"] += 1
        a = arows.get(t.get("opportunity_id"))
        graded.append(dict(request_id=t["request_id"], opportunity_id=t.get("opportunity_id"), question_id=qid,
                           subset=row["_subset"], prompt_format=t.get("prompt_format"), correct=g["correct"],
                           score=g["score"], parser_status=g["parser_status"], n_points=g["n_points"],
                           on_time=bool(a and a.get("source_by_deadline") == "cloud"),
                           answer_text=(t.get("answer_text") or "")[:200]))
    missing = [r["request_id"] for r in completed if r["request_id"] not in by_rid]
    if missing:
        fails["completed_request_without_text"] = len(missing)
    summ = {"cell": str(cell), "n_ss_rows": len(arows), "n_completed_cloud_ss_requests": len(completed),
            "n_ss_text_rows": len(texts), "n_ss_answers_lacking_text": len(missing),
            "completion_on_time": sum(1 for a in arows.values() if a.get("source_by_deadline") == "cloud"),
            "parser_status": dict(collections.Counter(g["parser_status"] for g in graded)), "by_subset": {}}
    for sub in ("refspatial", "rwq_mcq", "rwq_ff"):
        gs = [g for g in graded if g["subset"] == sub]
        sv = [g for g in gs if g["on_time"]]
        c = lambda xs: sum(1 for g in xs if g["correct"])
        summ["by_subset"][sub] = dict(n_graded=len(gs), n_correct=c(gs), served_on_time=len(sv), served_correct=c(sv),
                                      served_correct_share=(c(sv) / len(sv) if sv else None))
    sv = [g for g in graded if g["on_time"]]
    summ["served_ss_correct_share_all"] = (sum(1 for g in sv if g["correct"]) / len(sv)) if sv else None
    summ["scorer_failures"] = dict(fails)
    if out:
        o = Path(out); o.mkdir(parents=True, exist_ok=True)
        (o / "ss_graded.jsonl").write_text("".join(json.dumps(g, sort_keys=True) + "\n" for g in graded))
        (o / "ss_graded_summary.json").write_text(json.dumps(summ, indent=1, sort_keys=True))
    return summ, graded


def validate(files, repo, data_root):
    P, K, S2, qrows = load_profiler(repo)
    res, bad = {}, 0
    for f in files:
        last = P._read_pq(Path(f))
        k = collections.Counter(); n = collections.Counter(); mism = []; pt_mism = []; nomask = 0
        for qid, r in last.items():
            row = qrows[qid]; sub = row["_subset"]
            fmt = r.get("format", "B")
            g = grade_text(P, K, S2, row, r.get("text"), data_root, fmt, r.get("http_status", 200))
            logged = r["score"]
            if g["correct"] is None:
                nomask += 1
                H, W = row["height"], row["width"]
                pts = K.refspatial_parse_points(r.get("text") or "", W, H).tolist()
                if pts != logged.get("points"):
                    pt_mism.append(qid)
                g["correct"] = bool(logged.get("correct"))   # mask step taken from the profiler, flagged below
            n[sub] += 1; k[sub] += int(bool(g["correct"]))
            if bool(g["correct"]) != bool(logged.get("correct")):
                mism.append(qid)
        res[str(f)] = dict(n=dict(n), correct=dict(k), row_mismatches=len(mism), first_mismatch=mism[:3],
                           refspatial_without_mask_point_parse_only=nomask, parsed_point_mismatches=len(pt_mism))
        bad += len(mism) + len(pt_mism)
    return res, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--data-root", default="/dev/shm/ss2_data")
    ap.add_argument("--cell"); ap.add_argument("--out"); ap.add_argument("--format", default="B")
    ap.add_argument("--validate", nargs="+")
    a = ap.parse_args()
    if a.validate:
        res, bad = validate(a.validate, a.repo, a.data_root)
        print(json.dumps(res, indent=1)); sys.exit(1 if bad else 0)
    summ, _ = grade_cell(a.cell, a.repo, a.data_root, a.out, a.format)
    print(json.dumps(summ, indent=1, sort_keys=True))
    sys.exit(2 if summ["scorer_failures"] else 0)


if __name__ == "__main__":
    main()
