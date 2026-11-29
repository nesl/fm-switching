# Live study readiness checklist (StudyREAL-NET, branch live-experiment-d356)

Every item is a question with an expected value. Tick when confirmed. Nothing here has been checked on hardware.
Replay-set note: device answers are REPLAYED from the profiled Orin set (StudyORIN1); the Orins run no model.

## A. Devices and reachability
1. Are orin-1, orin-2, orin-3, orin-4 powered and answering ssh? Expected: 4/4. Hostnames come from `experiments/realnet/cells/*.json` (`host`); IPs are NOT in the branch, record them here: ______
2. Is Python on orin-1 and orin-2 3.8.10 and on orin-3/4 at least 3.8? `device_agent.py` must run on 3.8 (`python3 -c "import sys;print(sys.version)"`).
3. Does `python3 device_agent.py --slice <slice> --selftest` pass on each Orin (8/8 checks)? Expected: 8/8 per device.
4. Is each Orin's slice directory byte-identical to flash's (sha256 of `slice_meta.json` and `trace.jsonl`)? Expected: equal per device.
5. Do orin-1 to orin-4 each have sudo for `tc` (needed only for cells C and D; cell E is unshaped)? Expected: yes for C/D.
6. Is each Orin's NIC name the one in the cell config (`iface`, default eth0)? Expected: eth0 on all four.
7. Is orin-4 MTU 1466 and orin-1/2/3 1500 (`mnwifi_profiles.py`)? Expected: as listed.
8. Are the measured floors still valid (200 x 59,601 B RTT to the H100: orin-4 0.546 ms, orin-3 0.967, orin-2 1.073, orin-1 1.366, flash 0.761 p50)? Expected: within 2x of README table.

## B. Clocks
9. Is chrony/PTP synchronised across the Orins, flash and the H100? Code tolerance: NONE required. `device_agent.py` runs on its own `time.monotonic()` from the `run_start` message and the server stamps `t_arrive` on its own clock (net_fleet_server.py `now()`); wall clocks are never compared. Expected offset for post-hoc one-way analysis only: under 5 ms (`chronyc tracking`). Record: ______
10. Is the `run_start` skew understood? Each device starts its clock when `run_start` arrives, so its schedule is late by about one-way delay (under 2 ms unshaped, about 22 ms if shaping is applied before run_start). Expected: shaping applied before the barrier, skew logged.
11. Is host timer jitter acceptable? Gate 4: tick lateness p99 under 50 ms on the H100 (`MAX_P99_LATENESS_MS`, judged on the H100 not flash). Flash loopback baseline: p50 0.234 ms, p99 0.321 ms, max 5.3 ms.

## C. Software and weights (profiled-set provenance)
12. Does the replay set match? `device_answers.jsonl` of the recipe trace sha256 `d833467857b5766e4400143ff2aef1dc952d7b56606caafd641c70a12c265bef` (committed `.gz` sha256 `66395e5ccf1b7059c6bf628608c62f02624effe1059ca0f9c6c11b05ffeb2585`); `trace.jsonl` sha256 `24455ad2ab8c3621c8c33ab7fc77f90f3d6f0c0c05b6701d445433c61e25ce6e`. Expected: equal.
13. Is the trace fairness digest `96c1a0b486381709e2fc63e9b0f33f9e1ba1d887d6cedf21d89d407621177849` (equals the committed D356 cell)? Expected: equal.
14. Is the StudyORIN1 dense set present: `results/dashcam/study_orin1/orin1_dense_scores.jsonl.gz` sha256 `38614bfc7b29cc19e4559b75776911b6fd9efa2ae3716fde02a31d537a83873e`; `results/dashcam/study_orin2/orin2_calibration.json` sha256 `468148497d4c4e2780979522e2ce768b87a3d80a27dcb234aab8c831ffe77cdb`; `results/device/study_devlat/orin_device_latency_tables.json` sha256 `25594fd60ab2c22bcd76307336218922d2a3582cca3a3c4accce49f50acbdeb1`? Expected: equal.
15. Is the profiled Orin stack recorded and unchanged (`results/dashcam/study_orin1/orin1_meta.json`): llama.cpp c0fd786, Qwen3VL-4B-Instruct F16 GGUF, weights sha256 `4a6fb1ed...2ec761`, mmproj sha256 `256f3a43...985331`, clocks pinned 1300500000 Hz, n_ctx 57344? Expected: n/a for replay (no inference runs on the Orins), but record JetPack (`cat /etc/nv_tegra_release`) and confirm no vLLM/llama.cpp is needed. The profiled set uses llama.cpp, NOT vLLM.
16. On the H100 side: same live2 tree as D356 (`orchestration` tree 460f58ea4312c37dd358b69fef02075909933551, `live2` 215980dac061c03f23063ec0ce95c1a832862859), vLLM and the 32B weights as in the committed cell `run_meta.json`? Expected: identical.
17. Is the D356 env set: FM_SS_FORMAT=B, FAIR_TABLE=v2 (sha256 `b7261deaf9e89953d53b82bf08e8dba52f8576f168ab1debff493710b9d7161f`), LIVE2_SS_TEXT_LOG=1, LIVE2_DECISION_BUF and LIVE2_BELIEF_MEMO unset (default ON)? Expected: as in the D356 `harness.json`.
18. Does `git diff --name-only origin/main HEAD -- experiments/orchestration experiments/lib` print nothing on the H100 clone? Expected: empty.

## D. Network path
19. Is the server port free on the H100 (default 47900; queue A uses 8031, B 8032)? Expected: 47900 listening only by the realnet server.
20. Does the firewall allow each Orin and flash to reach H100:47900/tcp? Expected: yes both directions, no NAT.
21. Is the shaping profile for the cell the right one: C = `5g-committed` (13.6 Mbit/s, 44 ms RTT, D75); D = `wifi6-8clients` (44.8 ms); E = unshaped? Expected: `python3 mnwifi_profiles.py --profile ... --emit-tc orin-N:eth0` printed and read by the operator before any apply.
22. Is Mininet-WiFi required and installed? Expected: NOT installed (open item 3); use `tc netem` only, and the emulated devices on flash are shaped on flash.
23. Is the Irish 5G uplink caveat accepted (percentiles unconfirmed as UPLINK, D215)? Expected: yes or cell C labelled accordingly.

## E. Outputs and gating
24. Does the D92 pre-registration row for StudyREAL-NET exist in `research/EXPERIMENTS.md`? Expected: yes BEFORE any cell.
25. Are output paths writable and not under queue A/B work dirs (`results/orchestration/live2/realnet/<cell>/`, not `frozen_grid*`)? Expected: yes.
26. Is the JPEG frame store present on the H100 (`/home/pragya/data/live2/jpeg`, 375 MB on flash) and `frames_root` set for real cells? Expected: present; `synthetic_frames` false for measured cells.
27. Does the recipe trace exist at the `trace_dir` in the cell config (`.../seed4_n16_..._L3_epg_perframe_rq30` with trace.jsonl)? Expected: yes, with items 12-13 sha values.
28. Is the real-bridge server mode present (net_fleet_server `--coordinator` choices)? Expected: `bridge`. Currently BLOCKER: only `stub` exists.
29. Are the CPU cores pinned to the live-study set and disjoint from queue A and B (`check_pinning.sh`)? Expected: yes (see run_plan.md).
30. Are GPU 2 (or the second GPU) and its UUID free (zero processes)? Expected: yes, claimed in `research/HOSTS.md`.
