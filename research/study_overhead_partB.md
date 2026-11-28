PER-CELL (tok = uncached prompt tokens = prompt_tokens - cached_tokens; gpu_s at 5600 tok/s; HB = harness-bound flag; MARG = D346 MARGINAL)
fam | setting | s | HB | allTok | Qtok | nonQ tok (share) | pieceNew | pieceRe | touch(n,tok) | whole | gpu_s_nonQ@5600 (@4500) | waste lo..hi tok (share all) | rss MB | kvpeak/hostpeak/cap | engLocal ratio
F0(cand-tl-sync) n20_c3_outage 4 ok 4264597 2998357 1266240 (29.7%) 315580 847265 (3607,103395) 0 226 (281) 828029..1224477 (19.4..28.7%) 134.4 64973/70114/62944 1.000
F0(cand-tl-sync) n20_c3_outage 5 ok 4083396 3397330 686066 (16.8%) 311549 346797 (4687,27720) 0 123 (152) 424130..665970 (10.4..16.3%) 136.2 64965/63699/62944 1.000
F0(cand-tl-sync) n20_c3_outage 6 ok 4252545 2897387 1355158 (31.9%) 343050 867389 (2623,144719) 0 242 (301) 905373..1301325 (21.3..30.6%) 133.9 64122/93098/62944 1.001
KVFlow n16_1x 4 SAT 7068426 6960813 107613 (1.5%) 0 0 (0,0) 107613 19 (24) 53848..104424 (0.8..1.5%) 142.7 0/392110/62944 -
KVFlow n16_1x 5 MARG 6791227 6708017 83210 (1.2%) 0 0 (0,0) 83210 15 (18) 24985..79257 (0.4..1.2%) 142.4 0/367556/62944 -
KVFlow n16_1x 6 MARG 6574253 6528799 45454 (0.7%) 0 0 (0,0) 45454 8 (10) 15926..32214 (0.2..0.5%) 142.7 0/276194/62944 -
KVFlow n16_1x 7 SAT 6686208 6507332 178876 (2.7%) 0 0 (0,0) 178876 32 (40) 149740..176844 (2.2..2.6%) 141.7 0/541234/62944 -
LMCache n16_1x 4 ok 6888468 6106249 782219 (11.4%) 0 0 (0,0) 782219 140 (174) None..None (-..-%) 140.9 None/None/None -
LMCache n16_1x 5 MARG 7330719 6518238 812481 (11.1%) 0 0 (0,0) 812481 145 (181) None..None (-..-%) 140.9 None/None/None -
LMCache n16_1x 6 ok 6648773 5819583 829190 (12.5%) 0 0 (0,0) 829190 148 (184) None..None (-..-%) 141.1 None/None/None -
LMCache n16_1x 7 MARG 7189321 6456146 733175 (10.2%) 0 0 (0,0) 733175 131 (163) None..None (-..-%) 142.4 None/None/None -
Mooncake n16_1x 4 SAT 6796549 6796549 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 141.6 None/None/None -
Mooncake n16_1x 5 SAT 7141019 7141019 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 142.6 None/None/None -
Mooncake n16_1x 6 SAT 6182825 6182825 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 144.8 None/None/None -
Mooncake n16_1x 7 ok 5428348 5428348 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 146.5 0/0/62944 -
Mooncake n16_halved 4 ok 5758159 5758159 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 150.4 0/0/31472 1.002
Mooncake n16_halved 5 ok 5661669 5661669 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 150.8 0/0/31472 1.003
Mooncake n16_halved 6 ok 5777468 5777468 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 151.2 0/0/31472 1.003
Mooncake n16_halved 7 ok 5484932 5484932 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 151.3 0/0/31472 1.006
Mooncake n16_halvedKVonly 4 ok 5631320 5631320 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 149.6 0/0/31472 1.006
Mooncake n16_halvedKVonly 5 ok 5548936 5548936 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 149.9 0/0/31472 1.000
Mooncake n16_halvedKVonly 6 ok 5585861 5585861 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 150.9 0/0/31472 1.007
Mooncake n16_halvedKVonly 7 ok 5422322 5422322 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 150.2 0/0/31472 1.000
Mooncake n20_c3 4 ok 3931279 3931279 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 136.1 0/0/62944 1.000
Mooncake n20_c3_outage 4 ok 3931795 3931795 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 137.8 0/0/62944 1.009
Mooncake n20_c3_outage 5 ok 3766140 3766140 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 138.3 0/0/62944 1.007
Mooncake n20_noC3 4 SAT 4630470 4630470 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 160.2 None/None/None 0.685
Mooncake n24_noC3 4 NO REQUEST LOG
Mooncake n32_c3 4 SAT 7083121 7083121 0 (0.0%) 0 0 (0,0) 0 0 (0) 0..0 (0.0..0.0%) 164.6 None/None/None 0.965
WarmAllLRU n16_1x 4 SAT 6714165 6151799 562366 (8.4%) 189820 372546 (0,0) 0 100 (125) 427812..546036 (6.4..8.1%) 141.3 None/None/None -
WarmAllLRU n16_1x 5 SAT 7083374 6139172 944202 (13.3%) 257221 686981 (0,0) 0 169 (210) 879539..940211 (12.4..13.3%) 138.6 None/None/None -
WarmAllLRU n16_1x 6 SAT 6663587 5931046 732541 (11.0%) 200318 532223 (0,0) 0 131 (163) 669445..726693 (10.0..10.9%) 140.0 None/None/None -
WarmAllLRU n16_1x 7 SAT 4551571 1932959 2618612 (57.5%) 270160 2348452 (0,0) 0 468 (582) 2554473..2617641 (56.1..57.5%) 136.8 None/None/None -
WarmAllLRU-reactive n16_1x 4 ok 5292545 4896370 396175 (7.5%) 312467 83708 (0,0) 0 71 (88) 64447..396175 (1.2..7.5%) 146.1 20480/0/62944 -
WarmAllLRU-reactive n16_1x 5 ok 5304687 4897396 407291 (7.7%) 312091 95200 (0,0) 0 73 (91) 78267..407291 (1.5..7.7%) 145.9 19987/0/62944 -
WarmAllLRU-reactive n20_noC3 4 NO REQUEST LOG
WarmAllLRU-reactive n20_noC3 5 NO REQUEST LOG
cand-tl n16_1x 4 ok 4983157 4815519 167638 (3.4%) 131096 20495 (2671,16047) 0 30 (37) 51762..127890 (1.0..2.6%) 147.8 48975/0/62944 1.000
cand-tl n16_1x 5 ok 5033272 4877268 156004 (3.1%) 134005 21489 (174,510) 0 28 (35) 65472..124592 (1.3..2.5%) 147.2 46927/0/62944 1.000
cand-tl n16_1x 6 ok 4995906 4852006 143900 (2.9%) 128572 14104 (408,1224) 0 26 (32) 53349..127093 (1.1..2.5%) 148.5 40057/0/62944 1.000
cand-tl n16_1x 7 ok 5045761 4888896 156865 (3.1%) 141789 1389 (2211,13687) 0 28 (35) 99462..140470 (2.0..2.8%) 148.3 52829/0/62944 1.000
cand-tl n16_halved 4 ok 5044087 4416545 627542 (12.4%) 145079 436119 (1862,46344) 0 112 (139) 455718..612774 (9.0..12.1%) 144.1 33373/28011/31472 1.002
cand-tl n16_halved 5 ok 4955900 4444125 511775 (10.3%) 133391 378384 (0,0) 0 91 (114) 290410..478634 (5.9..9.7%) 144.7 32349/19698/31472 1.006
cand-tl n16_halved 6 ok 4853226 4414572 438654 (9.0%) 137127 297387 (1089,4140) 0 78 (97) 224263..414711 (4.6..8.5%) 145.0 32470/14457/31472 1.003
cand-tl n16_halved 7 ok 4958608 4440967 517641 (10.4%) 145236 357583 (2044,14822) 0 92 (115) 404732..514076 (8.2..10.4%) 144.9 32107/41202/31472 1.003
cand-tl n20_c3 4 ok 4238814 3341513 897301 (21.2%) 263975 621458 (2391,11868) 0 160 (199) 538601..866105 (12.7..20.4%) 133.7 63916/33252/62944 1.000
cand-tl n20_c3 5 stub-notinlist+backlog-notinlist 1601742 1218809 382933 (23.9%) 117551 263328 (158,2054) 0 68 (85) 287957..373653 (18.0..23.3%) None None/None/None 1.008
cand-tl n20_c3 6 ok 4365511 3204652 1160859 (26.6%) 291826 839714 (1689,29319) 0 207 (258) 661446..1134870 (15.2..26.0%) 132.7 63764/29485/62944 1.000
cand-tl n20_c3_outage 4 ok 4257934 3241847 1016087 (23.9%) 274619 695987 (1363,45481) 0 181 (226) 639592..974024 (15.0..22.9%) 134.9 65958/44243/62944 1.000
cand-tl n20_c3_outage 5 ok 4128938 3293056 835882 (20.2%) 293297 519187 (4300,23398) 0 149 (186) 629417..806633 (15.2..19.5%) 136.3 64543/41323/62944 1.000
cand-tl n20_c3_outage 6 ok 4207866 3216121 991745 (23.6%) 276233 701784 (1197,13728) 0 177 (220) 674498..939346 (16.0..22.3%) 135.4 65809/24908/62944 1.000
rung3 n16_1x 4 ok 5088654 4922020 166634 (3.3%) 130083 20495 (2674,16056) 0 30 (37) 41864..127896 (0.8..2.5%) 145.5 48975/0/62944 1.000
rung3 n16_1x 5 ok 5074397 4917936 156461 (3.1%) 131088 24857 (172,516) 0 28 (35) 58910..124030 (1.2..2.4%) 145.5 44758/0/62944 1.002
rung3 n16_1x 6 ok 5085996 4929228 156768 (3.1%) 132557 22960 (413,1251) 0 28 (35) 49620..137332 (1.0..2.7%) 146.3 40662/0/62944 1.002
rung3 n16_1x 7 ok 5055018 4897496 157522 (3.1%) 142512 1389 (2205,13621) 0 28 (35) 81433..137385 (1.6..2.7%) 146.4 52829/0/62944 1.000
rung3 n16_halved 4 NO REQUEST LOG
rung3 n16_halvedKVonly 4 ok 5077021 4896848 180173 (3.5%) 130769 35186 (2380,14218) 0 32 (40) 44812..154236 (0.9..3.0%) 143.5 32470/25963/31472 1.006
rung3 n16_halvedKVonly 5 MARG 5042591 4880670 161921 (3.2%) 136561 24841 (173,519) 0 29 (36) 41842..129026 (0.8..2.6%) 144.1 32470/18674/31472 1.008
rung3 n16_halvedKVonly 6 ok 5025143 4868600 156543 (3.1%) 132646 22720 (391,1177) 0 28 (35) 49066..137098 (1.0..2.7%) 145.4 32470/21625/31472 1.000
rung3 n16_halvedKVonly 7 ok 4975378 4818282 157096 (3.2%) 142512 1389 (2107,13195) 0 28 (35) 81007..136959 (1.6..2.8%) 144.5 32768/24697/31472 1.000
rung3 n20_c3 4 ok 4477928 3137530 1340398 (29.9%) 299379 993958 (2152,47061) 0 239 (298) 991171..1251091 (22.1..27.9%) 157.4 64084/46738/62944 1.001
rung3 n20_c3 5 ok 4454049 3295836 1158213 (26.0%) 306651 829971 (3353,21591) 0 207 (257) 859344..1111856 (19.3..25.0%) 159.1 64391/51051/62944 1.001
rung3 n20_c3 6 ok 4517516 3162928 1354588 (30.0%) 305035 1019281 (1078,30272) 0 242 (301) 1019893..1274245 (22.6..28.2%) 158.3 64779/35660/62944 1.000
rung3 n20_c3_outage 4 ok 4376073 3320395 1055678 (24.1%) 274751 739955 (2082,40972) 0 189 (235) 796478..1019214 (18.2..23.3%) 160.9 64900/48845/62944 1.000
rung3 n20_c3_outage 4 ok 4478228 3166505 1311723 (29.3%) 305607 920913 (2115,85203) 0 234 (291) 1001714..1229810 (22.4..27.5%) 160.0 63876/52252/62944 1.000
rung3 n20_c3_outage 5 ok 4285955 3297325 988630 (23.1%) 291744 661238 (2588,35648) 0 177 (220) 741086..913582 (17.3..21.3%) 161.5 66560/46952/62944 1.000
rung3 n20_c3_outage 6 ok 4300309 3270942 1029367 (23.9%) 286956 690841 (1189,51570) 0 184 (229) 690333..960477 (16.1..22.3%) 161.5 64723/42434/62944 1.001
rung3 n24_c3 4 ok 4784463 3077649 1706814 (35.7%) 376149 1306957 (398,23708) 0 305 (379) 1371118..1675566 (28.7..35.0%) 161.8 64385/50297/62944 1.001
rung3 n32_c3 4 ok 5461366 2715168 2746198 (50.3%) 500741 2219711 (248,25746) 0 490 (610) 2246361..2717241 (41.1..49.8%) 186.8 65775/70352/62944 1.000
rung3 n32_c3_outage 4 MARG 5408353 3016678 2391675 (44.2%) 444644 1947001 (2,30) 0 427 (531) 2160009..2354569 (39.9..43.5%) 191.0 65536/64512/62944 1.002

