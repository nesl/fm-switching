# Starting queue B on Monday 2026-11-30 (H100, GPU B). Everything below is a command the H100 runs; flash proved the logic, not the GPU.

Files (all from `queueB_full.patch`, applied to origin/main d71771cc; tree hashes in `tree_hashes.txt`):
`study_frozen_grid_driver_v49q.sh` (parametrised driver; v49 stays untouched), `run_queue.sh`, `check_pinning.sh`, `queues.conf`,
`h100_overnight_watchdog_b.sh`, `queue_scope.py` (lib), changes in `study_e10b_mixed.py`, `study_f3_latency.py`, `study_f_common.py`,
`study_live2_pilot.py`, and `experiments/analysis/fixcheck/queueB_matching_cell.sh`. `OPTIONAL_A_watchdog_migration.diff` is queue A's watchdog (not required for B).

## 0. Before 08:00 (queue A migration; one run boundary, A is never touched mid-cell)
A's check runs the NEW `study_e10b_mixed.py` as soon as A pulls it. With `FM_QUEUE` unset that is today's check, which would flag B's processes the moment B runs.
So A must run with `FM_QUEUE=A` and register its tree: at a run boundary of A: `touch $OUT/STOP` (wait for the driver to exit at the boundary), `git pull`, then
`tmux new-session -d -s frozengrid 'bash experiments/orchestration/run_queue.sh A'` (same UUID, 8031, log, HOLD, default STOP: proved identical argv in `off_identity.out`).
Apply `OPTIONAL_A_watchdog_migration.diff` so the A watchdog restarts A through the launcher. If A is NOT migrated, do not start B.

## 1. Read the hardware, fill three values
```
nvidia-smi -L                                   # pick GPU B; copy its FULL UUID
nvidia-smi --query-compute-apps=pid,gpu_uuid --format=csv   # GPU B must list nothing
nvidia-smi --query-gpu=index,uuid,memory.used --format=csv
lscpu -e=CPU,NODE,SOCKET,CORE                   # which cpus are on GPU B's NUMA node; HOST_H100.md says node 0 = 0-31,64-95
df -h ~/data
```
Edit `experiments/orchestration/queues.conf`: `B_GPU_UUID=` (the only mandatory one), and `A_CPUS` / `B_CPUS` if lscpu disagrees with the proposals (A 0-15,64-79; B 16-31,80-95).
Launcher and watchdog refuse to start while `B_GPU_UUID` still says FILL.

## 2. Clone, same tree as A
```
git clone <origin> ~/Desktop/fm-switching-b && cd ~/Desktop/fm-switching-b && cp ~/Desktop/fm-switching/hf-token.txt .
git rev-parse HEAD:experiments HEAD:experiments/orchestration       # must equal A's clone: run the same two commands there and diff
git -C ~/Desktop/fm-switching rev-parse HEAD:experiments            # = EXPECT_TREE_EXPERIMENTS below
# gitignored control files the driver reads from $OUT: copy A's, they are not in a fresh clone
cp ~/Desktop/fm-switching/results/orchestration/live2/frozen_test/runs/V6_GATE_OK results/orchestration/live2/frozen_test/runs/   # sha lines: valid only because the list files are byte-identical (same origin tree)
mkdir -p ~/data/live2/queues/B ~/data/live2/claims ~/data/live2/watchdog_b
```
Queue B's own list file: `~/data/live2/queues/B/CELLS`, one `arm n seed tag` per line (lines B may run). Plan: tests 12 / 24, held-out tail 34, then seeds 2 and 3.
Shared claims (`~/data/live2/claims/<cell>`, atomic mkdir) are the safety net; A (FM_QUEUE=A) uses them too. I recommend both: own lists decide the order, claims catch an edit mistake.

## 3. Pre-checks that need the GPU
```
experiments/orchestration/check_pinning.sh                       # core sets disjoint; trees (once running) pinned
QUEUES_CONF=... DRY=1 experiments/orchestration/run_queue.sh B   # prints the line it would run
DRY=1 bash experiments/orchestration/h100_overnight_watchdog_b.sh; tail ~/data/live2/watchdog_b/watchdog.log
```
## 4. The matching cell (BEFORE queue B's driver; it uses GPU B and port 8032 for ~30 min; A keeps running)
```
EXPECT_TREE_EXPERIMENTS=<A's HEAD:experiments> CELL=cand bash experiments/analysis/fixcheck/queueB_matching_cell.sh   # cand-tl n16 s4 _L3_epg_rq30_qp, REF = the committed GPU-A cell
EXPECT_TREE_EXPERIMENTS=... CELL=base bash experiments/analysis/fixcheck/queueB_matching_cell.sh                      # b7-edf-feasibility n16 s4 (cheap)
```
No seed-1 cell exists (committed seeds: 0 and 4-7). Default s4 (the only seed with a calibration pair); `SEED=5` for a held-out REF with the same s4 pair as floor.
The script verdict is `fixcheck_compare.py policy REF NEW --calib A B`; the pair is a GPU-A same-code pair, so a FAIL can be hardware and a PASS is the claim. Never score these cells.

