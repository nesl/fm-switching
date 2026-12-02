# selected_v4 (paper layout rows)

Each figure is one editable .pgf (matplotlib PGF backend, acmart fonts) with .pdf and .png previews, .rows.json and a placeholder .caption.txt of at most two sentences. Paper preamble needed: `\usepackage{pgf}` and `\providecommand\mathdefault[1]{#1}`. No figure is scaled in LaTeX and none has rasterized side files. The full method captions, cell names, seeds and caveats that used to sit in the captions are below and in the `notes` of each .rows.json.

| file | position | width x height (in) | \input line |
|---|---|---|---|
| Fig01_teaser | Fig 1, §1 | 3.33 x 3.288 | `\input{Fig01_teaser.pgf}` |
| Fig02_accuracy_ttft | Fig 2, §2.2 | 3.33 x 1.631 | `\input{Fig02_accuracy_ttft.pgf}` |
| Fig05_row_e2e_scale_deadline | row 1, §5.2 to §5.4 | 7.0 x 1.494 | `\input{Fig05_row_e2e_scale_deadline.pgf}` |
| Fig08_row_outage_efficiency_ablation | row 2, §5.5 and §5.3 | 7.0 x 1.863 | `\input{Fig08_row_outage_efficiency_ablation.pgf}` |
| Fig11_live | Fig 11, §5.7, panels (b) and (c) | 3.33 x 1.508 | `\input{Fig11_live.pgf}` |
| AppB_characterization | Appendix B, panels (a) to (c) | 7.0 x 1.675 | `\input{AppB_characterization.pgf}` |
| AppB3_ap_time | Appendix B, cited in §2.2 for the alert numbers | 3.33 x 2.271 | `\input{AppB3_ap_time.pgf}` |
| AppC1_half_memory | Appendix C | 3.33 x 2.109 | `\input{AppC1_half_memory.pgf}` |

Other files: LAYOUT.md (heights with captions), CHECKS.md, GALLERY.pdf and test/ (the compiled acmart sigconf 10pt test document with lorem ipsum body text), hold/ (Fig03, AppC2 and AppC3 as built in v3, not in the gallery), extras/ (cumulative outage variant, Fig02a alert variant, cold-share rows).

## Per-figure details

### Fig01_teaser
- seeds: [4], origin/main sha f772cfc34, 15 source cells listed in the rows.
- bars drawn: 13 (the label list); missing arms at n20 (not drawn, not zero): none
- extra cells at the floor, in rows.json, not drawn: ['mooncake', 'mooncake-v2-dedup']
- negative gains drawn at zero, true values in rows.json: ['AttentionStore', 'EDF', 'EDF + feasibility', 'SimpleStream', 'StreamScout', 'ECO-LLM', 'LMCache', 'KVFlow', 'Always-cloud FCFS', 'LLF']
- bar pitch 0.19 in so that 13 bars of 10 pt text fit
- legend is a single row under the x axis (Stateful and Stateless baseline), so it cannot meet any value label for any number of arms
- method caption: x

### Fig02_accuracy_ttft
- seeds: [4], origin/main sha f772cfc34, 0 source cells listed in the rows.
- the three groups of panel (a) come from three different studies (recall from the long-history device and cloud runs, alert from StudyEARLY1, assistance from the oracle table); the alert bars have 95 percent bootstrap intervals in early1_results.json
- panel (b) is a line plot with y limits from the data padded by 8 percent and the 3 s deadline line included, lower limit kept at 0 (data minimum 0.15 s), the tick label 3s marks the deadline
- data span fraction of the plot height: {'Fig02_b': 0.912}
- panel letter corners: {'Fig02_a': 'top-left with white box', 'Fig02_b': 'top-left with white box'}
- method caption: Why history and warm state matter. Panel (a) shows accuracy for recall with the device's recent window against the cloud's full history on 69 long-history questions, for alert as average precision at 0.5 s before the event, and for assistance on the 730 evaluation questions of the workload. Panel (b) shows the first-token time against the history length for a cold prefix that must be rebuilt, a prefix held warm in GPU memory, and one restore from host memory at 11k tokens, with the 3 s recall deadline marked. These are committed measurements and not system runs.

