# Dataset provenance for the three COVEX query types (D356)

Written 2026-11-30 (host clock) at the user's request. **Register: observed vs read.** Everything below marked `file:line` was read from `origin/main` (not run); the lines at `trace.py:674, 769, 859, 895`, `data_sources.py:67, 744-752` and `bodies.py:127-147` were re-read by flash. Licence strings and BibTeX come from public dataset cards and arXiv pages read by a research agent on 2026-11-30; fields it could not verify are marked `[UNVERIFIED]`. **Facts that exist only on the H100 filesystem (frame counts, real file sizes, manifest contents, the real asst000 totals) are NOT yet verified**: the H100 was asked (read-only) and its reply is pending; they are listed as open items and will be filled in. No code, trace or cell was changed. Single source of numbers for the byte gap: the live agent's totals (7,129,330 B, 15,800,717 B), which are in no committed file.

Paths: `DS` = `experiments/orchestration/live2/fleet/data_sources.py`, `TR` = `experiments/orchestration/live2/fleet/trace.py`.

## 0. One-table summary

| | RECALL (robot) | ALERT (dashcam) | ASSISTANCE (SS) |
|---|---|---|---|
| dataset | S-EMBER (`facebook/S-EMBER`, gated) | Nexar collision prediction (`nexar-ai/nexar_collision_prediction`) | StudySS2 pool: RefSpatial-Bench (277) + RealWorldQA (765) |
| licence | CC BY-NC 4.0 (non-commercial research) | Nexar Open Data License (custom; commercial use [UNVERIFIED]) | Apache-2.0 (RefSpatial) and CC BY-ND 4.0 (RealWorldQA) |
| used split | EVAL half of the committed DEV/EVAL split, LH-REQ subset (97 questions) for robot question sets | 300 clips, decision instants every 0.5 s from t = 3 s, no train/test split | seeded 30/70 DEV/EVAL, EVAL = 730 questions |
| frames | 352x256 JPEG q88 at a 2 s stride (D2) | 768x432 JPEG q90, 42,014 instants | one native-resolution photo per question (width p50 1152, max 1536; height p50 938, max 1536), staged JPEG q90 (hypothesis) |
| charged `frame_bytes` | nominal 24,570 B x frame count (`TR:895`) | measured per-file bytes from the manifest (`TR:674`) | nominal 24,570 B per question (`TR:769`, `DS:752`) |
| charged vs sent | charged below sent by 7.2 % (live agent's totals, unverified) | equal | charged below sent by 144 % (+2.44x, live agent's totals, unverified) |

## 1. Machinery common to all types (read)

- The trace carries `frame_ref` and `frame_bytes`; the coordinator reads the file at `frames_root/frame_ref` (CONTRACT.md:27-28; coordinator `_path`). Run frames root: `/home/pragya/data/live2/frames_by_ref` (frames_preflight.json of the n12 seed-4 frozen run: 14,432 refs, 0 missing, 0 empty; the preflight checks existence and non-empty size only, `preflight.py:47-85`).
- **The cloud request carries the stored file verbatim**: `bodies.py:127-147` base64-encodes the raw file bytes into `data:image/jpeg;base64,...`; no PIL, no resize, no re-encode (documented in `image_settings_by_type.py:323-345`). The type label is hard-coded `image/jpeg`. The vLLM processor is one server-wide setting that rescales no type (`image_settings_by_type.py:25-32, 348-352`).
- `request.jsonl` has NO bytes field (its fields: cache_path, cached_tokens, mm_uuids (composite cache keys), prompt_tokens, timing, ...).
- **`frame_bytes` drives only the emulated uplink serialisation**: `fleet/links.py:52-54, 157-167` (occupancy = bytes x 8 / (uplink_mbps x 1e6), default 13.6 Mbit/s, RTT 44 ms), called from `fleet/emulator.py` `_upload`. Nothing compares `frame_bytes` to the real file size anywhere in the code or in a committed check.
- Manifest: `$HOME/data/live2/jpeg/combined_manifest.jsonl`, written by `study_live2_pilot.py:50-63` from ONLY the stores `nexar_q90` and `sember_d2_q88`; rows {frame_ref, bytes, sha256}; `data/build_manifest.py:138` accepts only `--dataset nexar|sember`. The manifest sha256 is verified at encode time for the Nexar source PNGs (`data/encode_jpeg.py:167-179`); no code re-verifies the sha256 of the stored JPEGs before a run (preflight and framecache do not).

