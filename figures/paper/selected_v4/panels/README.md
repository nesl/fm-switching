# Standalone panels

Every panel of the multi-panel figures is also exported as its own pgf (with a pdf and png preview). Each is the same drawing as in the figure, at the same plot size, with its own axis labels, tick labels, panel letter and in-axes legend, cropped to its content plus 0.03 in. The text sizes are those of the figure. The single-pgf figures in the parent folder are unchanged. The pgf files have a transparent background so overlapping boxes can be combined. The legend rows shared by several panels (Fig02, Fig05, Fig08 and Fig11) are exported once each as `<figure>_row_legend`. AppB_b includes its own legend row because that legend belongs to the axes.

| file | width x height (in) | LaTeX |
|---|---|---|
| Fig11_b.pgf | 1.521 x 1.212 | `\input{panels/Fig11_b.pgf}` |
| Fig11_c.pgf | 1.520 x 1.217 | `\input{panels/Fig11_c.pgf}` |
| Fig11_row_legend.pgf | 3.311 x 0.183 | `\input{panels/Fig11_row_legend.pgf}` |
| Fig02_a.pgf | 1.560 x 0.959 | `\input{panels/Fig02_a.pgf}` |
| Fig02_b.pgf | 1.487 x 1.207 | `\input{panels/Fig02_b.pgf}` |
| Fig02_row_legend.pgf | 2.533 x 0.419 | `\input{panels/Fig02_row_legend.pgf}` |
| Fig05_a.pgf | 1.713 x 1.206 | `\input{panels/Fig05_a.pgf}` |
| Fig05_b.pgf | 1.579 x 1.188 | `\input{panels/Fig05_b.pgf}` |
| Fig05_c.pgf | 1.657 x 1.176 | `\input{panels/Fig05_c.pgf}` |
| Fig05_d.pgf | 1.592 x 1.218 | `\input{panels/Fig05_d.pgf}` |
| Fig05_row_legend.pgf | 6.626 x 0.189 | `\input{panels/Fig05_row_legend.pgf}` |
| Fig08_a.pgf | 1.835 x 1.232 | `\input{panels/Fig08_a.pgf}` |
| Fig08_b.pgf | 1.667 x 1.222 | `\input{panels/Fig08_b.pgf}` |
| Fig08_c.pgf | 1.733 x 1.133 | `\input{panels/Fig08_c.pgf}` |
| Fig08_d_placeholder.pgf | 1.383 x 0.797 | `\input{panels/Fig08_d_placeholder.pgf}` |
| Fig08_row_legend.pgf | 4.029 x 0.424 | `\input{panels/Fig08_row_legend.pgf}` |
| AppB_a.pgf | 1.808 x 1.313 | `\input{panels/AppB_a.pgf}` |
| AppB_b.pgf | 4.391 x 1.675 | `\input{panels/AppB_b.pgf}` |
| AppB_c.pgf | 2.228 x 1.473 | `\input{panels/AppB_c.pgf}` |
| AppC2_a.pgf | 5.986 x 0.941 | `\input{panels/AppC2_a.pgf}` |
| AppC2_b.pgf | 5.938 x 0.593 | `\input{panels/AppC2_b.pgf}` |
| AppC2_c.pgf | 6.443 x 0.621 | `\input{panels/AppC2_c.pgf}` |
| AppC2_d.pgf | 6.639 x 0.621 | `\input{panels/AppC2_d.pgf}` |
| AppC2_e.pgf | 6.355 x 0.901 | `\input{panels/AppC2_e.pgf}` |

Fig08_d_placeholder is the empty dashed box of the reserved ablation panel (Fig 10), exported as a placeholder.

## Rebuilding a row from its panels

Place each panel in a `picture` of the row size with `\put(x,y){\makebox(0,0)[bl]{\input{panels/<name>.pgf}}}` and `\setlength{\unitlength}{1in}`, where (x,y) is the lower-left corner of the panel box in the row frame (inches, from the lower-left of the row). The boxes overlap slightly because each panel keeps its own tick and axis labels. The offsets come from `panels/_layout.json`, which is also the machine-readable form.

**Fig05_row_e2e_scale_deadline** (row box 6.837 x 1.494 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig05_a | 0.000 | -0.000 | 1.713 | 1.206 |
| Fig05_b | 1.770 | 0.030 | 1.579 | 1.188 |
| Fig05_c | 3.475 | 0.030 | 1.657 | 1.176 |
| Fig05_d | 5.245 | -0.000 | 1.592 | 1.218 |
| Fig05_row_legend | 0.016 | 1.305 | 6.626 | 0.189 |

**Fig08_row_outage_efficiency_ablation** (row box 6.820 x 1.863 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig08_a | 0.000 | -0.000 | 1.835 | 1.232 |
| Fig08_b | 1.897 | 0.030 | 1.667 | 1.222 |
| Fig08_c | 3.709 | 0.030 | 1.733 | 1.133 |
| Fig08_d_placeholder | 5.437 | 0.336 | 1.383 | 0.797 |
| Fig08_row_legend | 1.320 | 1.439 | 4.029 | 0.424 |

**Fig02_accuracy_ttft** (row box 3.226 x 1.631 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig02_a | 0.000 | 0.202 | 1.560 | 0.959 |
| Fig02_b | 1.744 | -0.000 | 1.487 | 1.207 |
| Fig02_row_legend | 0.289 | 1.212 | 2.533 | 0.419 |

**Fig11_live** (row box 3.311 x 1.508 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig11_b | 0.119 | -0.000 | 1.521 | 1.212 |
| Fig11_c | 1.785 | -0.000 | 1.520 | 1.217 |
| Fig11_row_legend | 0.000 | 1.325 | 3.311 | 0.183 |

**AppB_characterization** (row box 6.769 x 1.675 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| AppB_a | -0.000 | 0.176 | 1.808 | 1.313 |
| AppB_b | 1.125 | 0.000 | 4.391 | 1.675 |
| AppB_c | 4.536 | 0.017 | 2.228 | 1.473 |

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

- Fig05_row_e2e_scale_deadline: ink width difference 0.000 in, ink height difference 0.000 in, ink origin shift 0.000 in by 0.000 in, 0.068 percent of pixels differ by more than 40 grey levels (sub-pixel antialiasing of thin lines). They look identical.
- Fig08_row_outage_efficiency_ablation: ink width difference 0.000 in, ink height difference 0.000 in, ink origin shift 0.000 in by 0.000 in, 0.061 percent of pixels differ by more than 40 grey levels (sub-pixel antialiasing of thin lines). They look identical.
- AppC2_policy_timeline: ink width difference 0.000 in, ink height difference 0.000 in, ink origin shift 0.000 in by 0.000 in, 0.030 percent of pixels differ by more than 40 grey levels (sub-pixel antialiasing of thin lines). They look identical.