### Fig05_row_e2e_scale_deadline
- seeds: [4], origin/main sha f772cfc34, 32 source cells listed in the rows.
- fleet sizes with a negative gain: [20, 24]
- panel (a) log axis; the confidence cascade line ends at minute 12.5 because no request submitted after that minute received a first token before the run ended
- y limits are the data range padded by 8 percent, panel (b) keeps 0 as its lower limit because LLF points are drawn at zero
- data span fraction of the plot height: {'Fig05_a': 0.862, 'Fig05_b': 0.926, 'Fig05_c': 0.862, 'Fig05_d': 0.862}
- panel letter corners: {'Fig05_a': 'top-left', 'Fig05_b': 'top-left', 'Fig05_c': 'top-left', 'Fig05_d': 'middle-right'}
- method caption: End-to-end behaviour, scaling and deadlines. Panel (a) shows the median first-token time of cloud requests in each minute on a 32-device fleet on a log axis with the 1 s alert and 3 s recall deadlines marked on the axis. Panel (b) shows the gain, the additional correct responses over device-only, as the fleet grows from 16 to 32 devices, with gains below the device-only configuration drawn at zero (LLF at 20 and 24 devices). Panel (c) shows the median first-token time against the fleet size with the same deadline lines. Panel (d) shows the gain on 16 devices as the recall deadline is relaxed, with the deployed 3 s deadline dotted. Single seed.

### Fig08_row_outage_efficiency_ablation
- seeds: [4, 5, 7], origin/main sha f772cfc34, 28 source cells listed in the rows.
- panel (a) is seed 4 only; panels (b) and (c) use seeds 4, 5 and 7
- the segment categories of panel (b) are a second line of the shared legend row, group labels are the tick labels 16 and 32 under the x label Number of devices
- data span fraction of the plot height: {'Fig08_a': 0.862}
- panel letter corners: {'Fig08_a': 'top-left', 'Fig08_b': 'top-left', 'Fig08_c': 'top-left'}
- method caption: Outage, prefill efficiency and ablation. Panel (a) shows the gain, the additional correct responses over device-only, in each 30 s window of the 20-device outage run, where 14 recall devices lose their link from 622 s to 922 s. Panel (b) shows the prefill tokens offered to the engine on 16 and 32 devices as the mean over seeds 4, 5 and 7, with the per-seed range on the total, where the segments are on time, late or unused, and evidence preparation. Panel (c) shows the share of prompt tokens served from the cache. Panel (d) is reserved for the ablation. The tokens are engine-reported and the confidence cascade exhausted its 1,200 GPU-second harness budget at 32 devices on every seed.

### Fig11_live
- seeds: [4], origin/main sha f772cfc34, 12 source cells listed in the rows.
- the 44.8 ms tick is labelled 45 for width
- y limits are the data range padded by 8 percent, the legend row is set at 9.5 pt to fit the column
- data span fraction of the plot height: {'Fig11_b': 0.862, 'Fig11_c': 0.862}
- panel letter corners: {'Fig11_b': 'middle-left', 'Fig11_c': 'bottom-left'}
- method caption: Live testbed against the emulated network at three round-trip times on a 16-device fleet. For each system the solid line joins the live runs and the dashed line joins the emulated runs of the same cells, with one translucent band between them. Panel (b) shows the gain, the additional correct responses over device-only, and panel (c) shows alert attainment. Single seed.

