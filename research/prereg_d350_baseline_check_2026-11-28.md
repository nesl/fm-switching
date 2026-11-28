# Pre-registration: D350 baseline check before freezing the d300 outage scenario (user ruling D350), written 2026-11-28 BEFORE the first cell starts

Status: a SCENARIO SANITY CHECK, not the final evaluation. s4 only; point estimates with question-clustered CIs. Do not change the scenario or the criteria.

Cells (n20, `_c3-11-2`, s4, the pilot's exact outage args: k14, d300, t0 622.0 (tag `t6220`, tenths), `_link`; NO `_qp` for baselines; the same driver and harness as the pilot; the argv is checked against the pilot's (only the arm differs)):
1. `streamscout` d300 outage: `_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link`
2. `mooncake` d300 outage: same tag
3. OPTIONAL (the user may cut): `warm-all-lru` d300 outage AND its no-outage control `warm-all-lru` n20 s4 `_c3-11-2_L3_epg_rq30` (none exists)

Controls already committed: `streamscout` and `mooncake` n20 s4 `_c3-11-2_L3_epg_rq30`. COVEX comparators: the pilot cells (cand-tl, F0) and cand-tl's no-outage control (`covex-v6-fair-final-cand-tl_n20_s4_..._c3-11-2_L3_epg_rq30_qp`). If any cell shows the D346 crash signature (REQUEST_LOG_INCOMPLETE, COORDINATOR_RESULT_MISSING, a `live2-coord-rx` exception): stop and report.

CRITERIA. COVEX = cand-tl (S2 off). "COVEX works and the baselines do not" holds if:
- (L) LEVEL: robot cbd on victim asks in [R+10, R+120] AND whole-run robot cbd: COVEX >= each baseline (point estimate; CI reported).
- (C) COLLATERAL: in [R+10, R+120], COVEX's harm (own control minus outage) on SS on-time and dashcam within_L <= each baseline's harm.
- (D) REPORT, for every arm, the outage cost (control minus outage) on robot cbd, cloud on-time, SS and dashcam in [R+10, R+120], [R+120, R+300] and the whole run, plus how each arm handled victim asks (cloud on time / late / device), even if the cost is zero.
If (L) or (C) fails for a baseline, it is reported as found. Scoring: the pilot's scorer and format.
