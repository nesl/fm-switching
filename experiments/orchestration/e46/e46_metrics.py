#!/usr/bin/env python3
"""E46 per-cell metrics and per-setting mean / min / max over seeds (CPU, read-only).

usage: FM_BLOCKSCORE_ROOT=DIR python3 -I e46_metrics.py CELLS [--repo PATH] [--out FILE]
CELLS lines: setting | seed | gpu | cell directory
DIR is a scorer mirror; it is filled from origin/main of --repo on first use (git show / archive).
Definitions: gain = pooled correct-by-deadline (figdata.cell_core) minus the seed's device-only floor
(441, 424, 423 for seeds 4, 5, 7); alert attainment = per-episode on-time attainment; per-device units
as in figures/appendix_v416/build_v416.py a4_units (targets alert 0.25, recall and assistance 0.90).
No em dashes.
"""
import argparse
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import block_score as BS                                                    # noqa: E402

FLOOR = {4: 441, 5: 424, 7: 423}
RHO = {"recall": 0.90, "assistance": 0.90, "alert": 0.25}


def units(FD, d):
    E, C = FD.C.E, FD.C
    sys.path.insert(0, os.path.join(BS.ROOT, "experiments/orchestration/live2"))
    import d179_rung2_verdict as VD                                         # noqa: PLC0415
    score = E.load_cell(d)["score"]["score"]
    outs = VD._read_jsonl(os.path.join(d, "outcomes.jsonl"))
    reqs = VD._read_jsonl(os.path.join(d, "request.jsonl")) or VD._read_jsonl(os.path.join(d, "requests.jsonl"))
    deliv = VD._committed_delivery(outs, reqs)
    per = {}

    def get(dev, t):
        return per.setdefault(dev, dict(type=t, n=0, ontime=0))
    for r in score["robot_rows"]:
        x = get(r["device_id"], "recall")
        x["n"] += 1
        x["ontime"] += r["source_by_deadline"] == "cloud"
    corr = E.ss2_correctness()
    refused, present = C.refused_and_present(d)
    for o in E.read_jsonl_gz(os.path.join(d, "outcomes.jsonl")):
        if not str(o.get("device_id", "")).startswith("asst") or corr.get(o.get("question_id")) is None:
            continue
        x = get(o["device_id"], "assistance")
        x["n"] += 1
        x["ontime"] += (bool((o.get("cloud_payload") or {}).get("on_time")) or bool(o.get("within_L"))) \
            and E.delivery_status(o, refused, present) == "delivered"
    for o in deliv.values():
        if VD._type_of(o.get("device_id")) != "alert":
            continue
        x = get(o["device_id"], "alert")
        x["n"] += 1
        x["ontime"] += VD._within(o, 1.0)
    return list(per.values())


def one(FD, setting, seed, gpu, d):
    core, dev = BS.score_cell(FD, d, os.path.basename(d))
    v = BS.validity(d)
    E = FD.C.E
    req = E.read_jsonl_gz(os.path.join(d, "request.jsonl"))
    kind = {r["request_id"]: r["kind"] for r in E.read_jsonl_gz(os.path.join(d, "booking.jsonl"))}
    ft = [(kind.get(x["request_id"]), x["t_first_token"] - x["t_submit"]) for x in req
          if x.get("t_first_token") is not None]
    q = [t for k, t in ft if k in ("monitor", "recall")]
    u = units(FD, d)
    p = os.path.join(d, "coordinator_result.json")
    co = E.read_json(p) if hasattr(E, "read_json") else None
    if co is None:
        import gzip                                                          # noqa: PLC0415
        co = json.load(open(p)) if os.path.exists(p) else json.load(gzip.open(p + ".gz", "rt"))
    s, c = co["arm_stats"], co["counts"]
    return dict(setting=setting, seed=seed, gpu=gpu, cell=os.path.basename(d), valid=v["valid"],
                gain=core["pooled_correct"] - FLOOR[seed], own_floor=dev["pooled_correct"],
                gain_recall=core["robot_correct"] - dev["robot_correct"],
                gain_assist=core["ss_correct"] - dev["ss_correct"],
                alert_attain=core["dash_attain_per_episode"],
                devices=len(u), meet=sum(x["ontime"] / x["n"] >= RHO[x["type"]] - 1e-12 for x in u),
                zero=sum(x["ontime"] == 0 for x in u),
                ttft_med_query_s=statistics.median(q), ttft_med_all_s=statistics.median(t for _, t in ft),
                WARM=s.get("state_chosen_WARM", 0), REFRESH=s.get("state_chosen_TOUCH", 0),
                RELOAD=s.get("state_chosen_RELOAD", 0), HOLD=s.get("state_chosen_HOLD_BACK", 0),
                refresh_submitted=c.get("submitted_touch", 0), planner_evals=s.get("state_decisions", 0),
                n_errors=v["n_errors"])


ap = argparse.ArgumentParser()
ap.add_argument("cells")
ap.add_argument("--repo", default=BS.REPO)
ap.add_argument("--out")
a = ap.parse_args()
BS.REPO = a.repo
BS.ensure_code()
FD = BS.load_modules()
rows = []
for line in open(a.cells):
    line = line.split("#")[0].strip()
    if line:
        setting, seed, gpu, d = [x.strip() for x in line.split("|")]
        rows.append(one(FD, setting, int(seed), gpu, d.rstrip("/")))
cols = ["gain", "gain_recall", "gain_assist", "alert_attain", "meet", "zero", "ttft_med_query_s",
        "ttft_med_all_s", "WARM", "REFRESH", "RELOAD", "HOLD", "refresh_submitted"]
head = ["setting", "seed", "gpu", "valid", "devices", "own_floor", "planner_evals", "n_errors"] + cols
L = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
f = lambda v: "%.3f" % v if isinstance(v, float) else str(v)
for r in rows:
    L.append("| " + " | ".join(f(r[k]) for k in head) + " |")
L += ["", "| setting | seeds | " + " | ".join(cols) + " |", "|" + "---|" * (len(cols) + 2)]
for s in dict.fromkeys(r["setting"] for r in rows):
    g = [r for r in rows if r["setting"] == s]
    L.append("| %s | %s | " % (s, ",".join(str(r["seed"]) for r in g)) + " | ".join(
        "%.3f (%s, %s)" % (statistics.mean(r[k] for r in g), f(min(r[k] for r in g)), f(max(r[k] for r in g)))
        for k in cols) + " |")
txt = "\n".join(L) + "\n"
print(txt)
if a.out:
    open(a.out, "w").write(txt)
    json.dump(rows, open(a.out + ".json", "w"), indent=1)
