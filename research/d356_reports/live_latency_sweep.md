# Live latency sweep (n16): COVEX `cand-tl _qp` vs `mooncake-v3`, live Jetsons and emulated twins

**What this is.** A **latency sweep at constant round-trip times with no throughput limit**. Each level adds a constant delay so that a device's
application-level round trip to the H100 equals the level's target (44.8, 250 and 20 ms), applied per message and independent of its size. **Per-frame
transfer time on a real Wi-Fi uplink is not modelled**: there is no rate cap, loss or jitter, and a 60 kB frame costs the same added delay as a 300 B
question. The levels are the 50th/90th/99th percentile RTTs of a campus Wi-Fi study (Sui et al., MobiSys 2016: about 3, 20 and over 250 ms) and the
8-client Wi-Fi 6 uplink latency (Liu and Choi, SIGMETRICS 2023, 22.4 ms one way = 44.8 ms). They are **constants at the level of each percentile**, a stress
sweep, **not a replayed latency distribution**. The 3 ms level was dropped by decision (it would be optimistic for camera-frame payloads with no rate cap).
Every cell is seed 4, n16 (3 real Jetsons + 13 virtual Jetsons on flash), the `_L3_epg_rq30` recipe trace, 1,200 s, raw lab LAN underneath.
Phase A (44.8 ms) is the emulation-fidelity check, Phase S adds 250 and 20 ms. Outages stay in the emulated evaluation. One seed per cell: differences of
about 6 pooled-correct between a live cell and its twin are within the run-to-run spread seen here, so treat single differences as unresolved.

## Results

Pooled gain = pooled correct-by-deadline (robot recall + SS, 489 questions) minus the device-only floor (241). Alert attainment is the per-episode alert score.

| level | COVEX live | COVEX twin | mooncake-v3 live | mooncake-v3 twin | COVEX minus mooncake, live | twin |
|---|---|---|---|---|---|---|
| 20 ms | 56 | 57 | 29 | 29 | 27 | 28 |
| 44.8 ms | 60 | 55 | 23 | 29 | 37 | 26 |
| 250 ms | 58 | 56 | 30 | 22 | 28 | 34 |

All cells:

| level | arm | live/twin | pooled gain | robot correct | SS correct | SS on-time | alert attainment | fallbacks (no answer / late) | first token p50 / p99 (s) | valid |
|---|---|---|---|---|---|---|---|---|---|---|
| 20 ms | COVEX | live | +56 (297/489) | 83/132 | 214/357 | 0.955 | 0.739 | 2684 / 365 | 0.39 / 1.40 | True |
| 20 ms | COVEX | twin | +57 (298/489) | 83/132 | 215/357 | 0.936 | 0.737 | 2699 / 396 | 0.36 / 1.50 | True |
| 20 ms | mooncake-v3 | live | +29 (270/489) | 57/132 | 213/357 | 0.714 | 0.633 | 1700 / 2739 | 0.54 / 3.28 | True |
| 20 ms | mooncake-v3 | twin | +29 (270/489) | 57/132 | 213/357 | 0.745 | 0.685 | 1397 / 2356 | 0.52 / 2.93 | True |
| 44.8 ms | COVEX | live | +60 (301/489) | 87/132 | 214/357 | 0.936 | 0.736 | 2675 / 428 | 0.37 / 1.53 | True |
| 44.8 ms | COVEX | twin | +55 (296/489) | 83/132 | 213/357 | 0.944 | 0.726 | 2705 / 511 | 0.38 / 1.51 | True |
| 44.8 ms | mooncake-v3 | live | +23 (264/489) | 56/132 | 208/357 | 0.667 | 0.529 | 2099 / 3601 | 0.63 / 3.81 | True |
| 44.8 ms | mooncake-v3 | twin | +29 (270/489) | 60/132 | 210/357 | 0.728 | 0.647 | 1543 / 2672 | 0.54 / 2.91 | True |
| 250 ms | COVEX | live | +58 (299/489) | 85/132 | 214/357 | 0.938 | 0.719 | 2841 / 494 | 0.34 / 1.00 | True |
| 250 ms | COVEX | twin | +56 (297/489) | 84/132 | 213/357 | 0.902 | 0.667 | 2588 / 1308 | 0.37 / 1.51 | True |
| 250 ms | mooncake-v3 | live | +30 (271/489) | 60/132 | 211/357 | 0.697 | 0.558 | 1660 / 3627 | 0.51 / 2.98 | True |
| 250 ms | mooncake-v3 | twin | +22 (263/489) | 54/132 | 209/357 | 0.650 | 0.483 | 2041 / 4240 | 0.58 / 4.20 | True |

