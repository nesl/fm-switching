# Dataset provenance for the three COVEX query types (D356)

Written 2026-11-30 (host clock) at the user's request. **Register: observed vs read.** Everything below marked `file:line` was read from `origin/main` (not run); the lines at `trace.py:674, 769, 859, 895`, `data_sources.py:67, 744-752` and `bodies.py:127-147` were re-read by flash. Licence strings and BibTeX come from public dataset cards and arXiv pages read by a research agent on 2026-11-30; fields it could not verify are marked `[UNVERIFIED]`. **The filesystem facts (frame directories, counts, formats, resolutions, manifest contents, real byte sums) were read on the H100 by the H100 session (read-only, header reads of a 300-file sample per type plus `stat` of every referenced file, 2026-11-30 12:01 to 12:03) and are marked 'H100' below; they come from its report and were not re-run by flash.** The trace used is `~/data/live2/frozen_grid/work/traces/seed4_n16_1200s_A_r40-40-20_lh_req_ss2_L3_epg_perframe_rq30/` (3 assistance, 7 robot and 6 dashcam devices). No code, trace or cell was changed.

Paths: `DS` = `experiments/orchestration/live2/fleet/data_sources.py`, `TR` = `experiments/orchestration/live2/fleet/trace.py`.

## 0. One-table summary

| | RECALL (robot) | ALERT (dashcam) | ASSISTANCE (SS) |
|---|---|---|---|
| dataset | S-EMBER (`facebook/S-EMBER`, gated) | Nexar collision prediction (`nexar-ai/nexar_collision_prediction`) | StudySS2 pool: RefSpatial-Bench (277) + RealWorldQA (765) |
| licence | CC BY-NC 4.0 (non-commercial research) | Nexar Open Data License (custom; commercial use [UNVERIFIED]) | Apache-2.0 (RefSpatial) and CC BY-ND 4.0 (RealWorldQA) |
| used split | EVAL half of the committed DEV/EVAL split, LH-REQ subset (97 questions) for robot question sets | 300 clips, decision instants every 0.5 s from t = 3 s, no train/test split | seeded 30/70 DEV/EVAL, EVAL = 730 questions |
| frames | 352x256 JPEG q88 at a 2 s stride (D2) | 768x432 JPEG q90, 42,014 instants | one native-resolution photo per question (width p50 1152, max 1536; height p50 938, max 1536), staged JPEG q90 (hypothesis) |
| charged `frame_bytes` | nominal 24,570 B x frame count (`TR:895`) | measured per-file bytes from the manifest (`TR:674`) | nominal 24,570 B per question (`TR:769`, `DS:752`) |
| charged vs sent (H100 `stat` of the referenced files, trace devices robo000 / dash000+004 / asst000) | charged 14,742,000 B against 15,675,623 B on disk (+6.3 %); the live agent's 15,800,717 B (+7.2 %) is for 603 frame refs, not 600: reconciled (see section 5) | equal (dash000 140,529,930 B both; dash004 135,732,533 B both) | charged 2,923,830 B against 7,129,330 B on disk (+144 %, reproduced); the other two assistance devices carry larger photos (sample median file 188,866 B), so the gap there is larger |

## 1. Machinery common to all types (read)