### AppB_characterization
- seeds: [4], origin/main sha f772cfc34, 0 source cells listed in the rows.
- panel (c) legend reads Delay imposed on others and Rebuild time (series names in rows.json are the v3 names); panel (b) 3 s line is the recall deadline; panel (b) y limits are the data range padded by 8 percent
- data span fraction of the plot height: {'AppB_b': 0.862}
- panel letter corners: {'AppB_a': 'top-left', 'AppB_b': 'top-left', 'AppB_c': 'top-right'}
- method caption: Workload characterization from committed measurements. Panel (a) shows accuracy on 69 long-history questions with the recent window and with full history, rising from 16% to 41% on the device and from 26% to 54% on the cloud. Panel (b) shows accuracy against first-token time, where a cold device pays 6.63 s with full history against the 3 s recall deadline and a warm recent window responds in 0.21 s. Panel (c) shows the delay a rebuild imposes on other jobs, a median of 13.6 s for a monolithic prefill against 3.0 s for 1024-token pieces. These are committed measurements.

### AppB3_ap_time
- seeds: [4], origin/main sha f772cfc34, 0 source cells listed in the rows.
- method caption: Alert average precision against the time before the event for the cloud model and the device model on the same 300 driving clips at 2 frames per second, with 95 percent bootstrap intervals over source videos. This is a committed model-level measurement and not a system run. The cloud model has the higher average precision at every horizon.

### AppC1_half_memory
- seeds: [4, 5, 7], origin/main sha f772cfc34, 24 source cells listed in the rows.
- mean of seeds 4, 5 and 7 with the per-seed minimum to maximum range as whiskers
- per-seed gains recomputed with figdata.cell_core from the n16 half-memory (B4) and full-memory (B1) cells and equal the s4, s5 and s7 B4 and B1 reports to the unit
- half memory means a 31,488 token KV pool and a 13.5 GiB host tier; the full-memory bars are the n16 1x cells of the same three seeds from B1
- cell choice: seed-7 half-memory cand-tl cell has no _d356 suffix; the full-memory COVEX cell of seed 4 is the _qp_actionfix cell, of seeds 5 and 7 the _qp_d356 cells; mooncake-v3 of seed 4 is the reused cell
- method caption: x

## Open issues

- The n20 teaser cells beyond COVEX, Mooncake, Confidence cascade, LLF and SimpleStream are not run, so Fig 1 shows five arms and names the missing ones in the note above. Add their cell names to experiments/analysis/figures/selected_v4/cells_extra/teaser_n20.cells.txt and rebuild, no code change.
- Axis ranges set to leave a free corner for legends (no value changed): Fig 2 (b) 0 to 8.5 s, Fig 8 (b) 0 to 7.5 M tokens.

## v4.8 layout pass

- Y ranges of line panels come from the plotted data (lines, bands, error bars, markers) padded by 8 percent. Bar panels keep 0. Fig05 (b) keeps 0 as its lower limit because LLF points are drawn at zero. Fig02 (b) keeps 0 as its lower limit (data minimum 0.15 s) and includes the 3 s line. The fraction of the plot height spanned by the data is recorded per panel in each rows.json notes.
- Plot boxes are set explicitly and are equal within the Fig05 and Fig08 rows (aspect 1.65 and 1.8), about 1.6 in Fig02 (b) and Fig11. Heights follow from the boxes.
- Panel letters are inside the axes, top-left where nothing is under them, otherwise another corner (recorded in rows.json notes) or a white box (Fig02 (a) and (b)).
- Legends are compact horizontal rows above the panels. Fig08 has a second row with the categories of panel (b), so the in-bar labels are gone. The group labels of Fig08 (b) and (c) are the tick labels 16 and 32 under the x label Number of devices. The y labels are single line. Fig05 (a) and (c) tick labels are 1s, 10s and 100s, and the 1 s and 3 s deadlines are in the legend row. Fig02 (b) tick labels carry s, so the 3s tick marks the deadline.
- Fig 11 legend row is set at 9.5 pt to fit the column. The gain label is Gain (responses) and the captions define it.

## Fig 1 (n20 teaser, seeds 4, 5 and 7)

