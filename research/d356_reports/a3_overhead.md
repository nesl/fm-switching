# A3 scheduler overhead (seed 4, 1,200 s virtual window, D356 cells unless noted)

Method: coordinator_result.json (cpu_s_child = process_time of the coordinator child, user+sys, all threads, from child start to `finish`; cpu_s is the same counter via getrusage), decision_time.jsonl.gz (one row per epoch: wall_ms = perf_counter around `self.arm(obs)`; cpu_ms = time.thread_time of the deciding thread over the same call). Epoch = one coordinator decision period (0.1 s, one arm(obs) call), so ~12,000 per cell. Per-epoch median/p99 below are over those rows (exact, not derived from totals). Child CPU/epoch is a MEAN only (total/epochs).

| arm | n | child CPU s | % of 1200 s wall | epochs | decisions logged (n_dec) | requests | child CPU s per 1k decisions | per-epoch decide() wall p50/p99 ms | decide() CPU p50/p99 ms | sum decide() CPU s (share of child) | mean child CPU ms per epoch | session actions | written_at |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| COVEX | 16 | 342.5672 | 28.6 | 11995 | 17028 | 12526 | 20.12 | 3.177 / 4.857 (max 8.05) | 3.153 / 4.063 | 35.67 (10.4%) | 28.6 | 2820 | n/a(11-28) |
| COVEX | 20 | 374.2317 | 31.3 | 11996 | 15258 | 10805 | 24.53 | 3.903 / 6.056 (max 10.43) | 3.872 / 5.739 | 43.31 (11.6%) | 31.2 | 1508 | 2026-11-29 14:53:39 |
| COVEX | 24 | 402.5774 | 33.6 | 11991 | 12768 | 8894 | 31.53 | 4.591 / 6.944 (max 14.25) | 4.536 / 6.602 | 51.04 (12.7%) | 33.6 | 308 | 2026-11-29 16:19:25 |
| COVEX | 32 | 489.3636 | 40.9 | 11995 | 22993 | 11810 | 21.28 | 5.264 / 7.799 (max 64.92) | 5.207 / 7.551 | 58.83 (12.0%) | 40.8 | 4861 | 2026-11-29 17:45:40 |
| mooncake-v3 | 16 | 200.0535 | 16.7 | 11993 | 12327 | 10115 | 16.23 | 2.194 / 3.77 (max 97.89) | 2.185 / 3.695 | 26.69 (13.3%) | 16.7 | 2122 | 2026-11-28 22:46:26 |
| mooncake-v3 | 20 | 195.5865 | 16.3 | 11998 | 7930 | 5108 | 24.66 | 3.031 / 4.359 (max 88.81) | 3.023 / 4.193 | 36.13 (18.5%) | 16.3 | 2543 | 2026-11-29 15:15:13 |
| mooncake-v3 | 24 | 198.6896 | 16.6 | 11999 | 5900 | 2737 | 33.68 | 2.965 / 4.3 (max 82.19) | 2.956 / 4.167 | 34.8 (17.5%) | 16.6 | 2528 | 2026-11-29 16:41:28 |
| mooncake-v3 | 32 | 223.4215 | 18.7 | 11997 | 5837 | 2156 | 38.28 | 3.746 / 4.891 (max 68.29) | 3.732 / 4.536 | 42.7 (19.1%) | 18.6 | 2816 | 2026-11-29 18:07:44 |

## Definitions and caveats
- "Decisions" = n_decisions (logged decision records: epoch decisions plus per-request/session-action records), NOT the ~12,000 epoch decide() calls; the two denominators are different, so CPU per 1k decisions varies with how many records an arm emits. Per-request normalisation is in overhead.csv (cpu_per_1k_req).
- Child CPU covers everything in the coordinator process: decide(), event ingest, request submission and the backend HTTP client, logging (decision.jsonl, request.jsonl, ss_text), the 5 ms self-tick loop (78k-107k ticks per cell), the rx thread. decide() itself is only 10-19% of it (sum of per-epoch thread CPU). The remainder is not split by the logs.
- Per-epoch wall vs CPU agree (wall/cpu p50 about 1.005), so no contention inflation inside decide().
- Latency here is the decide() call only. The request-level submit lag is separate (submit_delay_ms in coordinator_result: e.g. COVEX n24 p50 8.6 / p99 24.8 ms) and includes the epoch-batching wait; not reported per arm here.
- Concurrency: all D356 cells (n20, n24, n32) have written_at after 2026-11-29 14:27, i.e. ran with queue B concurrently on other cores/GPU; harness.json says FM_QUEUE=A. COVEX n16 is the `_qp_actionfix` cell run 2026-11-28 outside the queue (trees live2 215980d, no written_at), mooncake-v3 n16 is the reused 2026-11-28 22:46 cell (older trees, not a D356 cell); both pre-date the concurrent period, so n16 is not strictly comparable to n20-n32.
- Machine-level host_load.jsonl.gz and run_meta cpu_s (emulator/parent process, 74-88 s) were not used for the coordinator figure; the emulator process is a different process.
- Session-action volume: `sess_actions` is the sum of count keys starting session/build/evict/refresh in `counts` (COVEX n24: session_MATERIALIZE 177 + KEEP_GPU_WARM 131; mooncake n24: KEEP_GPU_WARM 1701 + OFFLOAD_TO_HOST 827). Indicative only.

## Not available from logs
- Median/p99 of coordinator CPU per epoch for the WHOLE process: not logged (only a single cpu_s_child total at `finish`). Available per epoch: only the decide() call (thread CPU and wall). To get whole-process per-epoch CPU: sample time.process_time() (or per-thread CPU) at each _epoch boundary and write it to decision_time rows.
- Split of child CPU between decide, ingest/logging, backend client, self-tick: needs per-thread getrusage deltas or a cProfile/py-spy run.
- Cells before/after the concurrency boundary are not labelled in-file except by written_at (a write time, not a start time).
