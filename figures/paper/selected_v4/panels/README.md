# Standalone panels

Every panel of the multi-panel figures is also exported as its own pgf (with a pdf and png preview). Each is the same drawing as in the figure, at the same plot size, with its own axis labels, tick labels, panel letter and in-axes legend, cropped to its content plus 0.03 in. The text sizes are those of the figure. The single-pgf figures in the parent folder are unchanged. The pgf files have a transparent background so overlapping boxes can be combined. The legend rows shared by several panels (Fig05, Fig08 and Fig11) are exported once each as `<figure>_row_legend`, the paper writes the row legends in LaTeX. Fig02_a carries its own legend inside the axes. AppB_b is exported without a legend.

| file | width x height (in) | LaTeX |
|---|---|---|
| Fig11_b.pgf | 1.529 x 1.607 | `\input{panels/Fig11_b.pgf}` |
| Fig11_c.pgf | 1.520 x 1.607 | `\input{panels/Fig11_c.pgf}` |
| Fig11_row_legend.pgf | 3.311 x 0.156 | `\input{panels/Fig11_row_legend.pgf}` |
| Fig02_a.pgf | 1.630 x 1.485 | `\input{panels/Fig02_a.pgf}` |
| Fig02_b.pgf | 1.487 x 1.664 | `\input{panels/Fig02_b.pgf}` |
| Fig05_a.pgf | 1.713 x 1.607 | `\input{panels/Fig05_a.pgf}` |
| Fig05_b.pgf | 1.576 x 1.577 | `\input{panels/Fig05_b.pgf}` |
| Fig05_c.pgf | 1.657 x 1.577 | `\input{panels/Fig05_c.pgf}` |
| Fig05_d.pgf | 1.594 x 1.607 | `\input{panels/Fig05_d.pgf}` |
| Fig05_row_legend.pgf | 6.626 x 0.161 | `\input{panels/Fig05_row_legend.pgf}` |
| Fig08_a.pgf | 1.611 x 1.347 | `\input{panels/Fig08_a.pgf}` |
| Fig08_b.pgf | 1.542 x 1.577 | `\input{panels/Fig08_b.pgf}` |
| Fig08_c.pgf | 1.608 x 1.577 | `\input{panels/Fig08_c.pgf}` |
| Fig08_d.pgf | 1.744 x 1.438 | `\input{panels/Fig08_d.pgf}` |
| Fig08_row_legend.pgf | 6.149 x 0.166 | `\input{panels/Fig08_row_legend.pgf}` |
| AppB_a.pgf | 1.501 x 1.578 | `\input{panels/AppB_a.pgf}` |
| AppB_b.pgf | 1.606 x 1.727 | `\input{panels/AppB_b.pgf}` |
| AppB_c.pgf | 1.875 x 1.703 | `\input{panels/AppB_c.pgf}` |
| AppC2_a.pgf | 5.986 x 0.941 | `\input{panels/AppC2_a.pgf}` |
| AppC2_b.pgf | 5.938 x 0.593 | `\input{panels/AppC2_b.pgf}` |
| AppC2_c.pgf | 6.443 x 0.621 | `\input{panels/AppC2_c.pgf}` |
| AppC2_d.pgf | 6.639 x 0.621 | `\input{panels/AppC2_d.pgf}` |
| AppC2_e.pgf | 6.355 x 0.901 | `\input{panels/AppC2_e.pgf}` |
| AppB3_a.pgf | 2.974 x 2.338 | `\input{panels/AppB3_a.pgf}` |
| AppC_all_a.pgf | 2.740 x 2.935 | `\input{panels/AppC_all_a.pgf}` |
| AppC1_a.pgf | 3.064 x 1.765 | `\input{panels/AppC1_a.pgf}` |
| Fig06_d_memory.pgf | 1.611 x 1.610 | `\input{panels/Fig06_d_memory.pgf}` |
| AppB_d.pgf | 1.401 x 1.727 | `\input{panels/AppB_d.pgf}` |

Fig06_d_memory and AppB_d are row panels built directly as single-axes panels (same data and cells as AppC1_half_memory and AppB3_ap_time). Fig08_d is exported with the letter (a) because it is panel (a) of the Fig 7 row. The panels of one row have the same plot-box height and the same distance from the top of the file to the top of the plot box, so they align when top-aligned in LaTeX.

## Plot boxes

