# selected_v2 checks

## Check 1: spot-check 10 plotted values

| figure | plotted | source value | source | result |
|---|---|---|---|---|
| Fig1_teaser | 67 | 67 | s4_B3.md n20 COVEX | PASS |
| Fig1_teaser | 25 | 25 | s4_B3.md n20 mooncake-v3 | PASS |
| Fig1_teaser | -3 | -3 | s4_B3.md n20 llf | PASS |
| S6_3_fleet | 91 | 91 | n32_main_s4.md COVEX | PASS |
| S6_4_deadline | 31 | 31 | s4_B7.md L5 mooncake-v3 | PASS |
| A1_half_memory | 11 | 11 | s4_B4.md llf half memory | PASS |
| S6_5_outage | 32 | 32 | s4_B5.md outage mooncake-v3 | PASS |
| S6_7_live | 56.0 | 56 | live_latency_sweep.csv | PASS |
| M4_imposed_delay_by_rebuild_shape | 13.561675000000001 | 13.6 | committed ENG1c via old M4 caption 13.6 s | PASS |
| BG1_accuracy_by_type | 0.5362318840579711 | 0.54 | old M1 caption 54% (round to 2 decimals) | PASS |

Check 1: PASS

## Check 2: legends

Each legend box was measured at save time against every axes box, every other legend and the figure edge, and every PNG was also viewed. Overlaps found: 0; legends outside the figure: 0.

Check 2: PASS (the measurement compares legend boxes with axes boxes, labels outside axes were checked by eye)

## Check 3: bold COVEX (ours), forbidden terms, no answers


Check 3: PASS (15 figures)

## Check 4: fonts

```
Fig1_teaser
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
CTZOLV+LibertinusSerif-Bold          CID Type 0C (OT)  Identity-H       yes yes yes     15  0
DSUUJD+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     22  0
GMWJKG+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     29  0
```
```
S6_5_outage
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
BRKSFC+LibertinusSerif-Bold          CID Type 0C (OT)  Identity-H       yes yes yes     19  0
FUBYBW+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     26  0
GMWJKG+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     33  0
```
```
A2_policy_timeline
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
CKUTHS+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     16  0
EBMHYW+LibertinusSerif-Regular       CID Type 0C (OT)  Identity-H       yes yes yes     23  0
```
Check 4: PASS

## .pgf of Fig1_teaser

\cite keys present in the .pgf text: ['chen2024frugalgpt,aggarwal2024automix', 'mok1983llf', 'qin2025mooncake']