- The trace carries `frame_ref` and `frame_bytes`; the coordinator reads the file at `frames_root/frame_ref` (CONTRACT.md:27-28; coordinator `_path`). Run frames root: `/home/pragya/data/live2/frames_by_ref` (frames_preflight.json of the n12 seed-4 frozen run: 14,432 refs, 0 missing, 0 empty; the preflight checks existence and non-empty size only, `preflight.py:47-85`).
- **The cloud request carries the stored file verbatim**: `bodies.py:127-147` base64-encodes the raw file bytes into `data:image/jpeg;base64,...`; no PIL, no resize, no re-encode (documented in `image_settings_by_type.py:323-345`). The type label is hard-coded `image/jpeg`. The vLLM processor is one server-wide setting that rescales no type (`image_settings_by_type.py:25-32, 348-352`).
- `request.jsonl` has NO bytes field (its fields: cache_path, cached_tokens, mm_uuids (composite cache keys), prompt_tokens, timing, ...).
- **`frame_bytes` drives only the emulated uplink serialisation**: `fleet/links.py:52-54, 157-167` (occupancy = bytes x 8 / (uplink_mbps x 1e6), default 13.6 Mbit/s, RTT 44 ms), called from `fleet/emulator.py` `_upload`. Nothing compares `frame_bytes` to the real file size anywhere in the code or in a committed check.
- Manifest: `$HOME/data/live2/jpeg/combined_manifest.jsonl`, written by `study_live2_pilot.py:50-63` from ONLY the stores `nexar_q90` and `sember_d2_q88`; rows {frame_ref, bytes, sha256}; `data/build_manifest.py:138` accepts only `--dataset nexar|sember`. The manifest sha256 is verified at encode time for the Nexar source PNGs (`data/encode_jpeg.py:167-179`); no code re-verifies the sha256 of the stored JPEGs before a run (preflight and framecache do not).

## 2. RECALL (robot devices)

1. **Dataset:** S-EMBER, Hugging Face `facebook/S-EMBER` (gated), CC BY-NC 4.0 (`reports/study_h_sember_structure.md:21-29`; card: "licensed under CC BY-NC 4.0 and is provided for non-commercial research use only"). Video ids are Ego4D-style `<uid>_start_<s>_end_<e>` (`DS:430-441`). Split: the committed DEV/EVAL split `experiments/orchestration/baselines/sember_split.py`; robots draw EVAL sessions (`DS:502`) or the LH-REQ subset of 97 questions whose evidence lies outside the 120 s window (`DS:461`, `results/orchestration/live2/lh_req/lh_req_definition.json`, trace flag at `TR:569`). Paper: Wang et al., arXiv 2607.02689 (BibTeX below). Citation key in the repo: none.
2. **Frames:** store `~/data/live2/jpeg/sember_d2_q88/` symlinked into `frames_by_ref/<session>|f<ssssss.ss>` (`study_live2_pilot.py:56-60`). D2 = fixed 2 s stride, 352x256 JPEG q88, no resize in the encode step (`data/encode_jpeg.py:77, 114-123, 284`). H100: frames root `~/data/live2/frames_by_ref` (80,620 symlink entries, one per frame_ref), each `<session>|fNNNNN.NN` -> `~/data/live2/jpeg/sember_d2_q88/frames/<session>/fNNNNN.NN.jpg`; in the seed-4 n16 trace 7 robot devices and 4,192 distinct frames (robo000: 600); all JPEG, 256x352 for every sampled file, 5,034 / 23,130 / 42,851 B (min / median / max). Manifest: `~/data/live2/jpeg/combined_manifest.jsonl` (80,618 lines, 11.6 MB, mtime 2026-11-18 14:43), 38,604 robot entries `{frame_ref, bytes, sha256}`, every line carries a sha256 (not re-verified at run time); the robot store manifest reports per-file bytes median 24,088, mean 24,487, min 2,334, max 49,579 and `byte_exactness_to_e10a` false. Writer: `experiments/orchestration/study_live2_d111_endframes.py:180` (COMBINED, line 41), not `study_live2_pilot.py` as an earlier read stated.
3. **Questions and reference answers:** S-EMBER five-option MCQ, `results/sember/study_h/data/sember_mcq.jsonl` (`DS:180`), reference = gold letter, question times are the annotated `question_time` (`DS:421`).
4. **Device and cloud responses:** device answers from StudyO-Q4 `results/sember/study_o/study_o_q4_trials_fa2.jsonl` (`DS:188`, sha256 at `DS:189-190`), filtered to model `4B-I`, state `RECENT` (845 questions, 277 correct = 32.78 %), restricted to EVAL (`DS:787-815`); **produced by the 4B on the A6000/H100, not on the Orin** (`DS:400-405`). Device latency: `results/sember/study_orin_rec/orin_rec_warm.jsonl`. Cloud correctness: the live 32B answer, frozen fair constants in `experiments/analysis/oracle/fair_const.py:1-12` (recall cloud with history 0.568799, without 0.212222, device 0.257732). The StudyORIN1 device replay for recall is the Q4 set above (StudyORIN1 itself covers the dashcam scores, below).
5. **Charged bytes:** `TR:895` `frame_bytes = len(fr) * default_hist_frame_bytes` (and `TR:859`), default = `round(24,570.0)` = `E10A_SEMBER_Q88_D2_MEDIAN_B` (`TR:591`, `DS:67`; StudyE10a Job A median of 352x256 q88 frames, `results/cost/study_e10/e10a_sizes.json`). **A nominal constant times the frame count; the manifest is never consulted for robot frames** (`frame_bytes_by_ref` is read only at `TR:674`).

