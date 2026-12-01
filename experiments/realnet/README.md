# StudyREAL-NET testbed

Real-device live experiment harness for the COVEX policy: **3 real Jetsons + 13 virtual Jetsons
on flash, on the raw lab LAN (D-L1 to D-L4)**, against the **unchanged** live2 coordinator.
~~4 real Jetson Orins + 12 emulated devices on flash, both over a shaped network.~~
**SUPERSEDED (D-L1, D-L3, D-L4)**; see the next section.

## Current decisions (2026-11-30, D-L1 to D-L7). These override anything below that conflicts.

| # | Decision | What it supersedes |
|---|---|---|
| D-L1 | **Three real Jetsons**, the three that are not the user's development Orin (hostnames fixed after the user confirms which one is the development Orin) | "4 real Orins" |
| D-L2 | **One query type per real Jetson**: one RECALL device, one ALERT device, one ASSISTANCE device. Each gets the trace slice, frames and `device_answers.jsonl` entries of one device of its type | "4 real Orins as dashcams" (the `cells/*.json` assignment) |
| D-L3 | **13 virtual Jetsons**: the other 13 devices of the n16 fleet run on flash through `emulated_fleet_client.py`, with the same Orin-profiled device responses | "12 emulated devices" |
| D-L4 | **Network: raw lab LAN for now.** No `tc`, no Mininet. Shaping comes later through CADET's Mininet-WiFi layer (NetWaggle), not `tc`; the paper cites CADET | the `tc` shaping plan and `mnwifi_profiles.tc_commands` for cells |
| D-L5 | **Arms:** COVEX = `covex-v6-fair-final-cand-tl` with `_qp`; comparator = `mooncake-v3` | `covex-v6-fair-final` in the old cell files |
| D-L6 | **Uplink:** the live device client is FIFO; question-first (`_qp` behaviour) is not implemented. Accepted and labelled for raw-LAN runs; per-transfer `queue_s` is logged and reported. Question-first in the client is required BEFORE any shaped run | n/a (new) |
| D-L7 | **Later stages** grow the virtual fleet (n20, n24, n32) on flash. Not now | n/a (new) |

Terms: "real Jetson" is a board running `device_agent.py`; "virtual Jetson" is a client on flash
running the same agent code against the same Orin-profiled answers.
Status of the files here: `cells/cell_c_5g.json`, `cell_d_wifi6.json` and `cell_e_unshaped.json`
describe the superseded 4 + 12 design and are not to be run; they are replaced in stage 1.
Nothing below was deleted; superseded items are marked **SUPERSEDED (D-L#)**.

### The FIFO uplink, as it affects the COVEX arm (D-L6)
The committed in-process cells of `cand-tl` with `_qp` serve a question ahead of the frame backlog
on each device's uplink. The live client and the virtual Jetsons are FIFO (the twin cell uses the
same agent code), so every live and twin cell is labelled **FIFO uplink**. On the raw LAN a frame
serialises in about 0.5 ms, so queueing is expected near zero, and the claim is checked from the
logged `queue_s` (p50, p99, max per device), not assumed.

### What the stages are
1. **Stage 1, smoke (plumbing only, 300 s, cand-tl `_qp`):** 3 real + 13 virtual, raw LAN. Not a measurement; never scored as a result.
2. **Stage 2, live versus emulated twins (cand-tl `_qp`, mooncake-v3):** per arm, a twin (16 virtual Jetsons through the front end) and a real cell (3 real + 13 virtual), both raw LAN, 1,200 s.
3. **Stage 3, later and not designed here:** shaped runs through CADET NetWaggle (needs question-first in the client first) and larger virtual fleets (n20, n24, n32). Each needs its own addendum with pass rules written before its data.
The pre-registration is `research/prereg_studyrealnet_2026-11-30.md` (amendment A1 on this branch).


## Why this lives at `experiments/realnet/`

Deliberately **outside** `experiments/orchestration/` and `experiments/lib/`. Those two trees
are the run-path identity used for same-code pairing, so adding a directory to either would
change that identity for every committed cell.

## Decision log

`DECISIONS.md` records where every network number came from, which are measurements and which
are assumptions, the architecture (also rendered in `architecture.svg`), the choices that were
reversed and why, and the eight items still open. Read it before citing any figure from this
harness.

## The invariant