- 13 bars from the label list (Mooncake is mooncake-v3), bar = mean over seeds 4, 5 and 7 of the gain over device-only, whisker = the per-seed minimum to maximum (not a confidence interval). Each gain is from one committed n20 cell per seed and arm (the five B3 cells and the ten teaser cells, listed per seed in the rows.json notes and in `cells_extra/b3a_n20.cells.txt` and `cells_extra/teaser_n20.cells.txt`), scored with `figdata.cell_core` through the guard, all 45 cells valid. The build fails if any per-seed gain differs from `research/d356_reports/n20_teaser_3seed.md` by one unit or any mean by more than 0.05. They all equal it (COVEX +67, +34, +59, mean +53.3; Mooncake +25, +22, +18, mean +21.7; Confidence cascade +17, +1, +30, mean +16.0; AttentionStore -1, -1, 0; LLF -3, -2, -1; the other nine baselines -2 on every seed).
- The arrow reads 2.5 times, the ratio of the three-seed means 53.3 / 21.7 = 2.46 (COVEX over the best baseline by mean). It is a ratio of means. At n20 the 95 percent intervals of COVEX [+10.6, +96.1] and mooncake-v3 [+12.9, +30.4] overlap, so the caption claims only the largest mean gain and not a separated difference.
- Negative or zero means are drawn at zero with the true values as labels and in rows.json (panel a holds the per-seed gains, the summary is the mean). The two extra cells at the floor, mooncake (D356 original port) and mooncake-v2-dedup (-2 on every seed), are not in the label list and are not drawn, they are in rows.json as panel extra.
- The bars are sorted by the three-seed mean. Bar pitch 0.19 in, legend as one row under the x axis. The earlier seed-4-only version (2.7 times, 67 against 25) is kept as `extras/Fig01_teaser_seed4`.

## Appendix figures (v4.9)

- **AppC_all_baselines (Fig C.1)**: Fig 1 style bars at 32 devices, COVEX and the 12 distinct baselines sorted by the three-seed mean gain (the two older Mooncake ports are not drawn and are in rows.json as panel extra). The mean and the two-sided 95 percent Student-t interval (t = 4.303, half-width t s / sqrt(3) over the three seed gains) are recomputed from the committed n32 main cells with `figdata.cell_core`, and the build fails if any per-seed gain, mean or interval differs from `research/d356_reports/n32_main_3seed.md`. They all equal it (per-seed to the unit, mean and interval to 0.1). Baselines at exactly the same gain on all three seeds have zero-width intervals because they sit at the device-only floor on every seed, which is not an exact measurement. Negative means are drawn at zero with their true values in rows.json. eco-llm-slo cells are the seed-4 re-run on the fixed harness tree, the seed-5 `_rerun` cell (the first seed-5 cell crashed) and the seed-7 cell. Stateful baselines are dark grey (Mooncake, LMCache, KVFlow, AttentionStore) and the other eight light grey, labels and cite keys as in Fig 1.
- **AppC1_half_memory (Fig C.2)**: rebuilt with seeds 4, 5 and 7, mean bars with the per-seed minimum to maximum range as whiskers, full memory (n16 1x cells of B1) and half memory (n16 half-memory cells of B4, 31,488 token KV pool and 13.5 GiB host tier). The per-seed gains are recomputed with `figdata.cell_core` and equal the s4, s5 and s7 B1 and B4 reports to the unit (the build fails otherwise). Cell choices (`cells_extra/appc1_s57.cells.txt`): seed-7 half-memory COVEX cell has no `_d356` suffix, the seed-4 full-memory COVEX cell is `_qp_actionfix`, the seed 5 and 7 full-memory COVEX cells are `_qp_d356`, mooncake-v3 at seed 4 is the reused cell. Values: COVEX 43 against 24 at full memory and 35 against 24 at half memory.
- **AppC2_policy_timeline (Fig C.3)**: the held one-window n32 seed-4 timeline (window 700 s to 880 s, chosen device, same rule), moved out of `hold/` into this folder (the held copy stays as it is). Same data: all 170 rows equal the held version. Lanes are separate axes of equal height with single-line horizontal labels, panel letters inside, 9.5 pt text, legends inside the lanes, event lines stop below the legends in lanes (a) to (c). The 3 s deadline is the dashed line and the 3s tick. Panels are in `panels/AppC2_a` to `AppC2_e`.

