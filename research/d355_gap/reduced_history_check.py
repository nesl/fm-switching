#!/usr/bin/env python3
"""Offline reduced-history accuracy check on the 69 LH-REQ x EVAL robot recall questions (the F16 set).

Variants of the SAME D2 history, 32B-I cloud model, harness body (bodies.build_body, header "D2 history",
recall question text = StudyO build_messages, RECALL_GEN: temperature 0, max_tokens 512, seed 42):
  full    every D2 frame (2 s stride, 2..t_ask) of the session at the question time (reference)
  recent  the harness RECENT send: k = ceil(n*467/(31+90n)) newest frames (cstate/coordinator formula)
  uni25   uniform subsample, 25 percent of frames   (linspace over the history, first and last included)
  uni10   uniform subsample, 10 percent of frames
  qdp30   query-aware pruning, 30 percent of frame tokens (see select_qdp)
CPU modes: --dry (bodies + token estimates, no server), --selftest. GPU mode: --run --endpoint URL --out DIR.
COLD PREFILL CONDITION: run against a server started with --no-enable-prefix-caching and
--mm-processor-cache-gb 0 (H100_COMMANDS.txt); every body also carries a unique cache_salt and unique
per-image uuids, so no request can hit a prefix or multimodal cache. One request at a time, 1 repeat.
"""
import argparse, gzip, hashlib, json, math, re, statistics, sys, time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANTS = ("full", "recent", "uni25", "uni10", "qdp30")
D2_TOK, D2_HDR, RECENT_TOK = 90, 31, 467
LAMBDA = 0.7          # MMR weight on relevance
QDP_FRAC = 0.30
MAN_REL = "results/orchestration/live2/pre/manifests/sember_d2_q88_manifest.jsonl.gz"
CAP_REL = "results/sember/study_f2/f2_captions_h100nvl.jsonl"
CHUNK_S = 30.0


# ------------------------------------------------------------------ selectors (pure, deterministic)
def n_for(frac, n):
    return max(1, min(n, int(math.floor(frac * n + 0.5))))


def select_full(times):
    return list(times)


