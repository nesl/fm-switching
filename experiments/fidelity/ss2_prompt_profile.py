#!/usr/bin/env python3
"""SS2 cloud / device prompt profiling (user ruling D345, job 2). Offline: no policy run, no harness.

Sends the 1,042 committed StudySS2 questions (RefSpatial 277, RealWorldQA 765) to ONE OpenAI-compatible
vLLM endpoint, ONE REQUEST AT A TIME (no concurrency: every latency here is a single-request latency),
temperature 0, and scores every answer with the committed StudySS2 scorers (imported, never
reimplemented). Three prompt formats:

  A  the offline SS2 kit prompts exactly (ss2_bench_kit.refspatial_prompt, max 256 = manifest
     gen_max_new_tokens; realworldqa_prompt = question verbatim, max 16); seed 0 (ss2_run.py).
  B  valid but short: RefSpatial asks for ONE point "(x, y)" on Qwen3-VL's native 0..1000 grid, cap 24;
     RealWorldQA is the question verbatim (it already carries "single word or number" / "only the letter"),
     cap 16, i.e. B == A for RealWorldQA by construction; seed 0.
  C  the CURRENT live2 harness SS body, REFERENCE ONLY: bodies.build_body(kind="recall") with the robot
     MCQ recall template (StudyO-Q4 build_messages), header coordinator.HEADER_TEXT, max_tokens and seed
     from bodies.RECALL_GEN (512, 42). Only rwq MCQ is scored; RefSpatial and rwq free-form are UNSCORABLE.

HEADLINE (user rulings 2026-11-28): (1) the headline "fraction within 2 s" is COMPLETION time (D146 rule: an SS
answer is delivered when generation ends, scorer/score.py LIVE2_DELIVERY=completion), field
frac_within_2s_completion = total_s <= 2 s; the first-line figure is a diagnostic only. (2) the headline question
set is the EVAL part (730 of 1,042: the 70 percent the harness samples, fleet/trace.py ss_questions("ss2","eval")),
reported BESIDE all 1,042 (the set the frozen FAIR constant 0.073896 = 648/1042 - 571/1042 used). Every run profiles
all 1,042 so both are available. (3) the headline cloud-minus-device format-A gap uses the HARNESS wrap on both
tiers; the OFFLINE wrap is run only as the reproduction control (648 cloud / 571 device).

Two WRAPS (how the image and text are put in the body):
  harness  what live2 sends: [text header "D2 history", image part with a client uuid, text prompt],
           the image as the RAW staged file bytes under --frames-root/<qid>|img labelled image/jpeg
           (bodies._data_url), body built by the committed bodies.build_body. DEFAULT for every format; the HEADLINE wrap.
  offline  what ss2_run.py sent: [text prompt, image], the image re-encoded by ss2_bench_kit.jpeg_data_url
           (JPEG q90, no uuid). Used for the format-A REPRODUCTION CONTROL ONLY, never a headline (must give 648 / 571).

Caching: vLLM prefix caching is on in the server; every harness-wrap request carries a per-question
cache_salt and a per-question client uuid unique to this run tag, so neither the text prefix cache nor the
multimodal cache can serve it warm across questions or formats (cold single-shot). The offline wrap has no
uuid, so its multimodal cache is keyed by image CONTENT and repeated RefSpatial images are served warm
within a pass, exactly as in the committed StudySS2 run (reports/study_ss2.md within-image test).

Usage (H100, GPU 2, server already started by the caller):
  python3 -I ss2_prompt_profile.py --repo ~/FM-switching --format A --model cloud \
      --server http://127.0.0.1:8031/v1 --frames-root ~/data/live2/frames_by_ref
  python3 -I ss2_prompt_profile.py --repo . --summarize
  python3 -I ss2_prompt_profile.py --repo . --dry            # builds and prints prompts, sends nothing
No em dashes.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT = "ss2_prompt_profile.py"
DEFAULT_OUT = "results/fidelity/ss2_prompt_profile_2026-11-28"
SS_DEADLINE_S = 2.0
HARNESS_PREFILL_MEDIANS = {"refspatial": 360, "rwq_ff": 1373, "rwq_mcq": 1396}   # D345 facts
FORMATS = ("A", "B", "C")
WRAPS = ("harness", "offline")
SUBSETS = ("refspatial", "rwq_mcq", "rwq_ff")
MODELS = {"cloud": dict(served="32BI", slug="qwen3vl32b", device="h100nvl"),
          "device": dict(served="qwen3vl4b", slug="qwen3vl4b", device="jetson_orin")}
BOOT_SEED, BOOT_REPS = 7, 2000

# ---------------------------------------------------------------- format B (proposed text, see notes)
B_REFSPATIAL = ("Locate {obj} in this image. Reply with only one point, formatted as (x, y), where x and y "
                "are integers from 0 to 1000 giving the point's position normalized to the image width "
                "and height.")
B_REFSPATIAL_MAX = 24
B_SEED = 0


def setup_imports(repo: Path):
    for p in ("experiments/casestudy", "experiments/lib", "experiments/orchestration/live2"):
        sys.path.insert(0, str(repo / p))
    import ss2_bench_kit as K          # committed scorers, prompts, offline preprocessing
    import bodies as BD                # committed live2 body builder (harness wrap, format C)
    import cachekeys as CK
    import scores as S2                # committed harness recall-letter extraction (diagnostic for C)
    src = (repo / "experiments/orchestration/live2/coordinator.py").read_text()
    m = re.search(r'^HEADER_TEXT\s*=\s*"([^"]*)"', src, re.M)
    if not m:
        raise SystemExit("cannot read HEADER_TEXT from coordinator.py: STOP")
    return K, BD, CK, S2, m.group(1)


# ---------------------------------------------------------------- questions
def load_questions(repo: Path, K) -> List[Dict[str, Any]]:
    d = repo / "results/casestudy/study_ss2"
    split = json.loads((d / "ss2_dev_eval_split.json").read_text())["per_dataset"]
    part = {}
    for name, blk in split.items():
        part.update({q: "dev" for q in blk["dev_qids"]})
        part.update({q: "eval" for q in blk["eval_qids"]})
    rows = []
    for ds in ("refspatial", "realworldqa"):
        for ln in (d / f"{ds}_manifest.jsonl").read_text().splitlines():
            if not ln.strip():
                continue
            r = json.loads(ln)
            if ds == "refspatial":
                sub = "refspatial"
            else:
                sub = "rwq_mcq" if K.realworldqa_is_mcq(r["references"][0]) else "rwq_ff"
                assert (sub == "rwq_mcq") == (r["subset"] == "mcq"), r["qid"]
            r["_subset"] = sub
            r["_part"] = part.get(r["qid"])
            # the harness question, exactly as data_sources.ss2_questions builds it
            r["_harness_question"] = r.get("question") or r.get("prompt_text")
            rows.append(r)
    n = {s: sum(1 for r in rows if r["_subset"] == s) for s in SUBSETS}
    if n != {"refspatial": 277, "rwq_mcq": 438, "rwq_ff": 327}:
        raise SystemExit(f"manifest counts {n} do not reproduce 277 / 438 / 327: STOP")
    return rows


def prompt_of(fmt: str, row: Dict[str, Any], K, BD) -> Tuple[str, int, int]:
    """(prompt text, max_tokens, seed) for this format."""
    rs = row["dataset"] == "refspatial"
    if fmt == "A":
        return ((K.refspatial_prompt(row["object"]) if rs else K.realworldqa_prompt(row["question"])),
                int(row["gen_max_new_tokens"]), 0)
    if fmt == "B":
        if rs:
            return B_REFSPATIAL.format(obj=row["object"].strip()), B_REFSPATIAL_MAX, B_SEED
        return K.realworldqa_prompt(row["question"]), int(row["gen_max_new_tokens"]), B_SEED
    return (BD.recall_question_text(row["_harness_question"], []), int(BD.RECALL_GEN["max_tokens"]),
            int(BD.RECALL_GEN["seed"]))


# ---------------------------------------------------------------- images
def harness_image_path(frames_root: Optional[Path], row, src: str = "frames_by_ref",
                       data_root: Optional[Path] = None) -> Optional[Path]:
    """The file whose RAW bytes the harness wrap sends. `frames_by_ref` is the live2 staging
    (<frames_root>/<qid>|img, the H100); `manifest` is <data_root>/<manifest image>, for a host without
    the live2 staging (the Orin). Each row records the sha16 of the bytes sent, and --summarize refuses a
    cloud/device pair whose bytes differ."""
    if src == "manifest":
        p = (data_root / row["image"]) if data_root is not None else None
    else:
        p = (frames_root / f"{row['qid']}|img") if frames_root is not None else None
    return p if (p is not None and p.exists()) else None


def image_info(path: Path) -> Dict[str, Any]:
    from PIL import Image
    b = path.read_bytes()
    with Image.open(io.BytesIO(b)) as im:
        w, h, fmt = im.size[0], im.size[1], im.format
    return dict(bytes=len(b), sha16=hashlib.sha256(b).hexdigest()[:16], w=w, h=h, file_format=fmt)


# ---------------------------------------------------------------- bodies
def build_request(fmt, wrap, row, a, K, BD, CK, header, run_tag, img_path, data_root, dry=False):
    text, max_tokens, seed = prompt_of(fmt, row, K, BD)
    served = a.served_model or MODELS[a.model]["served"]
    dev = "asst-prof-" + row["qid"].replace("/", "-")
    sid = dev + "|ss0000"
    salt = CK.cache_salt(run_tag, dev)
    if wrap == "harness":
        frames = [dict(frame_ref=f"{row['qid']}|img", path=img_path)]
        if img_path is None:
            if not dry:
                raise FileNotFoundError(f"harness image {row['qid']}|img not under --frames-root")
            frames = [dict(frame_ref=f"{row['qid']}|img", path=None)]
        if fmt == "C":
            body = BD.build_body(kind="recall", device_id=dev, session_id=sid, run_tag=run_tag, salt=salt,
                                 header=header, frames=frames, question=row["_harness_question"],
                                 options=[], max_tokens=max_tokens, model=served)
        else:
            body = BD.build_body(kind="ss_profile", device_id=dev, session_id=sid, run_tag=run_tag,
                                 salt=salt, header=header, frames=frames, question=text, options=[],
                                 max_tokens=max_tokens, model=served)
            body["seed"] = seed
        body = BD.strip_internal(body, strip_hints=True)
        if dry and img_path is None:
            body["messages"][0]["content"][1]["image_url"] = {"url": "data:image/jpeg;base64,<DRY: not staged>"}
    else:
        if dry and data_root is None:
            url = "data:image/jpeg;base64,<DRY: offline q90 re-encode>"
        else:
            url = K.jpeg_data_url(str(data_root / row["image"]))
        body = dict(model=served, temperature=0.0, seed=seed, max_tokens=max_tokens, stream=True,
                    stream_options={"include_usage": True}, cache_salt=salt,
                    messages=[{"role": "user", "content": [{"type": "text", "text": text},
                                                           {"type": "image_url", "image_url": {"url": url}}]}])
    assert body["temperature"] == 0.0 and body["max_tokens"] == max_tokens and body.get("seed") == seed
    return body, text, max_tokens, seed


def content_digest(body: Dict[str, Any]) -> str:
    """Body digest without the per-run cache keys (salt, uuid) and image bytes: equal digests mean the
    same prompt text, part order and generation parameters."""
    b = json.loads(json.dumps(body))
    b.pop("cache_salt", None)
    for p in b["messages"][0]["content"]:
        p.pop("uuid", None)
        if p.get("type") == "image_url":
            p["image_url"] = "<img>"
    return hashlib.sha256(json.dumps(b, sort_keys=True).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- HTTP (one request, streamed)
def send(server: str, body: Dict[str, Any], timeout: float = 300.0) -> Dict[str, Any]:
    import requests
    t0 = time.monotonic()
    ttft_line = ttft_content = None
    parts: List[str] = []
    usage: Dict[str, Any] = {}
    finish = None
    with requests.post(server.rstrip("/") + "/chat/completions", json=body, stream=True, timeout=timeout) as r:
        status = r.status_code
        if status != 200:
            return dict(http_status=status, error=r.text[:300], total_s=time.monotonic() - t0)
        for line in r.iter_lines(decode_unicode=True):
            if not line or not line.strip():
                continue
            if ttft_line is None:
                ttft_line = time.monotonic() - t0          # harness definition (asyncbackend: first SSE line)
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            d = json.loads(payload)
            if isinstance(d.get("usage"), dict):
                usage = d["usage"]
            for ch in d.get("choices") or ():
                delta = ch.get("delta") or {}
                piece = delta.get("content") or delta.get("reasoning_content") or ""
                if piece:
                    if ttft_content is None:
                        ttft_content = time.monotonic() - t0   # kit definition (ss2_run: first content)
                    parts.append(piece)
                if ch.get("finish_reason"):
                    finish = ch["finish_reason"]
    total = time.monotonic() - t0
    return dict(http_status=status, text="".join(parts), ttft_line_s=ttft_line, ttft_s=ttft_content,
                total_s=total, prompt_tokens=usage.get("prompt_tokens"),
                output_tokens=usage.get("completion_tokens"), finish_reason=finish)


# ---------------------------------------------------------------- scoring (committed scorers only)
def score(fmt, row, answer: str, K, S2, data_root: Optional[Path]) -> Dict[str, Any]:
    """`correct` is the FAIR-table definition (episodic_lib.ss2_correctness): kit score >= 0.5."""
    sub = row["_subset"]
    if fmt == "C" and sub != "rwq_mcq":
        return dict(scorable=False, why=("UNSCORABLE: the harness MCQ recall template asks for a letter A-E; "
                                         "%s has no letter answer type" % sub),
                    diag_harness_letter=S2.recall_letter(answer)["cloud_letter"])
    if sub == "refspatial":
        if data_root is None:
            return dict(scorable=None, why="mask root not given (--data-root)")
        mask = K.load_binary_mask(str(data_root / row["mask"]))
        H, W = mask.shape[:2]
        pts = K.refspatial_parse_points(answer, W, H)
        acc = K.refspatial_point_accuracy(pts, mask)
        return dict(scorable=True, point_accuracy=acc, n_points=int(len(pts)), points=pts.tolist(),
                    correct=bool(acc >= 0.5))
    s, subset = K.realworldqa_score(answer, row["references"][0])
    out = dict(scorable=True, exact_match=s, kit_subset=subset, correct=bool(s >= 0.5))
    if fmt == "C":
        out["diag_harness_letter"] = S2.recall_letter(answer)["cloud_letter"]
    return out


# ---------------------------------------------------------------- statistics
def _pct(v, p):
    import numpy as np
    return float(np.percentile(np.asarray(v, dtype=float), p)) if len(v) else None


def boot_ci(x: List[float]) -> List[Optional[float]]:
    import numpy as np
    if not x:
        return [None, None]
    x = np.asarray(x, dtype=float)
    rs = np.random.RandomState(BOOT_SEED)
    m = x[rs.randint(0, len(x), size=(BOOT_REPS, len(x)))].mean(axis=1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def boot_gap_ci(a: List[float], b: List[float]) -> List[Optional[float]]:
    """Paired bootstrap over questions (same index resample for both tiers)."""
    import numpy as np
    if not a:
        return [None, None]
    a, b = np.asarray(a, float), np.asarray(b, float)
    rs = np.random.RandomState(BOOT_SEED)
    idx = rs.randint(0, len(a), size=(BOOT_REPS, len(a)))
    g = a[idx].mean(axis=1) - b[idx].mean(axis=1)
    return [float(np.percentile(g, 2.5)), float(np.percentile(g, 97.5))]


def dist(v: List[float]) -> Dict[str, Any]:
    v = [float(x) for x in v if x is not None]
    if not v:
        return dict(n=0)
    return dict(n=len(v), mean=sum(v) / len(v), median=_pct(v, 50), p95=_pct(v, 95), min=min(v), max=max(v))


def subset_stats(rows: List[Dict[str, Any]], c_ttft: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    ok = [r for r in rows if r.get("http_status") == 200]
    sc = [r for r in ok if (r.get("score") or {}).get("scorable")]
    corr = [1.0 if r["score"]["correct"] else 0.0 for r in sc]
    dec_ms = [1000.0 * (r["total_s"] - r["ttft_s"]) for r in ok if r.get("ttft_s") is not None]
    st = dict(n_sent=len(rows), n_ok=len(ok), n_scorable=len(sc),
              unscorable=(len(sc) == 0 and len(ok) > 0),
              accuracy=(sum(corr) / len(corr) if corr else None), k=int(sum(corr)), ci95=boot_ci(corr),
              output_tokens=dist([r.get("output_tokens") for r in ok]),
              prompt_tokens=dist([r.get("prompt_tokens") for r in ok]),
              decode_ms=dist(dec_ms),
              ttft_content_s=dist([r.get("ttft_s") for r in ok]),
              ttft_first_line_s=dist([r.get("ttft_line_s") for r in ok]),
              e2e_single_request_s=dist([r.get("total_s") for r in ok]),
              finish_length_fraction=(sum(1 for r in ok if r.get("finish_reason") == "length") / len(ok)
                                      if ok else None),
              frac_within_2s_completion=(sum(1 for r in ok if r["total_s"] <= SS_DEADLINE_S) / len(ok) if ok else None),
              frac_first_line_within_2s_DIAGNOSTIC_NOT_HEADLINE=(sum(1 for r in ok if (r.get("ttft_line_s") or 1e9) <= SS_DEADLINE_S)
                                         / len(ok) if ok else None))
    if sc and "point_accuracy" in sc[0]["score"]:
        st["mean_point_accuracy"] = sum(r["score"]["point_accuracy"] for r in sc) / len(sc)
        st["n_zero_points"] = sum(1 for r in sc if r["score"]["n_points"] == 0)
    if c_ttft:
        # this format's decode on top of the HARNESS (format C) prefill measured for the same question
        v = [c_ttft[r["qid"]] + (r["total_s"] - r["ttft_s"]) for r in ok
             if r["qid"] in c_ttft and r.get("ttft_s") is not None]
        st["frac_within_2s_at_harness_prefill"] = (sum(1 for x in v if x <= SS_DEADLINE_S) / len(v)) if v else None
        st["n_at_harness_prefill"] = len(v)
    return st


# ---------------------------------------------------------------- run
def tag_of(a) -> str:
    m = MODELS[a.model]
    return f"ss2_prompt_profile_{a.format}{a.wrap}_{m['slug']}_{a.device_slug or m['device']}"


def run(a, repo, K, BD, CK, S2, header):
    out = (repo / a.out) if not Path(a.out).is_absolute() else Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tag = tag_of(a)
    pq = out / (tag + "_perquestion.jsonl")
    meta_p = out / (tag + "_runmeta.json")
    for frozen in ("oracle_fair_table.json", "fair_const.py"):
        assert frozen not in str(pq)
    if meta_p.exists():
        meta = json.loads(meta_p.read_text())
        if meta["server"] != a.server or meta["served_model"] != (a.served_model or MODELS[a.model]["served"]):
            raise SystemExit("resume with a different server or model than the run started with: STOP")
    else:
        meta = dict(run_tag=f"ssprof-{a.format}-{a.wrap}-{a.model}-{time.strftime('%Y%m%dT%H%M%S')}",
                    server=a.server, served_model=a.served_model or MODELS[a.model]["served"],
                    started=time.strftime("%F %T"))
    run_tag = meta["run_tag"]
    done = set()
    if pq.exists():
        for ln in pq.read_text().splitlines():
            try:
                r = json.loads(ln)
            except json.JSONDecodeError:
                continue
            if r.get("http_status") == 200:
                done.add(r["qid"])
    rows = [r for r in load_questions(repo, K) if r["_subset"] in a.subsets]
    if a.part != "all":
        rows = [r for r in rows if r["_part"] == a.part]
    if a.n:
        rows = rows[:a.n]
    frames_root = Path(a.frames_root).expanduser() if a.frames_root else None
    data_root = Path(a.data_root).expanduser() if a.data_root else None
    if a.wrap == "harness":
        miss = [r["qid"] for r in rows if harness_image_path(frames_root, r, a.harness_image_src, data_root) is None]
        if miss:
            raise SystemExit(f"{len(miss)} harness images missing under {frames_root} (first {miss[:3]}): STOP")
    if data_root is None and (a.wrap == "offline" or any(r["_subset"] == "refspatial" for r in rows)):
        raise SystemExit("--data-root (the ss2_data dir with refspatial masks / offline images) is required: STOP")
    meta.update(format=a.format, wrap=a.wrap, model=a.model, n_planned=len(rows), header=header,
                concurrency="one request at a time (sequential); every latency is single-request",
                caching=("prefix caching on; harness wrap: per-question cache_salt + client uuid unique to the "
                         "run tag, so text and multimodal caches cannot serve a question warm (cold single-shot); "
                         "offline wrap: no uuid, multimodal cache keyed by image content, repeated RefSpatial "
                         "images warm within the pass as in the committed StudySS2 run"),
                frames_root=str(frames_root), data_root=str(data_root), harness_image_src=a.harness_image_src)
    meta_p.write_text(json.dumps(meta, indent=1) + "\n")
    t_start = time.time()
    with open(pq, "a") as fh:
        for i, row in enumerate(rows):
            if row["qid"] in done:
                continue
            img = (harness_image_path(frames_root, row, a.harness_image_src, data_root)
                   if a.wrap == "harness" else None)
            body, text, mt, seed = build_request(a.format, a.wrap, row, a, K, BD, CK, header, run_tag, img, data_root)
            res = None
            for att in range(a.retries + 1):
                try:
                    res = send(a.server, body)
                    if res.get("http_status") == 200:
                        break
                except Exception as e:                                   # noqa: BLE001
                    res = dict(http_status=None, error=repr(e)[:300])
                time.sleep(1.5 * (att + 1))
            rec = dict(qid=row["qid"], subset=row["_subset"], split_part=row["_part"], format=a.format,
                       wrap=a.wrap, model=a.model, served_model=body["model"], prompt_sent=text,
                       header_sent=(header if a.wrap == "harness" else None), max_tokens=mt, seed=seed,
                       temperature=0.0, body_content_digest=content_digest(body),
                       image=(image_info(img) if img is not None else
                              dict(source="offline q90 re-encode of " + row["image"])), **res)
            if res.get("http_status") == 200:
                rec["raw_output"] = res["text"]
                rec["score"] = score(a.format, row, res["text"].strip(), K, S2, data_root)
                rec["parsed_answer"] = (rec["score"].get("points") if row["_subset"] == "refspatial"
                                        else res["text"].strip())
            fh.write(json.dumps(rec, default=float) + "\n")
            fh.flush()
            if (i + 1) % 25 == 0:
                print(f"  {tag} {i + 1}/{len(rows)} elapsed {time.time() - t_start:.0f}s", flush=True)
    meta["stopped"] = time.strftime("%F %T")
    meta_p.write_text(json.dumps(meta, indent=1) + "\n")
    summarize_one(a, repo, out, tag)


def _read_pq(p: Path) -> Dict[str, Dict[str, Any]]:
    last: Dict[str, Dict[str, Any]] = {}
    for ln in p.read_text().splitlines():
        r = json.loads(ln)
        if r.get("http_status") == 200 or r["qid"] not in last:
            last[r["qid"]] = r
    return last


def summarize_one(a, repo, out, tag):
    sys.path.insert(0, str(repo / "experiments/lib"))
    from _provenance import stamp
    rows = _read_pq(out / (tag + "_perquestion.jsonl"))
    c_ttft = None
    if a.model == "cloud" and a.format != "C":
        cp = out / (tag.replace(f"_{a.format}{a.wrap}_", f"_C{a.wrap}_") + "_perquestion.jsonl")
        if cp.exists():
            c_ttft = {q: r["ttft_s"] for q, r in _read_pq(cp).items() if r.get("ttft_s") is not None}
    res = dict(format=a.format, wrap=a.wrap, model=a.model,
               per_subset={s: subset_stats([r for r in rows.values() if r["subset"] == s], c_ttft)
                           for s in SUBSETS},
               per_subset_eval_part={s: subset_stats([r for r in rows.values()
                                                      if r["subset"] == s and r["split_part"] == "eval"])
                                     for s in SUBSETS},
               harness_prefill_medians=HARNESS_PREFILL_MEDIANS, deadline_s=SS_DEADLINE_S,
               bootstrap=dict(seed=BOOT_SEED, reps=BOOT_REPS, kind="percentile, per-question resample"),
               correct_definition="kit score >= 0.5 (episodic_lib.ss2_correctness, the FAIR-table definition)")
    m = MODELS[a.model]
    res["_provenance"] = stamp(script=SCRIPT, model=m["slug"], device=a.device_slug or m["device"],
                               n=len(rows), seed=(0 if a.format != "C" else 42), args=a)
    (out / (tag + ".json")).write_text(json.dumps(res, indent=1, default=float) + "\n")
    print("wrote", out / (tag + ".json"))


def summarize_all(a, repo):
    """Cross-run table: per format x wrap x subset, cloud and device accuracy and the paired cloud-minus-
    device gap. Only MATCHED (format, wrap) pairs are gapped; a mixed pair is never formed. B rwq falls
    back to A rwq of the same wrap and model, flagged, because the B and A RealWorldQA bodies are
    content-identical (proved by body_content_digest equality, checked here)."""
    sys.path.insert(0, str(repo / "experiments/lib"))
    from _provenance import stamp
    out = (repo / a.out) if not Path(a.out).is_absolute() else Path(a.out)
    runs: Dict[Tuple[str, str, str], Dict[str, Dict[str, Any]]] = {}
    for p in sorted(out.glob("ss2_prompt_profile_*_perquestion.jsonl")):
        m = re.match(r"ss2_prompt_profile_([ABC])(harness|offline)_(qwen3vl32b|qwen3vl4b)_(\w+?)_perquestion", p.name)
        if m:
            runs[(m.group(1), m.group(2), "cloud" if m.group(3) == "qwen3vl32b" else "device")] = _read_pq(p)
    table, notes = {}, []
    for (fmt, wrap, model) in list(runs):
        if fmt in ("A", "B"):
            other = "B" if fmt == "A" else "A"
            src, have = runs.get((other, wrap, model)), runs[(fmt, wrap, model)]
            if src:
                n_fill = n_diff = 0
                for q, r in src.items():
                    if r["subset"] == "refspatial":
                        continue
                    if q not in have:
                        have[q] = dict(r, format=fmt, _filled_from=other)
                        n_fill += 1
                    elif have[q].get("body_content_digest") != r.get("body_content_digest"):
                        n_diff += 1
                if n_diff:
                    raise SystemExit(f"{fmt}/{other} {wrap} {model}: {n_diff} rwq bodies differ in content: STOP")
                if n_fill:
                    notes.append(f"{fmt} {wrap} {model}: {n_fill} rwq rows taken from {other} "
                                 f"(content-identical bodies)")
    tables, pooleds = {}, {}
    for part in ("eval", "all"):
        table, pooled = {}, {}
        keep = (lambda r: True) if part == "all" else (lambda r: r.get("split_part") == "eval")
        for fmt in FORMATS:
            for wrap in WRAPS:
                cl, dv = runs.get((fmt, wrap, "cloud")), runs.get((fmt, wrap, "device"))
                pairs = {}
                for s in SUBSETS:
                    cell = {}
                    for nm, rr in (("cloud", cl), ("device", dv)):
                        if rr:
                            cell[nm] = subset_stats([r for r in rr.values() if r["subset"] == s and keep(r)])
                    if cl and dv:
                        qs = sorted(q for q in cl if q in dv and cl[q]["subset"] == s and keep(cl[q])
                                    and (cl[q].get("score") or {}).get("scorable")
                                    and (dv[q].get("score") or {}).get("scorable"))
                        ca = [1.0 if cl[q]["score"]["correct"] else 0.0 for q in qs]
                        da = [1.0 if dv[q]["score"]["correct"] else 0.0 for q in qs]
                        bad = [q for q in qs if (cl[q].get("image") or {}).get("sha16") != (dv[q].get("image") or {}).get("sha16")]
                        if bad:
                            raise SystemExit(f"{fmt}|{wrap}|{s}: {len(bad)} questions sent DIFFERENT image bytes to "
                                             f"cloud and device (first {bad[:3]}): a mixed-input gap is refused: STOP")
                        if qs:
                            cell["gap_cloud_minus_device"] = dict(n=len(qs), gap=sum(ca) / len(qs) - sum(da) / len(qs),
                                                                  ci95=boot_gap_ci(ca, da))
                            pairs[s] = (ca, da)
                    if cell:
                        table[f"{fmt}|{wrap}|{s}"] = cell
                if len(pairs) == len(SUBSETS):
                    ca = [x for s in SUBSETS for x in pairs[s][0]]
                    da = [x for s in SUBSETS for x in pairs[s][1]]
                    pooled[f"{fmt}|{wrap}"] = dict(
                        n=len(ca), k_cloud=int(sum(ca)), k_device=int(sum(da)), acc_cloud=sum(ca) / len(ca),
                        acc_device=sum(da) / len(da), gap=(sum(ca) - sum(da)) / len(ca), ci95=boot_gap_ci(ca, da),
                        note="POOLED COUNT over the three subsets (the FAIR-table definition), paired bootstrap "
                             "over questions; the per-subset gaps are primary and are never averaged")
        tables[part], pooleds[part] = table, pooled
    table = tables["all"]
    pooled = pooleds["all"]
    headline = dict(
        definition=("cloud 32B minus device 4B accuracy, format A, HARNESS wrap on BOTH tiers (header, part order, "
                    "uuid, raw staged bytes), temperature 0, one request at a time; correct = kit score >= 0.5"),
        question_set_headline=("EVAL part, 730 of 1,042 (RefSpatial 194, rwq_mcq 307, rwq_ff 229): the questions the "
                               "harness samples (fleet/trace.py ss_questions(question_set, 'eval'), D143 ruling A)"),
        question_set_beside="all 1,042 (the set the frozen FAIR constant used)",
        eval_part=dict(per_subset={s: tables["eval"].get(f"A|harness|{s}", {}).get("gap_cloud_minus_device")
                                   for s in SUBSETS}, pooled=pooleds["eval"].get("A|harness")),
        all_1042=dict(per_subset={s: tables["all"].get(f"A|harness|{s}", {}).get("gap_cloud_minus_device")
                                  for s in SUBSETS}, pooled=pooleds["all"].get("A|harness")),
        reproduction_control_offline_wrap=dict(
            eval_part=pooleds["eval"].get("A|offline"), all_1042=pooleds["all"].get("A|offline"),
            expected_all_1042="648 cloud / 571 device, gap 77/1042 = 0.073896"),
        committed_offline_reference=dict(
            note="from the committed StudySS2 answers (the A-offline run must reproduce these)",
            all_1042=dict(k_cloud=648, k_device=571, gap=77 / 1042),
            eval_part=dict(n=730, k_cloud=449, k_device=407, gap=42 / 730)))
    # A offline reproduction control against the committed StudySS2 answers
    ctrl = {}
    d = repo / "results/casestudy/study_ss2"
    for model, sfx in (("cloud", "cloud32b"), ("device", "device")):
        rr = runs.get(("A", "offline", model))
        if not rr:
            continue
        same = tot = 0
        for ds in ("refspatial", "realworldqa"):
            for r in json.loads((d / f"{ds}_{sfx}.json").read_text())["rows"]:
                if r["qid"] in rr and rr[r["qid"]].get("raw_output") is not None:
                    tot += 1
                    same += int(rr[r["qid"]]["raw_output"] == r.get("answer_raw"))
        obs = {s_: sum(1 for r in rr.values() if r["subset"] == s_ and (r.get("score") or {}).get("correct"))
               for s_ in SUBSETS}
        obs["total"] = sum(obs.values())
        com = {"cloud": dict(refspatial=103, rwq_mcq=313, rwq_ff=232, total=648),
               "device": dict(refspatial=70, rwq_mcq=279, rwq_ff=222, total=571)}[model]
        ctrl[model] = dict(n_compared=tot, n_identical_raw=same, committed_k=com, observed_k=obs,
                           reproduces_committed_k=(obs == com), n_rows=len(rr))
    res = dict(headline_A_gap_harness_wrap=headline, table_all_1042=table, table_eval_part=tables["eval"],
               pooled_all_1042=pooled, pooled_eval_part=pooleds["eval"], notes=notes,
               reproduction_control_A_offline=ctrl,
               frozen_fair_gap=dict(value=0.073896, set="all 1,042 (648/1042 - 571/1042)", offline_wrap=True,
                                    source="experiments/analysis/oracle/fair_const.py (FROZEN, read only)"),
               never_averaged="refspatial, rwq_mcq and rwq_ff are reported separately")
    res["_provenance"] = stamp(script=SCRIPT, model="qwen3vl32b+qwen3vl4b", n=None, args=a)
    (out / "ss2_prompt_profile_summary.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print("wrote", out / "ss2_prompt_profile_summary.json")


def dry(a, repo, K, BD, CK, S2, header):
    rows = load_questions(repo, K)
    pick = []
    for s in SUBSETS:
        pick += [r for r in rows if r["_subset"] == s][:3]
    digests = {}
    for fmt in FORMATS:
        print("=" * 100)
        print(f"FORMAT {fmt}  (wrap={a.wrap}, model={a.model}, nothing is sent)")
        for r in pick:
            body, text, mt, seed = build_request(fmt, a.wrap, r, a, K, BD, CK, header, "ssprof-DRY", None, None, dry=True)
            digests[(fmt, r["qid"])] = content_digest(body)
            parts = [(p["type"], p.get("text") if p["type"] == "text" else
                      (str(p.get("image_url"))[:48] + ("  uuid=" + p["uuid"] if p.get("uuid") else "")))
                     for p in body["messages"][0]["content"]]
            gen = {k: body.get(k) for k in ("temperature", "max_tokens", "seed", "stream")}
            print(f"--- {r['qid']} [{r['_subset']}, {r['_part']}] gen={gen} salt={body['cache_salt']}")
            for t, v in parts:
                print(f"    [{t}] {v!r}")
    same = all(digests[("A", r["qid"])] == digests[("B", r["qid"])] for r in pick if r["_subset"] != "refspatial")
    print("=" * 100)
    print(f"B == A body content digest on every rwq dry question: {same}")
    print(f"header read from coordinator.py HEADER_TEXT: {header!r}; RECALL_GEN: {BD.RECALL_GEN}")


def image_audit(a, repo, K):
    """CPU only. For every question, the sha16 / format / dims of the image bytes each harness source would send:
    frames_by_ref (the live2 staging, what the harness really sends) and manifest (the decoded PNG under the
    data root). The cloud and device passes MUST send the same bytes (--summarize refuses a pair otherwise), so
    this decides whether the Orin may use the manifest images or must be given a copy of the staged files."""
    out = (repo / a.out) if not Path(a.out).is_absolute() else Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    frames_root = Path(a.frames_root).expanduser() if a.frames_root else None
    data_root = Path(a.data_root).expanduser() if a.data_root else None
    rows, tab = load_questions(repo, K), {}
    n = dict(questions=len(rows), have_frames=0, have_manifest=0, both=0, same_bytes=0, diff_bytes=0)
    for r in rows:
        e = {}
        for src in ("frames_by_ref", "manifest"):
            pth = harness_image_path(frames_root, r, src, data_root)
            e[src] = image_info(pth) if pth is not None else None
        n["have_frames"] += e["frames_by_ref"] is not None
        n["have_manifest"] += e["manifest"] is not None
        if e["frames_by_ref"] and e["manifest"]:
            n["both"] += 1
            same = e["frames_by_ref"]["sha16"] == e["manifest"]["sha16"]
            n["same_bytes"] += same
            n["diff_bytes"] += (not same)
        e["manifest_image_sha16"] = r.get("image_sha16")
        tab[r["qid"]] = e
    (out / "ss2_prompt_profile_image_audit.json").write_text(json.dumps(dict(counts=n, per_question=tab), indent=1))
    print(json.dumps(n))
    print("wrote", out / "ss2_prompt_profile_image_audit.json",
          "| run on the H100 (both roots) and on the Orin (manifest root); compare the sha16 columns")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--format", choices=FORMATS)
    ap.add_argument("--wrap", choices=WRAPS, default="harness")
    ap.add_argument("--model", choices=tuple(MODELS), default="cloud")
    ap.add_argument("--served-model", default=None)
    ap.add_argument("--device-slug", default=None, help="override the provenance device slug, e.g. h100nvl "
                                                        "when the 4B is run on the H100 (must be SAID)")
    ap.add_argument("--server", default="http://127.0.0.1:8031/v1")
    ap.add_argument("--frames-root", default="~/data/live2/frames_by_ref")
    ap.add_argument("--data-root", default="/dev/shm/ss2_data")
    ap.add_argument("--harness-image-src", choices=("frames_by_ref", "manifest"), default="frames_by_ref")
    ap.add_argument("--subsets", nargs="+", default=list(SUBSETS), choices=SUBSETS)
    ap.add_argument("--part", choices=("all", "dev", "eval"), default="all")
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--summarize", action="store_true")
    ap.add_argument("--image-audit", action="store_true")
    a = ap.parse_args()
    repo = Path(a.repo).expanduser().resolve()
    K, BD, CK, S2, header = setup_imports(repo)
    if a.dry:
        return dry(a, repo, K, BD, CK, S2, header)
    if a.summarize:
        return summarize_all(a, repo)
    if a.image_audit:
        return image_audit(a, repo, K)
    if not a.format:
        ap.error("--format is required")
    if a.format == "C" and a.model == "device":
        ap.error("format C is the cloud harness body, reference only; there is no device C")
    run(a, repo, K, BD, CK, S2, header)


if __name__ == "__main__":
    main()