## 3. ALERT (dashcam devices)

1. **Dataset:** Nexar collision prediction, Hugging Face `nexar-ai/nexar_collision_prediction` (research/EXPERIMENTS.md row StudyD0-nexar); the card counts 1,500 train videos and a public/private test split ([UNVERIFIED] counts). Used here: **300 clips** (`DS:70, DS:123-145`), decision instants every 0.5 s from t = 3.0 s (`DS:41-44, 154-161`); no train/test split in the trace. **Licence: `nexar-open-data-license`, a CUSTOM licence** (card: "Access to this dataset is governed by the Nexar Open Data License, included in this repository as LICENSE"): free use with attribution; prohibits resale, re-identification of people or vehicles, weapons development and harmful-system use; **whether commercial use is allowed is [UNVERIFIED] (the LICENSE file returned HTTP 401 to the fetcher: read it in a browser before the paper states it)**. Paper: Moura, Zhu, Zvitia, arXiv 2503.03848 (CVPR Workshops 2025 venue [UNVERIFIED]); `research/policy_design_log.md:303` (D288) cites it in prose; no bib key in the repo.
2. **Frames:** `~/data/live2/jpeg/nexar_q90/` symlinked into `frames_by_ref/<clip>|t<tt.tt>`; **42,014 instants** (`live2_calibration_dense_jpeg.json` `n_instants`); 768x432 JPEG q90 re-encoded from the StudyD14 SMALL lossless PNGs, no resize (`data/encode_jpeg.py:16-27, 76, 102-110`); EP-G episodes of up to 21 frames (`TR:160`). H100: 6 dashcam devices and 13,188 distinct frames in the seed-4 n16 trace (dash000 2,176; dash004 2,223); all 768x432 JPEG, 17,436 / 63,144 / 115,859 B (min / median / max), `~/data/live2/jpeg/nexar_q90/frames/<clip>/tNNNN.NN.jpg` behind `frames_by_ref/<clip>.mp4|tNNNN.NN`. Manifest: the combined manifest, 42,014 dashcam entries with bytes and sha256.
3. **Questions and references:** no question corpus: a yes/no "crash imminent" prompt per instant; reference = clip label and event time from the D14b trace (`DS:123-145`); the alert value is streaming AP at horizons (0, 0.5, 1, 1.5) s.
4. **Device and cloud responses:** StudyORIN1 dense scores `results/dashcam/study_orin1/orin1_dense_scores.jsonl.gz` (`DS:195`, loader `DS:840-859`; 42,014 rows with score, p_yes, ttft_s, total_s; Jetson Orin 4B) become `device_answers.jsonl`; cloud side: Qwen3-VL-32B scores on the same stored JPEGs, fitted in `results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json` (folds by sha256 of file name; n_pos 600, n_neg 20,467); live cloud answers come from the run.
5. **Charged bytes:** `TR:674` `nb = frame_bytes_by_ref.get(frame_ref, default_frame_bytes)` = **the manifest's measured on-disk bytes** when `--frame-manifest` is passed (`TR:594-597`), else the 63,897.5 B median (`TR:590`, `DS:66`); EP-G sums the per-file bytes (`TR:681-690`). The calibration JSON holds scores and folds, no bytes. **Charged equals sent** (the cloud request reads the same files), which matches the live agent's exact match for alerts.