## 2. RECALL (robot devices)

1. **Dataset:** S-EMBER, Hugging Face `facebook/S-EMBER` (gated), CC BY-NC 4.0 (`reports/study_h_sember_structure.md:21-29`; card: "licensed under CC BY-NC 4.0 and is provided for non-commercial research use only"). Video ids are Ego4D-style `<uid>_start_<s>_end_<e>` (`DS:430-441`). Split: the committed DEV/EVAL split `experiments/orchestration/baselines/sember_split.py`; robots draw EVAL sessions (`DS:502`) or the LH-REQ subset of 97 questions whose evidence lies outside the 120 s window (`DS:461`, `results/orchestration/live2/lh_req/lh_req_definition.json`, trace flag at `TR:569`). Paper: Wang et al., arXiv 2607.02689 (BibTeX below). Citation key in the repo: none.
2. **Frames:** store `~/data/live2/jpeg/sember_d2_q88/` symlinked into `frames_by_ref/<session>|f<ssssss.ss>` (`study_live2_pilot.py:56-60`). D2 = fixed 2 s stride, 352x256 JPEG q88, no resize in the encode step (`data/encode_jpeg.py:77, 114-123, 284`). Count and manifest coverage on the H100: **pending** (open item 1, 2). Manifest: yes, `combined_manifest.jsonl` carries a row per frame with `bytes` and `sha256` (sha not re-verified at run time).
3. **Questions and reference answers:** S-EMBER five-option MCQ, `results/sember/study_h/data/sember_mcq.jsonl` (`DS:180`), reference = gold letter, question times are the annotated `question_time` (`DS:421`).
4. **Device and cloud responses:** device answers from StudyO-Q4 `results/sember/study_o/study_o_q4_trials_fa2.jsonl` (`DS:188`, sha256 at `DS:189-190`), filtered to model `4B-I`, state `RECENT` (845 questions, 277 correct = 32.78 %), restricted to EVAL (`DS:787-815`); **produced by the 4B on the A6000/H100, not on the Orin** (`DS:400-405`). Device latency: `results/sember/study_orin_rec/orin_rec_warm.jsonl`. Cloud correctness: the live 32B answer, frozen fair constants in `experiments/analysis/oracle/fair_const.py:1-12` (recall cloud with history 0.568799, without 0.212222, device 0.257732). The StudyORIN1 device replay for recall is the Q4 set above (StudyORIN1 itself covers the dashcam scores, below).
5. **Charged bytes:** `TR:895` `frame_bytes = len(fr) * default_hist_frame_bytes` (and `TR:859`), default = `round(24,570.0)` = `E10A_SEMBER_Q88_D2_MEDIAN_B` (`TR:591`, `DS:67`; StudyE10a Job A median of 352x256 q88 frames, `results/cost/study_e10/e10a_sizes.json`). **A nominal constant times the frame count; the manifest is never consulted for robot frames** (`frame_bytes_by_ref` is read only at `TR:674`).

## 3. ALERT (dashcam devices)

