# D351 second GPU: plan, REVISED against origin/main (v49 driver, current watchdog, current pilot/f3/x_vllm/f_common)

Revision 2026-11-28. All files read via `git show origin/main:<path>` (copies in scratchpad/gpub/o/). The sections below the line
"ORIGINAL v35-BASED TEXT" are the first draft; where a fact changed it is superseded by this block.

## What CHANGED versus the v35-based draft
| item | v35-based draft | v49 / current (file:line on origin/main) | status |
|---|---|---|---|
| H2 pkill / pgrep on command lines | pkill -f "run_live2_real ... --seed" and pgrep -n vllm serve would hit both queues | GONE from the driver. Harness is launched `( echo $BASHPID > $d.hpid; exec $PY ...)` (driver ~519-523); watchers use that pid, `wd_server` walks DESCENDANTS via `pgrep -P` (driver ~112), `wd_int` signals by pid and re-checks it is the harness (driver ~129). One residual: wd_server fallback (driver ~120, `ps -u $(id -u) ... index($0,"fm-switching-vllm/bin/vllm serve")`, age-bounded by the harness) scans ALL our vllm serves, so if the descendant walk fails it could name the other queue's server; low risk, only used for engine-flag cells. | RESOLVED in driver; watchdog still has pattern issue (below) |
| H3 gpu3_pids hard-coded GPU 3 UUID | x_vllm.py:206 `GPU-b3c6...` makes Server.stop wait 120 s / session_check fail | study_f_common.py:61 `X.gpu3_pids = gpu_pids` rebinds it to the F_GPU_UUID-filtered list (f_common:41-58, ANY user on OUR uuid). Server.stop (x_vllm:198-199) and session_check (x_vllm:212-216) therefore look only at our own GPU. Nothing to change for two queues, PROVIDED F_GPU_UUID is exported (f_common:31 silently defaults to the OLD GPU 1 uuid `GPU-235c6d2d...`: an unset variable makes queue B guard the wrong GPU). | RESOLVED; new risk: unset F_GPU_UUID default |
| H1 start check | same | UNCHANGED. study_live2_pilot.py:75-78: `snap = E.snapshot("pre_start")`; `if snap["ours_outside_job"] or snap["foreign_on_gpu"]: raise SystemExit(...)`; then `F.require_idle()` (GPU-scoped, any process on OUR uuid). snapshot = study_e10b_mixed.py:123-148: ours = same-user procs not in tree(os.getpid()), not defunct, args contain python/vllm/ffmpeg/torch or pcpu>20, not startswith SAFE_CMDS (:84-86). foreign_on_gpu = F.foreign() = other-user procs on F_GPU_UUID only. Midcell monitor() (e10b:153-161) is NOT used by the live2 path (no monitor/snapshot call in run_live2_real.py): the cross-queue refusal happens only at each cell's pre_start. | CONFIRMED |
| H1 consequence | STOP + HOLD cascade | CONFIRMED: driver ~763-765: if the cell result is not valid, finished < 120 s, and no cell.json, and not one of the D244 skip reasons: logs INFRASTRUCTURE FAILURE, `touch $OUT/STOP; echo ... > $HOME/data/live2/watchdog/HOLD`, commit_cell, `exit 1`. A refusal does not reach cell.json (the harness exits at SystemExit before the cell body), so one cross-queue refusal stops that driver, sets the SHARED HOLD (watchdog dir) so BOTH watchdogs refuse to restart (watchdog:`[ -f $ST/HOLD ]`), and the other driver is stopped only if it too refuses at its next cell start (which it will, since the first queue's tree is alive until exit). Timing: the overlap is guaranteed because B's tree exists during every A cell start. | CONFIRMED |
| git commit step | one checkout | commit_cell (driver ~551-581): `git add $OUT $LOG 2>/dev/null`; over-5-MB unstage; `git commit -q ... 2>/dev/null`; `git pull --rebase -q origin main 2>/dev/null; git push -q origin HEAD:main 2>/dev/null` x3 with `git add results/orchestration/live2/pilot/pilot_monitor.jsonl; git commit -q -m logs`; v41 guard: sync only if branch is main (:561-570); v35/v36 push verification by CONTENT blob compare, logs PUSH NOT ON ORIGIN. Failures are swallowed by 2>/dev/null; a failed rebase leaves the clone mid-rebase silently. NEW HAZARD H10: `pilot_monitor.jsonl` (study_live2_pilot.py:31 OUT, :74 `E.MON = OUT/"pilot_monitor.jsonl"`) is a shared append-only file written by every cell and committed by both queues: rebase conflict on it is near-certain between two clones. | CHANGED/NEW |
| H9 cell claim (new) | not noticed | `ordered_cells` (driver ~582-720) is a single global ordered list; the loop (~726-747) takes the first cell with no valid `$OUT/<name>/cell.json` (and no `_rerun/cell.json`), `mkdir -p $d` (:364, does not clear). Two queues walk the same list: both pick the same next cell while the first is still running (cell.json appears only at its end, and B sees it only after a pull). Needs a claim: atomic `mkdir ~/data/live2/claims/<name>` or a per-queue cell list. Control files ($OUT/STOP, V6_GATE_OK (gitignored), CALIB_CELLS, DEFER_SIZES, DEVWAIT_READY, *_CELLS) live under $OUT in the checkout: a second CLONE does not have the untracked ones. | NEW |
| port | 8031 in driver/f_common/pilot | driver :78 metrics curl, :521 `--server http://127.0.0.1:8031`; study_f_common.py:29-30 `X.PORT = 8031; X.BASE`; x_vllm:144 `--port str(PORT)` (module global, so the server binds f_common's constant, NOT the `--server` URL); study_live2_pilot.py:272 `Live2Backend("http://127.0.0.1:8031")` (old run_cell path; the live2 harness gets `--server`). The harness `--server` URL and the bound port must agree: today they agree by two separate literals. | CONFIRMED, needs env override |
| gate-wait UUID line | line ~127 | driver :362 `grep -c 4f1d7e47` hard-coded; d346_combined_check.sh also hard-codes UUID and 8031 (preflight `ss ... :8031`, argv `--server`, sampler arg 8031) and REFUSES to run when a frozen-grid driver is running (`ps ... study_frozen_grid_driver` die) | CONFIRMED |
| metrics loop GPU | gpu2= label | driver :84 uses $CLEAN_GPU_UUID (fine once exported) | OK |
| per-cell server | yes | CONFIRMED: `--start-server` on every cell (driver :521); `startup_s` is in `sinfo` (study_live2_pilot.py:200) and pilot_servers_meta.json; d346 says "3 to 6 min server start / drain each" and "about 27 min per cell": so the 22 min figure should be read as ~27 min + 3 to 6 min overhead unless the user's 22 is wall; schedule re-run below for 30 min. | CHANGED number |
| watchdog | DPAT etc. | CONFIRMED same as v35 (line 24 `DRIVER=...v49.sh`, GPU=4f1d7e47, `ST=$HOME/data/live2/watchdog`, flock lock `$ST/lock`, HOLD `$ST/HOLD`, STOP `$OUT/STOP` age rule 1800 s, DPAT `study_frozen_grid_driver_v[0-9]+\.sh`, tmux session `frozengrid`, HP pattern not GPU/port specific, orphan check by GPU uuid prefix GREP, kills our pids on that GPU after two passes). Item 3 (Claude resume): now disabled by flag `$ST/claude_resume_off` (D229); otherwise relaunches `claude -c` in tmux `claudeh100`. B's watchdog copy must drop item 3 (or point at a different flag file). DPAT regex would match a B driver named `study_frozen_grid_driver_b_v49.sh`? `study_frozen_grid_driver_v[0-9]+\.sh` does NOT match `..._driver_b_v49.sh`, so A's watchdog ignores B (good) and B's DPAT must be `study_frozen_grid_driver_b_v[0-9]+\.sh`. | CONFIRMED + item 3 changed |
| d346_combined_check.sh preflight | not read | read: step 0 stop conditions: HEAD trees `experiments/orchestration` = f4ddef15..., live2 = 365f97b6..., baselines 41d430d7..., diag 421e43e5...; working tree clean under experiments/orchestration; no frozen-grid driver process; GPU 2 memory < 2000 MiB; port 8031 free; py-spy present; REF_A/CALIB_A/CALIB_B exist; new run dirs must not exist. Cell A = covex-v6-fair-final-cand-tl n16 s4 `_L3_epg_rq30_qp` (REF = committed `.../covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp`, CALIB pair = covex-v6-fair-final n16 s4 `_L3_epg_rq30` and `_rep2`); comparison `fixcheck_compare.py policy REF NEW --calib A B` (BAND acc 0.015, ontime 0.008, ap0 0.0027, ap1 0.0007, ap_mid 0.0014, nreq_rel 0.0013, SLACK 1.10, CNT_REL 0.05). The d346 cell is the d346 policy check ITSELF on GPU 2 after the bundle: the matching cell for the new GPU can reuse its argv (`COMMON`, `--ss-question-set ss2 ...`) with a new RAW and the same REF. Matching REF = that committed cell, s4, not s1 as in the brief: say which; I recommend cand-tl n16 s4 (its REF and calib pair exist). Baseline cell: mooncake n20 s4 `_L3_epg_rq30` (cell B of d346, "crashed" rerun check). | NEW facts |

## FINAL list of code changes the second queue needs (file:line on origin/main; W = weakens a contamination guard, show the diff first)
1. study_e10b_mixed.py:140-144 (snapshot, ours_outside_job): exclude the OTHER queue's registered tree only (pidfile + FM_QUEUE in /proc/pid/environ, pid ancestry to the other queue's driver pid); strays still count. W (guard change; user must see the diff). Same logic in the identical copies study_f3_latency.py:~111-117 and study_eng1_steptime (if it carries its own copy; the live2 path uses e10b).
2. study_f_common.py:29-30: `X.PORT = int(os.environ.get("F_PORT", 8031))`; and the driver :78 and :521 `127.0.0.1:${F_PORT:-8031}`. Not W; implementation. Also study_f_common.py:31: remove the silent GPU-1 default or make it a hard error when unset (not W; tightens).
3. study_live2_pilot.py:31-32, :71-74: per-queue OUT and WORK (pilot_monitor.jsonl, pilot_servers_meta.json, statlog_*, traces) via env (FM_QUEUE); driver :567 `git add results/.../pilot/pilot_monitor.jsonl` accordingly (H10). Not W.
4. study_frozen_grid_driver_v49.sh:60-62 (GPU uuid), :65-67 (RAW, OUT/LOG), :78, :84, :362 (grep -c UUID), :521 (--server): parametrise by queue; copy to `study_frozen_grid_driver_b_v49.sh`. Not W.
5. study_frozen_grid_driver_v49.sh ~726-747 (loop): cell claim by atomic `mkdir` under ~/data/live2/claims (skip claimed cells; release on exit), or per-queue list file. Not W, but required (H9); also makes B's "tests first" ordering expressible.
6. study_frozen_grid_driver_v49.sh:763-765 (INFRASTRUCTURE FAILURE): HOLD path per queue (`$HOME/data/live2/watchdog_b/HOLD` for B) so one queue's failure does not hold the other. Not W (narrower scope of an operator hold).
7. h100_overnight_watchdog.sh:20-27 (ST, DRIVER, GPU, DPAT, SESS, HP), item 3: second copy, own ST/lock/HOLD/STOP, GPU=<new prefix>, DPAT `..._driver_b_v[0-9]+`, HP per queue (include `--server http://127.0.0.1:8032`), drop item 3. Not W (but HP: today A's orphan check is masked while B runs).
8. VLLM_CACHE_ROOT / torch compile cache per queue in the driver env (before `$PY` at :519). Not W.
9. taskset wrappers: `taskset -c <set> bash driver` in the tmux/cron launch (watchdog act line `tmux new-session ... 'bash $DRIVER'` becomes `taskset -c ... bash`). Not W.
10. A guard that DOES NOT change but needs a decision: study_live2_pilot.py:78 `F.require_idle()` (GPU-scoped; fine).

## Schedule with ~30 min per cell (22 min cell + 3 to 6 min server start/drain + commit; d346 says 27 + 3-6 for its cells; measure startup_s)
At 30 min/cell: A alone Sat 15:00 to Mon 08:00 = 41 h = 82 cells, 173 remain (86.5 h). Work after Monday: matching 2 (1 h), tests 12 (6 h) or 24 (12 h), seed 2 44 (22 h), seed 3 44 (22 h), held-out 173 (86.5 h): total 137.5 h (143.5 with 24). One GPU: Mon 08:00 + 137.5 h = Sun 12-06 ~ 01:30 (Sun 07:30 with 24). Two GPUs balanced (68.75 h each, finish Thu 12-03 ~ 04:45; 71.75 h = Thu ~ 07:45 with 24):
B: matching (1 h, to Mon 09:00), tests 12 (6 h, to Mon 15:00), held-out tail 34 cells (17 h, to Tue 08:00), seed 2 44 cells (22 h, to Wed 06:00), seed 3 44 cells (22 h, to Thu 04:00); A: held-out head 139 cells (69.5 h, to Thu 05:30). Both finish about Thu 12-03 05:00 (24 test cells: about 08:00). Recompute from the measured cell time. Numbers in the original 22-min table below stand for the 22-min assumption. Both tables are model outputs, not measurements.

---- ORIGINAL v35-BASED TEXT FOLLOWS (superseded where marked above) ----

# D351 second GPU: plan (nothing built, nothing run)

Written 2026-11-28 on flash. SOURCES AND GAPS: study_frozen_grid_driver_v49.sh, d346_combined_check.sh and
fixcheck_compare.py are NOT on flash. I read the archived v35 driver
(~/fm_archive/2026-11-24/rung4p1_contaminated_e2/experiments/orchestration/study_frozen_grid_driver_v35.sh), the archived
h100_overnight_watchdog.sh, and the repo's study_live2_pilot.py, study_e10b_mixed.py (snapshot), study_f_common.py (sember),
study_x_vllm.py. Every v35 line cited below must be re-checked against v49 on the H100 (command list at the end).

## 1. Host facts (HOST_H100.md, recorded 2026-10-14; re-verify)
- 4 x H100 NVL 95,830 MiB, driver 570.86.15. NVLink pairs 0-1 and 2-3 (NV12); pairs over PCIe NODE. All 4 GPUs on NUMA node 0.
- CPU: HOST_H100.md says AMD EPYC 9354, "2 sockets x 32 cores, SMT, 128 threads", but node 0 = CPUs 0-31,64-95
  (64 threads). Those two statements do not agree on the node size: lscpu decides. RAM 1.5 TB. numactl NOT installed (use taskset).
- Ours: GPU 2 = UUID GPU-4f1d7e47-e769-a289-4860-e71c0d97267c (v35 CUDA_VISIBLE_DEVICES / F_GPU_UUID / CLEAN_GPU_UUID).
  HOST_H100.md Rule 1 names GPU 3 (UUID GPU-b3c6399e-00c9-2ba7-8bd4-88570c884250) as the default; GPU 1 UUID GPU-235c6d2d-...
  appears in study_f_common.py as an old default. GPUs 0,1 (and 3 per the 11-17 notes) are other users' (liying on GPU 1).
  WHICH GPU IS THE NEW ONE IS NOT STATED ANYWHERE; likely GPU 3, the NVLink partner of GPU 2 (same PCIe/NUMA locality).
  Do not assume: user names the index, we read its UUID from nvidia-smi -L and require it to hold zero processes.
- Disk: flash's df (52 G free, 99 %) is irrelevant. The H100 must report df -h ~/data.

## 2. Second driver instance: everything that must differ (v35 line numbers, relative to the driver body)
| item | queue A (GPU 2, now) | queue B (new) |
|---|---|---|
| CUDA_VISIBLE_DEVICES, F_GPU_UUID, CLEAN_GPU_UUID | 4f1d7e47-... | new UUID (all three exported; F_GPU_UUID feeds study_f_common.foreign()/require_idle/sm_clock) |
| vLLM port | 8031: hard-coded in the driver (--server http://127.0.0.1:8031, metrics_loop curl), study_f_common.py:29 `X.PORT = 8031`, study_live2_pilot.py:137, study_x_vllm.py:144 `--port str(PORT)` | 8032 in ALL of those. The harness has `--server URL` but the port the launched server binds comes from X.PORT (module constant); needs an env override (e.g. F_PORT) read in study_f_common, otherwise the server binds 8031 and collides. |
| RAW root | ~/data/live2/frozen_grid | ~/data/live2/frozen_grid_b (runs, work; ssd) |
| repo OUT/LOG | results/orchestration/live2/frozen_test/runs, frozen_grid.log | same runs/ tree (cell names are disjoint) but LOG = frozen_grid_b.log; own STOP in a B-only control dir |
| shared files under repo | logs/live2_pilot_current.json (X.CURRENT), results/orchestration/live2/pilot/pilot_monitor.jsonl, pilot_servers_meta.json | must be per-queue (written by start_server; both queues would interleave/overwrite) |
| tmux session | frozengrid | frozengrid_b |
| watchdog | ST=~/data/live2/watchdog (lock, HOLD, orphan_seen), SESS frozengrid, DPAT study_frozen_grid_driver_v[0-9]+.sh, GPU=4f1d7e47, HP harness pattern | second copy: ST=~/data/live2/watchdog_b, SESS frozengrid_b, GPU=<new prefix>, own DRIVER line (line 24), own cron entry. DPAT must match B's driver file name only (copy the driver as study_frozen_grid_driver_b_v49.sh and use DPAT with _b_) else A's watchdog thinks B is A. |
| gate file | $RAW/... gated lists, V6_GATE_OK lines in frozen_grid.log | B reads its own gated list file; B's queue is a disjoint cell list |
| git | one checkout /home/pragya/Desktop/fm-switching | separate CLONE (not worktree: shared .git objects/refs but separate index is workable; a clone avoids the 33-worktree disk lesson and index.lock sharing) |
| CPU affinity | taskset set A | taskset set B (disjoint) |
| gpu-wait line | `nvidia-smi ... | grep -c 4f1d7e47` hard-coded UUID (v35 line ~127) | new UUID prefix |
| study_x_vllm.py gpu3_pids() | hard-coded UUID GPU-b3c6399e (GPU 3) | see hazard H3 |

### Hazards (read the code; each needs a fix or a decision BEFORE the first cell)
H1 (the one the user asked about). Start check = study_e10b_mixed.snapshot (called by study_live2_pilot.start_server line 75;
   refusal at line 76-77 `if snap["ours_outside_job"] or snap["foreign_on_gpu"]: raise SystemExit(...)`).
   - foreign_on_gpu = F.foreign() = gpu_procs() on F_GPU_UUID only (study_f_common.py:46 `startswith(GPU_UUID)`), whose user != ME. ME = the
     login name, so our own processes on our own GPU never count as foreign; other users' processes on the OTHER GPU do not count.
     So foreign_on_gpu is GPU-filtered and safe for two queues.
   - ours_outside_job is NOT GPU-filtered. It lists every process of user ME, not in pid tree of os.getpid() (tree() walks ppid), whose
     args.lower() contains python / vllm / ffmpeg / torch, or pcpu > 20, minus SAFE_CMDS startswith (claude, node, sshd, bash, tmux,
     systemd, sh , tail, grep, cat ...). B's harness python, B's vllm serve (python), B's ffmpeg and any B process above 20 % CPU
     are all "ours outside the job" to A, and vice versa. Result with no change: A's next cell refuses, no cell.json within 120 s,
     v29 logic (v35 lines ~359-366) treats it as INFRASTRUCTURE FAILURE: touches STOP, writes ~/data/live2/watchdog/HOLD, exits. B does the same.
     A single overlap would stop BOTH queues and block the watchdog restart. This is the blocking item.
   - Must NOT be assumed: that "ours outside the job" is GPU-scoped; that the tmux/bash parents protect it (only bash/tmux/sh are safe, python/vllm/ffmpeg are not);
     that pcpu is instantaneous (ps pcpu is lifetime average; a long-running B process can exceed 20 for the whole cell).
   - Fix (an implementation fix to the guard, flag it; do not weaken it for strangers): queue-aware allowlist. Each driver exports FM_QUEUE=A|B; the guard
     excludes a process only if /proc/pid/environ has FM_QUEUE equal to the OTHER queue id AND the pid's tree root is the other queue's registered
     driver pid (pidfile ~/data/live2/queue_<id>.pid). Anything else of ours (stray python, a forgotten ffmpeg) still triggers. Same change in
     monitor() of study_e10b_mixed (30 s loop sets VOID) and study_f3_latency.py snapshot (same code) and any copy in the live2 harness.
   - Test (CPU only, before Monday): start a fake queue-B tree (`FM_QUEUE=B python -c sleep` under a bash with the B pidfile) and a stray `FM_QUEUE=B python -c sleep` with no pidfile; run snapshot('t') as A: the first must give ours_outside_job == [], the stray must list. Also pcpu>20 busy loop of B.
H2 pkill / pgrep by pattern. v35 line ~151 `pgrep -n -u pragya -f "fm-switching-vllm/bin/vllm serve"` returns the NEWEST vllm serve of either queue
   (the flag-live check can read B's argv); line ~157 `pkill -INT -u pragya -f "run_live2_real.py --arm $arm --n-devices $n .*--seed $seed "` matches BOTH queues' cells
   if they run the same arm/n/seed, which is exactly the matching cell. Fix: add `--server http://127.0.0.1:<port>` (8031 vs 8032) to both patterns, or kill by pid/marker (the d216 driver already does "by marker, never by command-line pattern" per its docstring). Watchdog HP pattern `(run_live2_real|offload_verify).py` is not GPU-specific either: with B running, A's orphan check on GPU 2 sees a harness and never declares A's orphan; add the port or work dir to HP per queue.
H3 study_x_vllm.py Server.stop waits up to 120 s for gpu3_pids() to empty, and Server.start's session_check requires every process on the hard-coded GPU-3 UUID to share this process's session id (raises SystemExit otherwise). If the new GPU is GPU 3: A's stop waits the full 120 s every cell (B's server is on GPU 3), and A's/B's session_check fails when the other queue's server is in a different tmux session. If the new GPU is not GPU 3 these are inert. Whether live2's path uses Server.stop/session_check (study_live2_pilot.start_server: X.Server(...).start() yes) must be read in v49's live tree. Fix: derive the UUID from F_GPU_UUID.
H4 STOP/HOLD semantics. HOLD in watchdog dir is a global operator hold; give B its own watchdog dir so an A failure does not silence B and vice versa.
H5 Watchdog item 3 (Claude resume) and the shared `claudeh100` session: only one of the two watchdogs may carry item 3; B's copy drops it.
H6 Git (two drivers, same repo). v35 commit_cell: `git add $OUT $LOG; git commit; git pull --rebase; git push` in one checkout; two drivers would
   (a) race on .git/index.lock (a failed `git commit` is swallowed by 2>/dev/null, so a cell can go uncommitted silently), (b) `git add $OUT` stages the OTHER queue's half-copied cell dir
   (cp -r in progress), (c) pull --rebase with a dirty tree. Fix: queue B works in its own clone ~/Desktop/fm-switching-b (same origin, same code SHA, own
   .venv symlink / the shared ~/.venvs/fm-switching-vllm), commits only its own cell dirs and its own log, retries pull --rebase + push 3 times (already there). Cell dir names are disjoint so rebases do not conflict; shared text logs would, hence frozen_grid_b.log. Require identical `git rev-parse HEAD:experiments` in both clones at start of the matching cell and log it per cell (already logged: "HEAD sha TREE sha"). Note v35 pulls origin after every commit: both clones track origin/main, so code can drift between queues mid-sweep; freeze B to A's tree for the matching cell and pooling window, and record the TREE per cell.
H7 Port 8032, loopback only; confirm no other user holds it (`ss -ltnp | grep 803`). metrics_loop curl and `X.BASE` must use the queue's port.
H8 /dev/shm, ~/.cache/vllm torch compile cache and the vllm KV offload "native" 27 GiB host tier: each cell's server pins 27 GiB host memory (--kv-offloading-size 27): two servers = 54 GiB pinned; fine on 1.5 TB but confirm free RAM. Compile cache dir shared between two simultaneous server starts can race: set VLLM_CACHE_ROOT per queue.

### CPU pinning (to be fixed from lscpu on the H100; proposal assuming HOST_H100.md's node 0 = 0-31,64-95, SMT sibling = id+64)
- Q-A: taskset -c 0-15,64-79 (16 physical cores + their siblings). Q-B: taskset -c 16-31,80-95. Disjoint at both thread and physical-core level (A never shares a core with B).
- Apply to the whole driver tree: `taskset -c <set> bash driver` (children inherit: harness parent, coordinator child, vLLM server (+ its worker procs), sampler, ffmpeg).
  The vllm engine/worker procs spawn threads that inherit too. Do not use per-process taskset on only the harness.
- Other users' load: they may sit on cores 0-95 already. Read `ps -eo psr,pcpu,user,comm --sort=-pcpu | head -40` and mpstat per core; if foreign load sits on a half, choose the cleaner halves and record them. NUMA memory: taskset does not bind memory (numactl absent); first touch keeps it on node 0 provided the cores are node 0. If lscpu shows node 0 is not 0-31,64-95 on the H100, replace.
- Test that the sets are disjoint and effective (30 s, no GPU needed): `taskset -pc <pid>` for each of the tree's pids of both queues (python harness, coordinator, vllm EngineCore and workers, ffmpeg), assert every `Cpus_allowed_list` is within its set and the intersection of A and B sets is empty; plus a per-core sample (`mpstat -P ALL 1 5` or /proc/stat) showing B cores idle while only A runs and vice versa; run ONLY after the GPU exists, but the set arithmetic can be unit tested now.
- Timing effect: the harness measures wall-clock (latency SLO, on-time rate). Contention for the shared PCIe/host bridge, memory bandwidth, L3 (CCD shared; EPYC 9354 has 8 CCDs of 4 cores... halves of 16 cores = 4 CCDs each, disjoint if CCD-aligned: cores 0-3 CCD0 etc. verify with lscpu -e / lstopo (L3 id) and choose the split on L3 boundaries), and the thermal envelope (HOST_H100.md) are NOT removed by pinning. That is the purpose of the matching cell.

## 3. Matching cell protocol
- Choose from the GPU-2 held-out cells already done: (i) policy cell: cand-tl n16 1x s1 _L3_epg_rq30_qp (about 22 min; sensitive: decisions + all metrics),
  (ii) one baseline cell of the same n/seed/tag (cheapest, e.g. b7 or edf, whichever has the shortest run; baseline sensitivity to host timing is
  different from policy, so one of each is the minimum). Reference = the committed GPU-2 cell dirs (git SHA recorded; read from the cell's run_meta).
- Run them on the new GPU with the other queue (A, held-out) BUSY, both queues on their final pinned sets, same code TREE as the reference. If the reference was run
  with GPU 2 alone, then the new GPU's cell includes the contention effect and the comparison measures "contended second GPU vs uncontended first GPU" plus the A-queue's own contention for the first time:
  also A's cells after Monday 08:00 are now contended, so the right comparison for A's post-Monday cells is also against pre-Monday reference. Name this as a limitation: fixcheck's floors were calibrated on A-vs-A repeat (--calib A B) and contain no contention term. If contention shifts a metric by more than the floor, that is a finding, not a pass.
  Order inside the matching cell: B alone first (A queue paused at a cell boundary) for 22 min? Not recommended by the user text; recommend: run the policy cell on B while A runs (contended), and ALSO, if time allows, a second copy of the same cell on B with A paused, so the contention term is separable: 22 min extra, buys the diagnosis if the first fails.
- Compare: experiments/analysis/fixcheck/fixcheck_compare.py policy REF NEW --calib A B. Floors quoted in the task: accuracy 0.015, on-time 0.008, AP@0 0.0027, AP@1 0.0007, n_requests 0.13 percent with 10 percent slack; decision-log agreement floor 0.7472. EVERY metric, not the headline. Per-cell values in a table (REF, NEW, diff, floor, verdict).
  Positive control: run the same script on REF vs a second committed repeat of the same cell on GPU 2 (the calib pair) and require pass; and one sanity negative (REF vs a different-seed cell) must fail the decision-log floor, else the script cannot discriminate.
- Before the cell (Step 2b-style, CPU): diff the launched argv of A's and B's servers (only port, GPU, cache root may differ), the git TREE sha, the vLLM flags, the pool (`GPU KV cache size 62,944 tokens`, driver's KV POOL log line, vs DE_c38 flag diff check at start_server line 80-83), and the model revision. "Every metric within floor" is only meaningful if the input and stack match: state this per CLAUDE.md.
- If it fails: do NOT pool; B's cells are labelled gpu_b (provenance), B does not run any held-out/seed cell that would be pooled; report each failing metric with the delta in floor units; separate the diagnoses in order: (1) config diff, (2) contention (run with A paused), (3) GPU/chip difference (the same cell on GPU 2 again with B idle is the calib), (4) CPU-set/NUMA. Policy tests can still run if the user decides; they are paired within B only (cand-tl and variant both on B).
- Hardware check: nvidia-smi -q -d CLOCK,POWER,PERFORMANCE for both GPUs under load (clock, power cap, throttle reasons); per HOST_H100.md thermals matter next to a 400 W neighbour.

## 4. Schedule (assumptions stated; replace with measured per-cell wall time)
Cell time = 22 min wall INCLUDING server start, as the user's figure; the v35 driver restarts the server for every cell (--start-server), so per cell overhead = startup_s (pilot_servers_meta.json) + 120 s drain-wait if H3 applies + the end copy/commit; read startup_s from last 20 cells and add if the 22 min excludes it.
Today is Sat 2026-11-28. Held-out matrix 255 cells at 22 min = 93.5 h on one GPU. A starts Sat 15:00.
- A alone from Sat 15:00 to Mon 08:00 = 41 h = 111 cells. Remaining on Monday 08:00: 144 cells (52.8 h).
- Work after Monday 08:00 in cell-hours (cell = 0.367 h):
  matching 2 cells = 0.7 h; policy-improvement tests: 4 conditions (n16 1x, halved, n20, d300 outage) x 3 dev seeds (s4-s6): the variant cells = 12 (4.4 h);
  if the cand-tl reference cells at those dev seeds do not already exist add 12 more (24 total, 8.8 h): count what exists with ls of results (an H100 task);
  seed 2: 44 cells = 16.1 h; seed 3: 44 cells = 16.1 h; held-out remainder 144 cells = 52.8 h.
  Total 90.2 h (12-cell tests) or 94.6 h (24).
- One GPU only (A): Mon 08:00 + 90.2 h = Fri 2026-12-04 02:15 (Fri 06:40 with 24 test cells).
- Two GPUs, balanced (45.1 h each, Mon 08:00 to Wed 12-02 about 05:00; 47.3 h with the 24-cell tests, ends about 07:20):
| GPU | order | cells | hours | clock |
|---|---|---|---|---|
| B | matching (2) | 2 | 0.7 | Mon 08:00-08:45 |
| B | policy-improvement tests (variant cells, all on B so a pair shares one GPU) | 12 (24) | 4.4 (8.8) | 08:45-13:10 (17:30) |
| B | held-out tail (last 21 cells of the queue, only after matching PASSED) | 21 | 7.7 | to Mon 20:55 (Tue 01:15) |
| B | seed 2 sweep | 44 | 16.1 | to Tue 13:00 (Tue 17:20) |
| B | seed 3 sweep | 44 | 16.1 | to Wed 05:05 (Wed 09:25) |
| A | held-out head | 123 | 45.1 | Mon 08:00 to Wed 05:05 |
  Notes: the tests window the user gave (Mon 08:30-13:30) fits only with 12 variant cells (4.4 h): 24 cells overflows to 17:30 and needs either the reference cells to exist or both GPUs on tests. Alternative if the tests need to finish by 13:30 regardless: split the 24 cells across both queues (12 each; tests within a pair must stay on ONE queue, so split by condition, 2 conditions x 3 seeds x cand-tl+variant = 12 per queue), A pauses held-out (A finishes later by 4.4 h, the sum is unchanged: finish about Wed 07:20 either way).
  Seeds 2 and 3 need the final policy from the tests; if a test changes the policy, ALL policy cells of the sweep are on the new version (D79 correction rule). Held-out cells already run stay; the held-out tail on B ahead of the seeds is the part to reorder if the user prefers seeds first.
  Pooling rule: cells from B join any pooled number only after the matching verdict PASS and are labelled with their queue; before the verdict, B-only cells are held out of every pooled table.
  Both queues are contended for the whole time after Monday 08:00 (A's contended cells are not the same condition as A's pre-Monday cells); tracked by logging loadavg per cell (the metrics_loop already records loadavg).

## 5. Risks
- Shared host: other users (liying on GPU 1, others on GPU 0/3) load the CPUs; HOST_H100.md: host CPU "at most 3.1 percent" on 11-17 but HF generate-style work is CPU bound; log per-cell loadavg and `ps` top-by-cpu (non-us). A foreign process landing on the new GPU triggers foreign_on_gpu refusal => the same infrastructure-failure chain (STOP + HOLD), so B's HOLD must be separate (H4).
- Memory: 1.5 TB host; 27 GiB native KV host tier per server (x2). Confirm `free -g`, and /dev/shm size.
- Disk: ~/data space needed: held-out 255 cells x about 50 MB = 13 GB plus seed 2/3 (88 cells, 4.4 GB) plus work (traces, frames symlinks, statlogs) and server logs logs/study_x_server_*.log; must see `df -h ~/data` and `du -sh ~/data/live2/frozen_grid`. Over 5 MB files are not committed by the driver (D166 rule, line ~175).
- Server start time per cell: server per cell. Add startup_s; v35 also waits for the GPU to hold no process of the UUID before each cell (a loop).
- Watchdog interactions: cron every 10 min; its orphan kill acts on GPU = a single prefix and is user-scoped; run a second copy with own GPU, own lock (flock on ST/lock: a shared ST dir would make the second watchdog `exit 0` silently because the first holds the flock only while running, but state files orphan_seen/HOLD are shared). Test with DRY=1 for both before activating. A STOP older than 30 min with no driver is deleted by the watchdog: B's STOP path is B's own.
- Time: any contention-shifted metric on B may be an artefact rather than a defect; hence the contention-separable second matching copy.
- Methodological flags to raise with user before building: the guard change (H1) weakens a protection used to void contaminated runs; the port override touches study_f_common. Both are implementation changes but they alter what counts as "our process" so I recommend the user sees the diff.

## Commands the H100 must run (read-only, before building)
1. nvidia-smi -L; nvidia-smi --query-gpu=index,uuid,memory.used,utilization.gpu,power.draw,temperature.gpu --format=csv; nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv
2. nvidia-smi topo -m; nvidia-smi -q -d CLOCK,PERFORMANCE -i <new>
3. lscpu; lscpu -e=CPU,CORE,SOCKET,NODE,L3 ; nproc; numactl --hardware (if present); cat /proc/cpuinfo | grep -c processor
4. ps -eo user,pid,psr,pcpu,args --sort=-pcpu | head -40; mpstat -P ALL 5 3 (or top -H); uptime; free -g; ss -ltnp | grep -E ':803[0-9]'
5. df -h ~/data /; du -sh ~/data/live2/frozen_grid; ls results/orchestration/live2/frozen_test/runs | wc -l (cells done); ls the gated list files
6. On the driver: grep -nE '8031|UUID|CUDA_VISIBLE|taskset|pkill|pgrep|git (add|commit|pull|push)|STOP|HOLD|tmux|mkdir -p|frozengrid|RAW=|OUT=|LOG=' experiments/orchestration/study_frozen_grid_driver_v49.sh; same for experiments/orchestration/h100_overnight_watchdog.sh and experiments/analysis/fixcheck/d346_combined_check.sh (the preflight conditions I could not read)
7. grep -rn "8031\|GPU_UUID\|gpu3_pids\|OURS_PAT\|ours_outside" experiments --include=*.py; grep -n "startup_s" over the last 20 pilot_servers_meta.json files (per-cell overhead); crontab -l
8. cat experiments/analysis/fixcheck/fixcheck_compare.py header (floors, args) and check the calib A B pair exists
