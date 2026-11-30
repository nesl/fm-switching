import sys, os, json, bisect, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lib
D = 300.0; LIMIT = 32768; STEP = 0.5; POST = 150.0; RUN = 1200.0
def qtok_bound(r):  # conservative text bound: chars/3 + 20 template tokens
    return (len(r["question"]) + sum(len(o) for o in r["options"])) // 3 + 20
def prep(seed):
    b = lib.base(seed)
    rec = b["records"]
    rob = sorted({r["device_id"] for r in rec if str(r["device_id"]).startswith("robo")})
    hb = {}
    for r in rec:
        if r["kind"] == "history_batch" and r["device_id"] in rob:
            hb.setdefault(r["session_id"], []).append(float(r["t"]))
    for v in hb.values(): v.sort()
    qs = sorted([r for r in rec if r["kind"] == "recall_question" and r["device_id"] in rob], key=lambda r: r["t"])
    ss = [r for r in rec if r["kind"] == "session_start" and r["device_id"] in rob]
    se = {r["session_id"]: float(r["t"]) for r in rec if r["kind"] == "session_end"}
    return b, rob, hb, qs, ss, se
def interrupted(hb, t0):
    out = set()
    for sid, ts in hb.items():
        i = bisect.bisect_left(ts, t0)
        if i < len(ts) and ts[i] < t0 + D: out.add(sid)
    return out
def evaluate(seed, P, t0):
    b, rob, hb, qs, ss, se = P
    R = t0 + D; isx = interrupted(hb, t0)
    aff = [q for q in qs if q["session_id"] in isx and q["t"] >= R]
    over = [q for q in aff if q["history_tokens"] + qtok_bound(q) > LIMIT]
    Q = sum(1 for q in aff if R + 10 <= q["t"] <= R + 120)
    return dict(t0=t0, R=R, Q=Q, pre10=sum(1 for q in aff if q["t"] < R + 10),
                r120_300=sum(1 for q in aff if R + 120 < q["t"] < R + 300),
                whole_postR=len(aff), during=sum(1 for q in qs if q["session_id"] in isx and t0 <= q["t"] < R),
                over=len(over), max_prompt=max([0] + [q["history_tokens"] + qtok_bound(q) for q in aff]))
if __name__ == "__main__":
    res = {}
    for seed in (4, 5, 6):
        P = prep(seed)
        hi = RUN - D - POST
        rows = [evaluate(seed, P, i * STEP) for i in range(int(hi / STEP) + 1)]
        res[seed] = rows
        json.dump(rows, open("search_s%d.json" % seed, "w"))
        okrows = [r for r in rows if r["over"] == 0]
        best = max(r["Q"] for r in okrows)
        top = sorted(rows, key=lambda r: (-r["Q"], r["t0"]))[:10]
        ch = min((r for r in okrows if r["Q"] == best), key=lambda r: r["t0"])
        plateau = [r["t0"] for r in okrows if r["Q"] == best]
        print("s%d grid [0,%.1f] n=%d  maxQ %d  chosen t0 %.1f  #t0 at max %d (first %.1f last %.1f)  over-limit any t0: %d  max prompt bound %d"
              % (seed, hi, len(rows), best, ch["t0"], len(plateau), plateau[0], plateau[-1], sum(1 for r in rows if r["over"]), max(r["max_prompt"] for r in rows)))
        for r in top: print("   top", r)
