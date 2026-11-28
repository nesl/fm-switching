TRACE s4 t0 622.0 R 922.0 Q=46 victim asks; digest 5e627f35cc07
=========== (0) POSITIVE CONTROLS / VALIDITY / SATURATION per cell
  [cand-tl outage] covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_qp
    run_valid True digests_equal True err None result_status received request_log_complete True n_errors 0 | fairness digest 5e627f35cc07 (ref d300 MATCH) | n_link_events 28
    D346 crash signature: REQUEST_LOG_INCOMPLETE/COORDINATOR_RESULT_MISSING/coord-rx in stdout: none (stdout present); stub coordinator_result: False (bytes 815795); git 791901b8
    label outage args (k14-d300, evid-t0-622.0, link-events, uplink-question-priority): (True, True, True, True) ; robot rows 283 SS rows 237 ; classifier cbd == committed cbd on 283/283 ; committed cbd 155
    SATURATION (satlist rule lag_med_max>=5 or ft2_p99>=10 or crash sig): class CLEAN lag_med_max 0.03 ft2_p99 0.24 backlog 49 max_inflight 59
  [cand-tl control] covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_qp
    run_valid True digests_equal True err None result_status received request_log_complete True n_errors 1 | fairness digest e19c49eadee8 (ref d300 differs (expected for no-outage control)) | n_link_events None
    D346 crash signature: REQUEST_LOG_INCOMPLETE/COORDINATOR_RESULT_MISSING/coord-rx in stdout: none (stdout present); stub coordinator_result: False (bytes 925923); git f13b2e14
    label outage args (k14-d300, evid-t0-622.0, link-events, uplink-question-priority): (False, False, False, True) ; robot rows 283 SS rows 237 ; classifier cbd == committed cbd on 283/283 ; committed cbd 154
    SATURATION (satlist rule lag_med_max>=5 or ft2_p99>=10 or crash sig): class CLEAN lag_med_max 0.03 ft2_p99 0.29 backlog 49 max_inflight 89
    same opp ids as cand-tl control: robot 283/283, SS 237/237 (outage cell 283/237)
  [F0 outage] covex-v6-fair-final-cand-tl-sync_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_qp
    run_valid True digests_equal True err None result_status received request_log_complete True n_errors 1 | fairness digest 5e627f35cc07 (ref d300 MATCH) | n_link_events 28
    D346 crash signature: REQUEST_LOG_INCOMPLETE/COORDINATOR_RESULT_MISSING/coord-rx in stdout: none (stdout present); stub coordinator_result: False (bytes 908367); git c69de873
    label outage args (k14-d300, evid-t0-622.0, link-events, uplink-question-priority): (True, True, True, True) ; robot rows 283 SS rows 237 ; classifier cbd == committed cbd on 283/283 ; committed cbd 157
    SATURATION (satlist rule lag_med_max>=5 or ft2_p99>=10 or crash sig): class CLEAN lag_med_max 0.03 ft2_p99 0.23 backlog 317 max_inflight 142
  [F0 control] covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_qp
    run_valid True digests_equal True err None result_status received request_log_complete True n_errors 1 | fairness digest e19c49eadee8 (ref d300 differs (expected for no-outage control)) | n_link_events None
    D346 crash signature: REQUEST_LOG_INCOMPLETE/COORDINATOR_RESULT_MISSING/coord-rx in stdout: none (stdout present); stub coordinator_result: False (bytes 925923); git f13b2e14
    label outage args (k14-d300, evid-t0-622.0, link-events, uplink-question-priority): (False, False, False, True) ; robot rows 283 SS rows 237 ; classifier cbd == committed cbd on 283/283 ; committed cbd 154
    SATURATION (satlist rule lag_med_max>=5 or ft2_p99>=10 or crash sig): class CLEAN lag_med_max 0.03 ft2_p99 0.29 backlog 49 max_inflight 89
    same opp ids as cand-tl control: robot 283/283, SS 237/237 (outage cell 283/237)
  [streamscout outage] streamscout_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link
    run_valid True digests_equal True err None result_status received request_log_complete True n_errors 0 | fairness digest 5e627f35cc07 (ref d300 MATCH) | n_link_events 28
    D346 crash signature: REQUEST_LOG_INCOMPLETE/COORDINATOR_RESULT_MISSING/coord-rx in stdout: none (stdout present); stub coordinator_result: False (bytes 7308); git abafc321
    label outage args (k14-d300, evid-t0-622.0, link-events, uplink-question-priority): (True, True, True, False) ; robot rows 283 SS rows 237 ; classifier cbd == committed cbd on 283/283 ; committed cbd 75
    SATURATION (satlist rule lag_med_max>=5 or ft2_p99>=10 or crash sig): class CLEAN lag_med_max 0.03 ft2_p99 0.2 backlog 49 max_inflight 9
  [streamscout control] streamscout_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30
    run_valid True digests_equal True err None result_status received request_log_complete True n_errors 0 | fairness digest e19c49eadee8 (ref d300 differs (expected for no-outage control)) | n_link_events None
    D346 crash signature: REQUEST_LOG_INCOMPLETE/COORDINATOR_RESULT_MISSING/coord-rx in stdout: none (stdout present); stub coordinator_result: False (bytes 7307); git d8e0ad56
    label outage args (k14-d300, evid-t0-622.0, link-events, uplink-question-priority): (False, False, False, False) ; robot rows 283 SS rows 237 ; classifier cbd == committed cbd on 283/283 ; committed cbd 59
    SATURATION (satlist rule lag_med_max>=5 or ft2_p99>=10 or crash sig): class CLEAN lag_med_max 0.03 ft2_p99 0.21 backlog 49 max_inflight 9
    same opp ids as cand-tl control: robot 283/283, SS 237/237 (outage cell 283/237)
  [mooncake outage] mooncake_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link
    run_valid True digests_equal True err None result_status received request_log_complete True n_errors 0 | fairness digest 5e627f35cc07 (ref d300 MATCH) | n_link_events 28
    D346 crash signature: REQUEST_LOG_INCOMPLETE/COORDINATOR_RESULT_MISSING/coord-rx in stdout: none (stdout present); stub coordinator_result: False (bytes 7280); git fd442ba6
    label outage args (k14-d300, evid-t0-622.0, link-events, uplink-question-priority): (True, True, True, False) ; robot rows 283 SS rows 237 ; classifier cbd == committed cbd on 283/283 ; committed cbd 110
    SATURATION (satlist rule lag_med_max>=5 or ft2_p99>=10 or crash sig): class CLEAN lag_med_max 0.03 ft2_p99 1.52 backlog 49 max_inflight 59
  [mooncake control] mooncake_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30
    run_valid True digests_equal True err None result_status received request_log_complete True n_errors 1 | fairness digest e19c49eadee8 (ref d300 differs (expected for no-outage control)) | n_link_events None
    D346 crash signature: REQUEST_LOG_INCOMPLETE/COORDINATOR_RESULT_MISSING/coord-rx in stdout: none (stdout present); stub coordinator_result: False (bytes 7296); git 4500565d
    label outage args (k14-d300, evid-t0-622.0, link-events, uplink-question-priority): (False, False, False, False) ; robot rows 283 SS rows 237 ; classifier cbd == committed cbd on 283/283 ; committed cbd 111
    SATURATION (satlist rule lag_med_max>=5 or ft2_p99>=10 or crash sig): class CLEAN lag_med_max 0.03 ft2_p99 1.56 backlog 49 max_inflight 59
    same opp ids as cand-tl control: robot 283/283, SS 237/237 (outage cell 283/237)
  NOTE: F0 has no committed own no-outage control on origin; the cand-tl _qp control is used for F0 (as in the pilot).
  SATLIST: committed controls streamscout/mooncake n20 s4 are CLEAN in satlist/out.txt (mooncake control lag_med_max 0.03, ft2_p99 1.56; streamscout ft2_p99 0.21). Class per cell shown above.

