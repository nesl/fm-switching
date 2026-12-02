# selected_v4 (paper layout rows)

Each figure is one editable .pgf (matplotlib PGF backend, acmart fonts) with .pdf and .png previews, .rows.json and a placeholder .caption.txt of at most two sentences. Paper preamble needed: `\usepackage{pgf}` and `\providecommand\mathdefault[1]{#1}`. No figure is scaled in LaTeX and none has rasterized side files. The full method captions, cell names, seeds and caveats that used to sit in the captions are below and in the `notes` of each .rows.json.

| file | position | width x height (in) | \input line |
|---|---|---|---|
| Fig01_teaser | Fig 1, §1 | 3.33 x 2.11 | `\input{Fig01_teaser.pgf}` |
| Fig02_accuracy_ttft | Fig 2, §2.2 | 3.33 x 2.35 | `\input{Fig02_accuracy_ttft.pgf}` |
| Fig05_row_e2e_scale_deadline | row 1, §5.2 to §5.4 | 7.0 x 2.0 | `\input{Fig05_row_e2e_scale_deadline.pgf}` |
| Fig08_row_outage_efficiency_ablation | row 2, §5.5 and §5.3 | 7.0 x 2.0 | `\input{Fig08_row_outage_efficiency_ablation.pgf}` |
| Fig11_live | Fig 11, §5.7, panels (b) and (c) | 3.33 x 2.44 | `\input{Fig11_live.pgf}` |
| AppB_characterization | Appendix B, panels (a) to (c) | 7.0 x 2.4 | `\input{AppB_characterization.pgf}` |
| AppB3_ap_time | Appendix B, cited in §2.2 for the alert numbers | 3.33 x 2.5 | `\input{AppB3_ap_time.pgf}` |
| AppC1_half_memory | Appendix C | 3.33 x 2.5 | `\input{AppC1_half_memory.pgf}` |

Other files: LAYOUT.md (heights with captions), CHECKS.md, GALLERY.pdf and test/ (the compiled acmart sigconf 10pt test document with lorem ipsum body text), hold/ (Fig03, AppC2 and AppC3 as built in v3, not in the gallery), extras/ (cumulative outage variant, Fig02a alert variant, cold-share rows).

## Per-figure details

### Fig01_teaser
- seeds: [4], origin/main sha 61fba6c7b, 5 source cells listed in the rows.
- missing arms at n20 (not drawn, not zero): EDF, EDF + feasibility, StreamScout, ECO-LLM, LMCache, KVFlow, AttentionStore, Always-cloud FCFS
- five arms exist at n20: COVEX (ours), Mooncake, Confidence cascade, SimpleStream, LLF
- legend entries are Stateful and Stateless baseline (shortened for width)
- method caption: x

### Fig02_accuracy_ttft
- seeds: [4], origin/main sha 61fba6c7b, 0 source cells listed in the rows.
- the three groups of panel (a) come from three different studies (recall from the long-history device and cloud runs, alert from StudyEARLY1, assistance from the oracle table); the alert bars have 95 percent bootstrap intervals in early1_results.json
- method caption: Why history and warm state matter. Panel (a) shows accuracy for recall with the device's recent window against the cloud's full history on 69 long-history questions, for alert as average precision at 0.5 s before the event, and for assistance on the 730 evaluation questions of the workload. Panel (b) shows the first-token time against the history length for a cold prefix that must be rebuilt, a prefix held warm in GPU memory, and one restore from host memory at 11k tokens, with the 3 s recall deadline marked. These are committed measurements and not system runs.

### Fig05_row_e2e_scale_deadline
- seeds: [4], origin/main sha 61fba6c7b, 32 source cells listed in the rows.
- fleet sizes with a negative gain: [20, 24]
- panel (a) log axis; the confidence cascade line ends at minute 12.5 because no request submitted after that minute received a first token before the run ended
- panel (d) x label is Recall deadline (s)
- method caption: End-to-end behaviour, scaling and deadlines. Panel (a) shows the median first-token time of cloud requests in each minute on a 32-device fleet on a log axis with the 1 s alert and 3 s recall deadlines marked on the axis. Panel (b) shows the gain over device-only as the fleet grows from 16 to 32 devices, with gains below the device-only configuration drawn at zero (LLF at 20 and 24 devices). Panel (c) shows the median first-token time against the fleet size with the same deadline lines. Panel (d) shows the gain over device-only on 16 devices as the recall deadline is relaxed, with the deployed 3 s deadline dotted. Single seed.

