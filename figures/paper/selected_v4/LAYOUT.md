# LAYOUT (heights in inches)

Figure height is the drawn figure. Total height is the figure plus its caption at its column width in acmart sigconf 10pt, measured in LaTeX (`test/heights_in.json`, caption font and spacing of the class).

| figure | width | stated height | drawn height | total with caption |
|---|---|---|---|---|
| Fig01_teaser | 3.33 in | 2.0 | 3.288 | 4.12 |
| Fig02_accuracy_ttft | 3.33 in | 1.6 | 1.631 | 2.46 |
| Fig05_row_e2e_scale_deadline | 7.0 in | 1.6 | 1.494 | 2.16 |
| Fig08_row_outage_efficiency_ablation | 7.0 in | 1.6 | 1.863 | 2.53 |
| Fig11_live | 3.33 in | 1.6 | 1.508 | 2.34 |
| AppB_characterization | 7.0 in | 1.8 | 1.675 | 2.17 |
| AppB3_ap_time | 3.33 in | 2.5 | 2.271 | 2.93 |
| AppC_all_baselines | 3.33 in | 0 | 3.135 | 4.63 |
| AppC1_half_memory | 3.33 in | 2.5 | 2.109 | 3.27 |
| AppC2_policy_timeline | 7.0 in | 0 | 3.775 | 4.60 |

Sum of the main-text figures (Fig 1, Fig 2, row 1, row 2, Fig 11) including captions: 13.60 in. Their figure heights alone sum to 9.78 in.

Single-column figures sit in one 3.33 in column and the double-column rows span both columns, so the page cost of the main text is the two double-column rows plus half of the single-column heights when two columns are used, which is an upper bound from the sums above, not a page count.

Height search (smallest height with 7 pt text and zero legend overlap, step 0.01 in): Fig02_accuracy_ttft: stated 1.9 in, smallest working 1.9 in; Fig05_row_e2e_scale_deadline: stated 1.7 in, smallest working 1.7 in; Fig08_row_outage_efficiency_ablation: stated 1.9 in, smallest working 1.9 in; Fig11_live: stated 1.7 in, smallest working 1.7 in; AppB_characterization: stated 1.9 in, smallest working 1.9 in.