1. **Dataset:** Nexar collision prediction, Hugging Face `nexar-ai/nexar_collision_prediction` (research/EXPERIMENTS.md row StudyD0-nexar); the card counts 1,500 train videos and a public/private test split ([UNVERIFIED] counts). Used here: **300 clips** (`DS:70, DS:123-145`), decision instants every 0.5 s from t = 3.0 s (`DS:41-44, 154-161`); no train/test split in the trace. **Licence: `nexar-open-data-license`, a CUSTOM licence** (card: "Access to this dataset is governed by the Nexar Open Data License, included in this repository as LICENSE"): free use with attribution; prohibits resale, re-identification of people or vehicles, weapons development and harmful-system use; **whether commercial use is allowed is [UNVERIFIED] (the LICENSE file returned HTTP 401 to the fetcher: read it in a browser before the paper states it)**. Paper: Moura, Zhu, Zvitia, arXiv 2503.03848 (CVPR Workshops 2025 venue [UNVERIFIED]); `research/policy_design_log.md:303` (D288) cites it in prose; no bib key in the repo.
2. **Frames:** `~/data/live2/jpeg/nexar_q90/` symlinked into `frames_by_ref/<clip>|t<tt.tt>`; **42,014 instants** (`live2_calibration_dense_jpeg.json` `n_instants`); 768x432 JPEG q90 re-encoded from the StudyD14 SMALL lossless PNGs, no resize (`data/encode_jpeg.py:16-27, 76, 102-110`); EP-G episodes of up to 21 frames (`TR:160`). Manifest: the combined manifest (bytes + sha256 per frame).
3. **Questions and references:** no question corpus: a yes/no "crash imminent" prompt per instant; reference = clip label and event time from the D14b trace (`DS:123-145`); the alert value is streaming AP at horizons (0, 0.5, 1, 1.5) s.
4. **Device and cloud responses:** StudyORIN1 dense scores `results/dashcam/study_orin1/orin1_dense_scores.jsonl.gz` (`DS:195`, loader `DS:840-859`; 42,014 rows with score, p_yes, ttft_s, total_s; Jetson Orin 4B) become `device_answers.jsonl`; cloud side: Qwen3-VL-32B scores on the same stored JPEGs, fitted in `results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json` (folds by sha256 of file name; n_pos 600, n_neg 20,467); live cloud answers come from the run.
5. **Charged bytes:** `TR:674` `nb = frame_bytes_by_ref.get(frame_ref, default_frame_bytes)` = **the manifest's measured on-disk bytes** when `--frame-manifest` is passed (`TR:594-597`), else the 63,897.5 B median (`TR:590`, `DS:66`); EP-G sums the per-file bytes (`TR:681-690`). The calibration JSON holds scores and folds, no bytes. **Charged equals sent** (the cloud request reads the same files), which matches the live agent's exact match for alerts.

## 4. ASSISTANCE (single-shot, SS)

1. **Datasets:** the StudySS2 pool: RefSpatial-Bench (`BAAI/RefSpatial-Bench`, Apache-2.0, 277 rows: location 100, placement 100, unseen 77; paper RoboRefer, arXiv 2506.04308, NeurIPS 2025) and RealWorldQA (`xai-org/RealworldQA`, CC BY-ND 4.0, 765 rows, no paper) (`reports/study_ss2.md`, `experiments/casestudy/ss2_bench_kit.py:10-30`; CODA-LM skipped for licence). Split: seeded 30/70 DEV/EVAL (`results/casestudy/study_ss2/ss2_dev_eval_split.json`, `experiments/casestudy/ss2_make_split.py`); SS devices draw EVAL = **730 questions** (`DS:649-680`, `TR:742`). `ss2` is this pool; `ss1` (VizWiz + EgoThink) is the older one (`DS:584-589`). Citation keys in the repo: none. **RealWorldQA's no-derivatives clause may constrain redistributing re-cropped or re-hosted copies [UNVERIFIED legal reading].**
2. **Frames:** `~/data/live2/frames_by_ref/<qid>|img` (nested, e.g. `refspatial/location/0|img`); one image per question; 1,042 images across both datasets, 730 in EVAL. Native resolution, NOT downsized: width p50 1152 (max 1536), height p50 938 (max 1536), area 196,608 to 1,786,368 px, about 1,307 image tokens at p50 against 338 per alert frame and 90 per recall frame (`results/orchestration/live2/frozen_test/image_settings_by_type.json`). Format: **the staging script is not committed** (`image_settings_by_type.py:432-440`); the best hypothesis is the q90 recipe in `ss2_bench_kit.py:35-53` (RGB, Lanczos downscale only if the longest side exceeds 2048, JPEG q90); an independent re-stage on the Orin matched `sha16` on 1,042 of 1,042 files (README D345 amendment). **Manifest: the combined manifest has no entry for them** (it is built from the nexar and sember stores only); the SS2 manifests `results/casestudy/study_ss2/{refspatial,realworldqa}_manifest.jsonl` carry qid, width, height and `image_sha16` of the source image, with no byte count and no full sha256.
3. **Questions and references:** the same two SS2 manifests (qid, question, references); RefSpatial scored point-in-mask, RealWorldQA by exact match (`ss2_bench_kit.py:10-25`); format B ruled by the user (RefSpatial one point, RealWorldQA unchanged).
4. **Device and cloud responses:** device: `results/casestudy/study_ss2/{refspatial,realworldqa}_device.json` (Qwen3-VL-4B on a Jetson Orin per their provenance); with `FM_SS_FORMAT=B` the device text and score come from `results/fidelity/ss2_prompt_profile_2026-11-28/orin_frames_by_ref/*_perquestion.jsonl` (`DS:322-345`, "identical JPEG bytes as the cloud"). Cloud: `*_cloud32b.json` (Qwen3-VL-32B on the H100) plus the live run; v2 fair constants single-shot cloud 0.712329, device 0.615068 on the 730 EVAL questions (`fair_const.py:25-39`).
5. **Charged bytes:** `TR:769` `frame_bytes = int(q["image_bytes"])`, and `q["image_bytes"] = round(E10A_SEMBER_Q88_D2_MEDIAN_B) = 24,570` **for every SS2 question** (`DS:752`; the SS1 loader does the same, `DS:639`). The code comment at `DS:744-751` says in advance that this "almost certainly UNDERSTATES assistive uplink cost" because SS2 images are 2.2x to 24x larger in area than a 352x256 frame.