### Fig08_row_outage_efficiency_ablation
- seeds: [4, 5, 7], origin/main sha 61fba6c7b, 28 source cells listed in the rows.
- panel (a) is seed 4 only; panels (b) and (c) use seeds 4, 5 and 7
- method caption: Outage, prefill efficiency and ablation. Panel (a) shows the gain over device-only in each 30 s window of the 20-device outage run, where 14 recall devices lose their link from 622 s to 922 s. Panel (b) shows the prefill tokens offered to the engine on 16 and 32 devices as the mean over seeds 4, 5 and 7, with the per-seed range on the total, where the segments are labelled in the panel as on time, late or unused, and evidence preparation. Panel (c) shows the share of prompt tokens served from the cache. Panel (d) is reserved for the ablation. The tokens are engine-reported and the confidence cascade exhausted its 1,200 GPU-second harness budget at 32 devices on every seed.

### Fig11_live
- seeds: [4], origin/main sha 61fba6c7b, 12 source cells listed in the rows.
- the 44.8 ms tick is labelled 45 for width
- method caption: Live testbed against the emulated network at three round-trip times on a 16-device fleet. For each system the solid line joins the live runs and the dashed line joins the emulated runs of the same cells, with one translucent band between them. Panel (b) shows gain over device-only and panel (c) shows alert attainment. Single seed.

### AppB_characterization
- seeds: [4], origin/main sha 61fba6c7b, 0 source cells listed in the rows.
- panel (c) legend reads Delay imposed on others and Rebuild time (series names in rows.json are the v3 names); panel (b) 3 s line is the recall deadline
- method caption: Workload characterization from committed measurements. Panel (a) shows accuracy on 69 long-history questions with the recent window and with full history, rising from 16% to 41% on the device and from 26% to 54% on the cloud. Panel (b) shows accuracy against first-token time, where a cold device pays 6.63 s with full history against the 3 s recall deadline and a warm recent window responds in 0.21 s. Panel (c) shows the delay a rebuild imposes on other jobs, a median of 13.6 s for a monolithic prefill against 3.0 s for 1024-token pieces. These are committed measurements.

### AppB3_ap_time
- seeds: [4], origin/main sha 61fba6c7b, 0 source cells listed in the rows.
- method caption: Alert average precision against the time before the event for the cloud model and the device model on the same 300 driving clips at 2 frames per second, with 95 percent bootstrap intervals over source videos. This is a committed model-level measurement and not a system run. The cloud model has the higher average precision at every horizon.

### AppC1_half_memory
- seeds: [4], origin/main sha 61fba6c7b, 8 source cells listed in the rows.
- method caption: Gain in correct responses over device-only on a 16-device fleet with the full accelerator memory and with half of it, where half means a 31,488 token KV pool and a 13.5 GiB host tier. Halving memory costs COVEX 18 responses and costs the baselines between minus 3 and plus 2, so COVEX keeps a lead of 36 against 22 for the best baseline. Single seed.

## Open issues

- The n20 teaser cells beyond COVEX, Mooncake, Confidence cascade, LLF and SimpleStream are not run, so Fig 1 shows five arms and names the missing ones in the note above. Add their cell names to experiments/analysis/figures/selected_v4/cells_extra/teaser_n20.cells.txt and rebuild, no code change.
- Axis ranges set to leave a free corner for legends (no value changed): Fig 2 (b) 0 to 8.5 s, Fig 8 (b) 0 to 7.5 M tokens.

## v4.3 notes (updated after the second owner review)

- Text is 9 pt for labels and 8.5 pt for ticks in all main-text figures and AppB_characterization. AppB3 and AppC1 keep the old 7 pt text.
- Fig 2 (a): the three groups come from three different studies. Recall is from the long-history device and cloud runs, alert (AP at 0.5 s before the event, 95 percent bootstrap intervals) is from StudyEARLY1 (reports/figures/early1_results.json, epg-2fps, ALL), and assistance is from the oracle table (730 EVAL items of the ss2 workload). The alert bars are marked as a different study in rows.json. Value labels drop the leading zero.
- Fig 2 (b): a one-entry legend (blue filled diamond, Host offload, 11k tokens) sits in the top-left corner with zero measured overlap with the curves, the 3s label and the Cold label. Cold (rebuilt) and Warm in GPU are direct labels and the deadline line carries a 3s label. The y axis ends at 8.6 s (8.0 s did not leave room for the legend beside the cold curve). No plotted median is above 7.68 s and the cold percentile band tops at 7.84 s, so nothing is clipped. rows.json values are unchanged.
- Row 1 (a) and (c): 1s and 3s are y tick labels on the log axes. Row 1 (d) x label is Recall deadline (s).
- Row 2 (b): no key. The segments are labelled in the bars at 8.5 pt: on time (white, COVEX 16 devices), late or unused (dark, Mooncake 32 devices), and prep. with a short leader to the COVEX 32-device preparation segment. The y axis ends at 7.5 M and the bars use the full panel width. Colours: on time is the system colour, late or unused is one neutral grey, preparation is a light tint with a system-colour outline.
- AppB (c) legend reads Delay imposed on others and Rebuild time. The rows.json series names are the v3 names.
- Fig 1 keeps its five-arm build until the ten seed-4 n20 cells are valid.
