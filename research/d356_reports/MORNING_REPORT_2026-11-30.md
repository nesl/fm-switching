# Morning report, Monday 2026-11-30 (host clock 07:00)

## 1. Are both queues proceeding correctly? Yes, with one incident (fixed) and one planned offset
| | Queue A (GPU 2, seed 4) | Queue B (GPU 3, seed 5) |
|---|---|---|
| Cells complete | 65 (seed 4 total 79: 72 planned + 3 simplestream + 4 leave-one-out); 14 left (deadline sweep B7) | 43 of about 84 seed-5 cells; about 41 left |
| Running now | `confidence-cascade` L1.5 (due about 07:10) | `simplestream` n24 (due about 07:00) |
| Safety net | driver, cron watchdog, supervisor, live watcher | the same (supervisor B added 18:04 Sunday) |
| Validity | all cells valid by the rule (err None, run_valid, digests_equal) | same |
Alerts overnight: server-queue lag waves only (3 to 49 s), none with a crash signature; no kills; no bad cells; free disk 127 GB (our cells add about 0.13 GB each).
Projection (one cell about 21.5 min per queue): seed 4 finishes about Mon 12:00; seed 5 and the seed-4 tail handoff then finish both queues about Mon 16:45; seed 7 (62 gated cells + 3 simplestream + 4 leave-one-out + 4 outage) follows, gated blocks about Tue 05:00, outage about Tue 06:30; seed-7 ablation (B2) is held.

Incidents overnight (all fixed, no data lost): (1) Sunday 15:12: queue B's driver pushed one cell commit to main by its own sync (rule slip; B now pushes only to `overnight-results-b`; the commit is harmless). (2) 06:00: queue A's first deadline-sweep cell failed its GPU-exclusivity preflight because queue B's vLLM server start overlapped (a cpuinfo helper counted as 'ours outside the job'); A's cron watchdog was blind for 5 minutes because tmux matches session names by prefix (`frozengrid` vs `frozengrid_b`). Fixed: sessions renamed so no name is a prefix of another; exact-match kills; queue B shifted by about 10 minutes (B's boundaries are about 10.8 minutes from A's) with the supervisor's retry as backstop. (3) A false overdue alert on the half-memory cells (threshold 1,290 s vs normal 1,300 s); not changed.