## 5. Start B
```
tmux new-session -d -s frozengrid_b 'bash experiments/orchestration/run_queue.sh B'
crontab -e   # */10 * * * * bash /home/pragya/Desktop/fm-switching-b/experiments/orchestration/h100_overnight_watchdog_b.sh   (and @reboot)
```
Stop B: `touch ~/data/live2/queues/B/STOP`. B's operator hold: `~/data/live2/watchdog_b/HOLD`. A's HOLD and STOP paths are never written by B.

## 6. What to look at in the first B cell
`ss -ltn | grep 803`, `ps -o args= -C vllm` shows `--port 8032` and B's harness `--server http://127.0.0.1:8032`; `cat ~/data/live2/queues/{A,B}.pids`; `ls ~/data/live2/claims`;
`grep "GPU KV cache size" <B server log>` equals A's 62,944 tokens; `startup_s` (B compiles into its own cache: the first B start is slower); `frozen_grid_b.log` `PUSH VERIFIED`.

## 7. Checks that CANNOT be done on flash and must be re-run on the H100 (flash had fake python, fake nvidia-smi, no vLLM, no jq)
1. `nvidia-smi -L` UUID of GPU B, zero processes on it, `lscpu -e` node map (core sets are PROPOSALS), `df -h ~/data`.
2. The vLLM server really binds `--port 8032` under `F_PORT` (study_x_vllm builds `--port str(PORT)` from the module global that study_f_common sets) and the harness `--server` URL agrees; `ss -ltn`.
3. `F.foreign()` / `require_idle` / `gpu_pids` use real `nvidia-smi --query-compute-apps` output on GPU B (flash tested with shims); `Server.stop` waits only on B's GPU.
4. The pre-start check with BOTH queues live: A's and B's starts both pass; a deliberate stray (`python -c "import time;time.sleep(900)"`) is flagged by both; `queues/A.pids` and `B.pids` hold live roots; the `exempt_other_queue` list in each queue's `pilot_monitor.jsonl` is non-empty during a start.
5. `check_pinning.sh` against the real trees (vLLM engine core and ffmpeg children inherit the taskset), no cell slower than A's historic startup / lateness.
6. Per-queue `VLLM_CACHE_ROOT` / TRITON / INDUCTOR dirs: first B start compiles (slower, record `startup_s`), later starts reuse; the engine's `GPU KV cache size` equals A's 62,944 tokens.
7. Concurrent git: both queues push to origin main: `PUSH VERIFIED (content)` in both logs; no mid-rebase clone (`git status` in both after the first overlapping commits); `pilot_b` and `frozen_grid_b.log` paths on origin.
8. Cell claims under real concurrency (two drivers, one list overlap): `ls ~/data/live2/claims`, a `CLAIMED by queue` log line, no cell run twice.
9. Watchdog B on the real tmux / cron: `DRY=1` first, then one live pass; B's orphan check names only GPU B's pids.
10. The matching cell (section 4) and its `fixcheck_compare.py` verdict, plus the first A cell after the migration: harness argv identical to v49's (`ps`, `header.json`), `start` log line unchanged.
11. A with pinning: A's earlier 80+ cells ran UNPINNED; pinning A is a change of CPU environment for A (flagged to the user, not decided here).

## 8. What remains after this delivery (estimate)
Flash: nothing blocking; user commits the patch (scoped list = the 11 paths in `queueB_full.patch`). H100, Monday: 15 min fill + clone + dry runs, A migration at a boundary (0 min of A GPU time lost beyond one boundary), matching cells about 1 h of GPU B (two cells), checks 1-11 about 1 to 1.5 h of operator time overlapping the matching cells, first B cell about 35 min to confirm items 2, 4, 6, 7. So queue B can start its list about 3 to 4 h after 08:00 if the matching cell is run first (it is the plan's order), about 1 h after if the matching cell is deferred.
