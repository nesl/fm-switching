min | nreq C A | dashreq C A | infeas C A | robot-alert W med C A
0 | 443 442 | 415 414 | 10 10 | 2386 5243
1 | 589 601 | 561 573 | 42 34 | 4267 5124
2 | 504 512 | 471 479 | 111 106 | 2576 2513
3 | 495 497 | 458 460 | 125 119 | 2170 2172
4 | 525 539 | 494 508 | 75 62 | 1900 1816
5 | 498 503 | 468 473 | 91 92 | 2128 1786
6 | 493 468 | 459 434 | 95 113 | 1774 1816
7 | 509 451 | 479 422 | 79 132 | 2872 3126
8 | 526 531 | 495 500 | 65 63 | 1520 1816
9 | 472 495 | 441 464 | 122 99 | 2543 2238
10 | 523 506 | 495 478 | 70 79 | 2196 2408
11 | 515 507 | 483 475 | 85 100 | 2196 3245
12 | 513 513 | 477 476 | 65 61 | 1520 1436
13 | 1069 1046 | 438 415 | 92 73 | 2079 1451
14 | 1015 1035 | 382 402 | 117 144 | 1834 2227
15 | 1001 1039 | 295 338 | 139 189 | 2083 4723
16 | 1098 1069 | 466 437 | 79 112 | 1580 1826
17 | 582 534 | 380 332 | 149 166 | 2803 2860
18 | 535 522 | 477 464 | 88 100 | 2135 2363
19 | 510 483 | 480 454 | 79 98 | 2196 2534
C ft2 p50/p99/max 0.04057799999998224 0.34288100000003396 0.7263520000000199 dash submit->done p50/p90/p99 0.43341300000003 0.7510960000000182 1.1120089999999436 max_inflight 45
C alert event W ahead p10/p50/p90/max 760 2112 6495 23069 remaining_s p50 0.4732930008876792 est_first_token_s p50 0.7883037599935998
C by device [('dash000', 308), ('dash001', 278), ('dash002', 275), ('dash003', 347), ('dash004', 302), ('dash005', 268)]
C qtype Counter({'alert': 1778})
A ft2 p50/p99/max 0.039834000000155356 0.3349730000000193 1.1493739999999661 dash submit->done p50/p90/p99 0.4328259999999773 0.7537429999999858 1.0749849999999697 max_inflight 45
A alert event W ahead p10/p50/p90/max 760 2226 6703 23069 remaining_s p50 0.5357510003119046 est_first_token_s p50 0.8638583037338974
A by device [('dash000', 353), ('dash001', 294), ('dash002', 416), ('dash003', 272), ('dash004', 356), ('dash005', 261)]
A qtype Counter({'alert': 1952})
C t[0,400) nreq 3381 mon 3173 infeas 514
C t[400,800) nreq 3560 mon 3147 infeas 565
C t[800,1200) nreq 5474 mon 2794 infeas 699
A t[0,400) nreq 3404 mon 3196 infeas 502
A t[400,800) nreq 3495 mon 3082 infeas 600
A t[800,1200) nreq 5394 mon 2720 infeas 850
infeas opp ids C 1778 A 1952 both 691 C only 1087 A only 1261
dash opp with request C 9114 A 8998 both 7541 C only 1573 A only 1457
A-only infeasible & C had request: 1063  ; C-only infeas & A had request 952
A-only infeasible times: min/median/max 35.510000000001504 729.089999999482 1199.759999999054
C-only infeasible times: min/median/max 39.50000000000071 669.7899999995359 1199.709999999054
covex-v6-fair-final_n16_s6_1200s_h27_3t_kv0.5r_L3_
 thirds [762, 860, 687] vs [832, 937, 772] ; dec wall p50 2.0603 vs 2.1493 cpu_s 496.389 vs 508.81
 per-min abs diff sum 332 (of 2309/2541); per-min diffs [6, 13, 5, -12, 26, 47, -9, -1, 33, 9, 4, -11, 24, 17, 33, 6, 56, 3, -10, -7]