=========== (D) OUTAGE COST per arm (control minus outage; own control; CI question/block-clustered, seed 7, 2000 reps)
---- ARM cand-tl (control: covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_qp)
  [R+10,R+120]   robot cbd            n_clusters  14 ctl    25 out    19 cost(ctl-out)    +6 CI[-1,+14]
  [R+10,R+120]   robot cloud on-time  n_clusters  14 ctl    17 out    12 cost(ctl-out)    +5 CI[-6,+16]
  [R+10,R+120]   SS on-time           n_clusters  22 ctl    12 out    12 cost(ctl-out)    +0 CI[-4,+4]
  [R+10,R+120]   dashcam within_L     n_clusters   3 ctl   337 out   230 cost(ctl-out)  +107 CI[+72,+159]
  [R+120,R+300]  robot cbd            n_clusters  16 ctl    10 out    10 cost(ctl-out)    +0 CI[-7,+5]
  [R+120,R+300]  robot cloud on-time  n_clusters  16 ctl    15 out    12 cost(ctl-out)    +3 CI[-9,+13]
  [R+120,R+300]  SS on-time           n_clusters  32 ctl    23 out    18 cost(ctl-out)    +5 CI[-3,+13]
  [R+120,R+300]  dashcam within_L     n_clusters   3 ctl   589 out   522 cost(ctl-out)   +67 CI[-222,+294]
  WHOLE RUN      robot cbd            n_clusters  47 ctl   154 out   155 cost(ctl-out)    -1 CI[-29,+22]
  WHOLE RUN      robot cloud on-time  n_clusters  47 ctl   181 out   130 cost(ctl-out)   +51 CI[+18,+86]
  WHOLE RUN      SS on-time           n_clusters 237 ctl   199 out   201 cost(ctl-out)    -2 CI[-15,+10]
  WHOLE RUN      dashcam within_L     n_clusters  20 ctl  5343 out  5755 cost(ctl-out)  -412 CI[-1026,+199]
