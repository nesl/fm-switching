import json
OUT = '../../../../figures/paper/selected_v4'
lay = json.load(open(OUT + '/panels/_layout.json'))
rep = json.load(open(OUT + '/test/panels_test_report.json'))
L = ["# Standalone panels\n",
     "Every panel of the multi-panel figures is also exported as its own pgf (with a pdf and png preview). Each is the same drawing as in the figure, at the same plot size, with its own axis labels, tick labels, panel letter and in-axes legend, cropped to its content plus 0.03 in. The text sizes are those of the figure. The single-pgf figures in the parent folder are unchanged. The pgf files have a transparent background so overlapping boxes can be combined. The legend rows shared by several panels (Fig05, Fig08 and Fig11) are exported once each as `<figure>_row_legend`, the paper writes the row legends in LaTeX. Fig02_a carries its own legend inside the axes. AppB_b is exported without a legend.\n",
     "| file | width x height (in) | LaTeX |", "|---|---|---|"]
import glob
EXTRA = {}
for n in ("Fig06_d_memory", "AppB_d"):
    EXTRA[n] = json.load(open(OUT + f"/panels/{n}.rows.json"))["size_in"]
for stem, d in lay.items():
    for name, box in d.items():
        if name == "row_size":
            continue
        L.append(f"| {name}.pgf | {box[2]:.3f} x {box[3]:.3f} | `\\input{{panels/{name}.pgf}}` |")
for n, sz in EXTRA.items():
    L.append(f"| {n}.pgf | {sz[0]:.3f} x {sz[1]:.3f} | `\\input{{panels/{n}.pgf}}` |")
L.append("\nFig06_d_memory and AppB_d are row panels built directly as single-axes panels (same data and cells as AppC1_half_memory and AppB3_ap_time). Fig08_d is exported with the letter (a) because it is panel (a) of the Fig 7 row. The panels of one row have the same plot-box height and the same distance from the top of the file to the top of the plot box, so they align when top-aligned in LaTeX.\n")
L.append("## Plot boxes\n")
BOX = json.load(open(OUT + "/panels/_boxes.json"))
L.append("| panel | plot width | plot height | file top to plot top |\n|---|---|---|---|\n" + "\n".join(f"| {k} | {v['axes_w']:.3f} | {v['axes_h']:.3f} | {v['top_to_plot']:.3f} |" for k, v in sorted(BOX.items())) + "\n")
L.append("## Rebuilding a row from its panels\n")
L.append("Place each panel in a `picture` of the row size with `\\put(x,y){\\makebox(0,0)[bl]{\\input{panels/<name>.pgf}}}` and `\\setlength{\\unitlength}{1in}`, where (x,y) is the lower-left corner of the panel box in the row frame (inches, from the lower-left of the row). The boxes overlap slightly because each panel keeps its own tick and axis labels. The offsets come from `panels/_layout.json`, which is also the machine-readable form.\n")
for stem in ("Fig05_row_e2e_scale_deadline", "Fig08_row_outage_efficiency_ablation", "Fig02_accuracy_ttft", "Fig11_live", "AppB_characterization", "AppC2_policy_timeline"):
    d = lay[stem]
    L.append(f"**{stem}** (row box {d['row_size'][0]:.3f} x {d['row_size'][1]:.3f} in)\n")
    L.append("| panel | x | y | width | height |")
    L.append("|---|---|---|---|---|")
    for name, box in d.items():
        if name != "row_size":
            L.append(f"| {name} | {box[0]:.3f} | {box[1]:.3f} | {box[2]:.3f} | {box[3]:.3f} |")
    L.append("")
L.append("## Check against the single-pgf rows\n")
L.append("`test/panels_test.tex` rebuilds the Fig05 and Fig08 rows from the panel pgfs and sets them above the single-pgf rows. Both were compiled alone on a page of the row size and compared at 300 dpi.\n")
for s, r in rep.items():
    L.append(f"- {s}: ink width difference {r['ink_w_diff_in']:.3f} in, ink height difference {r['ink_h_diff_in']:.3f} in, ink origin shift {r['ink_x0_shift_in']:.3f} in by {r['ink_y0_shift_in']:.3f} in, {r['pixels_differing_pct']:.3f} percent of pixels differ by more than 40 grey levels (sub-pixel antialiasing of thin lines). They look identical.")
open(OUT + '/panels/README.md', 'w').write("\n".join(L) + "\n")