## Tick stalls of the live front end (the bound the paper can state)

The live front end (`net_fleet_server.py`, one loop that issues the 10 ms ticks and also reads every device) occasionally stalls: no arrivals are stamped and no
tick is issued for 1 to 6 s. **The emulated twins never stall** (same arm and coordinator, no sockets). In this sweep the worst stall was **4.15 s** and the largest
share of alert deadlines inside a stall was **0.39 %** (see the table; stop rule was 5 s or 1 % of alerts). Mechanism: with the old front end a device's
partly delivered message makes the loop wait for the rest (a positive control with the frozen code and a 3 s mid-message pause reproduces a 3 s stall;
likely trigger in the lab is a lost segment waiting for TCP retransmission, unproven). Every COVEX stall of Phase A and the aborted n32 cell started at
the same sub-second phase of the run clock (x.83 s), which is unexplained. A fix (per-connection non-blocking reads, queued sends) exists on branch
`live-frontend-fix` (commit `c2c15958`, 168/168 tests incl. the pause test) and was **not used by any cell here**; every cell ran the front end of commit
`d6ca7ff3` (`wire.py` and `net_fleet_server.py` byte-identical to it; sweep branch revert `76f238ad`).

| level | arm | live/twin | tick p99 / max (ms) | stalls over 500 ms | worst stall (s) | alert deadlines inside stalls | recall | SS | stall times (H100 clock, start+duration) |
|---|---|---|---|---|---|---|---|---|---|
| 20 ms | COVEX | live | 0.51 / 4148 | 1 | 4.15 | 46 (0.391%) | 0 | 2 | 18:16:28+4.15s |
| 20 ms | COVEX | twin | 0.28 / 60 | 0 | 0 | 0 (0.0%) | 0 | 0 | none |
| 20 ms | mooncake-v3 | live | 0.28 / 62 | 0 | 0 | 0 (0.0%) | 0 | 0 | none |
| 20 ms | mooncake-v3 | twin | 0.25 / 94 | 0 | 0 | 0 (0.0%) | 0 | 0 | none |
| 44.8 ms | COVEX | live | 0.56 / 2054 | 2 | 2.06 | 29 (0.247%) | 2 | 0 | 14:31:27+1.03s;14:32:07+2.06s |
| 44.8 ms | COVEX | twin | 0.19 / 53 | 0 | 0 | 0 (0.0%) | 0 | 0 | none |
| 44.8 ms | mooncake-v3 | live | 0.90 / 3136 | 2 | 3.14 | 34 (0.289%) | 3 | 1 | 14:47:09+1.02s;14:49:39+3.14s |
| 44.8 ms | mooncake-v3 | twin | 0.19 / 58 | 0 | 0 | 0 (0.0%) | 0 | 0 | none |
| 250 ms | COVEX | live | 0.36 / 1003 | 1 | 1.0 | 8 (0.068%) | 0 | 1 | 16:52:39+1.00s |
| 250 ms | COVEX | twin | 0.19 / 16 | 0 | 0 | 0 (0.0%) | 0 | 0 | none |
| 250 ms | mooncake-v3 | live | 0.39 / 54 | 0 | 0 | 0 (0.0%) | 0 | 0 | none |
| 250 ms | mooncake-v3 | twin | 0.18 / 64 | 0 | 0 | 0 (0.0%) | 0 | 0 | none |

## How the delay was applied and checked

The H100 was not shaped. Each client host (orin-1, orin-2, orin-4, flash) delays every outbound **data** message by `d_up = target RTT - that host's RTT p50 floor`
(floor re-measured right before every live cell, 200 samples, application level), with `d_down = 0` (the full offset sits on the uplink; no ordering issue).
A single timer thread releases each message at its own offer time + `d_up`, so messages never stack and keep their order; registration and the final done
message are not delayed. The added delay is logged separately from `queue_s` (device uplink logs carry `t_release` and `added_up_s`). No
`tc`/netem was used (Jetson kernels have none and no host has passwordless sudo). The coordinator is told the level's RTT and an uplink of 1e6 Mbit/s (no cap) for
every device; the twins use `run_live2_real.py --uniform-link-rtt-ms <level>` (default off) with the same link. Phase A registered 44.8 ms with no cap; the
stage 1 smoke test alone registered 44.0 ms and 13.6 Mbit/s. COVEX reads the registered RTT (`policy/state.py` link model: `up_s` and `down_s` include rtt/2);
`mooncake-v3` reads only whether a device is connected.

