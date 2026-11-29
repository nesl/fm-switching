<!-- D355 group 3. Companion to `ecollm.md`; `eco-llm` is unchanged and keeps its row in the dev matrix. -->
# ECO-LLM, SLO-corrected (`eco-llm-slo`), arXiv:2507.09003

**Runtime rule in the paper** (section 3.3.4, Algorithm 3, eq. 6 and 13): among paths whose predicted
`Latency(q,P) <= Lmax` and `Cost(q,P) <= Cmax` and which contain the query's critical components,
pick the path maximising accuracy (nearest-neighbour score over training queries, eq. 14). The
exploration half (Emulator, SBA, CCA, DSQE) is offline.

**What `eco-llm` got wrong (port faults, D355 class a).** DEVICE was 0 of 489 recalls because the
device point entered the selection with three invented inputs: quality `0.5 * quality(RECENT)` =
0.198 (committed StudyR1 device cell: 0.3278), latency 0.0 (device answer: `costs.DEV_LAT_S` =
0.567), and a cloud latency that was the zero-load table TTFT, blind to queue ahead and to a down
link. The rule itself (lexicographic, D138) is the paper's and is kept: the device wins only when the
cloud violates an SLO.

**What `eco-llm-slo` changes.** F1 device quality 0.3278 (imported from `cascade_routing_adapted`).
F2 device latency `costs.DEV_LAT_S`. F3 cloud latency = table TTFT + `d162_price.PER_QUEUE_S` x
uncached tokens in flight ahead (`obs.cloud.in_flight_work`, the D249 (a) channel, enabled by the
instance switch `live2_d249_queue_visibility`, data only), accumulated over this epoch's cloud picks;
a recall whose device link is down (`obs.device_links`, `link_events` switch) gets the sentinel
`LINK_DOWN_S`. Negative control: `queue_term=False, link_term=False` reproduces `eco-llm`
byte for byte.

**Adaptations that remain (class c).** Emulator replaced by committed measurements (A2). DSQE / CCA /
nearest-neighbour accuracy replaced by a trace-wide per-representation quality: the arm sees no query
text, and per-category conditioning was measured harmful (D137). `Cmax` is the pooled remaining
GPU-second budget, not a per-query price: this deployment has one accelerator and a pooled budget, no
per-query tariff. RICH is unexpressible in live2 (cstate builds only RECENT and D2 evidence, D209 hit 16).