## 5. The two gaps reported by the live agent (item 2 of the request)

- **(a) "asst000 frames have no manifest entry (no sha256)": CONFIRMED from code.** The combined manifest is built only from `nexar_q90` and `sember_d2_q88` (`study_live2_pilot.py:56`) and the builder cannot take another dataset; no committed script stages `<qid>|img` into `frames_by_ref`. It does not affect a run: the trace never reads the manifest for assistance (`TR:769`). The H100 listing is pending.
- **(b) 7,129,330 B real against 2,923,830 B charged (+144 %); recall 15,800,717 against 14,742,000 (+7.2 %); alert exact: CONSISTENT with the code.** 2,923,830 = 119 x 24,570 exactly and 14,742,000 = 600 x 24,570 exactly: both are the nominal constant times a count; the counts 119 and 600 are inferred by division, and the real totals are not in any committed file (**to be verified on the H100**). Per image, 7,129,330 / 119 = 59,910 B (native-resolution q90 photos); per recall frame 15,800,717 / 600 = 26,334 B against the 24,570 B median (a spread around a median-derived constant).
- **Are the live devices sending the same images the emulated runs referenced?** The emulated cloud request reads the same staged file the trace references (`bodies.py:127-147`); only the *charge* differs. The live devices send the real files; so, if the staged files are the same bytes (the Orin re-stage matched 1,042 of 1,042 sha16, README D345), the images are the same and the live uplink time is the real one. Whether the live devices send a different encode or resolution is **not shown by anything committed**; the sha16 match is of the source image, and the check that the Orins hold byte-identical files to the H100's frames_by_ref is a live-agent item.
- **Plainly: the emulated harness charged a different size than the images used for cloud inference** for assistance (+144 %) and mildly for recall (+7.2 %): the uplink serialisation in the emulated runs used 24,570 B while the cloud request carried the full file. Alert is charged what is sent. The cloud-side prefill cost of the real image is not understated (measured by the live server).

## 6. Byte accounting (one paragraph, estimates at 13.6 Mbit/s)