## 4. ASSISTANCE (single-shot, SS)

1. **Datasets:** the StudySS2 pool: RefSpatial-Bench (`BAAI/RefSpatial-Bench`, Apache-2.0, 277 rows: location 100, placement 100, unseen 77; paper RoboRefer, arXiv 2506.04308, NeurIPS 2025) and RealWorldQA (`xai-org/RealworldQA`, CC BY-ND 4.0, 765 rows, no paper) (`reports/study_ss2.md`, `experiments/casestudy/ss2_bench_kit.py:10-30`; CODA-LM skipped for licence). Split: seeded 30/70 DEV/EVAL (`results/casestudy/study_ss2/ss2_dev_eval_split.json`, `experiments/casestudy/ss2_make_split.py`); SS devices draw EVAL = **730 questions** (`DS:649-680`, `TR:742`). `ss2` is this pool; `ss1` (VizWiz + EgoThink) is the older one (`DS:584-589`). Citation keys in the repo: none. **RealWorldQA's no-derivatives clause may constrain redistributing re-cropped or re-hosted copies [UNVERIFIED legal reading].**
2. **Frames:** `~/data/live2/frames_by_ref/<qid>|img` (nested, e.g. `refspatial/location/0|img`); one image per question; 1,042 images across both datasets, 730 in EVAL. Native resolution, NOT downsized: width p50 1152 (max 1536), height p50 938 (max 1536), area 196,608 to 1,786,368 px, about 1,307 image tokens at p50 against 338 per alert frame and 90 per recall frame (`results/orchestration/live2/frozen_test/image_settings_by_type.json`). Format: **the staging script is not committed** (`image_settings_by_type.py:432-440`); the best hypothesis is the q90 recipe in `ss2_bench_kit.py:35-53` (RGB, Lanczos downscale only if the longest side exceeds 2048, JPEG q90); an independent re-stage on the Orin matched `sha16` on 1,042 of 1,042 files (README D345 amendment). **H100: the combined manifest has 0 entries for them** (it holds 42,014 dashcam and 38,604 robot rows only); the files live in `~/data/live2/jpeg/ss2_kit/{refspatial/location,refspatial/placement,realworldqa}/N.jpg` (765 + 100 + 100) behind `frames_by_ref/refspatial/{location,placement}/N|img` and `frames_by_ref/realworldqa/N|img` (symlinks). They ARE described by `ss2_kit/encode_log.jsonl` (1,042 lines `{ref, file, source_sha16, jpeg_sha16, bytes}`: a 16-hex digest, not a full sha256; only 853 distinct `jpeg_sha16` because some questions share an image, e.g. `refspatial/location/0.jpg` and `1.jpg` are byte-identical, 105,876 B), so a byte count per file exists there. The committed SS2 manifests `results/casestudy/study_ss2/{refspatial,realworldqa}_manifest.jsonl` carry qid, width, height and `image_sha16` of the source image only. H100 sample of 300 assistance files: **mixed sizes**, width 384 / 1,448 / 1,536 and height 384 / 938 / 1,536 (min / median / max), file size 25,278 / 188,866 / 857,489 B; in the seed-4 n16 trace 3 assistance devices and 357 distinct images (asst000: 119 refs, RefSpatial location photos). All JPEG. (The earlier width p50 of 1,152 comes from `image_settings_by_type.json`, over requests rather than a file sample: different populations.)
3. **Questions and references:** the same two SS2 manifests (qid, question, references); RefSpatial scored point-in-mask, RealWorldQA by exact match (`ss2_bench_kit.py:10-25`); format B ruled by the user (RefSpatial one point, RealWorldQA unchanged).
4. **Device and cloud responses:** device: `results/casestudy/study_ss2/{refspatial,realworldqa}_device.json` (Qwen3-VL-4B on a Jetson Orin per their provenance); with `FM_SS_FORMAT=B` the device text and score come from `results/fidelity/ss2_prompt_profile_2026-11-28/orin_frames_by_ref/*_perquestion.jsonl` (`DS:322-345`, "identical JPEG bytes as the cloud"). **Caveat from the H100: the trace's `trace_meta.json` records `ss_device_answer_source` = 'StudySS1 8492e02' with NO `_provenance` block in any of the five artifacts, endpoint localhost, and `ss_device_answer_host` = 'unconfirmed'; the rows say `device_host` `jetson_orin`, `device_model` `qwen3vl4b`, but the Orin attribution cannot be confirmed from the file.** Cloud: `*_cloud32b.json` (Qwen3-VL-32B on the H100) plus the live run; v2 fair constants single-shot cloud 0.712329, device 0.615068 on the 730 EVAL questions (`fair_const.py:25-39`).
5. **Charged bytes:** `TR:769` `frame_bytes = int(q["image_bytes"])`, and `q["image_bytes"] = round(E10A_SEMBER_Q88_D2_MEDIAN_B) = 24,570` **for every SS2 question** (`DS:752`; the SS1 loader does the same, `DS:639`). The code comment at `DS:744-751` says in advance that this "almost certainly UNDERSTATES assistive uplink cost" because SS2 images are 2.2x to 24x larger in area than a 352x256 frame.

