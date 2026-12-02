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
- seeds: [4], origin/main sha 60ce6d4f5, 15 source cells listed in the rows.
- bars drawn: 13 (the label list); missing arms at n20 (not drawn, not zero): none
- extra cells at the floor, in rows.json, not drawn: ['mooncake', 'mooncake-v2-dedup']
- negative gains drawn at zero, true values in rows.json: ['AttentionStore', 'EDF', 'EDF + feasibility', 'SimpleStream', 'StreamScout', 'ECO-LLM', 'LMCache', 'KVFlow', 'Always-cloud FCFS', 'LLF']
- bar pitch 0.19 in so that 13 bars of 10 pt text fit
- legend is a single row under the x axis (Stateful and Stateless baseline), so it cannot meet any value label for any number of arms
- method caption: x

### Fig02_accuracy_ttft
- seeds: [4], origin/main sha 60ce6d4f5, 0 source cells listed in the rows.
- the three groups of panel (a) come from three different studies (recall from the long-history device and cloud runs, alert from StudyEARLY1, assistance from the oracle table); the alert bars have 95 percent bootstrap intervals in early1_results.json
- panel (b) is a line plot with y limits from the data padded by 8 percent and the 3 s deadline line included, lower limit kept at 0 (data minimum 0.15 s), the tick label 3s marks the deadline
- data span fraction of the plot height: {'Fig02_b': 0.912}
- panel letter corners: {'Fig02_a': 'top-left with white box', 'Fig02_b': 'top-left with white box'}
- method caption: Why history and warm state matter. Panel (a) shows accuracy for recall with the device's recent window against the cloud's full history on 69 long-history questions, for alert as average precision at 0.5 s before the event, and for assistance on the 730 evaluation questions of the workload. Panel (b) shows the first-token time against the history length for a cold prefix that must be rebuilt, a prefix held warm in GPU memory, and one restore from host memory at 11k tokens, with the 3 s recall deadline marked. These are committed measurements and not system runs.

### Fig05_row_e2e_scale_deadline
- seeds: [4], origin/main sha 60ce6d4f5, 32 source cells listed in the rows.
- fleet sizes with a negative gain: [20, 24]
- panel (a) log axis; the confidence cascade line ends at minute 12.5 because no request submitted after that minute received a first token before the run ended
- y limits are the data range padded by 8 percent, panel (b) keeps 0 as its lower limit because LLF points are drawn at zero
- data span fraction of the plot height: {'Fig05_a': 0.862, 'Fig05_b': 0.926, 'Fig05_c': 0.862, 'Fig05_d': 0.862}
- panel letter corners: {'Fig05_a': 'top-left', 'Fig05_b': 'top-left', 'Fig05_c': 'top-left', 'Fig05_d': 'middle-right'}
- method caption: End-to-end behaviour, scaling and deadlines. Panel (a) shows the median first-token time of cloud requests in each minute on a 32-device fleet on a log axis with the 1 s alert and 3 s recall deadlines marked on the axis. Panel (b) shows the gain, the additional correct responses over device-only, as the fleet grows from 16 to 32 devices, with gains below the device-only configuration drawn at zero (LLF at 20 and 24 devices). Panel (c) shows the median first-token time against the fleet size with the same deadline lines. Panel (d) shows the gain on 16 devices as the recall deadline is relaxed, with the deployed 3 s deadline dotted. Single seed.

### Fig08_row_outage_efficiency_ablation
- seeds: [4, 5, 7], origin/main sha 60ce6d4f5, 28 source cells listed in the rows.
- panel (a) is seed 4 only; panels (b) and (c) use seeds 4, 5 and 7
- the segment categories of panel (b) are a second line of the shared legend row, group labels are the tick labels 16 and 32 under the x label Number of devices
- data span fraction of the plot height: {'Fig08_a': 0.862}
- panel letter corners: {'Fig08_a': 'top-left', 'Fig08_b': 'top-left', 'Fig08_c': 'top-left'}
- method caption: Outage, prefill efficiency and ablation. Panel (a) shows the gain, the additional correct responses over device-only, in each 30 s window of the 20-device outage run, where 14 recall devices lose their link from 622 s to 922 s. Panel (b) shows the prefill tokens offered to the engine on 16 and 32 devices as the mean over seeds 4, 5 and 7, with the per-seed range on the total, where the segments are on time, late or unused, and evidence preparation. Panel (c) shows the share of prompt tokens served from the cache. Panel (d) is reserved for the ablation. The tokens are engine-reported and the confidence cascade exhausted its 1,200 GPU-second harness budget at 32 devices on every seed.

### Fig11_live
- seeds: [4], origin/main sha 60ce6d4f5, 12 source cells listed in the rows.
- the 44.8 ms tick is labelled 45 for width
- y limits are the data range padded by 8 percent, the legend row is set at 9.5 pt to fit the column
- data span fraction of the plot height: {'Fig11_b': 0.862, 'Fig11_c': 0.862}
- panel letter corners: {'Fig11_b': 'middle-left', 'Fig11_c': 'bottom-left'}
- method caption: Live testbed against the emulated network at three round-trip times on a 16-device fleet. For each system the solid line joins the live runs and the dashed line joins the emulated runs of the same cells, with one translucent band between them. Panel (b) shows the gain, the additional correct responses over device-only, and panel (c) shows alert attainment. Single seed.

