# Standalone panels

Every panel of the multi-panel figures is also exported as its own pgf (with a pdf and png preview). Each is the same drawing as in the figure, at the same plot size, with its own axis labels, tick labels, panel label and in-axes legend, cropped to its content plus 0.03 in. The text sizes are those of the figure (9.5 pt ticks and 10 pt labels in Fig02 and the two rows, 8.5 pt ticks and 9 pt labels in Fig11 and AppB). The single-pgf figures in the parent folder are unchanged. The pgf files have a transparent background so overlapping boxes can be combined. The row-level shared legends are exported once each.

| file | width x height (in) | LaTeX |
|---|---|---|
| Fig11_b.pgf | 1.357 x 2.031 | `\input{panels/Fig11_b.pgf}` |
| Fig11_c.pgf | 1.791 x 2.031 | `\input{panels/Fig11_c.pgf}` |
| Fig02_a.pgf | 1.683 x 1.934 | `\input{panels/Fig02_a.pgf}` |
| Fig02_b.pgf | 1.486 x 2.136 | `\input{panels/Fig02_b.pgf}` |
| Fig05_a.pgf | 1.833 x 1.831 | `\input{panels/Fig05_a.pgf}` |
| Fig05_b.pgf | 1.482 x 1.801 | `\input{panels/Fig05_b.pgf}` |
| Fig05_c.pgf | 1.427 x 1.801 | `\input{panels/Fig05_c.pgf}` |
| Fig05_d.pgf | 1.369 x 1.831 | `\input{panels/Fig05_d.pgf}` |
| Fig05_row_legend.pgf | 6.022 x 0.194 | `\input{panels/Fig05_row_legend.pgf}` |
| Fig08_a.pgf | 1.788 x 1.831 | `\input{panels/Fig08_a.pgf}` |
| Fig08_b.pgf | 1.812 x 1.634 | `\input{panels/Fig08_b.pgf}` |
| Fig08_c.pgf | 1.891 x 1.634 | `\input{panels/Fig08_c.pgf}` |
| Fig08_d_placeholder.pgf | 0.565 x 1.500 | `\input{panels/Fig08_d_placeholder.pgf}` |
| Fig08_row_legend.pgf | 4.515 x 0.189 | `\input{panels/Fig08_row_legend.pgf}` |
| AppB_a.pgf | 1.726 x 1.863 | `\input{panels/AppB_a.pgf}` |
| AppB_b.pgf | 2.581 x 2.040 | `\input{panels/AppB_b.pgf}` |
| AppB_c.pgf | 2.005 x 2.023 | `\input{panels/AppB_c.pgf}` |

Fig08_d_placeholder is the empty dashed box of the reserved ablation panel (Fig 10), exported as a placeholder.

## Rebuilding a row from its panels

Place each panel in a `picture` of the row size with `\put(x,y){\makebox(0,0)[bl]{\input{panels/<name>.pgf}}}` and `\setlength{\unitlength}{1in}`, where (x,y) is the lower-left corner of the panel box in the row frame (inches, from the lower-left of the row). The boxes overlap slightly because each panel keeps its own tick and axis labels. The offsets come from `panels/_layout.json`, which is also the machine-readable form.

**Fig05_row_e2e_scale_deadline** (row box 6.433 x 2.081 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig05_a | 0.074 | -0.000 | 1.833 | 1.831 |
| Fig05_b | 2.014 | 0.030 | 1.482 | 1.801 |
| Fig05_c | 3.774 | 0.030 | 1.427 | 1.801 |
| Fig05_d | 5.064 | -0.000 | 1.369 | 1.831 |
| Fig05_row_legend | -0.000 | 1.887 | 6.022 | 0.194 |

**Fig08_row_outage_efficiency_ablation** (row box 6.715 x 2.081 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig08_a | 0.000 | -0.000 | 1.788 | 1.831 |
| Fig08_b | 2.048 | 0.197 | 1.812 | 1.634 |
| Fig08_c | 4.199 | 0.197 | 1.891 | 1.634 |
| Fig08_d_placeholder | 6.145 | 0.331 | 0.565 | 1.500 |
| Fig08_row_legend | 0.945 | 1.892 | 4.515 | 0.189 |

**Fig02_accuracy_ttft** (row box 3.281 x 2.136 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig02_a | 0.000 | 0.202 | 1.683 | 1.934 |
| Fig02_b | 1.790 | 0.000 | 1.486 | 2.136 |

**Fig11_live** (row box 3.147 x 2.031 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| Fig11_b | 0.000 | 0.000 | 1.357 | 2.031 |
| Fig11_c | 1.356 | 0.000 | 1.791 | 2.031 |

**AppB_characterization** (row box 6.666 x 2.035 in)

| panel | x | y | width | height |
|---|---|---|---|---|
| AppB_a | -0.000 | 0.171 | 1.726 | 1.863 |
| AppB_b | 1.785 | -0.005 | 2.581 | 2.040 |
| AppB_c | 4.666 | 0.012 | 2.005 | 2.023 |

## Check against the single-pgf rows

`test/panels_test.tex` rebuilds the Fig05 and Fig08 rows from the panel pgfs and sets them above the single-pgf rows. Both were compiled alone on a page of the row size and compared at 300 dpi.

- Fig05_row_e2e_scale_deadline: ink width difference 0.000 in, ink height difference 0.000 in, ink origin shift 0.000 in by 0.000 in, 0.030 percent of pixels differ by more than 40 grey levels (sub-pixel antialiasing of thin lines). They look identical.
- Fig08_row_outage_efficiency_ablation: ink width difference 0.000 in, ink height difference 0.000 in, ink origin shift 0.000 in by 0.000 in, 0.026 percent of pixels differ by more than 40 grey levels (sub-pixel antialiasing of thin lines). They look identical.