## 5. The two gaps reported by the live agent (item 2 of the request), with the H100 measurements

- **(a) "asst000 frames have no manifest entry (no sha256)": CONFIRMED** (H100: 0 asst entries in `combined_manifest.jsonl`, which has 80,618 lines, all with sha256, 42,014 dashcam and 38,604 robot). It does not affect a run: the trace never reads the manifest for assistance (`TR:769`). Assistance files are described instead by `ss2_kit/encode_log.jsonl` (bytes and a 16-hex digest, not sha256).
- **(b) assistance: 7,129,330 B on disk against 2,923,830 B charged (+144 %): REPRODUCED by the H100** (asst000: 119 history_batch rows, each `frame_bytes` 24,570, sum 2,923,830; `stat` of its 119 distinct files sums to 7,129,330 B). Over all three assistance devices of the trace: 357 rows, min = max = 24,570, charged sum 8,771,490; the on-disk total for the other two devices is not reported; the file median of the 300-file assistance sample is 188,866 B, which is 7.7x the 24,570 B charge (flash arithmetic on a sample; the H100 withdrew an earlier '7.7x on average' statement, the measured sum ratio being 2.44x for asst000). **Recall: reconciled.** robo000 charged 600 x 24,570 = 14,742,000; the on-disk sum of its 600 distinct frames is 15,675,623 B (the manifest `bytes` sum over the same 600 refs is identical): **+6.3 %**. The live agent's 15,800,717 B is the sum over **603** unique frame refs of the robo000 slice (`sl/robo000/frames.txt`), read as files through `open()` from `sember_d2_q88/frames/` and each checked against the manifest sha256 (0 mismatches, 0 missing); the difference of 125,094 B is 3 extra refs of about 41.7 kB each (one robot frame is up to 42,851 B), plausibly frames referenced only by a later re-ask record and not by the 600 history-preload frames the trace charges (live agent's reading; the list of the 3 refs is to follow). On 603 refs the gap against 603 x 24,570 = 14,815,710 would be +6.6 %; against the 600 charged it is +7.2 %: the +7.2 % compares unequal counts. **Alert: exact** (dash000 charged 140,529,930 = on-disk 140,529,930; dash004 135,732,533 = 135,732,533).
- **Why:** the charge is a nominal constant for assistance and recall, and the measured file size only for alert: `TR:769` (`frame_bytes = q["image_bytes"]`, `DS:752` = `round(E10A_SEMBER_Q88_D2_MEDIAN_B)` = 24,570, the median of a 352x256 q88 frame), `TR:859, 895` (`default_hist_frame_bytes`, same constant), `TR:674` (manifest bytes for dashcam only).
- **Are the live devices sending the same images the emulated runs referenced?** The emulated cloud request sends the same stored file the trace references (H100: `coordinator._path` follows the symlink, `bodies._data_url` base64-encodes `path.read_bytes()` verbatim, no resize, crop or re-encode in our code, `bodies.py:126-147`). The charge, not the image, is what differs. Whether the files on the Orins are byte-identical to the H100's `frames_by_ref` targets is shown only by the Orin re-stage matching 1,042 of 1,042 `sha16` against the source images (README D345); a byte-level comparison of the staged JPEGs is a live-agent check. What vLLM does to the image inside (its processor resize) is server-wide and is not logged per request (`request.jsonl` has no sent-bytes or dimension field; its closest signals are `prompt_tokens` and `mm_uuids`).
- **Plainly: yes, the emulated harness charged a different size than the images used for cloud inference**: assistance by +144 % on asst000 and more on the devices with larger photos, recall by +6.3 % (robo000), alert exactly right.

