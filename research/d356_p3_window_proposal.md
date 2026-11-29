# P3 "decisions interact": window proposal (for user review; NOT finalised)

Source: seed-4 n16 cells, format B, fix ON. Cloud-first baseline = `mooncake-v2-dedup` (reused);
COVEX = `covex-v6-fair-final-cand-tl` actionfix (reused reference). Script: `experiments/analysis/figdata/p3_queue_trace.py`
(output `reports/figdata/d356/p3_queue_trace.json`).

## Proposed window: 120 to 240 s (run clock)

Onset is at 120 s in the baseline: 88% of its dashcam alerts in 120 to 180 s are late, and every alert from 180 s on is late.

Per-window numbers (request log; queue depth = requests submitted and not done at the bin midpoint):

| t (s) | cloud-first inflight | COVEX inflight | cloud-first dash TTFT med / p90 (s) | COVEX dash TTFT med / p90 (s) | cloud-first cached frac | COVEX cached frac |
|---|---|---|---|---|---|---|
| 60  | 7   | 8   | 0.55 / 3.47 | 0.39 / 0.58 | 0.89 | 0.89 |
| 120 | 10  | 3   | 1.17 / 1.67 | 0.37 / 0.57 | 0.88 | 0.86 |
| 150 | 44  | 8   | 2.55 / 3.68 | 0.52 / 0.68 | 0.90 | 0.89 |
| 180 | 99  | 7   | 17.76 / 20.01 | 0.47 / 0.88 | 0.83 | 0.87 |
| 210 | 242 | 8   | 40.78 / 46.33 | 0.41 / 0.58 | 0.60 | 0.89 |

Late fraction over 60 to 240 s (outcomes, `within_L` false):

| arm | dashcam | single-shot | robot |
|---|---|---|---|
| cloud-first (v2-dedup) | 1373/1796 = 0.76 | 35/54 = 0.65 | 19/25 = 0.76 |
| COVEX (actionfix) | 298/1796 = 0.17 | 0/54 = 0.00 | 0/25 = 0.00 |

Request counts per bin are similar in both arms (about 100 dashcam requests per 10 s), so the difference is service, not arrivals.

## What the trace supports and what it does not

- Supported: in the cloud-first arm the queue grows and the cached-token fraction falls (0.83 to 0.60) as the queue grows.
  Dashcam and recall time-to-first-token rise with it. COVEX holds a queue of 3 to 8 requests.
- Not supported yet: "other devices' requests queue ahead". The log has no per-request queue position, so the time
  from submit to first token (queueing plus prefill) cannot be split. The per-device attribution of the queued requests needs
  the metrics snapshots, which the COVEX cell does not have (`metrics_snapshots.log` is absent there).

## Eviction half (COVEX log): one candidate, ambiguous, not used

COVEX `decision.jsonl.gz` has no explicit eviction event. The only GPU demotion matching "one session demoted while another
warmed" is at t = 1057.8 s: `release_infeasible` for `robo006|s002` while `robo001|s002` grew. But `robo001|s002` is a new session
starting at that moment (its previous session ended), so this is a session start, not an eviction of a warm session.
robo006's next recall was partly cached (0.67 at 1102 s) and on time (within_L true). No late or cold recall was caused by it.
So no clean eviction-caused late recall exists in this cell. A clean example needs a second search over other cells
or a log field that records evictions explicitly.

## Decision needed from the user

1. Accept the 120 to 240 s window and this trace as the P3 proposal, or pick another window.
2. For the eviction half: accept that no clean instance exists in this cell and drop the eviction panel, or search other seed-4
   cells for one (I would need to know whether an explicit eviction field may be added to the scorer).
