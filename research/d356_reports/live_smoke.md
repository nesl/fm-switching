# StudyREAL-NET stage 1 (SMOKE, plumbing only, never scored): pre-flight, 2026-11-30

Status: pre-flight in progress, run NOT started. Branch `live-experiment-d356`.

| check | result | evidence |
|---|---|---|
| a GPU 2 + core set A released | PENDING | no release post yet; GPU 2 showed 87,850 MiB used at 10:55 host time. Nothing started. |
| b slices, mapping, frames | PASS with one note | gate 1 reunion digest `dea01c85776d1882`. Real: dash000 on orin-2 (2,176 frames, 140,529,930 B, all sha256 match the manifest), robo000 on orin-1 (603 frames, 15,800,717 B real vs 14,742,000 B charged), asst000 on orin-4 (119 frames, 7,129,330 B real vs 2,923,830 B charged; assistive frames have no manifest entry, so no sha256 check). Virtual: 13 slices, 15,128 frames, 788,242,367 B, to be read on flash. |
| c lookup table, gate 3 | PASS | `device_agent --selftest`: 8/8 on dash000@orin-2, robo000@orin-1, asst000@orin-4 and on all 13 virtual slices on flash. Missing answers: 0. |
| d reachability | PASS at IP layer, TCP to the server port not testable until the server is up | RTT p50/p99 ms to the H100: orin-1 1.230/1.340, orin-2 1.110/1.320, flash 0.331/0.450, orin-4 0.851/0.881 (IPv6 link-local only, see note). 2026-11-25 floors: orin-1 1.310/1.400, orin-2 1.110/1.330, flash 0.243 p50. |
| e tests | PASS | `tests/test_realnet.py` 132/132 at `03e44bc9`. |

Notes
- orin-4 reaches the H100 only over IPv6 link-local (`fe80::a236:bcff:fecc:9c1c%eth0`); 10.77.0.1 does not answer because the H100 side of `h100_direct_link.sh` has not been run. The client and server already speak scoped IPv6. The H100's link-local address changes if its NetworkManager profile changes.
- orin-4's clock is about 7,000 s behind. The server stamps arrival, so this does not enter any metric; the offset is reported.
- Flash capacity (loopback, stub coordinator, 13 virtual devices, 300 s window, synthetic frames of exact size): 1x: 0.12 cores, 71 MB RSS, 42 threads, tick lateness p99 1.9 ms, uplink queue_s p99 3 ms. 8x: 0.24 cores, tick p99 4.7 ms, queue_s p99 37 ms, max 86 ms. 2,451 outcomes, 0 failures. Not a measurement.
- Real frame bytes exceed the charged bytes for robot (+7.2%) and assistive (+144%); the dashcam matches exactly.