## 2. Results so far (seed 4 complete through B6; seed 5 through the fleet sweep; all single seeds, no confidence intervals)
COVEX = covex-v6-fair-final-cand-tl with the question-priority uplink; gain = pooled correct (robot + SS) over the device-only floor.
| block | condition | COVEX gain | best baseline | ratio |
|---|---|---|---|---|
| B1 teaser | seed 4 n16 | +54 | mooncake-v3 +25 | 2.16 |
| B1 teaser | seed 5 n16 | +33 | simplestream +23 | 1.43 |
| B3 fleet sweep (seed 4) | n20 / n24 / n32 | +67 / +66 / +91 | +25 / +12 / +7 | 2.68 / 5.50 / 13.0 |
| B4 half memory (seed 4) | n16 | +36 | mooncake-v3 +22 | 1.64 |
| B5 outage (seed 4) | n20 c3-11-2, t0 622 | +54 | mooncake-v3 +32 | 1.69 (baselines lead dashcam: 0.815 and 0.788 vs 0.688) |
| B6 composition (seed 4) | mixed c3-11-2 | +66 | mooncake-v3 +40 | 1.65 |
| B6 composition (seed 4) | robots only | +34 | confidence-cascade +50 | 0.68 (COVEX third) |
| B6 composition (seed 4) | assistive only | +109 | tie with mooncake-v3 and llf | 1.00 |
| B6 composition (seed 4) | dashcam only | 0.346 on time | 0.003 to 0.005 | n/a |
- The gap to the baselines widens with fleet size, because the baselines collapse (first-token queues of seconds to minutes) while COVEX does not at n32.
- simplestream (the fourth baseline, B3 only) is at the device floor at n20, n24, n32 on seed 4 (-2) with 260 to 1,984 client ReadTimeouts: it collapses between n16 and n20 on both seeds.
- COVEX does NOT lead everywhere: robots-only (confidence-cascade and mooncake-v3 score higher, sending 116 to 199 requests vs COVEX's 1,444) and dashcam under the outage (mooncake-v3 and llf higher). Caveats: one seed each.
- Ablation (noplan, rung 3, p0b, cand-tl; seeds 4 and 5): the rungs are not separable from noise at n16 1x or half memory; cand-tl leads dashcam at n20 `_c3-11-2` on both seeds (0.608 vs 0.51 to 0.53; 0.709 vs 0.63), confounded with the question-priority flag.
- Leave-one-out at n32 (seeds 4 and 5, 5 cells each, A/A repeat as noise band): the sign of every removal's effect differs between the two seeds (admission off: +9 at seed 4, -27 at seed 5; planner and tl off: +18, -8; question-first uplink off: +3, -5); the pre-registered hypotheses are neither confirmed nor refuted on two seeds; seed 7 (queued last) is the third. The live touch, resync and touch-guard counters were non-zero for the first time (not exercisable in dry runs).
- Mechanisms read from counters: mooncake-v3 rejected 97.7% of monitor-window predictions on the dashcam-only fleet (predicted wait 6 s); lmcache-v3 and kvflow-prefetch-livefix-v3 filter session actions to ended sessions (1,324 post-end actions removed vs lmcache-v2-dedup) and are request-identical to always-cloud, so they collapse like it.
- Scheduler overhead (A3): COVEX's decide() takes 3 to 5 ms median (p99 under 8 ms) with zero epoch overruns; child CPU is 343 to 489 s of 1,200 s (29 to 41%); decide() is only 10 to 13% of it (the rest is ingest, client, logging, ticks: unsplit).
- Cross-GPU equivalence cell (queue B on GPU 3) passed (cost-benefit-decided 82, SS on-time 0.941, dashcam 0.756; contention none).

## 3. What needs your ruling
1. A2 offline ceiling: the definition is ambiguous in the scorer (robot cloud correctness is not a recorded per-question value; cloud-only vs cloud-or-device). Options: A with the robot union over a fixed cell set (my recommendation), A with the FAIR robot figure, or B. No captured fraction will be quoted until you rule.
2. Seed-7 outage block (t0 741.0, deterministic under the rule, three flags listed in the loop log): gated after the deadline sweep about Tuesday 01:00 unless you object. Seed-7 ablation (B2): held for your arm list (does the leave-one-out replace it?).
3. Live study (branch live-experiment-d356, real-coordinator mode built and dry-proven; pre-registration draft for `research/EXPERIMENTS.md`; gate-7 bands borrowed from pre-fix repeats; Orin hardware checklist): nothing runs without your word.
4. StreamScout (prompted stop rule, uni25 variant): adopt as a baseline row or relabel; its marker fires on 52 to 53% of robot recalls live (9.7% in the R1-format pilot).
5. GPU 3 is ours until about 12-06 (your ruling); queue B stops being usable after that unless you extend it.

## 4. Not verified / known gaps
- Cell figures in the queue updates are the H100's relays; the block reports are scored by me with figdata.cell_core (validated against F01). No block has confidence intervals yet; the three-seed t-interval (df 2) comes when seed 7 lands.
- The seed-5 fleet-sweep report is waiting for three simplestream cells (about 07:25); seed-4 deadline sweep (B7) is 2 of 16.
- Ended-session counts for kvflow-v3 come from the H100's id-stamp method, not the harness session_end events; lmcache-v3's were recomputed correctly.
- `pool_stats` (v3_ended_filtered) is not exported to the result files; the leave-one-out removed-component counters are exported.
- Seeds 4, 5 and 7 are the contended seeds of this program; the 36 held-out seed-1 cells (fix off, lighter workload) stay on origin as an appendix point.