`orchestration/live2/coordinator.py`, `bridge.py`, `fleet/links.py` and every `arms_*.py` are
**byte-identical to main**. D214 is a byte-identity proof and D225 reads switch state out of
code; changing the coordinator forfeits every committed cell.

Everything here sits on the **fleet side** of the 2-method Protocol
(`orchestration/live2/fleet/emulator.py:76-78`):

    on_event(event, t) -> Sequence[reply]
    tick(t)            -> Sequence[reply]

`bridge.py` already holds no clock of its own ("every call carries the emulator's `t` ... it
therefore cannot drift from the fleet") and already enforces D99 (1) one-decision-per-period on
the caller's clock, so a new loop owner that honours the Protocol inherits both.

## Components

| File | Host | Role |
|---|---|---|
| `cell_config.py` | anywhere | resolve one cell from a single JSON file; refuse bad cells |
| `cells/*.json` | — | the cell definitions (C, D, E and a loopback smoke cell) |
| `slice_trace.py` | anywhere, offline | split a frozen trace into per-device slices |
| `wire.py` | shared | NDJSON + length-prefixed raw blobs, one persistent connection |
| `events_check.py` | shared | build events through the REPO's own `events.py`; report drift |
| `device_agent.py` | the 3 real Jetsons (was: the 4 Orins, **SUPERSEDED D-L1**) and, as the same code, the virtual Jetsons | workload manager: replay a slice, fall back on deadline miss; FIFO uplink |
| `net_fleet_server.py` | H100 | network front end; owns the run clock, drives the Protocol |
| `emulated_fleet_client.py` | flash | the 13 virtual Jetsons (was: 12 emulated devices, **SUPERSEDED D-L3**) as real network clients |
| `mnwifi_profiles.py` | flash + Orins | shaping profiles, feasibility, and the `tc` / Mininet-WiFi commands. **Not used for raw-LAN runs (D-L4); the `tc` path is SUPERSEDED, shaping later goes through CADET NetWaggle** |

## Verification gates

Each is a check that CAN FAIL, per D92/D225 — not a demonstration.

| # | Gate | Where |
|---|---|---|
| 1 | slice reunion: records, multiset, digest, opportunity ids | `slice_trace.py --trace-dir` |
| 2 | schema identity + malformed events fail loudly | `tests/test_realnet.py` |
| 3 | per-device slice selftest | `device_agent.py --selftest` |
| 2b | every OUTBOUND device message is schema-valid | `tests/test_realnet.py` |
| 4 | tick lateness p99 < 50 ms | run-time, **judge on the H100, not a laptop** |
| 5 | no `opportunity_id` invented at run time (D96(1)) | integration test |
| 6 | a stub run is not a measurement | integration test |
| 7 | negative control: real devices swapped for emulated must match | **run time, 2 cells** |

Gate 7 is the one that distinguishes "real devices changed the result" from "our new code
changed the result". It needs two cells and is not a unit test.

Gate 2b exists because the first review found the gap: the original gates checked that the
SERVER could build a valid event and never that the DEVICE sent one. `_send_passthrough` was
forwarding the trace generator's own bookkeeping (`duration_s`, `join_offset_s`,
`joined_part_way`, `source_session` on `session_start`) onto the wire, surviving only because
the server rebuilt from named fields and discarded the rest. `bridge.py` calls `SC.parse()`
and is stricter than that.

## Known limitation: mode B is not implemented

No `monitor_offer` is ever sent, so the coordinator could never issue a `pull_request`. Both
the server CLI and the cell loader **refuse** `mode: "B"` rather than running an empty cell.
The frozen trace is `mode=A`.

## The uplink is a FIFO queue, not a blocking write

`links.py` defines the semantics: *"ONE UPLINK PER DEVICE, SHARED SERIALLY... a transfer
starts at `max(offer_time, uplink_free_at)` and the queueing delay it suffered is recorded,
never hidden inside the transfer time."*

So `device_agent.UplinkSender` runs a sender thread with an explicit FIFO. The replay loop
**offers** and never blocks; the sender drains and records `t_offer`, `t_start`, `t_done`,
`queue_s` and `occupancy_s` per transfer into `uplink_<device>.jsonl`.

A blocking `sendall` would break both halves: the replay would stall under shaping (at the
Irish 5G p10 profile, 0.90 Mbit/s, one 66,595 B frame serialises in **0.592 s** against a
0.5 s dashcam cadence), and the queueing delay would be folded into the next frame's send
time — losing the one quantity a real-fleet run measures better than arithmetic.