## v4.11 (taller plot boxes, no value changes)

- The v4.8 plot boxes were too short, so they are now set by height. Fig05 row and Fig08 row boxes are 1.15 in tall (1.17 and 1.33 in wide) and equal across the row, Fig02 boxes are 1.20 in tall (1.13 and 1.10 in wide) and AppB boxes are 1.30 in tall. Line plot y ranges stay tight to the data.
- Fig08 row has one legend row. The categories of panel (b) are direct labels in the bars as in v4.5 (on time, late or unused, prep. with a leader line), panel (d) is still the placeholder.
- Fig02 has one legend row above the panels (Device VLM (4B), Cloud VLM (32B)) and the host-offload key is back inside panel (b) at the top left (three entries in one row do not fit the 3.33 in column), with the y axis of (b) extended to leave room for it. The panel letter (b) moved to the top right.
- AppB (b) has its marker explanation in one legend row above the panel.
- Fig 1 and Fig 11 are unchanged.

## v4.12 Fig 8 panel (d), the ablation (n32, seeds 4, 5 and 7)

- **What is drawn.** X ticks are the three variants Base (covex-v6-base, the floor), + Evidence (covex-v6-fair-final) and COVEX (cand-tl `_qp`, bold, shortened from COVEX (ours) for width). Each variant has a Full memory bar (solid COVEX blue) and a Half memory bar (light blue with hatch), legend Full and Half inside the panel. Bars are the three-seed means of the gain over the device-only floor of the same seed (`figdata.cell_core`, same scorer as Fig 1) and the whiskers are the per-seed minimum to maximum, not a confidence interval. Negative values would be drawn at zero with the true values in rows.json (none occur in the bars). Mooncake (mooncake-v3) is two orange dashed lines, one at its full-memory three-seed mean (5.67) and one at its half-memory mean (6.00), with no text label because the row legend maps orange to Mooncake. The two lines are nearly equal and overlap. The seed-4 half-memory Mooncake gain is -1, stored as the true value in rows.json (panel d). The "+ Evidence" tick label is lowered by one line because the ticks are only 0.4 in apart.
- **The build fails loudly** if any per-seed gain differs by even one unit from the values below.

| gain over device-only, n32 | seed 4 | seed 5 | seed 7 | mean |
|---|---|---|---|---|
| Base, full | 39 | 54 | 37 | 43.33 |
| + Evidence, full | 89 | 73 | 64 | 75.33 |
| COVEX, full | 91 | 93 | 69 | 84.33 |
| Mooncake, full | 7 | 1 | 9 | 5.67 |
| Base, half | 34 | 40 | 45 | 39.67 |
| + Evidence, half | 49 | 42 | 35 | 42.00 |
| COVEX, half | 62 | 52 | 47 | 53.67 |
| Mooncake, half | -1 | 6 | 13 | 6.00 |

