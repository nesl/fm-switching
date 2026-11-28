#!/bin/bash
# SS2 prompt profile, D345 job 2: Orin recipe for the DEVICE Qwen3-VL-4B passes. NOT RUN HERE (no GPU / Orin in this session).
# Matches the committed device constants (571 / 1,042): the 4B under the committed vLLM 0.20.0 launcher, like ss2_run.py.
# Runs in PARALLEL with the H100 (separate host). Estimated Orin time, sequential (max-num-seqs 1), from the committed
# StudySS2 device run (RefSpatial 580 s for 277, RealWorldQA 764 s for 765):
#   A harness, all 1,042   about 23 min      A offline (571 reproduction), all 1,042   about 23 min
#   B harness, RefSpatial  about 5 min       smoke + audit about 3 min          TOTAL about 55 min
# DEPENDENCIES:
#   1. the runner on the Orin checkout (user pushes experiments/fidelity/ss2_prompt_profile.py, Orin pulls), at a commit
#      >= origin 8d41c054 (kit, bodies.py, cachekeys.py, scores.py, coordinator.py, split file, manifests);
#   2. /dev/shm/ss2_data on the Orin with the manifest images AND the RefSpatial masks (re-stage with
#      experiments/casestudy/ss2_build_manifests.py from the parquet if /dev/shm was cleared); it is the image source
#      for --harness-image-src manifest and the only image source for the offline wrap (kit re-encodes q90);
#   3. python3 with numpy, Pillow, requests (all present for ss2_run.py).
# IMAGE BYTES: the cloud harness pass sends the live2 staged files; --harness-image-src manifest sends the decoded
#   manifest PNGs. --summarize REFUSES a pair whose sha16 differ. Run step 1 on BOTH hosts and compare the audit JSONs:
#     identical sha16 for all 1,042  -> use manifest as below;
#     differ (expected if staged = JPEG, manifest = PNG) -> copy the staged files to the Orin (about 1,042 files, well
#       under 1 GB) and replace "--harness-image-src manifest" by
#       "--harness-image-src frames_by_ref --frames-root $HOME/ss2_frames_by_ref" on every harness pass below:
#         (on the H100) cd ~/data/live2/frames_by_ref && tar -cf - refspatial realworldqa | ssh <orin> 'mkdir -p ~/ss2_frames_by_ref && tar -C ~/ss2_frames_by_ref -xf -'
#   The OFFLINE wrap is unaffected (both tiers re-encode the manifest image with the kit, identical bytes by construction).
set -euo pipefail
REPO=${REPO:-$HOME/FM-switching}
PY="python3 -I $REPO/experiments/fidelity/ss2_prompt_profile.py --repo $REPO --model device --server http://127.0.0.1:8000/v1"
OUT=results/fidelity/ss2_prompt_profile_2026-11-28
IMG="--harness-image-src manifest --data-root /dev/shm/ss2_data"
cd "$REPO"

# 0. server (separate shell), the StudySS2 device configuration: orin3_serve.sh (vLLM 0.20.0, bf16, max-num-seqs 1,
#    prefix caching on, enforce-eager, seed 0, served name qwen3vl4b, port 8000; NO mm-processor-kwargs, as committed)
#      GPU_MEM_UTIL=0.22 MAX_MODEL_LEN=8192 FLASHINFER_DISABLE_VERSION_CHECK=1 VLLM_ATTENTION_BACKEND=FLASH_ATTN \
#        bash experiments/device/orin3_serve.sh
#    check: curl -s http://127.0.0.1:8000/v1/models  (must list qwen3vl4b)

# 1. image audit (CPU, 1 min)
$PY --image-audit --out $OUT $IMG
# 2. smoke (about 1 min): harness body accepted by the 4B; manifest image resolves
$PY --format A --n 3 --out $OUT/smoke $IMG
# 3. HEADLINE device pass: format A, HARNESS wrap, all 1,042 (about 23 min)
$PY --format A --wrap harness --out $OUT $IMG
# 4. format B, harness wrap, RefSpatial only (about 5 min); rwq B is content-identical to A
$PY --format B --wrap harness --subsets refspatial --out $OUT $IMG
# 5. REPRODUCTION CONTROL ONLY: format A, OFFLINE wrap, all 1,042 (about 23 min). Must give 571 (70 / 279 / 222)
$PY --format A --wrap offline --out $OUT --data-root /dev/shm/ss2_data
# 6. copy $OUT/ss2_prompt_profile_*qwen3vl4b_jetson_orin* to the H100 / flash results dir, then run --summarize there.
#    FALLBACK only if the Orin is unavailable: serve the 4B on the H100 and add "--device-slug h100nvl" to every
#    command above (file names and provenance then say h100nvl; the gap is then labelled H100-4B, NOT the Orin constants).