## Defining a cell

A cell is one JSON file, so a run is reproducible from an artifact rather than from shell
history:

    python3 cell_config.py cells/cell_c_5g.json

The loader resolves the measured floor, the shaping offset and feasibility for every device,
and **refuses** rather than defaulting: a `run_s` shorter than the trace, `mode: "B"`, an
unknown profile, a host with no measured floor, a missing key, or a target below a host's
floor are all hard errors.

### Both seams are pluggable

- **Dataset**: `trace_dir` plus `frames_root` (or `synthetic_frames` for byte-exact synthetic
  payloads). Verified on an unrelated 64-device trace with no code change.
- **Network**: `profile` per device, and `profiles_file` points at a JSON file of extra
  profiles, host floors and MTUs — so a new link model or a new host needs **no edit to
  `mnwifi_profiles.py`**. See `cells/profiles_example.json`.

## D356: the settings every live cell must declare

`cell_config.py` refuses a cell unless it declares `env` with `FM_SS_FORMAT=B`,
`FAIR_TABLE=v2`, `LIVE2_SS_TEXT_LOG=1` (per-action fix on: `LIVE2_BELIEF_MEMO` unset or `1`,
`LIVE2_DECISION_BUF` unset), seed 4, 16 devices, recipe `L3_epg_rq30`, tag
`_L3_epg_rq30_d356` and a `_d356` comparator. `--check-env` also checks the shell it runs in.
Only `transport_test` cells (stub coordinator, synthetic frames, no comparator) are exempt.

This validates declarations. The server and device agents do not yet load cell files, so no
code applies the environment or the link profile to a run.

## Shaping: emitted, applied only on confirmation

> **SUPERSEDED (D-L4) as the shaping plan.** No `tc` and no Mininet in stage 1 or 2: cells run on the
> raw lab LAN. Shaping returns later through CADET's NetWaggle (Mininet-WiFi) layer. Open before any
> shaped run: the Orin kernels lack `netem`, `tbf` and `mac80211_hwsim` (checked 2026-11-29), and CADET
> refuses to attach a qdisc to a remote node, so how NetWaggle reaches the real Jetsons (for example by
> shaping on the server or flash side, or CADET's in-process `delay` mode, which has no uplink queue) is
> to be settled in the stage 3 addendum, together with question-first in the client (D-L6). The text
> below is kept as history.

`mnwifi_profiles.py` produces the exact commands and applies nothing by default:

    python3 mnwifi_profiles.py --profile 5g-committed --emit-tc orin-1:eth0
    python3 mnwifi_profiles.py --profile wifi6-8clients --emit-mnwifi orin-4

`apply(..., confirm=True)` runs them. Shaping needs root and changes the NIC for every
process on that host, so the default is a dry run and the commands are meant to be run **by
that host, under the operator's own hand** — nothing here reaches out to another machine.

`tc` is given **half** the round-trip offset, since netem delays egress only and the reply
traverses the peer's own qdisc.

## Running the tests (no lab device is touched)

    cd experiments/realnet
    python3 tests/test_realnet.py \
      --trace-dir ../../results/orchestration/live2/frozen_test/traces/seed4_n16_1200s_A_r40-40-20_lh_req_ss2

Add `--skip-integration` for the unit gates alone.

## What is real and what is profiled

**Real:** the frame bytes on the wire, the send schedule, the transport, arrival timing, the
deadline comparison, and which branch the application takes.

**Profiled:** the device's own answer, read from `device_answers.jsonl` (StudyORIN1's dense
per-instant set). Per D177 the device accuracy gap is a positive constant within a type that
never changes a policy decision, so replaying it is the correct treatment of a profiled input.
D201: a missing `device_score` RAISES; it is never replaced with a neutral value.

## Measured network floors (2026-11-25)

Real 59,601 B round trips, 200 samples per host, to the H100. **All values are
MILLISECONDS** (a sub-millisecond floor on a 1 to 10 GbE LAN is expected, not anomalous):

