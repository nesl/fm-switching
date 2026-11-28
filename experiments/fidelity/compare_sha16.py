#!/usr/bin/env python3
"""Compare a restage TSV (qid, staged_bytes, sha16) with the H100 audit. H100 side: the audit JSON
(ss2_prompt_profile_image_audit.json: per_question[qid].frames_by_ref.{sha16,bytes}) or a TSV qid<TAB>sha16[<TAB>bytes]."""
import argparse, json, csv, sys

def load(p, key):
    if p.endswith(".json"):
        d = json.load(open(p))["per_question"]
        return {q: (e[key]["sha16"], e[key]["bytes"]) for q, e in d.items() if e.get(key)}
    out = {}
    for r in csv.reader(open(p), delimiter="\t"):
        if not r or r[0] == "qid": continue
        out[r[0]] = (r[2] if len(r) >= 3 and r[1].isdigit() else r[1], int(r[1]) if r[1].isdigit() else (int(r[2]) if len(r) > 2 and r[2].isdigit() else None))
    return out

ap = argparse.ArgumentParser()
ap.add_argument("--h100", required=True); ap.add_argument("--orin", required=True)
a = ap.parse_args()
h, o = load(a.h100, "frames_by_ref"), load(a.orin, "frames_by_ref")
qs = sorted(set(h) | set(o))
match = [q for q in qs if q in h and q in o and h[q][0] == o[q][0]]
bad = [q for q in qs if q not in match]
print(f"qids h100={len(h)} orin={len(o)} union={len(qs)}; MATCH {len(match)} / {len(qs)}; MISMATCH {len(bad)}")
for q in bad[:5]:
    print(f"  {q}\th100={h.get(q)}\torin={o.get(q)}")
sys.exit(0 if not bad else 1)