def select_recent(times):
    n = len(times)
    whole = D2_HDR + D2_TOK * n
    k = max(1, min(n, -(-n * RECENT_TOK // whole)))
    return list(times[n - k:])


def select_uniform(times, frac):
    n = len(times)
    k = n_for(frac, n)
    if k == 1:
        return [times[n - 1]]
    idx = [int(math.floor(i * (n - 1) / (k - 1) + 0.5)) for i in range(k)]
    return [times[i] for i in idx]


_TOK = re.compile(r"[a-z0-9]+")
_STOP = set("the a an of and or to in on at is was were are be been it its this that these those with for from by as "
            "which what who whom where when how did do does after before earlier then than into out up down over "
            "i me my we our you your they them their he she his her not no yes about according".split())


def toks(s):
    return [w for w in _TOK.findall(s.lower()) if w not in _STOP]


def tfidf_vec(words, idf):
    c = Counter(words)
    v = {w: (1.0 + math.log(n)) * idf.get(w, idf["__unk__"]) for w, n in c.items()}
    nrm = math.sqrt(sum(x * x for x in v.values()))
    return {w: x / nrm for w, x in v.items()} if nrm > 0 else {}


def cos(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(w, 0.0) for w, x in a.items())


def build_idf(caption_texts):
    df = Counter()
    for t in caption_texts:
        df.update(set(toks(t)))
    N = len(caption_texts)
    idf = {w: math.log((1 + N) / (1 + d)) + 1.0 for w, d in df.items()}
    idf["__unk__"] = math.log(1 + N) + 1.0
    return idf


def select_qdp(times, query_text, chunk_caps, idf):
    """Query-aware evidence pruning to 30 percent of frame tokens (QDP adaptation, see H100_COMMANDS.txt).

    budget B = round(0.30 n) frames (90 tokens each, header and text excluded). The RECENT frames (select_recent)
    are always kept (the live path always has them) and count against B. Units = 30 s chunks [30k, 30k+30) of
    the remaining history that carry a committed StudyF2 caption. Greedy MMR:
        score(c) = LAMBDA * rel(c) - (1 - LAMBDA) * max_{s in kept chunks} cos(c, s)      (second term 0 for the first)
        rel(c)   = cos(tfidf(question + options), tfidf(caption_c));   nov(c) = 1 - max cos(c, s)
    Ties: higher rel, then earlier chunk. A chunk is added whole if it fits the remaining budget, else its frames
    are subsampled uniformly (select_uniform-style linspace) to the remaining count and selection stops.
    Pure python, no randomness, no model."""
    n = len(times)
    B = n_for(QDP_FRAC, n)
    keep = set(select_recent(times))
    rem = B - len(keep)
    if rem > 0:
        chunks = defaultdict(list)
        for t in times:
            if t not in keep:
                chunks[int(t // CHUNK_S)].append(t)
        q = tfidf_vec(toks(query_text), idf)
        cand = {k: (chunk_caps[k]) for k in chunks if k in chunk_caps}
        vec = {k: tfidf_vec(toks(c), idf) for k, c in cand.items()}
        rel = {k: cos(q, vec[k]) for k in vec}
        chosen = []
        while rem > 0 and len(chosen) < len(vec):
            best = None
            for k in sorted(vec):
                if k in chosen:
                    continue
                red = max((cos(vec[k], vec[s]) for s in chosen), default=0.0)
                sc = LAMBDA * rel[k] - (1 - LAMBDA) * red
                key = (sc, rel[k], -k)
                if best is None or key > best[0]:
                    best = (key, k)
            k = best[1]
            chosen.append(k)
            fr = chunks[k]
            if len(fr) <= rem:
                keep.update(fr)
                rem -= len(fr)
            else:
                keep.update(select_uniform(fr, rem / len(fr)) if rem > 1 else [fr[len(fr) // 2]])
                rem = 0
    return sorted(keep)


# ------------------------------------------------------------------ stats
def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def pct(v, q):
    v = sorted(v)
    if not v:
        return None
    i = (len(v) - 1) * q
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return round(v[lo] + (v[hi] - v[lo]) * (i - lo), 3)


def dist(v):
    return dict(mean=round(statistics.mean(v), 3), median=round(statistics.median(v), 3), p90=pct(v, 0.9),
                min=min(v), max=max(v)) if v else None


def parse_sse(lines):
    chunks, usage, finish, first = [], None, None, None
    for line in lines:
        if not line.startswith("data: ") or line == "data: [DONE]":
            continue
        j = json.loads(line[6:])
        if j.get("usage"):
            usage = j["usage"]
        for ch in j.get("choices", []):
            c = (ch.get("delta") or {}).get("content")
            if c:
                chunks.append(c)
            if ch.get("finish_reason"):
                finish = ch["finish_reason"]
    return "".join(chunks), usage, finish


# ------------------------------------------------------------------ repo plumbing
def find_repo(arg):
    for c in ([Path(arg)] if arg else []) + [HERE / "src", HERE.parent, Path.cwd()] + list(HERE.parents):
        if (c / "experiments/orchestration/live2/bodies.py").exists():
            return c.resolve()
    raise SystemExit("repo root not found: pass --repo (needs experiments/orchestration/live2/bodies.py)")


def load_repo(repo):
    sys.path[:0] = [str(repo / "experiments/orchestration/live2"), str(repo / "experiments/orchestration/live2/fleet")]
    import data_sources as DS
    import bodies as B
    import scores as SC
    return DS, B, SC


def load_questions(DS):
    S = DS.lh_req_sessions()
    out = [(sid, q) for sid, s in S.items() for q in s.questions]
    out.sort(key=lambda x: (x[0], x[1].t_ask, x[1].question_id))
    assert len(out) == 69, len(out)
    return out


def load_manifest(repo):
    man = defaultdict(dict)
    for l in gzip.open(repo / MAN_REL, "rt"):
        r = json.loads(l)
        sid, t = r["frame_ref"].split("|f")
        man[sid][round(float(t), 2)] = r
    return man


def load_captions(repo):
    caps = defaultdict(dict)
    for l in open(repo / CAP_REL):
        r = json.loads(l)
        caps[r["video_id"]][int(r["k"])] = r["caption"]
    return caps


def frame_ref(sid, t):
    return f"{sid}|f{t:08.2f}"


def history_times(DS, man, sid, t_ask):
    ts = [round(t, 2) for t in DS.d2_frames_in(0.0, t_ask)]
    miss = [t for t in ts if t not in man[sid]]
    if miss:
        raise SystemExit(f"{sid}: {len(miss)} D2 frames absent from the committed manifest")
    return ts


def variant_frames(variant, times, query_text, chunk_caps, idf):
    if variant == "full":
        return select_full(times)
    if variant == "recent":
        return select_recent(times)
    if variant == "uni25":
        return select_uniform(times, 0.25)
    if variant == "uni10":
        return select_uniform(times, 0.10)
    if variant == "qdp30":
        return select_qdp(times, query_text, chunk_caps, idf)
    raise ValueError(variant)


def est_prompt_tokens(n_frames, body_text_chars):
    return D2_HDR + D2_TOK * n_frames + int(round(body_text_chars / 4.0))


def frame_path(frames_root, man, sid, t):
    p = man[sid][t]["path"]
    tail = p.split("sember_d2_q88/", 1)[1]
    return Path(frames_root) / tail if frames_root else Path(p)


def build_plan(repo, frames_root):
    DS, B, SC = load_repo(repo)
    qs = load_questions(DS)
    man, caps = load_manifest(repo), load_captions(repo)
    idf = build_idf([c for v in caps.values() for c in v.values()])
    plan = []
    for sid, q in qs:
        times = history_times(DS, man, sid, q.t_ask)
        qtext = q.question + " " + " ".join(q.options)
        for v in VARIANTS:
            ts = variant_frames(v, times, qtext, caps.get(sid, {}), idf)
            plan.append(dict(question_id=q.question_id, session_id=sid, category=q.category, t_ask=q.t_ask,
                             gold=q.gold_letter, variant=v, n_history=len(times), n_frames=len(ts),
                             frame_times=ts, question=q.question, options=list(q.options),
                             n_captioned_chunks=len(caps.get(sid, {}))))
    return DS, B, SC, man, plan


def make_body(B, man, frames_root, r, with_images=True):
    frames = [dict(frame_ref=frame_ref(r["session_id"], t),
                   path=frame_path(frames_root, man, r["session_id"], t) if with_images else Path("/nonexistent"))
              for t in r["frame_times"]]
    salt = hashlib.sha256(f"redhist|{r['question_id']}|{r['variant']}".encode()).hexdigest()[:32]
    return B.build_body(kind="recall", device_id="redhist", session_id=r["session_id"],
                        run_tag=f"redhist|{r['variant']}|{r['question_id'][:12]}", salt=salt,
                        header="D2 history", frames=frames, question=r["question"], options=r["options"],
                        max_tokens=B.RECALL_GEN["max_tokens"], stream=True, defer_images=True,
                        est_tokens=D2_HDR + D2_TOK * len(frames))


def summarize_plan(plan, B):
    out = {}
    for v in VARIANTS:
        rows = [r for r in plan if r["variant"] == v]
        nf = [r["n_frames"] for r in rows]
        tk = [r["est_tokens"] for r in rows]
        out[v] = dict(n=len(rows), frames=dist(nf), est_prompt_tokens=dist(tk),
                      frac_of_full_frames=round(sum(nf) / sum(r["n_history"] for r in rows), 4))
    return out


def dry(a):
    repo = find_repo(a.repo)
    DS, B, SC, man, plan = build_plan(repo, a.frames_root)
    for r in plan:
        body = make_body(B, man, a.frames_root, r, with_images=False)
        txt = body["messages"][0]["content"][-1]["text"] + body["messages"][0]["content"][0]["text"]
        r["est_tokens"] = est_prompt_tokens(r["n_frames"], len(txt))
        r["body_digest"] = B.body_digest(body)
        r["seed"], r["max_tokens"], r["temperature"] = body["seed"], body["max_tokens"], body["temperature"]
    summ = summarize_plan(plan, B)
    cats = Counter(r["category"] for r in plan if r["variant"] == "full")
    res = dict(n_questions=len({r["question_id"] for r in plan}), n_sessions=len({r["session_id"] for r in plan}),
               n_requests=len(plan), categories=dict(cats), per_variant=summ,
               token_estimate="31 header + 90 per frame + chars/4 for text; the run records measured usage.prompt_tokens",
               plan=plan)
    Path(a.out).mkdir(parents=True, exist_ok=True)
    (Path(a.out) / "plan_dry.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "plan"}, indent=1))


# ------------------------------------------------------------------ run (GPU host)
def run(a):
    import httpx
    repo = find_repo(a.repo)
    DS, B, SC, man, plan = build_plan(repo, a.frames_root)
    if a.limit:
        keep = list(dict.fromkeys(r["question_id"] for r in plan))[:a.limit]
        plan = [r for r in plan if r["question_id"] in keep]
    missing = [str(frame_path(a.frames_root, man, r["session_id"], t)) for r in plan for t in r["frame_times"]
               if not frame_path(a.frames_root, man, r["session_id"], t).exists()]
    if missing:
        raise SystemExit(f"{len(set(missing))} frame files missing, first {missing[0]}")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    logp = out / "requests.jsonl"
    done = {(json.loads(l)["question_id"], json.loads(l)["variant"]) for l in open(logp)} if logp.exists() else set()
    cache_ok = not a.skip_cache_check
    with httpx.Client(timeout=None) as c:
        if cache_ok:
            m = c.get(a.endpoint.rstrip("/") + "/metrics").text
            hits = [l for l in m.splitlines() if l.startswith("vllm:prefix_cache_queries_total") or
                    l.startswith("vllm:prefix_cache_hits_total")]
            print("prefix-cache counters before:", hits)
        def post(r, tag):
            body = B.strip_internal(make_body(B, man, a.frames_root, r), strip_hints=True)
            B.materialize(body)
            t0 = time.perf_counter()
            ttft, err, lines = None, None, []
            try:
                with c.stream("POST", a.endpoint.rstrip("/") + "/v1/chat/completions", json=body) as resp:
                    if resp.status_code != 200:
                        err = f"HTTP {resp.status_code}: {resp.read()[:300]!r}"
                    else:
                        for line in resp.iter_lines():
                            lines.append(line)
                            if ttft is None and line.startswith("data: ") and '"content":"' in line.replace('": "', '":"'):
                                ttft = time.perf_counter() - t0
            except Exception as e:  # noqa: BLE001
                err = f"{type(e).__name__}: {e}"
            total = time.perf_counter() - t0
            text, usage, finish = parse_sse(lines) if not err else ("", None, None)
            return text, usage, finish, err, ttft, total
        w = plan[0]
        post(dict(w, variant="recent", frame_times=select_recent(w["frame_times"]),
                  question_id=w["question_id"] + "_warmup"), "warmup")
        for r in plan:
            if (r["question_id"], r["variant"]) in done:
                continue
            text, usage, finish, err, ttft, total = post(r, "run")
            pred = SC.recall_letter(text)["cloud_letter"] if text else "X"
            row = dict({k: v for k, v in r.items() if k not in ("frame_times", "options")},
                       prompt_tokens=usage and usage.get("prompt_tokens"),
                       cached_tokens=((usage or {}).get("prompt_tokens_details") or {}).get("cached_tokens"),
                       completion_tokens=usage and usage.get("completion_tokens"), ttft_s=ttft and round(ttft, 4),
                       total_s=round(total, 4), finish=finish, text=text, pred=pred, correct=bool(pred == r["gold"]),
                       error=err, cold_condition="no-enable-prefix-caching + mm-processor-cache-gb 0 + unique salt/uuids")
            with open(logp, "a") as f:
                f.write(json.dumps(row) + "\n")
            print(r["variant"], r["question_id"][:8], row["prompt_tokens"], row["ttft_s"], pred, r["gold"], err or "")
    report(out)


def report(out):
    rows = [json.loads(l) for l in open(Path(out) / "requests.jsonl")]
    res = {}
    for v in VARIANTS:
        rs = [r for r in rows if r["variant"] == v and not r["error"]]
        k = sum(r["correct"] for r in rs)
        res[v] = dict(n=len(rs), n_errors=sum(1 for r in rows if r["variant"] == v and r["error"]), correct=k,
                      acc=round(k / len(rs), 4) if rs else None, wilson95=wilson(k, len(rs)),
                      prompt_tokens=dist([r["prompt_tokens"] for r in rs if r["prompt_tokens"]]),
                      ttft_s=dist([r["ttft_s"] for r in rs if r["ttft_s"]]),
                      total_s=dist([r["total_s"] for r in rs]),
                      max_cached_tokens=max([r["cached_tokens"] or 0 for r in rs], default=0))
    (Path(out) / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


# ------------------------------------------------------------------ selftest (CPU, synthetic)
def selftest():
    times = [float(t) for t in range(2, 322, 2)]
    n = len(times)
    assert len(select_full(times)) == n
    r = select_recent(times)
    assert r == times[-len(r):] and 5 <= len(r) <= 7, len(r)
    u25, u10 = select_uniform(times, 0.25), select_uniform(times, 0.10)
    assert len(u25) == n_for(0.25, n) == 40 and len(u10) == 16 and u25[0] == times[0] and u25[-1] == times[-1]
    assert len(set(u25)) == len(u25) and u25 == sorted(u25)
    caps = {k: ("kitchen red spatula pan stove cooking" if k == 2 else "street bridge sign car road") for k in range(0, 8)}
    caps[5] = "red spatula placed on the shelf in kitchen"
    idf = build_idf(list(caps.values()) + ["people talking in a room", "a dog in a park"])
    q = "Where did I put the red spatula? shelf stove kitchen"
    s1, s2 = select_qdp(times, q, caps, idf), select_qdp(times, q, caps, idf)
    assert s1 == s2 and s1 == sorted(s1), "determinism"
    assert len(s1) == n_for(0.30, n), (len(s1), n_for(0.30, n))
    assert set(r) <= set(s1)
    ks = {int(t // 30) for t in s1 if t not in r}
    assert 2 in ks or 5 in ks, ks
    nocap = select_qdp(times, q, {}, idf)
    assert set(nocap) == set(r)
    short = [2.0, 4.0, 6.0]
    assert len(select_qdp(short, q, caps, idf)) >= 1 and len(select_uniform(short, 0.1)) == 1
    assert wilson(0, 0) == (None, None) and wilson(35, 69)[0] < 35 / 69 < wilson(35, 69)[1]
    assert pct([1, 2, 3, 4], 0.5) == 2.5
    t, u, f = parse_sse(['data: {"choices":[{"delta":{"content":"C"}}]}',
                         'data: {"choices":[{"delta":{},"finish_reason":"stop"}],"usage":{"prompt_tokens":9}}', "data: [DONE]"])
    assert t == "C" and u["prompt_tokens"] == 9 and f == "stop"
    try:
        repo = find_repo(None)
    except SystemExit:
        print("selftest ok (no repo found: plan build not exercised)")
        return
    DS, B, SC, man, plan = build_plan(repo, None)
    assert len(plan) == 69 * 5 and len({r["question_id"] for r in plan}) == 69
    for r in plan:
        assert r["n_frames"] >= 1 and set(r["frame_times"]) <= set(man[r["session_id"]])
        if r["variant"] == "qdp30":
            assert r["n_frames"] == n_for(0.30, r["n_history"])
    b = make_body(B, man, None, plan[0], with_images=False)
    assert b["seed"] == 42 and b["temperature"] == 0.0 and b["messages"][0]["content"][0]["text"] == "D2 history"
    print("selftest ok:", len(plan), "plan rows; body keys", sorted(b)[:6])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--endpoint", default="http://127.0.0.1:8031")
    ap.add_argument("--out", default="results/orchestration/reduced_history_check")
    ap.add_argument("--frames-root", default=str(Path.home() / "data/live2/jpeg/sember_d2_q88"))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--skip-cache-check", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.dry:
        return dry(a)
    if a.run:
        return run(a)
    ap.error("one of --dry --run --selftest")


if __name__ == "__main__":
    main()
