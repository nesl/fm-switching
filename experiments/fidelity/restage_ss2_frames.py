#!/usr/bin/env python3
"""Re-stage the SS2 images the way the live2 harness staging is believed to have (see CAVEAT).

CAVEAT: the script that wrote ~/data/live2/frames_by_ref/<qid>|img is NOT committed (image_settings_by_type.py
:432 says so). The encoder below is the committed SS2 recipe, the only committed SS2 JPEG path, copied verbatim
from experiments/casestudy/ss2_bench_kit.py:35-53 (preprocess_to_jpeg_bytes, JPEG_QUALITY=90, MAX_SIDE=2048),
itself identical to ss1_kit.py:52 and to the E10a Nexar recipe (study_e10a_parity_vllm.py:73-87: Pillow
Image.save(format="JPEG", quality=q), no optimize/progressive/subsampling/qtables). Whether it reproduces the
H100 staged bytes is exactly what compare_sha16.py decides. Use --probe to try encoder variants on one qid.

Manifest resolution = ss2_prompt_profile.py:137 harness_image_path src="manifest": <data_root>/<row["image"]>.
Rows from results/casestudy/study_ss2/{refspatial,realworldqa}_manifest.jsonl (committed; 277 + 765 = 1,042).
Output name = <outdir>/<qid>|img with qid containing '/', i.e. <outdir>/refspatial/location/0|img (nested dirs).
sha16 = hashlib.sha256(bytes).hexdigest()[:16] (ss2_prompt_profile.py:image_info).
"""
import argparse, hashlib, io, json, sys
from pathlib import Path
from PIL import Image

JPEG_QUALITY = 90
MAX_SIDE = 2048


def preprocess_to_jpeg_bytes(path, quality=JPEG_QUALITY, **save_kw):   # ss2_bench_kit.py:42-53 verbatim + knobs
    im = Image.open(path)
    im = im.convert("RGB")
    w, h = im.size
    m = max(w, h)
    if m > MAX_SIDE:
        s = MAX_SIDE / float(m)
        im = im.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=quality, **save_kw)
    return buf.getvalue()


VARIANTS = {
    "q90": dict(quality=90),
    "q90_opt": dict(quality=90, optimize=True),
    "q90_444": dict(quality=90, subsampling=0),
    "q95": dict(quality=95), "q85": dict(quality=85), "q88": dict(quality=88), "q75": dict(quality=75),
    "q90_prog": dict(quality=90, progressive=True),
}


def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def load_rows(mdir):
    rows = []
    for ds in ("refspatial", "realworldqa"):
        for ln in (Path(mdir) / f"{ds}_manifest.jsonl").read_text().splitlines():
            if ln.strip():
                rows.append(json.loads(ln))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", default="/dev/shm/ss2_data")
    ap.add_argument("--manifest-dir", default="results/casestudy/study_ss2")
    ap.add_argument("--outdir", default="ss2_restaged")
    ap.add_argument("--tsv", default=None, help="default <outdir>/restage.tsv")
    ap.add_argument("--variant", default="q90", choices=sorted(VARIANTS))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--probe", default=None, help="qid: print size+sha16 for every variant, write nothing")
    a = ap.parse_args()
    import PIL
    from PIL import features
    print("Pillow", PIL.__version__, "libjpeg", features.version("jpeg"), "turbo", features.check_feature("libjpeg_turbo"), file=sys.stderr)
    rows = load_rows(a.manifest_dir)
    dr = Path(a.data_root)
    if a.probe:
        r = next(r for r in rows if r["qid"] == a.probe)
        for v, kw in VARIANTS.items():
            b = preprocess_to_jpeg_bytes(dr / r["image"], **kw)
            print(f"{v}\t{len(b)}\t{sha16(b)}")
        return
    out = Path(a.outdir)
    tsv = Path(a.tsv) if a.tsv else out / "restage.tsv"
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(tsv, "w") as f:
        f.write("qid\tstaged_bytes\tsha16\n")
        for r in rows:
            if a.limit and n >= a.limit:
                break
            src = dr / r["image"]
            if not src.exists():
                print("MISSING", src, file=sys.stderr); continue
            b = preprocess_to_jpeg_bytes(src, **VARIANTS[a.variant])
            p = out / f"{r['qid']}|img"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b)
            f.write(f"{r['qid']}\t{len(b)}\t{sha16(b)}\n")
            n += 1
    print(f"wrote {n} files under {out}, table {tsv}")


if __name__ == "__main__":
    main()
