# LAYOUT (heights in inches)

Figure height is the drawn figure. Total height is the figure plus its caption at its column width in acmart sigconf 10pt, measured in LaTeX (`test/heights_in.json`, caption font and spacing of the class).

| figure | width | stated height | drawn height | total with caption |
|---|---|---|---|---|
| Fig01_teaser | 3.33 in | 2.0 | 3.105 | 3.93 |
| Fig02_accuracy_ttft | 3.33 in | 1.6 | 1.579 | 2.41 |
| Fig05_row_e2e_scale_deadline | 7.0 in | 1.6 | 1.852 | 2.68 |
| Fig08_row_outage_efficiency_ablation | 7.0 in | 1.6 | 1.822 | 2.98 |
| Fig11_live | 3.33 in | 1.6 | 1.957 | 2.79 |
| AppB_characterization | 7.0 in | 1.8 | 1.801 | 2.30 |
| AppB3_ap_time | 3.33 in | 2.5 | 2.271 | 2.93 |
| AppC_all_baselines | 3.33 in | 0 | 3.135 | 4.63 |
| AppC1_half_memory | 3.33 in | 2.5 | 2.109 | 3.27 |
| AppC2_policy_timeline | 7.0 in | 0 | 3.775 | 4.60 |

Sum of the main-text figures (Fig 1, Fig 2, row 1, row 2, Fig 11) including captions: 14.80 in. Their figure heights alone sum to 10.32 in.

Single-column figures sit in one 3.33 in column and the double-column rows span both columns, so the page cost of the main text is the two double-column rows plus half of the single-column heights when two columns are used, which is an upper bound from the sums above, not a page count.

Height search (smallest height with 7 pt text and zero legend overlap, step 0.01 in): .
