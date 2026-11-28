#!/usr/bin/env bash
# Orin recipe: SS format B device confidence. Run from the repo root on the Orin (~/FM-switching).
# Server first (separate shell, serial, prefix caching on, as the D345 pass):
#   bash experiments/device/orin3_serve.sh     # qwen3vl4b on 127.0.0.1:8000
# CPU only after step 3; steps 1-2 need the server. One request at a time throughout.
set -eu
S=experiments/fidelity/ss2_b_device_confidence.py
OUT=results/fidelity/ss2_prompt_profile_2026-11-28/orin_frames_logprobs
CTL=results/fidelity/ss2_prompt_profile_2026-11-28/orin_control_offline
FR=~/ss2_restaged
curl -sf http://127.0.0.1:8000/v1/models >/dev/null || { echo "server not up"; exit 1; }

# 0. positive control FIRST (offline wrap, format A, 7+7+6 qids): must reproduce the committed confidences
python3 -I $S run --format A --wrap offline --subsets refspatial --n 7 --out $CTL/rs
python3 -I $S run --format A --wrap offline --subsets rwq_mcq    --n 7 --out $CTL/mcq
python3 -I $S run --format A --wrap offline --subsets rwq_ff     --n 6 --out $CTL/ff
python3 -I $S control --tol 0.02 --perquestion \
  $CTL/rs/ss2_prompt_profile_Aoffline_qwen3vl4b_jetson_orin_perquestion.jsonl
python3 -I $S control --tol 0.02 --perquestion \
  $CTL/mcq/ss2_prompt_profile_Aoffline_qwen3vl4b_jetson_orin_perquestion.jsonl
python3 -I $S control --tol 0.02 --perquestion \
  $CTL/ff/ss2_prompt_profile_Aoffline_qwen3vl4b_jetson_orin_perquestion.jsonl

# 1. RefSpatial format B, frames-based (277 qids, 11 tokens each)
python3 -I $S run --format B --subsets refspatial --frames-root $FR --out $OUT
# 2. RWQ (mcq 438 + free-form 327), format A prompt == format B prompt, frames-based
python3 -I $S run --format A --subsets rwq_mcq rwq_ff --frames-root $FR --out $OUT
# (optional, for the A table: RefSpatial format A with logprobs)
# python3 -I $S run --format A --subsets refspatial --frames-root $FR --out $OUT

# 3. determinism check vs the D345 frames-based answers (rwq lives in the A file, refspatial B in the B file)
python3 -I $S validate --tags A B

# 4. build the B table (committed schema); RWQ rows come from the A-tag file, RefSpatial from the B-tag file
P=$OUT/ss2_prompt_profile_
python3 -I $S build --format-label B --perquestion ${P}Bharness_qwen3vl4b_jetson_orin_perquestion.jsonl \
  ${P}Aharness_qwen3vl4b_jetson_orin_perquestion.jsonl