| panel | plot width | plot height | file top to plot top |
|---|---|---|---|
| AppB3_a | 2.564 | 1.875 | 0.120 |
| AppB_a | 1.100 | 1.300 | 0.120 |
| AppB_b | 1.150 | 1.300 | 0.120 |
| AppB_c | 1.500 | 1.300 | 0.120 |
| AppB_d | 1.000 | 1.300 | 0.120 |
| AppC1_a | 2.650 | 1.450 | 0.120 |
| AppC2_a | 5.070 | 0.500 | 0.383 |
| AppC2_b | 5.070 | 0.500 | 0.120 |
| AppC2_c | 5.070 | 0.500 | 0.120 |
| AppC2_d | 5.070 | 0.500 | 0.120 |
| AppC2_e | 5.070 | 0.500 | 0.120 |
| AppC_all_a | 1.280 | 2.470 | 0.120 |
| Fig02_a | 1.200 | 1.200 | 0.120 |
| Fig02_b | 1.100 | 1.200 | 0.120 |
| Fig05_a | 1.167 | 1.150 | 0.120 |
| Fig05_b | 1.167 | 1.150 | 0.120 |
| Fig05_c | 1.167 | 1.150 | 0.120 |
| Fig05_d | 1.167 | 1.150 | 0.120 |
| Fig06_d_memory | 1.202 | 1.150 | 0.120 |
| Fig08_a | 1.202 | 1.150 | 0.120 |
| Fig08_b | 1.202 | 1.150 | 0.120 |
| Fig08_c | 1.202 | 1.150 | 0.120 |
| Fig08_d | 1.202 | 1.150 | 0.120 |
| Fig11_b | 1.115 | 1.150 | 0.120 |
| Fig11_c | 1.115 | 1.150 | 0.120 |

## Rebuilding a row from its panels

Place each panel in a `picture` of the row size with `\put(x,y){\makebox(0,0)[bl]{\input{panels/<name>.pgf}}}` and `\setlength{\unitlength}{1in}`, where (x,y) is the lower-left corner of the panel box in the row frame (inches, from the lower-left of the row). The boxes overlap slightly because each panel keeps its own tick and axis labels. The offsets come from `panels/_layout.json`, which is also the machine-readable form.

**Fig05_row_e2e_scale_deadline** (row box 6.837 x 1.853 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig05_a | 0.000 | -0.000 | 1.713 | 1.607 |
| Fig05_b | 1.768 | 0.030 | 1.576 | 1.577 |
| Fig05_c | 3.475 | 0.030 | 1.657 | 1.577 |
| Fig05_d | 5.243 | -0.000 | 1.594 | 1.607 |
| Fig05_row_legend | 0.016 | 1.667 | 6.626 | 0.161 |

**Fig08_row_outage_efficiency_ablation** (row box 6.910 x 1.823 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig08_a | -0.000 | 0.231 | 1.611 | 1.347 |
| Fig08_b | 1.791 | 0.000 | 1.542 | 1.577 |
| Fig08_c | 3.478 | 0.000 | 1.608 | 1.577 |
| Fig08_d | 5.166 | 0.139 | 1.744 | 1.438 |
| Fig08_row_legend | 0.279 | 1.632 | 6.149 | 0.166 |

**Fig02_accuracy_ttft** (row box 3.246 x 1.579 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig02_a | 0.000 | 0.179 | 1.630 | 1.485 |
| Fig02_b | 1.764 | -0.000 | 1.487 | 1.664 |

**Fig11_live** (row box 3.311 x 1.958 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig11_b | 0.117 | 0.000 | 1.529 | 1.607 |
| Fig11_c | 1.785 | 0.000 | 1.520 | 1.607 |
| Fig11_row_legend | 0.000 | 1.776 | 3.311 | 0.156 |

**AppB_characterization** (row box 5.151 x 1.801 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| AppB_a | 0.000 | 0.149 | 1.501 | 1.578 |
| AppB_b | 1.545 | 0.000 | 1.606 | 1.727 |
| AppB_c | 3.276 | 0.024 | 1.875 | 1.703 |

**AppC2_policy_timeline** (row box 6.716 x 3.775 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| AppC2_a | 0.648 | 2.833 | 5.986 | 0.941 |
| AppC2_b | 0.697 | 2.199 | 5.938 | 0.593 |
| AppC2_c | 0.196 | 1.540 | 6.443 | 0.621 |
| AppC2_d | 0.000 | 0.910 | 6.639 | 0.621 |
| AppC2_e | 0.366 | -0.000 | 6.355 | 0.901 |

## Check against the single-pgf rows

`test/panels_test.tex` rebuilds the Fig05 and Fig08 rows from the panel pgfs and sets them above the single-pgf rows. Both were compiled alone on a page of the row size and compared at 300 dpi.

- Fig05_row_e2e_scale_deadline: ink width difference 0.000 in, ink height difference 0.000 in, ink origin shift 0.000 in by 0.000 in, 0.006 percent of pixels differ by more than 40 grey levels (sub-pixel antialiasing of thin lines). They look identical.
- Fig08_row_outage_efficiency_ablation: ink width difference 0.003 in, ink height difference 0.000 in, ink origin shift 0.000 in by 0.000 in, 0.055 percent of pixels differ by more than 40 grey levels (sub-pixel antialiasing of thin lines). They look identical.
- AppC2_policy_timeline: ink width difference 0.000 in, ink height difference 0.000 in, ink origin shift 0.000 in by 0.000 in, 0.030 percent of pixels differ by more than 40 grey levels (sub-pixel antialiasing of thin lines). They look identical.
