#!/usr/bin/env python3
"""Trim per-device slices to the first WINDOW seconds of the trace (a SHORT RUN, stage-1 smoke).

The server side of a short run is `real_cell --allow-short-run`; each device must stop offering
at the same instant, so every slice is cut at the same window. device_register is always kept;
device_answers.jsonl is copied unchanged (a lookup table); frames.txt is rewritten to the frames
the kept records reference. The source slices are never modified.

Usage: python3 trim_slices.py --src SLICES --dst OUT --window-s 300 [--devices a,b,...]
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slice_trace as ST  # noqa: E402


def trim_slice(src: Path, dst: Path, window_s: float) -> Dict[str, object]:
    src, dst = Path(src), Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    recs = [json.loads(l) for l in open(src / "trace.jsonl") if l.strip()]
    keep = [r for r in recs if r["kind"] == "device_register" or float(r.get("t", 0.0)) <= window_s]
    with open(dst / "trace.jsonl", "w") as fh:
        for r in keep:
            fh.write(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n")
    refs: List[str] = []
    seen = set()
    for r in keep:
        for x in ST.frame_refs_of(r):
            if x not in seen:
                seen.add(x)
                refs.append(x)
    (dst / "frames.txt").write_text("".join(x + "\n" for x in refs))
    shutil.copyfile(src / "device_answers.jsonl", dst / "device_answers.jsonl")
    m = json.loads((src / "slice_meta.json").read_text())
    kinds: Dict[str, int] = {}
    for r in keep:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    m.update(n_records=len(keep), n_frames=len(refs), kinds=kinds, run_s=float(window_s),
             trimmed_from_records=len(recs), trimmed_window_s=float(window_s))
    m.pop("payload_bytes", None)
    (dst / "slice_meta.json").write_text(json.dumps(m, indent=2, sort_keys=True) + "\n")
    return m


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    ap.add_argument("--window-s", type=float, required=True)
    ap.add_argument("--devices", default=None)
    a = ap.parse_args(argv)
    devs = (a.devices.split(",") if a.devices
            else sorted(p.name for p in Path(a.src).iterdir() if p.is_dir() and not p.name.startswith(".")))
    tot = 0
    for d in devs:
        m = trim_slice(Path(a.src) / d, Path(a.dst) / d, a.window_s)
        tot += int(m["n_records"])
        print("%s: %d of %d records, %d frames" % (d, m["n_records"], m["trimmed_from_records"], m["n_frames"]))
    print("%d devices, %d records" % (len(devs), tot))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