- **Which groups to show (the user's rule, applied mechanically by flash, loop log entry at tip 7c37d192).** Half-memory three-seed means M_base = 39.67, M_ev = 42.00, M_covex = 53.67, and the half-memory A/A difference (mean of the absolute differences between the cand-tl `_qp` and `_qp_aa` cells over the three seeds) is (13 + 4 + 7) / 3 = 8.00. Condition 1 (M_ev > M_base) holds, 42.00 > 39.67, by 2.33. Condition 2 (M_covex > M_ev) holds, 53.67 > 42.00, by 11.67. Condition 3 (the admission step 53.67 - 42.00 = 11.67 exceeds the A/A difference 8.00) holds, by 3.67. All three hold, so panel (d) shows both the Full and the Half memory group. Caveats from the loop log: the first half-memory step is small (+2.33 on a base of about 40) and fair-final is below the floor on seed 7 (+35 against +45), and the admission step margin over the A/A difference is 3.67 from a single A/A pair per seed.
- **Provenance and caveats.** The three COVEX cells at full memory are older cells of the n32 main-table runs and their code tree is unverified. The other cells ran on harness tree c6fdb88403b1. The floor, fair-final and Mooncake cells at half memory are new. Prefix caching is enabled in all cells (the last flag wins). Half memory means a 31,472 max-model-len (honoured) and a 13.5 GiB host tier. Cell names are `<arm>_n32_s{4,5,7}_1200s_h27_3t_L3_epg_rq30_d356` for full memory (cand-tl `_qp_d356`) and `<arm>_n32_s{4,5,7}_1200s_h27_3t_kv0.5r_h0.5_L3_epg_rq30_d356` for half memory (cand-tl `..._qp_d356`), listed per cell in rows.json and in `cells_extra/ablation_n32.cells.txt`.
- **Caption.** The row caption is two sentences and carries the user's wording for (d), merged so that the row caption stays at two sentences (the user's three sentence version is split into the two clauses "where evidence management adds ..., COVEX adds ..., and dashed lines mark Mooncake").
- **Layout.** The plot boxes stay equal across the row at 1.15 in tall (1.20 in wide for the four panels now, the previous placeholder version is in `extras/Fig08_row_placeholder_v411.*` and `extras/Fig08_d_placeholder_v411.*`). The row height is unchanged at 1.86 in and the panel pgf is `panels/Fig08_d.pgf`.

## v4.13 Fig 8 panels (a) and (d)

- **Panel (a), the outage panel, rebuilt as paired bars** (replaces the time series, which is kept in `extras/Fig08_row_v412_timeseries_a.*` and `extras/Fig08_a_timeseries_v412.*`). Per system in the row's order (COVEX (ours), Mooncake, Confidence cascade, LLF): No outage is a light tint of the system colour and Outage the full colour. Each bar is the mean of seeds 4 and 7 of the gain over device-only (pooled correct by deadline minus the device-only floor of the same seed, `figdata.cell_core` through the same scorer as every other figure), with both per-seed values as black dots. Seed 5 is not used. The y axis starts at 0 and the legend No outage / Outage (neutral grey) is inside the panel. The build recomputes every cell and fails loudly on any missing or invalid cell (all sixteen cells are in rows.json panel a, the eight bar values in panel summary_a). Cells: n20, c3-11-2 mix, L3, epg, rq30, 1,200 s, `_d356` (cand-tl `_qp_d356`), outage cells with tag `out-k14-d300_evid-t6220_link` on seed 4 and `out-k14-d300_evid-t7410_link` on seed 7, no-outage cells of the same arms and seeds (`cells_extra/outage_n20.cells.txt`).
- **Values (seed 4, seed 7, mean).** COVEX no outage 51, 51, 51.0, outage 54, 32, 43.0. Mooncake no outage 37, 25, 31.0, outage 32, 27, 29.5. Confidence cascade no outage 26, 12, 19.0, outage 27, 12, 19.5. LLF no outage 19, 17, 18.0, outage 24, 19, 21.5.
- **Outage timing.** The outage (14 recall devices disconnected for 300 s) starts at 622.0 s on seed 4 and at 741.0 s on seed 7 (both from the D347 placement rule). The post-reconnection window is 278 s on seed 4 and 159 s on seed 7. Each bar pair is within one seed: the outage cell is compared with the no-outage cell of the same trace and seed, never across seeds. The user ruled the 119 s offset between the two seeds acceptable (seed variation, not a confound). The bars average two seeds with different timing.
- **Panel (d) tweaks.** The memory legend uses neutral grey swatches, Full memory (solid) and Half memory (hatched). It could not fit inside the panel at y top 100 without covering the + Evidence Full bar and its whisker, so it is appended at the right end of the row's shared legend row. X ticks are one line, Base, +Evid. and COVEX (bold), with the bars narrowed to 0.125 in each (0.30 of a group) so that the gap between +Evid. and COVEX is about 0.057 in. The y axis is 0 to 100. The Mooncake dashed lines are 1.5 pt. The panel (d) groups, rule and caveats are as in the v4.12 section.
- **Layout.** All four plot boxes are equal, 1.20 x 1.15 in. The row is 6.91 x 1.826 in. The row caption is two sentences and merges the user's (a) and (d) wording.

