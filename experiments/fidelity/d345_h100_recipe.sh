#!/bin/bash
# SS2 prompt profile, D345 job 2: H100 recipe for the CLOUD 32B passes. NOT RUN HERE (no GPU, no server in this session).
# Estimated H100 time: about 31 min typical (smoke 2 + A harness 11 + A offline 11 + B 2 + C 6..8 + audit/summarize 1),
# 58 min worst case for C if RefSpatial runs to the 512 cap. One request at a time; nothing else may share the GPU.
# DEPENDENCIES (what the user must do first):
#   1. push ss2_prompt_profile.py to experiments/fidelity/ at an idle gap (copy from scratchpad/ssprof2/), plus an
#      E-id row in research/EXPERIMENTS.md (CLAUDE.md requires one; none exists for D345 job 2);
#   2. the H100 checkout is at a commit that contains the runner and origin 8d41c054 or later (kit files, bodies.py,
#      cachekeys.py, scores.py, coordinator.py HEADER_TEXT, ss2_dev_eval_split.json, both manifests);
#   3. ~/data/live2/frames_by_ref/<qid>|img holds the 1,042 staged SS2 images (live2 staging), and /dev/shm/ss2_data
#      holds the RefSpatial masks (re-stage with experiments/casestudy/ss2_build_manifests.py if /dev/shm was cleared);
#   4. job 1 has released the GPU. Use the GPU flash assigns (HOST_H100.md prefers GPU 3; D345 said GPU 2).
set -euo pipefail
REPO=${REPO:-$HOME/FM-switching}
PY="python3 -I $REPO/experiments/fidelity/ss2_prompt_profile.py --repo $REPO"
OUT=results/fidelity/ss2_prompt_profile_2026-11-28            # NEW dir; never an existing SS2 result path
SRV=http://127.0.0.1:8031/v1
cd "$REPO"

# 0. server, exactly as ss2_cloud_run.py did (study_live2_pilot.start_server(27.0): served "32BI", port 8031,
#    --enable-prefix-caching, mm-processor-kwargs shortest_edge 4096 longest_edge 16777216, vLLM 0.31.0).
#    Run in its own shell and leave it up for the whole sequence:
#      cd $REPO && CUDA_VISIBLE_DEVICES=<gpu> python3 -c \
#        "import sys; sys.path.insert(0,'experiments/orchestration'); import study_live2_pilot as PL; s,i,_=PL.start_server(27.0); print(i); import time; time.sleep(10**6)"
#    MUST run from the REPO ROOT (study_live2_pilot lives in experiments/orchestration; relative logs/ path; from experiments/casestudy it fails
#    with FileNotFoundError, as it did on the H100).
#    (use the same helper module path ss2_cloud_run.py imports; confirm the served name with curl $SRV/models)

# 1. image audit (CPU, 1 min): do the staged files and the manifest PNGs carry the same bytes? Decides the Orin plan.
$PY --image-audit --out $OUT --frames-root ~/data/live2/frames_by_ref --data-root /dev/shm/ss2_data

# 2. smoke (about 2 min): B coordinate convention, harness body acceptance, C prompt size
$PY --format B --subsets refspatial --n 9 --out $OUT/smoke --server $SRV
$PY --format A --n 3 --out $OUT/smoke --server $SRV
$PY --format C --n 3 --out $OUT/smoke --server $SRV
#    STOP if a B smoke answer parses to 0 points or lands out of bounds, an A harness body is refused, or C
#    prompt_tokens is far from 360 (RefSpatial) / 1,400 (rwq)

# 3. HEADLINE: format A, HARNESS wrap, all 1,042 (about 11 min). The A gap = this vs the Orin's A harness pass.
$PY --format A --wrap harness --out $OUT --server $SRV
# 4. REPRODUCTION CONTROL ONLY: format A, OFFLINE wrap, all 1,042 (about 11 min). Must give 648 cloud (103 / 313 / 232)
$PY --format A --wrap offline --out $OUT --server $SRV
# 5. format B, harness wrap, RefSpatial only (about 2 min); rwq B is content-identical to A and is filled from it
$PY --format B --wrap harness --subsets refspatial --out $OUT --server $SRV
# 6. format C, harness wrap, REFERENCE ONLY (6 min typical, 58 min worst case)
$PY --format C --wrap harness --out $OUT --server $SRV
# 7. after the Orin files are copied back next to these: CPU only
# $PY --summarize --out $OUT