| Host | p50 (ms) | p99 (ms) | stdev (ms) | link |
|---|---|---|---|---|
| flash (A6000) | 0.761 | 0.862 | 0.032 | 10 GbE, 1 hop |
| orin-4 | 0.546 | 1.248 | 0.332 | 10 GbE direct, **MTU 1466** |
| orin-3 | 0.967 | 1.260 | 0.134 | 1 GbE switch |
| orin-2 | 1.073 | 2.069 | 0.313 | 1 GbE switch |
| orin-1 | 1.366 | 2.354 | 0.369 | 1 GbE switch |

Shaping targets `(target - floor p50)`; feasibility tests `floor p99 < target`.

### The floor is far BELOW every profile, which is why shaping is required

Read as seconds these figures would exceed the links being emulated and nothing could be
shaped. They are milliseconds, so the margin is large and runs the other way:

| Profile | Target RTT | Worst floor p99 | Headroom | Emulable |
|---|---|---|---|---|
| 5G committed (D75) | 44.0 ms | 2.354 ms (orin-1) | **+41.6 ms** | all 5 hosts |
| Wi-Fi 6, 8 clients | 44.8 ms | 2.354 ms | **+42.4 ms** | all 5 hosts |
| Wi-Fi 6, quiet 2-client | 3.6 ms | 2.354 ms | +1.2 ms | all 5 hosts |
| Wi-Fi 6 best case, 1 ms one-way | 2.0 ms | 2.354 ms | **-0.4 ms** | orin-3, orin-4, flash only |

For the same 59,601 B frame the committed 5G link costs about 79 ms end to end
(35.1 ms serialisation + 44 ms RTT) against a measured floor of 0.55 to 1.37 ms: a 58x to
145x margin. `cell_config.py` refuses a target BELOW a host's floor, which at these targets
refuses nothing: `cells/cell_c_5g.json` resolves with all 16 devices feasible.

The only regime this testbed cannot represent is an idealised contention-free Wi-Fi link
around 1 ms one-way, and only on orin-1 and orin-2.

## Citations

- Emulation methodology: **CADET**, Sharma, Wang & Srivastava, ICRA 2026, doi 10.1109/ICRA57385.2026.11696961 (as given in the CADET repository README; DOI not independently checked); arXiv:2606.04072. **The paper cites CADET** (user decision 2026-11-29). In stages 1 and 2 no CADET layer is running (raw LAN)
- Mininet-WiFi: **Fontes et al.**, CNSM 2015 (CADET's reference [20])
- Wi-Fi 6 latency: **Liu & Choi**, Proc. ACM Meas. Anal. Comput. Syst. 7(1) Art. 25 (2023) —
  real commodity hardware; values are **one-way**, measured by sniffer, and are doubled here
  for a round trip

No public per-packet Wi-Fi 6 latency trace exists. These profiles are condition-level measured
means with an **assumed** jitter shape, recorded in each profile's `provenance`. The paper must
not describe this as replaying a measured Wi-Fi 6 distribution.

## Status

The StudyREAL-NET row is in `research/EXPERIMENTS.md` on main and the pre-registration is
`research/prereg_studyrealnet_2026-11-30.md` (on main; amendment A1 for D-L1 to D-L7 is on this
branch and is to be folded into main by flash). The row text still describes 4 real Orins, `tc` and
a main cell; it needs the same amendment. **No stage-1 cell has run.** Steps that produce no cell
(slicing, unit tests, loopback against `StubCoordinator`) need no go-ahead.

Hardware note: the Orins carry Realtek RTL8822CE radios, which are **802.11ac (Wi-Fi 5)** and
have no HE capability. The Wi-Fi 6 condition is therefore emulated on the wired path from
published 802.11ax measurements; it was never measured on our own radios. Jetson AGX Thor
(Aug 2025) does ship Wi-Fi 6E, which is what makes the condition representative of the
platform class.

## Latency sweep (n16, live Jetsons and emulated twins)

`research/d356_reports/live_latency_sweep.md` reports a **latency sweep at constant round-trip times with no throughput limit**: 20, 44.8 and 250 ms, applied as a
client-side software delay per message (default off, `--added-delay-up-ms`), COVEX `cand-tl _qp` versus `mooncake-v3`, each with a live cell (3 real Jetsons + 13
virtual) and an emulated twin (`run_live2_real.py --uniform-link-rtt-ms`, default off). **Per-frame transfer time on a real Wi-Fi uplink is not modelled.** The
live front end can stall for 1 to 6 s (reported per cell); the non-blocking fix is on branch `live-frontend-fix` and was not used by any sweep cell.