## v4.14 standalone panel set

- **Panels.** Every panel is a standalone pgf, pdf and png in `panels/` with its own rows.json (seeds, cells or committed sources). Within a row all plot boxes have the same height and the same distance of 0.12 in from the file top, so they align when top-aligned in LaTeX (`panels/README.md` has the sizes). The row legends are written in LaTeX (see `test/mock.tex`).
- **Fig 1.** Three-seed means, no error bars, whole-number labels (rows.json keeps the exact means), negative means as real bars left of zero, x axis 0 to 100 with a small negative range, a straight double-headed arrow from the best baseline mean to the COVEX mean with the ratio of means above it, legend inside at the lower right, x label Gain over on-device (responses) right-aligned. The box is 3.33 x 3.11 in and keeps 0.28 in free on the left for real citation numbers, which are wider than the [00] stubs.
- **Fig 2 (a)** has its legend inside the axes (y top 1.45), with the panel letter in a white box at mid left.
- **Fig 5 (b) to (d)** are means over seeds 4, 5 and 7 with per-seed minimum to maximum whiskers (negative gains drawn at zero, true values in rows.json), panel (a) stays seed 4.
- **Fig 8 (a)** (the outage panel) draws both bars in the system colour, no outage solid and outage hatched, with no dots or error bars. **Fig06_d_memory** is the AppC1 data redrawn as a row panel. **Fig08_d** is exported with the letter (a) for the Fig 7 row, and **Fig11_b** has the same plot height.
- **AppB_d** is the AppB3 data as a row panel (letter (d), no legend). AppB panels a to c were re-proportioned (plot widths 1.10, 1.15, 1.50 in) so the four AppB panels fit a row, and AppB_b is exported without its legend.
- **Mock.** `test/mock.tex` and `test/mock.pdf` (acmart sigconf 10pt), page PNGs `test/mock_page-*.png`.
- **Known failure of the 9.5 pt rule.** AppB_a to AppB_d keep the AppB text sizes (8.5 pt ticks, 9 pt labels) and AppB3_a keeps 7 pt.

## v4.15 (fix round on v4.14 before merge, styling only except the teaser data)

1. Fig01_teaser is now seed 4 only at 20 devices (ratio 2.7x), bar pitch 0.13 in, 3.33 x 2.27 in. The three-seed v4.14 teaser is kept as extras/Fig01_teaser_3seed.
2. No error bars or whiskers in Fig05 (b) to (d), Fig08 (b) to (d) and Fig06_d_memory. Fig05 (b) to (d), Fig08 (b) to (d) and Fig06_d_memory are means of seeds 4, 5, 7. Fig08 (a) is the mean of seeds 4 and 7. Fig11 (b) is not a mean over seeds (one live and one emulated run per point, seed 4); it had no error bars and its live to emulated band is unchanged. Fig02 (a) keeps its error bars.
3. Row panels have a 0.95 in plot box and are cropped 0.02 in above it. Y labels longer than the box are aligned with its top and run below it. Fig11 boxes are now 1.2025 in wide as in Fig08 (d).
4. AppB_a to AppB_d use 9.5 and 10 pt text, with the legends of AppB_a and AppB_c above their axes and a common 0.34 in band above all four boxes. AppB3_a is unused (AppB_d replaces it).
5. Fig06_d_memory has the ticks Full and Half under the x label Cloud memory.
6. The Fig05 rows.json notes hold the means table of panels (b) to (d). The mock sets \vspace{-4pt} after each LaTeX legend line.