---- ARM F0 (control: covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_qp)
  [R+10,R+120]   robot cbd            n_clusters  14 ctl    25 out    23 cost(ctl-out)    +2 CI[-6,+10]
  [R+10,R+120]   robot cloud on-time  n_clusters  14 ctl    17 out    13 cost(ctl-out)    +4 CI[-5,+13]
  [R+10,R+120]   SS on-time           n_clusters  22 ctl    12 out    11 cost(ctl-out)    +1 CI[-5,+7]
  [R+10,R+120]   dashcam within_L     n_clusters   3 ctl   337 out   186 cost(ctl-out)  +151 CI[+78,+204]
  [R+120,R+300]  robot cbd            n_clusters  16 ctl    10 out     6 cost(ctl-out)    +4 CI[+0,+11]
  [R+120,R+300]  robot cloud on-time  n_clusters  16 ctl    15 out     6 cost(ctl-out)    +9 CI[+2,+17]
  [R+120,R+300]  SS on-time           n_clusters  32 ctl    23 out    19 cost(ctl-out)    +4 CI[-4,+12]
  [R+120,R+300]  dashcam within_L     n_clusters   3 ctl   589 out   367 cost(ctl-out)  +222 CI[+153,+318]
  WHOLE RUN      robot cbd            n_clusters  47 ctl   154 out   157 cost(ctl-out)    -3 CI[-29,+20]
  WHOLE RUN      robot cloud on-time  n_clusters  47 ctl   181 out   128 cost(ctl-out)   +53 CI[+19,+90]
  WHOLE RUN      SS on-time           n_clusters 237 ctl   199 out   197 cost(ctl-out)    +2 CI[-11,+15]
  WHOLE RUN      dashcam within_L     n_clusters  20 ctl  5343 out  5488 cost(ctl-out)  -145 CI[-851,+517]
---- ARM streamscout (control: streamscout_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30)
  [R+10,R+120]   robot cbd            n_clusters  14 ctl     9 out     9 cost(ctl-out)    +0 CI[+0,+0]
  [R+10,R+120]   robot cloud on-time  n_clusters  14 ctl    46 out    46 cost(ctl-out)    +0 CI[+0,+0]
  [R+10,R+120]   SS on-time           n_clusters  22 ctl    22 out    22 cost(ctl-out)    +0 CI[+0,+0]
  [R+10,R+120]   dashcam within_L     n_clusters   3 ctl   748 out   748 cost(ctl-out)    +0 CI[+0,+0]
  [R+120,R+300]  robot cbd            n_clusters  16 ctl     4 out     4 cost(ctl-out)    +0 CI[+0,+0]
  [R+120,R+300]  robot cloud on-time  n_clusters  16 ctl    31 out    31 cost(ctl-out)    +0 CI[+0,+0]
  [R+120,R+300]  SS on-time           n_clusters  32 ctl    32 out    32 cost(ctl-out)    +0 CI[+0,+0]
  [R+120,R+300]  dashcam within_L     n_clusters   3 ctl  1027 out  1036 cost(ctl-out)    -9 CI[-18,+3]
  WHOLE RUN      robot cbd            n_clusters  47 ctl    59 out    75 cost(ctl-out)   -16 CI[-38,+0]
  WHOLE RUN      robot cloud on-time  n_clusters  47 ctl   283 out   219 cost(ctl-out)   +64 CI[+32,+101]
  WHOLE RUN      SS on-time           n_clusters 237 ctl   237 out   237 cost(ctl-out)    +0 CI[+0,+0]
  WHOLE RUN      dashcam within_L     n_clusters  20 ctl  7827 out  7834 cost(ctl-out)    -7 CI[-24,+6]
