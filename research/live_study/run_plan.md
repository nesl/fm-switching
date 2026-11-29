# Run plan, Monday (second H100 GPU, or 2 h slot on GPU 2)

Device answers are REPLAYED from the profiled Orin set (StudyORIN1). Network, timing and fallback are real. Nothing here claims device-side inference. A real-fleet cell is a new measurement class, not comparable to a committed emulated cell (D209 parity).

PRECONDITION (BLOCKER): `net_fleet_server.py` supports `--coordinator stub` only. A cell with the real coordinator needs a `bridge` mode (procsplit SplitRun child plus HTTP backend to the H100 vLLM, and the cell.json / request / decision / outcomes / harness.json writers). Until that exists, every row below except row 1 cannot run.

| # | Run | What | GPU time | Wall |
|---|---|---|---|---|
| 1 | smoke | loopback, stub coordinator, 3 devices, 60 s, synthetic frames | 0 | about 1.5 min |
| 2 | gate 7 pair, emulated twin | cell E (unshaped, seed 4, n16, _L3_epg_rq30), 16 devices emulated | 1200 s | 21.7 min |
| 3 | gate 7 pair, real | cell E, 4 real Orins + 12 emulated, same slices, same config | 1200 s | 21.7 min |
| 4 | main cell C | 5G committed (13.6 Mbit/s, 44 ms) | 1200 s | 21.7 min |
| 5 | main cell D | Wi-Fi 6, 8 clients (44.8 ms) | 1200 s | 21.7 min |

Total GPU time 4 x 1200 s = 80 min of GPU, 86.8 min wall for the cells, plus about 10 min setup/barrier = under 100 min: fits a 2 h slot with about 20 min margin. If only one cell fits: rows 2 and 3 (gate 7) first; do not run C/D if gate 7 fails (real vs emulated must match within noise).

Gate 7 pass criterion must be written down before run 3 (open item 7 gives none): proposal, delivered-stream correct-by-deadline and fairness digest equal, and per-type on-time within the seed-to-seed spread of committed s4..s7 cells.

CPU cores on the H100 (NUMA node 0 = CPUs 0-31,64-95):
- queue A A_CPUS: 0-7,9-15,64-71,73-79
- queue B: 17-19,21-31,81-83,85-95
- free: 8,72,16,80,20,84 (three physical cores and their SMT siblings)
- PROPOSAL LIVE_CPUS=8,72,16,80,20,84. Server tick loop + coordinator child + vLLM client only; this is 6 threads, tight. The Orins and the 12 emulated devices run on flash and the Orins, not on the H100, so the H100 needs no Jetson-bridge cores beyond the network server. If vLLM for the second GPU needs more CPU, ask for node-1 cores (32-63,96-127), accepting cross-socket latency; confirm with `lscpu -e` and `check_pinning.sh`; the disjointness assertion there must also learn LIVE_CPUS.

F17 (reports/figdata/F17.schema.json, D214 "real deployment if hardware lands"): currently a placeholder with 0 rows and no data columns. It needs one row per cell with provenance columns (arm, policy_version, rung, run_dir, run_commit, pipeline_sha, seed, cond_memory, cond_n_devices, cond_deadline_s, cond_reask_s, cond_ratio, cond_network, status). The data columns are undefined; propose correct-by-deadline per type, on-time, fallback rate and real-vs-emulated delta, from outcomes.jsonl.gz / request.jsonl.gz through the D209 canon scorer. That needs the real-bridge writers.

## UPDATE 2026-11-29 (supersedes the CPU section above)
Cores: on a second GPU the live server (net_fleet_server real mode + coordinator child + vLLM client + engine) uses core set B ENTIRELY: 17-19,21-31,81-83,85-95 (FM_QUEUE=B). The 6-thread set (8,72,16,80,20,84) is used ONLY for the fallback slot on GPU 2 (the 2 h slot). Pin with `taskset -c <set> python3 experiments/realnet/net_fleet_server.py --coordinator real ...` (the procsplit child is spawned and inherits the affinity). Confirmation commands (read-only; do NOT run on the H100 from this session):
  lscpu -e=CPU,CORE,SOCKET,NODE,ONLINE | awk 'NR==1 || $1~/^(8|72|16|80|20|84)$/'            # each pair shares a CORE id: 8/72, 16/80, 20/84
  lscpu -e=CPU,CORE,SOCKET,NODE,ONLINE | awk 'NR==1 || ($1>=17&&$1<=19)||($1>=21&&$1<=31)||($1>=81&&$1<=83)||($1>=85&&$1<=95)'   # set B, all NODE 0 ONLINE yes
  lscpu -p=CPU,CORE | grep -v '^#' | awk -F, '{c[$1]=$2} END{for(i=17;i<=31;i++) if(i!=20 && c[i]!=c[i+64]) print "NOT SMT SIBLINGS",i,i+64}'   # prints nothing
  ps -C python3 -o pid,cmd | grep -E "net_fleet_server|run_live2_real" | grep -v grep      # then: taskset -cp <pid> for every pid of the tree (engine, ffmpeg, child included) must be inside set B
  check_pinning.sh B   # its disjointness assertion must also know queue A's A_CPUS and the fallback set