Alert: charged = sent (the manifest's measured bytes), unmodelled uplink time 0. Recall: the trace charges a nominal 24,570 B per frame (14.45 ms at 13.6 Mbit/s) while the cloud request carries the full file (average 26,334 B per frame on the live agent's totals, 15.49 ms): about 1.0 ms unmodelled per frame (+7.2 %), about 0.6 s cumulative over a 600-frame history. Assistance: the trace charges 24,570 B per question (14.45 ms) while the cloud request carries the full native-resolution photo (average 59,910 B on the live agent's totals, 35.2 ms): about 21 ms unmodelled per image (+144 %), more for the largest photos (up to 1536x1536), about 2.5 s cumulative over 119 images; queueing on a shared uplink would add to this. These are per-request additions of tens of milliseconds against robot and SS deadlines of 1.5 to 5 s, so the effect on on-time outcomes is small unless the uplink is queued; they are **estimates** from the live agent's totals and the committed 13.6 Mbit/s default, not measurements of a run. No code or trace was changed.

## 7. BibTeX (ready for the paper; fields marked [UNVERIFIED] were not confirmed on the primary page)

Alert, Nexar (arXiv page read 2026-11-30; CVPR Workshops 2025 venue, pages and DOI [UNVERIFIED]):
```bibtex
@misc{moura2025nexar,
  title         = {Nexar Dashcam Collision Prediction Dataset and Challenge},
  author        = {Moura, Daniel C. and Zhu, Shizhan and Zvitia, Orly},
  year          = {2025},
  eprint        = {2503.03848},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV},
  url           = {https://arxiv.org/abs/2503.03848}
}
```

Recall, S-EMBER (built from the arXiv page 2607.02689 and the fields the card reported; the card's own BibTeX block was not fetchable: compare with its Citation section; per-split row counts [UNVERIFIED]):
```bibtex
@article{wang2026sember,
  title   = {S-EMBER: A Large-Scale Benchmark for Streaming Egocentric Memory Retrieval},
  author  = {Wang, Xiaodong and Zhao, Xuanyi and Rodriguez, Pedro and Sachan, Devendra Singh and Oguz, Barlas and Moon, Seungwhan and Li, Shang-Wen and Ghosh, Gargi and Dong, Xin and Yih, Wen-Tau},
  journal = {arXiv preprint arXiv:2607.02689},
  year    = {2026},
  url     = {https://arxiv.org/abs/2607.02689}
}
```

Assistance, RefSpatial-Bench via RoboRefer (volume and pages left out: the card cites NeurIPS vol. 38, pp. 28404-28481 and year 2026, arXiv and NeurIPS say 2025 [UNVERIFIED]; copy the card's Citation block for the exact form):
```bibtex
@inproceedings{zhou2025roborefer,
  title         = {RoboRefer: Towards Spatial Referring with Reasoning in Vision-Language Models for Robotics},
  author        = {Zhou, Enshen and An, Jingkun and Chi, Cheng and Han, Yi and Rong, Shanyu and Zhang, Chi and Wang, Pengwei and Wang, Zhongyuan and Huang, Tiejun and Sheng, Lu and Zhang, Shanghang},
  booktitle     = {Advances in Neural Information Processing Systems},
  year          = {2025},
  eprint        = {2506.04308},
  archivePrefix = {arXiv}
}
```

Assistance, RealWorldQA (no paper; best-practice entry from the xAI announcement; set the access date; `x.ai/news/grok-1.5v` now redirects to `spacexsi.com/news/grok-1.5v`):
```bibtex
@misc{xai2024grok15v,
  author       = {{xAI}},
  title        = {Grok-1.5 Vision Preview},
  year         = {2024},
  month        = apr,
  howpublished = {\url{https://x.ai/news/grok-1.5v}},
  note         = {Introduces RealWorldQA. Dataset: \url{https://huggingface.co/datasets/xai-org/RealworldQA}. Accessed: <ACCESS-DATE>}
}
```

## 8. Open items (H100 filesystem or unread sources; none verified yet)

1. The real byte totals: sum of the `stat -L` sizes of asst000's 119 `<qid>|img` files (expect 7,129,330) and robo000's referenced frames (expect 15,800,717); alert (expect equal to the charged sum).
2. `grep -c '|img' ~/data/live2/jpeg/combined_manifest.jsonl` (expect 0); rows per dataset; whether the 30 S-EMBER refs without a manifest row (`framecache.py:12-14`) still apply to the frozen traces.
3. `file` on a staged `<qid>|img` (JPEG or PNG; the cloud body labels every frame `image/jpeg`).
4. The script that staged the SS files (not committed; the q90 recipe is a hypothesis confirmed only by the sha16 match).
5. The cell's `trace_meta.json`: `frame_bytes_source`, the asst000 question count (119?) and its uplink spec.
6. Whether the Orins' staged frames are byte-identical to the H100's (live agent).
7. Nexar LICENSE text (commercial use), S-EMBER and RoboRefer exact citation blocks, RealWorldQA no-derivatives scope.