---- ARM mooncake (control: mooncake_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30)
  [R+10,R+120]   robot cbd            n_clusters  14 ctl    17 out    17 cost(ctl-out)    +0 CI[+0,+0]
  [R+10,R+120]   robot cloud on-time  n_clusters  14 ctl     4 out     4 cost(ctl-out)    +0 CI[+0,+0]
  [R+10,R+120]   SS on-time           n_clusters  22 ctl    20 out    20 cost(ctl-out)    +0 CI[+0,+0]
  [R+10,R+120]   dashcam within_L     n_clusters   3 ctl   647 out   648 cost(ctl-out)    -1 CI[-3,+0]
  [R+120,R+300]  robot cbd            n_clusters  16 ctl     5 out     5 cost(ctl-out)    +0 CI[+0,+0]
  [R+120,R+300]  robot cloud on-time  n_clusters  16 ctl     3 out     3 cost(ctl-out)    +0 CI[+0,+0]
  [R+120,R+300]  SS on-time           n_clusters  32 ctl    32 out    30 cost(ctl-out)    +2 CI[+0,+5]
  [R+120,R+300]  dashcam within_L     n_clusters   3 ctl   966 out   972 cost(ctl-out)    -6 CI[-18,+0]
  WHOLE RUN      robot cbd            n_clusters  47 ctl   111 out   110 cost(ctl-out)    +1 CI[-5,+7]
  WHOLE RUN      robot cloud on-time  n_clusters  47 ctl    53 out    38 cost(ctl-out)   +15 CI[+3,+32]
  WHOLE RUN      SS on-time           n_clusters 237 ctl   211 out   217 cost(ctl-out)    -6 CI[-13,+0]
  WHOLE RUN      dashcam within_L     n_clusters  20 ctl  6656 out  6912 cost(ctl-out)  -256 CI[-550,-36]

=========== (D) HANDLING of the 46 victim asks (robot rows; cloud on-time = source_by_deadline cloud; cloud late = cloud request existed but not on time; no-cloud = device / declined)
  cand-tl      outage   cloud_on_time 12 cloud_late  6 no_cloud 28 | cbd 19 of 46 | correct among cloud-on-time 7, device-correct among no-cloud 11
  cand-tl      control  cloud_on_time 17 cloud_late  6 no_cloud 23 | cbd 25 of 46 | correct among cloud-on-time 14, device-correct among no-cloud 10
      load-aware decisions on the 46 asks (final): {'REJECT': 28, 'CLOUD': 18}
  F0           outage   cloud_on_time 13 cloud_late  3 no_cloud 30 | cbd 23 of 46 | correct among cloud-on-time 10, device-correct among no-cloud 13
  F0           control  cloud_on_time 17 cloud_late  6 no_cloud 23 | cbd 25 of 46 | correct among cloud-on-time 14, device-correct among no-cloud 10
      load-aware decisions on the 46 asks (final): {'REJECT': 30, 'CLOUD': 16}
  streamscout  outage   cloud_on_time 46 cloud_late  0 no_cloud  0 | cbd  9 of 46 | correct among cloud-on-time 9, device-correct among no-cloud 0
  streamscout  control  cloud_on_time 46 cloud_late  0 no_cloud  0 | cbd  9 of 46 | correct among cloud-on-time 9, device-correct among no-cloud 0
  mooncake     outage   cloud_on_time  4 cloud_late  3 no_cloud 39 | cbd 17 of 46 | correct among cloud-on-time 3, device-correct among no-cloud 14
  mooncake     control  cloud_on_time  4 cloud_late  3 no_cloud 39 | cbd 17 of 46 | correct among cloud-on-time 3, device-correct among no-cloud 14

=========== (L) LEVEL: cand-tl vs each baseline, OUTAGE cells (cand-tl minus baseline; question-clustered paired bootstrap)
  L1 Q victim asks [R+10,R+120] robot cbd (n=46): cand-tl 19  streamscout 9  diff +10 CI[+2,+19] clusters 14  -> PASS
  L2 whole-run robot cbd (n=283): cand-tl 155  streamscout 75  diff +80 CI[+44,+123] clusters 47  -> PASS
  L1 Q victim asks [R+10,R+120] robot cbd (n=46): cand-tl 19  mooncake 17  diff +2 CI[-2,+7] clusters 14  -> PASS
  L2 whole-run robot cbd (n=283): cand-tl 155  mooncake 110  diff +45 CI[+10,+89] clusters 47  -> PASS

=========== (C) COLLATERAL in [R+10,R+120]: harm = own control minus outage; PASS if cand-tl harm <= baseline harm (point)
  streamscout  SS on-time        harm cand-tl +0 (n=22) | streamscout +0 (n=22) | cand-tl minus streamscout +0 CI[-4,+4] -> PASS
  streamscout  dashcam within_L  harm cand-tl +107 (n=3) | streamscout +0 (n=3) | cand-tl minus streamscout +107 CI[+72,+159] -> FAIL
  mooncake     SS on-time        harm cand-tl +0 (n=22) | mooncake +0 (n=22) | cand-tl minus mooncake +0 CI[-4,+4] -> PASS
  mooncake     dashcam within_L  harm cand-tl +107 (n=3) | mooncake -1 (n=3) | cand-tl minus mooncake +108 CI[+72,+159] -> FAIL

=========== VERDICTS (as pre-registered; no reinterpretation)
  vs streamscout: L PASS (Q-asks diff +10, whole-run diff +80), C FAIL
  vs mooncake: L PASS (Q-asks diff +2, whole-run diff +45), C FAIL