AGGREGATE by family x setting (HEADLINE-ELIGIBLE cells only: not stub, not SATURATED, backlog<=40; MARGINAL kept and counted); mean over seeds [min..max]
fam | setting | n | allTok | nonQ tok | nonQ share % | piece new | piece re-prefill | touch tok | nonQ gpu_s@5600 | waste_lo tok | waste_lo % all | waste_hi % all | waste_lo % of housekeeping | rss MB | kv peak tok | host peak
F0(cand-tl-sync) n20_c3_outage 3 4200179[4083396..4264597] 1102488[686066..1355158] 26.1[16.8..31.9] 323393[311549..343050] 687150[346797..867389] 91945[27720..144719] 197[123..242] 719177[424130..905373] 17.0[10.4..21.3] 25.2[16.3..30.6] 64.7[61.8..66.8] 135[134..136] 64687[64122..64973] 75637[63699..93098]
KVFlow n16_1x 2 6682740[6574253..6791227] 64332[45454..83210] 1.0[0.7..1.2] 0[0..0] 0[0..0] 0[0..0] 11[8..15] 20456[15926..24985] 0.3[0.2..0.4] 0.8[0.5..1.2] 32.5[30.0..35.0] 143[142..143] 0[0..0] 321875[276194..367556]
LMCache n16_1x 4 7014320[6648773..7330719] 789266[733175..829190] 11.3[10.2..12.5] 0[0..0] 0[0..0] 0[0..0] 141[131..148] - - - - 141[141..142] - -
Mooncake n16_1x 1 5428348[5428348..5428348] 0[0..0] 0.0[0.0..0.0] 0[0..0] 0[0..0] 0[0..0] 0[0..0] 0[0..0] 0.0[0.0..0.0] 0.0[0.0..0.0] - 146[146..146] 0[0..0] 0[0..0]
Mooncake n16_halved 4 5670557[5484932..5777468] 0[0..0] 0.0[0.0..0.0] 0[0..0] 0[0..0] 0[0..0] 0[0..0] 0[0..0] 0.0[0.0..0.0] 0.0[0.0..0.0] - 151[150..151] 0[0..0] 0[0..0]
Mooncake n16_halvedKVonly 4 5547110[5422322..5631320] 0[0..0] 0.0[0.0..0.0] 0[0..0] 0[0..0] 0[0..0] 0[0..0] 0[0..0] 0.0[0.0..0.0] 0.0[0.0..0.0] - 150[150..151] 0[0..0] 0[0..0]
Mooncake n20_c3 1 3931279[3931279..3931279] 0[0..0] 0.0[0.0..0.0] 0[0..0] 0[0..0] 0[0..0] 0[0..0] 0[0..0] 0.0[0.0..0.0] 0.0[0.0..0.0] - 136[136..136] 0[0..0] 0[0..0]
Mooncake n20_c3_outage 2 3848968[3766140..3931795] 0[0..0] 0.0[0.0..0.0] 0[0..0] 0[0..0] 0[0..0] 0[0..0] 0[0..0] 0.0[0.0..0.0] 0.0[0.0..0.0] - 138[138..138] 0[0..0] 0[0..0]
WarmAllLRU-reactive n16_1x 2 5298616[5292545..5304687] 401733[396175..407291] 7.6[7.5..7.7] 312279[312091..312467] 89454[83708..95200] 0[0..0] 72[71..73] 71357[64447..78267] 1.3[1.2..1.5] 7.6[7.5..7.7] 17.7[16.3..19.2] 146[146..146] 20234[19987..20480] 0[0..0]
cand-tl n16_1x 4 5014524[4983157..5045761] 156102[143900..167638] 3.1[2.9..3.4] 133866[128572..141789] 14369[1389..21489] 7867[510..16047] 28[26..30] 67511[51762..99462] 1.3[1.0..2.0] 2.6[2.5..2.8] 43.3[30.9..63.4] 148[147..148] 47197[40057..52829] 0[0..0]
cand-tl n16_halved 4 4952955[4853226..5044087] 523903[438654..627542] 10.6[9.0..12.4] 140208[133391..145236] 367368[297387..436119] 16326[0..46344] 94[78..112] 343781[224263..455718] 6.9[4.6..9.0] 10.2[8.5..12.1] 64.7[51.1..78.2] 145[144..145] 32575[32107..33373] 25842[14457..41202]
cand-tl n20_c3 2 4302162[4238814..4365511] 1029080[897301..1160859] 23.9[21.2..26.6] 277900[263975..291826] 730586[621458..839714] 20594[11868..29319] 184[160..207] 600024[538601..661446] 13.9[12.7..15.2] 23.2[20.4..26.0] 58.5[57.0..60.0] 133[133..134] 63840[63764..63916] 31368[29485..33252]
cand-tl n20_c3_outage 3 4198246[4128938..4257934] 947905[835882..1016087] 22.6[20.2..23.9] 281383[274619..293297] 638986[519187..701784] 27536[13728..45481] 169[149..181] 647836[629417..674498] 15.4[15.0..16.0] 21.6[19.5..22.9] 68.8[62.9..75.3] 136[135..136] 65437[64543..65958] 36825[24908..44243]
rung3 n16_1x 4 5076016[5055018..5088654] 159346[156461..166634] 3.1[3.1..3.3] 134060[130083..142512] 17425[1389..24857] 7861[516..16056] 28[28..30] 57957[41864..81433] 1.1[0.8..1.6] 2.6[2.4..2.7] 36.5[25.1..51.7] 146[146..146] 46806[40662..52829] 0[0..0]
rung3 n16_halvedKVonly 4 5030033[4975378..5077021] 163933[156543..180173] 3.3[3.1..3.5] 135622[130769..142512] 21034[1389..35186] 7277[519..14218] 29[28..32] 54182[41842..81007] 1.1[0.8..1.6] 2.8[2.6..3.0] 33.4[24.9..51.6] 144[144..145] 32544[32470..32768] 22740[18674..25963]
rung3 n20_c3 3 4483164[4454049..4517516] 1284400[1158213..1354588] 28.6[26.0..30.0] 303688[299379..306651] 947737[829971..1019281] 32975[21591..47061] 229[207..242] 956803[859344..1019893] 21.3[19.3..22.6] 27.0[25.0..28.2] 74.5[73.9..75.3] 158[157..159] 64418[64084..64779] 44483[35660..51051]
rung3 n20_c3_outage 4 4360141[4285955..4478228] 1096350[988630..1311723] 25.1[23.1..29.3] 289764[274751..305607] 753237[661238..920913] 53348[35648..85203] 196[177..234] 807403[690333..1001714] 18.5[16.1..22.4] 23.6[21.3..27.5] 73.5[67.1..76.4] 161[160..162] 65015[63876..66560] 47621[42434..52252]
rung3 n24_c3 1 4784463[4784463..4784463] 1706814[1706814..1706814] 35.7[35.7..35.7] 376149[376149..376149] 1306957[1306957..1306957] 23708[23708..23708] 305[305..305] 1371118[1371118..1371118] 28.7[28.7..28.7] 35.0[35.0..35.0] 80.3[80.3..80.3] 162[162..162] 64385[64385..64385] 50297[50297..50297]
rung3 n32_c3 1 5461366[5461366..5461366] 2746198[2746198..2746198] 50.3[50.3..50.3] 500741[500741..500741] 2219711[2219711..2219711] 25746[25746..25746] 490[490..490] 2246361[2246361..2246361] 41.1[41.1..41.1] 49.8[49.8..49.8] 81.8[81.8..81.8] 187[187..187] 65775[65775..65775] 70352[70352..70352]
rung3 n32_c3_outage 1 5408353[5408353..5408353] 2391675[2391675..2391675] 44.2[44.2..44.2] 444644[444644..444644] 1947001[1947001..1947001] 30[30..30] 427[427..427] 2160009[2160009..2160009] 39.9[39.9..39.9] 43.5[43.5..43.5] 90.3[90.3..90.3] 191[191..191] 65536[65536..65536] 64512[64512..64512]

