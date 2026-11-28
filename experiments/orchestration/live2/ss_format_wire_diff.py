#!/usr/bin/env python3
"""D345 wire check (CPU only). Diffs the SS request bodies the HARNESS put on the wire (LIVE2_SS_BODY_DUMP=<file>,
asyncbackend._ss_body_dump) against the bodies the PROFILE RUNNER (experiments/fidelity/ss2_prompt_profile.py,
format B, harness wrap, real staged image) builds for the same questions. Equal means: same prompt text, part order,
max_tokens, seed, temperature, stream, stream_options, model, and byte-identical image data URL (length and sha256).
Usage: python3 -I ss_format_wire_diff.py --repo . --dump <file> --frames-root ~/data/live2/frames_by_ref [--per-subset 3]
Exit 0 only if every dumped SS request matches and every subset has at least --per-subset requests. No em dashes."""
import argparse
import hashlib
import importlib.util
import json
import sys
import types
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dump", required=True)
    ap.add_argument("--frames-root", default="~/data/live2/frames_by_ref")
    ap.add_argument("--per-subset", type=int, default=3)
    ap.add_argument("--format", default="B", choices=("B",))
    a = ap.parse_args()
    repo = Path(a.repo).expanduser().resolve()
    spec = importlib.util.spec_from_file_location("ss2_prompt_profile", repo / "experiments/fidelity/ss2_prompt_profile.py")
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    K, BD, CK, S2, header = P.setup_imports(repo)
    rows = {r["qid"]: r for r in P.load_questions(repo, K)}
    fr = Path(a.frames_root).expanduser()
    args = types.SimpleNamespace(served_model=None, model="cloud")
    ok = bad = 0
    seen = {s: 0 for s in P.SUBSETS}
    for ln in Path(a.dump).read_text().splitlines():
        d = json.loads(ln)
        qid = d["frame_refs"][0].split("|")[0]
        r = rows[qid]
        img = P.harness_image_path(fr, r, "frames_by_ref", None)
        pb, ptext, pmt, pseed = P.build_request("B", "harness", r, args, K, BD, CK, header, "ssprof-wire", img, None)
        url = pb["messages"][0]["content"][1]["image_url"]["url"]
        pdig = P.content_digest(pb)
        w = json.loads(json.dumps(d["body"]))
        extra = sorted(set(w) - set(pb))
        for k in extra:
            w.pop(k)
        iu = None
        for p in w["messages"][0]["content"]:
            if p.get("type") == "image_url":
                iu = p["image_url"]
                p["image_url"] = "<img>"
                p.pop("uuid", None)
        w.pop("cache_salt", None)
        for p in pb["messages"][0]["content"]:
            p.pop("uuid", None)
        pb2 = json.loads(json.dumps(pb))
        pb2.pop("cache_salt", None)
        for p in pb2["messages"][0]["content"]:
            if p.get("type") == "image_url":
                p["image_url"] = "<img>"
        same_body = json.dumps(w, sort_keys=True) == json.dumps(pb2, sort_keys=True)
        same_img = iu is not None and iu.get("n_chars") == len(url) and iu.get("sha256_16") == hashlib.sha256(url.encode()).hexdigest()[:16]
        good = same_body and same_img
        ok += good
        bad += (not good)
        seen[r["_subset"]] += 1
        print(f"{'OK ' if good else 'BAD'} {d['request_id']:>6} {qid:<24} [{r['_subset']}] max_tokens={w.get('max_tokens')} seed={w.get('seed')} "
              f"img_equal={same_img} body_equal={same_body} wire_only_keys={extra}")
        if not good:
            print("   wire :", json.dumps(w, sort_keys=True)[:400])
            print("   prof :", json.dumps(pb2, sort_keys=True)[:400])
    print(f"compared {ok + bad}: equal {ok}, different {bad}; per subset {seen}")
    enough = all(v >= a.per_subset for v in seen.values())
    print("RESULT", "PASS" if (bad == 0 and ok > 0 and enough) else "FAIL", "(need >= %d per subset)" % a.per_subset)
    return 0 if (bad == 0 and ok > 0 and enough) else 1


if __name__ == "__main__":
    sys.exit(main())