## 6. Byte accounting (one paragraph; estimates at 13.6 Mbit/s, the committed default uplink)

Alert: charged equals sent (manifest bytes, verified exact on two devices), unmodelled uplink time 0. Recall: the trace charges a nominal 24,570 B per frame (14.45 ms) while the cloud request carries the full file (robo000 average 15,675,623 / 600 = 26,126 B, 15.4 ms): about 1.0 ms unmodelled per frame (+6.3 %), about 0.6 s cumulative over a 600-frame history. Assistance: the trace charges 24,570 B per question (14.45 ms) while the cloud request carries the full photo: asst000 average 7,129,330 / 119 = 59,910 B (35.2 ms), about 21 ms unmodelled per image (+144 %), about 2.5 s over its 119 images; for the sampled file median of 188,866 B across the assistance devices (111 ms) the unmodelled time is about 97 ms per image, and up to about 500 ms for the largest sampled file (857,489 B, 504 ms). Queueing on a shared uplink would add to this. These are per-request additions of 1 to about 100 ms against robot and SS deadlines of 1.5 to 5 s, so the effect on on-time outcomes is small unless the uplink is queued; they are **estimates** from measured file sizes and the committed link default, not measurements of a run. The cloud-side prefill cost of the real image is not understated (measured by the live server). No code or trace was changed.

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

## 8. Open items

1. The 3 extra robo000 refs behind the live agent's 603-ref total (list to follow from the live agent); the arithmetic reconciles (125,094 B for 3 frames) but the three refs are not yet named.
2. Which script staged the SS files into `ss2_kit` (`encode_log.jsonl` exists; the script is not committed; the q90 recipe in `ss2_bench_kit.py:35-53` remains the hypothesis) and whether the Orins' staged JPEGs are byte-identical to the H100's (live agent).
3. The robot device-answers file: `trace_meta.json` names only the caveat; the repo path `results/sember/study_o/study_o_q4_trials_fa2.jsonl` (`DS:188`) is the expected source but whether the trace's `device_answers.jsonl` (sha256 d8334678..., 12,253 rows) was built from it, and from a StudyORIN1 file for dashcam, was not compared byte for byte.
4. The assistance device-answer host: `trace_meta.json` says 'unconfirmed' (StudySS1 8492e02, no `_provenance`); the Orin attribution is unconfirmed.
5. Nexar LICENSE text (commercial use), S-EMBER and RoboRefer exact citation blocks, RealWorldQA no-derivatives scope.
6. The 30 S-EMBER refs without a manifest row noted in `framecache.py:12-14`: the H100 found all 600 robo000 refs in the manifest; the statement may no longer apply to the frozen traces (not checked for the other robot devices).