covex-v6-fair-final_n16_s4_1200s_h27_3t_L3_epg_rq3
 thirds [546, 700, 782] vs [514, 705, 760] ; dec wall p50 2.0823 vs 2.0355 cpu_s 521.297 vs 521.247
 per-min abs diff sum 237 (of 2028/1979); per-min diffs [0, 14, -25, 4, -9, -12, -19, -2, 15, 1, 1, 7, 4, -32, -19, -13, -2, -10, 21, 27]
covex-v6-fair-final_n16_s4_1200s_h27_3t_kv0.5r_L3_
 thirds [775, 858, 920] vs [723, 804, 1005] ; dec wall p50 1.8773 vs 2.1087 cpu_s 479.191 vs 530.832
 per-min abs diff sum 415 (of 2553/2532); per-min diffs [-10, 7, -3, 15, -37, 2, -25, 34, -53, -7, -11, -12, 12, -47, 11, 57, -13, 17, 12, 30]
b7-edf-feasibility_n16_s0_1200s_h27_3t | _rerun CLEAN CLEAN | n_req=13616/13616(0.0%) rel_inf=None/None(-) rel_mon=13241/13241(0.0%) within_L=0.8355233348436792/0.8374867844736444(0.2%)
b7-edf-feasibility_n20_s0_1200s_h27_3t | _rerun MARGINAL MARGINAL | n_req=16372/16372(0.0%) rel_inf=None/None(-) rel_mon=15923/15923(0.0%) within_L=0.008280399274047187/0.008280399274047187(0.0%)
confidence-cascade_n16_s4_1200s_h27_3t_L3_epg_rq30 | _rerun MARGINAL CLEAN | n_req=11985/3568(-70.2%) rel_inf=None/None(-) rel_mon=11762/3345(-71.6%) within_L=0.29012240734444067/0.19134648078884733(-34.0%)
confidence-cascade_n16_s5_1200s_h27_3t_L3_epg_rq30 | _rerun SATURATED CLEAN | n_req=None/3735(-) rel_inf=None/None(-) rel_mon=None/3522(-) within_L=0.19033052935678477/0.20367066020902372(7.0%)
confidence-cascade_n16_s6_1200s_h27_3t_L3_epg_rq30 | _rerun SATURATED CLEAN | n_req=None/3731(-) rel_inf=None/None(-) rel_mon=None/3494(-) within_L=0.13880875615136604/0.1947225521805532(40.3%)
confidence-cascade_n16_s7_1200s_h27_3t_L3_epg_rq30 | _rerun SATURATED CLEAN | n_req=None/3597(-) rel_inf=None/None(-) rel_mon=None/3372(-) within_L=0.08735885898633161/0.18600899906613463(112.9%)
covex-v6-fair-final-cand-tl_n20_s5_1200s_h27_3t_c3-11-2_L3_e | _rerun None CLEAN | n_req=None/11445(-) rel_inf=None/2094(-) rel_mon=None/5288(-) within_L=None/None(-)
covex-v6-fair-final-la-er_n16_s4_1200s_h27_3t_kv0.5r_h0.5_L3 | _rep2 CLEAN CLEAN | n_req=8523/9447(10.8%) rel_inf=3442/3480(1.1%) rel_mon=6907/6572(-4.9%) within_L=0.5356171370282217/0.5011050663039782(-6.4%)
covex-v6-fair-final-la-er_n32_s4_1200s_h27_3t_c3-11-2_L3_epg | _rep2 CLEAN CLEAN | n_req=4141/3832(-7.5%) rel_inf=7881/7918(0.5%) rel_mon=2882/2699(-6.3%) within_L=0.22577354641278477/0.20911254675280516(-7.4%)
covex-v6-fair-final-stateoff_n16_s4_1200s_h27_3t_kv0.5r_L3_e | _rerun None CLEAN | n_req=7147/7247(1.4%) rel_inf=3151/3182(1.0%) rel_mon=6529/6629(1.5%) within_L=0.4990649438966338/0.5059503570214213(1.4%)
covex-v6-fair-final_n16_s4_1200s_h27_3t_L3_epg_rq30 | _rep2 CLEAN CLEAN | n_req=12193/12177(-0.1%) rel_inf=2028/1979(-2.4%) rel_mon=8885/8868(-0.2%) within_L=0.7121727303638218/0.7074974498469908(-0.7%)
covex-v6-fair-final_n16_s4_1200s_h27_3t_kv0.5r_L3_epg_rq30 | _rep2 CLEAN CLEAN | n_req=10178/10585(4.0%) rel_inf=2553/2532(-0.8%) rel_mon=7159/7050(-1.5%) within_L=0.5438626317579055/0.5307718463107787(-2.4%)
covex-v6-fair-final_n16_s4_1200s_h27_3t_kv0.5r_L3_epg_rq30 | _rep3 CLEAN CLEAN | n_req=10178/10700(5.1%) rel_inf=2553/2593(1.6%) rel_mon=7159/7086(-1.0%) within_L=0.5438626317579055/0.5310268616116967(-2.4%)
covex-v6-fair-final_n16_s5_1200s_h27_3t_kv0.5r_L3_epg_rq30 | _rep2 MARGINAL CLEAN | n_req=8110/8111(0.0%) rel_inf=2394/2344(-2.1%) rel_mon=7303/7305(0.0%) within_L=0.5580763021497154/0.5605404027529951(0.4%)
covex-v6-fair-final_n16_s6_1200s_h27_3t_kv0.5r_L3_epg_rq30 | _rep2 CLEAN CLEAN | n_req=8853/8608(-2.8%) rel_inf=2309/2541(10.0%) rel_mon=7836/7582(-3.2%) within_L=0.6108094349227897/0.5845070422535211(-4.3%)
covex-v6-fair-final_n16_s7_1200s_h27_3t_kv0.5r_L3_epg_rq30 | _rep2 CLEAN CLEAN | n_req=10361/10309(-0.5%) rel_inf=2111/2166(2.6%) rel_mon=7655/7558(-1.3%) within_L=0.5886747601663979/0.5776381696239069(-1.9%)
covex-v6-final_n16_s4_1200s_h27_3t_L3_epg_rq30 | _rerun CLEAN CLEAN | n_req=11499/12456(8.3%) rel_inf=1968/2044(3.9%) rel_mon=8866/8798(-0.8%) within_L=0.7167630057803468/0.7006120367222033(-2.3%)
eco-llm_n14_s0_1200s_h27_3t | _rerun CLEAN CLEAN | n_req=13613/13614(0.0%) rel_inf=None/None(-) rel_mon=13241/13242(0.0%) within_L=0.8420933393747169/0.8423954085485577(0.0%)
eco-llm_n16_s0_1200s_h27_3t | _rerun CLEAN CLEAN | n_req=13620/13621(0.0%) rel_inf=None/None(-) rel_mon=13240/13241(0.0%) within_L=0.7579670744600514/0.7573629361123697(-0.1%)
eco-llm_n16_s4_1200s_h27_3t_L3_epg_rq30 | _rerun SATURATED SATURATED | n_req=12253/12253(0.0%) rel_inf=None/None(-) rel_mon=11764/11764(0.0%) within_L=0.0708092485549133/0.0675790547432846(-4.6%)
eco-llm_n16_s5_1200s_h27_3t_L3_epg_rq30 | _rerun SATURATED None | n_req=None/None(-) rel_inf=None/None(-) rel_mon=None/None(-) within_L=0.059563259410315234/None(-)
eco-llm_n16_s5_1200s_h27_3t_L3_epg_rq30_rerun | _rerun None SATURATED | n_req=None/None(-) rel_inf=None/None(-) rel_mon=None/None(-) within_L=None/0.06364177075367491(-)
eco-llm_n16_s6_1200s_h27_3t_L3_epg_rq30 | _rerun MARGINAL SATURATED | n_req=12264/12264(0.0%) rel_inf=None/None(-) rel_mon=11786/11786(0.0%) within_L=0.43076531478024777/0.4129475649075174(-4.1%)
eco-llm_n16_s6_1200s_h27_3t | _rerun CLEAN CLEAN | n_req=13591/13591(0.0%) rel_inf=None/None(-) rel_mon=13214/13214(0.0%) within_L=0.7767519297714545/0.7747086423490238(-0.3%)
eco-llm_n16_s7_1200s_h27_3t_L3_epg_rq30 | _rerun CLEAN CLEAN | n_req=12242/12241(-0.0%) rel_inf=None/None(-) rel_mon=11778/11777(-0.0%) within_L=0.7702691230155361/0.7664487647508278(-0.5%)
hybrid-F-lhreq_n16_s0_1200s_h27_3t | _rerun CLEAN CLEAN | n_req=12774/12720(-0.4%) rel_inf=None/None(-) rel_mon=12394/12340(-0.4%) within_L=0.8076574535568645/0.8001057242108442(-0.9%)
hybrid-F6-lhreq_n16_s0_1200s_h27_3t | _rerun CLEAN CLEAN | n_req=12461/12583(1.0%) rel_inf=None/None(-) rel_mon=12081/12204(1.0%) within_L=0.729119468358254/0.7575894879927504(3.9%)
mooncake_n16_s6_1200s_h27_3t | _rerun CLEAN CLEAN | n_req=13586/13586(0.0%) rel_inf=None/None(-) rel_mon=13214/13214(0.0%) within_L=0.8777811412138641/0.8817163614348419(0.4%)
mooncake_n32_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30 | _rep2 SATURATED SATURATED | n_req=None/11720(-) rel_inf=None/None(-) rel_mon=None/11147(-) within_L=0.03621217273036382/0.03859231553893234(6.6%)
simplestream_n16_s4_1200s_h27_3t_L3_epg_rq30 | _rerun CLEAN CLEAN | n_req=12253/12253(0.0%) rel_inf=None/None(-) rel_mon=11764/11764(0.0%) within_L=0.921455287317239/0.9415164909894593(2.2%)
simplestream_n16_s5_1200s_h27_3t_L3_epg_rq30 | _rerun CLEAN CLEAN | n_req=12250/12250(0.0%) rel_inf=None/None(-) rel_mon=11767/11767(0.0%) within_L=0.8821480159741695/0.9144362307757669(3.7%)
simplestream_n16_s6_1200s_h27_3t_L3_epg_rq30 | _rerun CLEAN CLEAN | n_req=12264/12264(0.0%) rel_inf=None/None(-) rel_mon=11786/11786(0.0%) within_L=0.9513829967758357/0.9795520108603428(3.0%)
simplestream_n16_s7_1200s_h27_3t_L3_epg_rq30 | _rerun CLEAN CLEAN | n_req=12242/12242(0.0%) rel_inf=None/None(-) rel_mon=11778/11778(0.0%) within_L=0.9478733338993124/0.9736819763986756(2.7%)
simplestream_n20_s4_1200s_h27_3t_L3_epg_rq30 | _rep2 SATURATED SATURATED | n_req=5017/None(-) rel_inf=None/None(-) rel_mon=4824/None(-) within_L=0.012696994831876475/0.013079818796656671(3.0%)
warm-all-lru_n16_s5_1200s_h27_3t_L3_epg | _rerun None SATURATED | n_req=None/None(-) rel_inf=None/None(-) rel_mon=None/None(-) within_L=0.039085733707196875/0.050046732942476(28.0%)
covex-family replicate pairs (n=10): release_infeasible rel diff mean +1.54% sd 3.56% max +10.0% ; n_requests mean +1.87% sd 5.36% range -7.5..+10.8 ; A vs C: +9.8% and -1.0%