HARNESS-BOUND / EXCLUDED CELLS:
  cand-tl n20_c3 5 stub-notinlist+backlog-notinlist NA 
  rung3 n16_halved 4 stub-notinlist+nolog NA 
  KVFlow n16_1x 4 SAT SATURATED lag>=5
  KVFlow n16_1x 7 SAT SATURATED lag>=5
  Mooncake n16_1x 4 SAT SATURATED lag>=5+ft2>=10
  Mooncake n16_1x 5 SAT SATURATED lag>=5
  Mooncake n16_1x 6 SAT SATURATED lag>=5
  Mooncake n20_noC3 4 SAT SATURATED crash-signature+lag>=5+ft2>=10
  Mooncake n24_noC3 4 SAT+nolog SATURATED crash-signature+lag>=5+ft2>=10
  Mooncake n32_c3 4 SAT SATURATED crash-signature+lag>=5+ft2>=10
  WarmAllLRU-reactive n20_noC3 4 SAT+nolog SATURATED lag>=5+ft2>=10
  WarmAllLRU-reactive n20_noC3 5 SAT+nolog SATURATED lag>=5+ft2>=10
  WarmAllLRU n16_1x 4 SAT SATURATED lag>=5
  WarmAllLRU n16_1x 5 SAT SATURATED lag>=5+ft2>=10
  WarmAllLRU n16_1x 6 SAT SATURATED lag>=5+ft2>=10
  WarmAllLRU n16_1x 7 SAT SATURATED lag>=5+ft2>=10