### AppB_characterization
- seeds: [4], origin/main sha 60ce6d4f5, 0 source cells listed in the rows.
- panel (c) legend reads Delay imposed on others and Rebuild time (series names in rows.json are the v3 names); panel (b) 3 s line is the recall deadline; panel (b) y limits are the data range padded by 8 percent
- data span fraction of the plot height: {'AppB_b': 0.862}
- panel letter corners: {'AppB_a': 'top-left', 'AppB_b': 'top-left', 'AppB_c': 'top-right'}
- method caption: Workload characterization from committed measurements. Panel (a) shows accuracy on 69 long-history questions with the recent window and with full history, rising from 16% to 41% on the device and from 26% to 54% on the cloud. Panel (b) shows accuracy against first-token time, where a cold device pays 6.63 s with full history against the 3 s recall deadline and a warm recent window responds in 0.21 s. Panel (c) shows the delay a rebuild imposes on other jobs, a median of 13.6 s for a monolithic prefill against 3.0 s for 1024-token pieces. These are committed measurements.

### AppB3_ap_time
- seeds: [4], origin/main sha 60ce6d4f5, 0 source cells listed in the rows.
- method caption: Alert average precision against the time before the event for the cloud model and the device model on the same 300 driving clips at 2 frames per second, with 95 percent bootstrap intervals over source videos. This is a committed model-level measurement and not a system run. The cloud model has the higher average precision at every horizon.

### AppC1_half_memory
- seeds: [4], origin/main sha 60ce6d4f5, 8 source cells listed in the rows.
- method caption: Gain in correct responses over device-only on a 16-device fleet with the full accelerator memory and with half of it, where half means a 31,488 token KV pool and a 13.5 GiB host tier. Halving memory costs COVEX 18 responses and costs the baselines between minus 3 and plus 2, so COVEX keeps a lead of 36 against 22 for the best baseline. Single seed.

## Open issues

- The n20 teaser cells beyond COVEX, Mooncake, Confidence cascade, LLF and SimpleStream are not run, so Fig 1 shows five arms and names the missing ones in the note above. Add their cell names to experiments/analysis/figures/selected_v4/cells_extra/teaser_n20.cells.txt and rebuild, no code change.
- Axis ranges set to leave a free corner for legends (no value changed): Fig 2 (b) 0 to 8.5 s, Fig 8 (b) 0 to 7.5 M tokens.

## v4.8 layout pass

- Y ranges of line panels come from the plotted data (lines, bands, error bars, markers) padded by 8 percent. Bar panels keep 0. Fig05 (b) keeps 0 as its lower limit because LLF points are drawn at zero. Fig02 (b) keeps 0 as its lower limit (data minimum 0.15 s) and includes the 3 s line. The fraction of the plot height spanned by the data is recorded per panel in each rows.json notes.
- Plot boxes are set explicitly and are equal within the Fig05 and Fig08 rows (aspect 1.65 and 1.8), about 1.6 in Fig02 (b) and Fig11. Heights follow from the boxes.
- Panel letters are inside the axes, top-left where nothing is under them, otherwise another corner (recorded in rows.json notes) or a white box (Fig02 (a) and (b)).
- Legends are compact horizontal rows above the panels. Fig08 has a second row with the categories of panel (b), so the in-bar labels are gone. The group labels of Fig08 (b) and (c) are the tick labels 16 and 32 under the x label Number of devices. The y labels are single line. Fig05 (a) and (c) tick labels are 1s, 10s and 100s, and the 1 s and 3 s deadlines are in the legend row. Fig02 (b) tick labels carry s, so the 3s tick marks the deadline.
- Fig 11 legend row is set at 9.5 pt to fit the column. The gain label is Gain (responses) and the captions define it.

## Fig 1 (n20 teaser, seed 4)

- 13 bars from the label list, each from one committed cell listed in `cells_extra/b3a_n20.cells.txt` and `cells_extra/teaser_n20.cells.txt` (gains from `figdata.cell_core`, 15 cells scored through the guard, all valid). COVEX gains 67 and the best baseline Mooncake 25, so the arrow reads 2.7 times.
- Negative gains (AttentionStore -1, EDF, EDF + feasibility, SimpleStream, StreamScout, ECO-LLM, LMCache, KVFlow, Always-cloud FCFS -2 each and LLF -3) are drawn at zero with their true values as labels and in rows.json. The caption says so.
- Two extra cells at the floor are not in the owner's label list and are not drawn. They are mooncake (D356 original port, -2) and mooncake-v2-dedup (-2), recorded in rows.json as panel extra.
- The bar pitch is 0.19 in so that 13 bars of 10 pt text fit. The legend is one row under the x axis. For seeds 4, 5 and 7 run `build_v4.py --seeds 4,5,7 --only Fig01_teaser` once the seed 5 and 7 cells of all 13 label arms exist on origin; the code already averages over seeds and draws the per-seed range as error bars, and `teaser_cells` maps the cell names to the other seeds.
