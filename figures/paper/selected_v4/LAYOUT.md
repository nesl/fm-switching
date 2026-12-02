# LAYOUT (heights in inches)

Figure height is the drawn figure. Total height is the figure plus its caption at its column width in acmart sigconf 10pt, measured in LaTeX (`test/heights_in.json`, caption font and spacing of the class).

| figure | width | stated height | drawn height | total with caption |
|---|---|---|---|---|
| Fig01_teaser | 3.33 in | 2.0 | 2.11 | 2.77 |
| Fig02_accuracy_ttft | 3.33 in | 1.6 | 2.35 | 3.18 |
| Fig05_row_e2e_scale_deadline | 7.0 in | 1.6 | 2.0 | 2.50 |
| Fig08_row_outage_efficiency_ablation | 7.0 in | 1.6 | 2.23 | 2.73 |
| Fig11_live | 3.33 in | 1.6 | 2.44 | 3.10 |
| AppB_characterization | 7.0 in | 1.8 | 2.4 | 2.90 |
| AppB3_ap_time | 3.33 in | 2.5 | 2.5 | 3.16 |
| AppC1_half_memory | 3.33 in | 2.5 | 2.5 | 3.16 |

Sum of the main-text figures (Fig 1, Fig 2, row 1, row 2, Fig 11) including captions: 14.28 in. Their figure heights alone sum to 11.13 in.

Single-column figures sit in one 3.33 in column and the double-column rows span both columns, so the page cost of the main text is the two double-column rows plus half of the single-column heights when two columns are used, which is an upper bound from the sums above, not a page count.

Height search (smallest height with 7 pt text and zero legend overlap, step 0.01 in): Fig01_teaser: stated 2.0 in, smallest working 2.11 in; Fig02_a_ymax: stated 1.0 in, smallest working 1.3 in; Fig02_b_ymax: stated 8.0 in, smallest working 8.0 in; Fig02_accuracy_ttft: stated 2.35 in, smallest working 2.35 in; Fig05_row_e2e_scale_deadline: stated 2.0 in, smallest working 2.0 in; Fig08_tokens_ymax: stated 7.5 in, smallest working 14.8 in; Fig08_row_outage_efficiency_ablation: stated 2.0 in, smallest working 2.23 in; Fig11_live: stated 2.1 in, smallest working 2.44 in; AppB_b_ymax: stated 0.5 in, smallest working 0.66 in; AppB_c_ymax: stated 22 in, smallest working 22 in; AppB_characterization: stated 2.4 in, smallest working 2.4 in.
