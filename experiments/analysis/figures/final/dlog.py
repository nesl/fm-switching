"""Per-request, per-opportunity and per-unit tables derived from the D356 cell logs (read-only, cached in WORK/cache)."""
import os
import pickle
import statistics as st
import sys

import fdata

CACHE = os.path.join(fdata.WORK, "cache")
os.makedirs(CACHE, exist_ok=True)
TYPE = {"robo": "recall", "asst": "assistance", "dash": "alert"}


def qtype(dev):
    return TYPE.get(str(dev)[:4], "other")


def cached(key):
    def deco(fn):
        def w(cell, *a):
            p = os.path.join(CACHE, f"{key}_{cell}_{'_'.join(map(str, a))}.pkl")
            if os.path.exists(p):
                return pickle.load(open(p, "rb"))
            v = fn(cell, *a)
            pickle.dump(v, open(p, "wb"))
            return v
        return w
    return deco


@cached("req")
def requests(cell):
    out = []
    for r in fdata.jl(cell, "request.jsonl.gz"):
        ts, tf, td = r.get("t_submit"), r.get("t_first_token"), r.get("t_done")
        out.append(dict(rid=r.get("request_id"), dev=r.get("device_id"), t=ts, tft=tf, tdone=td,
                        ttft=(tf - ts) if (tf is not None and ts is not None) else None,
                        dur=(td - ts) if (td is not None and ts is not None) else None,
                        path=r.get("cache_path"), prompt=r.get("prompt_tokens"), cached=r.get("cached_tokens"),
                        cfrac=r.get("cached_fraction"), out=r.get("output_tokens"), opp=r.get("opportunity_id"),
                        did=r.get("decision_id"), abandoned=bool(r.get("abandoned")), status=r.get("http_status"),
                        traffic=r.get("traffic_mix")))
    return out


@cached("outc")
def outcomes(cell):
    out = []
    for o in fdata.jl(cell, "outcomes.jsonl.gz"):
        cp = o.get("cloud_payload") or {}
        out.append(dict(opp=o.get("opportunity_id"), dev=o.get("device_id"), kind=o.get("kind"), t=o.get("t_opportunity"),
                        deadline=o.get("deadline_s"), within=bool(o.get("within_L")), delivered=o.get("t_delivered"),
                        cloud_on_time=cp.get("on_time"), has_cloud=bool(cp), rid=cp.get("request_id"),
                        qid=o.get("question_id"), play=o.get("play_id")))
    return out


@cached("rows")
def score_rows(cell):
    import json
    c = json.load(open(os.path.join(fdata.cell_dir(cell), "cell.json")))["score"]["score"]
    return dict(robot=c.get("robot_rows") or [], assist=c.get("assistive_rows") or [])


def median(xs):
    xs = [x for x in xs if x is not None]
    return st.median(xs) if xs else None


def quantile(xs, q):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    k = (len(xs) - 1) * q
    f = int(k)
    c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def ttft_by_minute(cell, devtypes=None, width=60, run_s=1200):
    """median first-token time per time window over answered requests (window of t_submit)."""
    rs = [r for r in requests(cell) if r["ttft"] is not None and (devtypes is None or qtype(r["dev"]) in devtypes)]
    nb = int(run_s // width)
    out = []
    for i in range(nb):
        v = [r["ttft"] for r in rs if i * width <= r["t"] < (i + 1) * width]
        out.append((i * width + width / 2, median(v), len(v)))
    return out


@cached("units")
def units_timed(cell, device_only=False):
    """[(kind, key, t_opportunity, correct_in_time)] with the canon.collect_units definition (device_only gives the floor)."""
    FD = fdata.FD()
    C, E = FD.C, FD.C.E
    path = fdata.cell_dir(cell)
    c = E.load_cell(path)
    rr = (((c.get("score") or {}).get("score") or {}).get("robot_rows")) or []
    over = C.over32k_oids(path)
    tmap = {o["opp"]: o["t"] for o in outcomes(cell)}
    out = []
    for r in rr:
        oid = r.get("opportunity_id")
        if oid is None or oid in over:
            continue
        ok = (bool(r.get("device_correct")) and (r.get("device_latency_s") or 1e9) <= 3.0) if device_only \
            else bool(r.get("standing_correct_by_deadline"))
        out.append(("R", oid, tmap.get(oid), int(ok), r.get("device_id")))
    corr = E.ss2_correctness()
    refused, present = C.refused_and_present(path)
    for o in E.read_jsonl_gz(os.path.join(path, "outcomes.jsonl")):
        if not str(o.get("device_id", "")).startswith("asst"):
            continue
        qid = o.get("question_id")
        cc = corr.get(qid)
        if cc is None:
            continue
        if device_only:
            ok = cc.get("device")
        else:
            cp = o.get("cloud_payload") or {}
            verified = E.delivery_status(o, refused, present) == "delivered"
            on_time = (bool(cp.get("on_time")) or bool(o.get("within_L"))) and verified
            ok = cc.get("cloud") if on_time else cc.get("device")
        out.append(("S", qid, o.get("t_opportunity"), int(bool(ok)), o.get("device_id")))
    return out


def windows(items, width=30, run_s=1200):
    """count items by window; items = [(t, value)]"""
    nb = int(run_s // width)
    acc = [0.0] * nb
    for t, v in items:
        if t is None:
            continue
        i = min(int(t // width), nb - 1)
        acc[i] += v
    return acc


def opp_table(cell):
    """one row per recall/assistance opportunity: device, t, deadline, source ('cloud' on time or 'device'), request sent."""
    sr = score_rows(cell)
    oc = {o["opp"]: o for o in outcomes(cell)}
    sent = {}
    for r in requests(cell):
        if r["opp"]:
            sent.setdefault(r["opp"], []).append(r)
    out = []
    for r in sr["robot"]:
        o = oc.get(r["opportunity_id"], {})
        out.append(dict(opp=r["opportunity_id"], dev=r["device_id"], type="recall", t=o.get("t"), deadline=o.get("deadline"),
                        source=r.get("source_by_deadline"), correct=bool(r.get("standing_correct_by_deadline")),
                        cloud_correct=r.get("cloud_correct"), device_correct=bool(r.get("device_correct")),
                        sent=r["opportunity_id"] in sent or r.get("cloud_correct") is not None, cache=r.get("cache_path")))
    for r in sr["assist"]:
        o = oc.get(r["opportunity_id"], {})
        sc = r.get("standing_score_by_deadline")
        out.append(dict(opp=r["opportunity_id"], dev=r["device_id"], type="assistance", t=o.get("t"), deadline=o.get("deadline"),
                        source=r.get("source_by_deadline"), correct=None, cloud_correct=None, device_correct=None,
                        sent=r["opportunity_id"] in sent, on_time=r.get("on_time"), cache=None, qid=r.get("question_id")))
    return out