Verified RTT p50 per host over 200 samples through the delayed path (target within +-5 %). Phase A (44.8 ms) calibration records are in the Phase A report and its cell folders:

| level | arm | host | floor p50 (ms) | delay added (ms) | verified RTT p50 (ms) | error |
|---|---|---|---|---|---|---|
| 20 ms | COVEX | orin1 | 1.481 | 18.519 | 20.260 | +1.30 % |
| 20 ms | COVEX | orin2 | 1.456 | 18.544 | 20.336 | +1.68 % |
| 20 ms | COVEX | orin4 | 1.249 | 18.751 | 19.914 | -0.43 % |
| 20 ms | COVEX | flash | 0.833 | 19.167 | 19.975 | -0.12 % |
| 20 ms | mooncake-v3 | orin1 | 1.394 | 18.606 | 20.253 | +1.27 % |
| 20 ms | mooncake-v3 | orin2 | 1.306 | 18.694 | 20.346 | +1.73 % |
| 20 ms | mooncake-v3 | orin4 | 1.206 | 18.794 | 20.066 | +0.33 % |
| 20 ms | mooncake-v3 | flash | 0.824 | 19.176 | 19.964 | -0.18 % |
| 250 ms | COVEX | orin1 | 1.272 | 248.728 | 251.072 | +0.43 % |
| 250 ms | COVEX | orin2 | 1.469 | 248.531 | 250.859 | +0.34 % |
| 250 ms | COVEX | orin4 | 1.226 | 248.774 | 250.463 | +0.19 % |
| 250 ms | COVEX | flash | 0.861 | 249.139 | 249.988 | -0.00 % |
| 250 ms | mooncake-v3 | orin1 | 1.513 | 248.487 | 251.003 | +0.40 % |
| 250 ms | mooncake-v3 | orin2 | 1.445 | 248.555 | 251.143 | +0.46 % |
| 250 ms | mooncake-v3 | orin4 | 1.239 | 248.761 | 250.527 | +0.21 % |
| 250 ms | mooncake-v3 | flash | 0.737 | 249.263 | 250.068 | +0.03 % |

## Real versus charged bytes (the +58 % / +180 % vs +7.2 % / +144 % question)

The simulator charges a flat 24,570 B for every robot and assistive frame; real JPEG sizes vary. The morning figures are the full 1,200 s slice (robot 15.80 MB real
vs 14.74 MB charged for 600 charged frames = +7.2 %; assistive 7.13 MB vs 2.92 MB = +144 %). The smoke test replayed only the first 300 s, whose frames are
larger (robot mean 38.8 kB per frame in the window vs 26.2 kB over the whole slice; assistive 68.9 kB vs 59.9 kB), giving 5.82 vs 3.69 MB (+58 %) and 2.00 vs
0.71 MB (+180 %). Same files, a different frame subset; not a measurement error. Dashcam frames match the charge exactly.

## Incidents and cells that do not count

Archived by renaming (nothing deleted): 13:28 abort; 13:30 start lost to another user's job on GPU 2; 13:44 cell invalid because queue A's orphan-server watchdog killed vLLM (watchdog then paused by flash); 14:21 start aborted because orin-4 had no delay; the n32 44.8 ms live cell (stop rule: front-end stalls 4 to 6.6 s, 1.37 % of alerts inside stalls; `run_valid` false) and the n32 start aborted at 16:37 on the old front end; the 20 ms `mooncake-v3` live cell that failed at 18:37 when orin-2's calibration was refused (25 min lost; connect retries added) and was rerun. None of them is in the tables or the CSV. The n32 work is not part of this sweep.

## Load on the host during the cells

not summarised here; the per-minute CPU samples of core set A and the host are in each cell's data folder (top logs). Foreign processes (queue B cells, other users' jobs) shared the host throughout; queue B starts a cell every 21.5 min and some cells overlapped a queue-B start. Stall times are in the table so they can be checked against the H100 logs.

## Files

`research/d356_reports/live_latency_sweep.csv` (one row per cell), per-cell stall reports and outcome files under the data folder named in the CSV,
`research/d356_reports/live_phaseA_queue_by_minute.csv` (Phase A per-minute first-token latency and in-flight requests), scripts in `experiments/realnet/`
(`stage2_launch.sh`, `rtt_probe.py`, `stall_report.py`, `analyze_outcomes.py`, `queue_minute.py`, `build_sweep_table.py`, `final_report.py`).