METHOD NOTES
- Source: git origin/main committed cells only (frozen_test/runs/<cell>/), dev seeds s4-s7. Extracted copies under overheadB/cells/. Script an.py (per cell) and agg.py (aggregate). tables.csv = per-cell (all columns), aggregate.csv = family x setting means.
- Prefill per request = prompt_tokens - cached_tokens from request.jsonl.gz (sum over rows with prompt_tokens; abandoned rows have none). Cross-check: sum equals engine vllm local_compute (host_counters_d211.log last line) within 0.96-1.009 in 47 of 48 cells that have engine counters (the exception, saturated mooncake n20 noC3, 0.68: excluded); no engine counters in kvflow, warm-all, lmcache cells.
- Request kind: booking.jsonl.gz kind (monitor, recall, touch, piece) where present; else decision.jsonl.gz decision_id -> kind (release_monitor/recall/piece/whole, touch); lmcache has neither: 'question_unk' (opportunity_id set) and 'housekeeping_unk' (opportunity_id None). Housekeeping == opportunity_id is None in every classified cell (0 mismatches).
- GPU-s: tokens / 5600 tok/s (PREFILL_TOK_S["32BI"], baselines/costs.py, StudyD7 saturated, the coordinator's own pricing); slow bound 4500 tok/s (COLD_PREFILL_TOK_S at 11k; 3800 at 28k). No committed rate exists for Qwen3-VL-32B-Instruct specifically beyond these 32B-class StudyD7/RH5 values (cost_matrix.csv holds only qwen7b/qwen3b rows). Coordinator budget_spent_gpu_s runs 3 to 7 percent above my all-prefill@5600 (cand-tl n16 1x: 915-932 vs 890-901). Per-request fixed overhead and decode are not charged here.
- pieces: uncached split into new increment (min(uncached, piece_tokens)=state built) and re-prefill excess (piece issued onto an evicted prefix re-prefills the whole prefix: 'piece 4961/0').
- touches: a resident touch costs ~6-15 uncached tokens; touch_cold = uncached >200.
- WASTE (reconstruction; not logged): per robot session, in t_submit order, pending housekeeping uncached tokens accrue; at the next robot recall with cached_tokens c, used=min(pending,c) (waste_lo = pending-c if positive; waste_hi = all pending if c<pending); leftover at last event = session-end waste. Logged: coordinator counters evicted (policy-side placement evictions, 0 to 33 per cell) and per-request cached_tokens; NOT logged: engine-side LRU eviction events. Limits: c includes older cached prefix so waste_lo is a LOWER bound; a recall whose prefix hit is partial may be reused by a later recall; sessions with no recall in the 1200 s window count fully as waste though a later question might come.
- catch-up (F0): catchup_emitted (41 or 193) are released as ordinary piece requests and are not separable in request.jsonl; catchup_est_tok = emitted x mean piece-new tokens (estimate, upper-bound-ish).
- engine_resync: pb_resyncs 5.6k-10k per cell are belief-side reads of telemetry; no request/prefill is emitted by them, GPU tokens = 0 (count only). HOLD_BACK: state_chosen_HOLD_BACK 1-15 per cell, enacts no request (0 tokens). WARM: session_KEEP_GPU_WARM == touches (touch request is how warmth is enacted; equals touch_issued, plus 'state_action' decisions that were KEEP). RELOAD: touch_issued_host 0-1 per cell; engine-level host->GPU reload (vllm external_kv_transfer tokens, 1.2M-2.6M tokens/cell, 0.3-0.7 TB at 262,144 B/token, about 6-15 s of transfer at ~48 GB/s) is not attributable to housekeeping requests and is NOT counted in prefill.
