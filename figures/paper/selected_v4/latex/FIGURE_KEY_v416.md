# COVEX figure key, v4.16 (for the Overleaf agent)

This key updates v4.15. Sections 0 to 3 of v4.15 (files, preamble, legend.tex, layout rules), Figures 1 to 4, Appendix B and Appendix C stay as written there, with two changes:
- Figure 1 (teaser) shows twelve baselines, with only the current Mooncake port (new `Fig01_teaser.pgf`).
- `legend.tex` gains three macros (section A below).

Sections 4 (Figures 5 to 7), 5 (Appendix) and 6 (text references) of v4.15 are REPLACED by this file.

Source: branch `figs-v416-appendix` at the commit flash reports for v4.16b. Upload every file named below to `figures/paper/panels/`, keeping its name.

---

## A. Add to `figures/paper/legend.tex`

```latex
% Neutral line styles for the prediction-error CDF (query types, not policies)
\definecolor{cblack}{rgb}{0.10,0.10,0.10}
\definecolor{cmid}{rgb}{0.45,0.45,0.45}
% Filled grey box and hatched box for no outage / outage
\newcommand{\lgfull}[1]{{\lgfont\tikz[baseline=-0.6ex]{\fill[cgreyfull](0,-0.09)rectangle(0.25,0.09);}~#1}}
% Thin rule that introduces a sub-legend, e.g. "(d)"
\newcommand{\lgpanel}[1]{{\lgfont\textbf{#1}~}}
```

---

## B. Main-text figures

Panel order and files:

| figure | label | (a) | (b) | (c) | (d) |
|---|---|---|---|---|---|
| 5, §5.3 | `fig:row1` | `Fig5_a.pgf` first-token time over the run, 32 devices | `Fig5_b.pgf` per-device service, 16 devices | `Fig5_c.pgf` per-device service, 32 devices | `Fig5_d.pgf` live and emulated gain across RTT |
| 6, §5.3 | `fig:testbed` | testbed image (single column) | | | |
| 7, §5.4 and §5.5 | `fig:row2` | `Fig7_a.pgf` ablation with eager warming | `Fig7_b.pgf` prefill tokens by outcome | `Fig7_c.pgf` cache hit rate | `Fig7_d.pgf` first-token prediction error |
| 8, §5.6 | `fig:row3` | `Fig8_a.pgf` gain against fleet size | `Fig8_b.pgf` first-token time against fleet size | `Fig8_c.pgf` gain across recall deadlines | `Fig8_d.pgf` gain without and with an outage |

Every panel letter is printed inside its PGF at the top left. Deadline reference lines carry their own small labels ("1 s", "3 s") inside the panels, so they need no legend entry.

DELETE from the source: the old Figure 6 (outage, prefill, cache hit, memory) row, the old Figure 7 (ablation, live, testbed) row, and any input of `Fig05_*`, `Fig08_*`, `Fig06_d_memory` or `Fig11_*` in the main text.

### Figure 5 (figure*)

```latex
\begin{figure*}[t]
\centering
\lgline{ccovex}{\textbf{COVEX (ours)}}\lgsep
\lgline{cmoon}{Mooncake}\lgsep
\lgline{ccasc}{Confidence cascade}\lgsep
\lgline{cllf}{LLF}\lgsep
\lgsolid{cgrey}{Live}\lgsep
\lgdash{cgrey}{Emulated}\par\vspace{-4pt}
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig5_a.pgf}\end{minipage}\hfill
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig5_b.pgf}\end{minipage}\hfill
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig5_c.pgf}\end{minipage}\hfill
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig5_d.pgf}\end{minipage}
\caption{(a) Median first-token time over the run with 32 devices. (b,c) Fraction of devices whose on-time cloud response rate reaches at least the given share of the target of their query type, with 16 and 32 devices. (d) Gain on the testbed and in the emulated harness across round-trip times, with 16 devices.}
\label{fig:row1}
\end{figure*}
```

### Figure 6, testbed (single column)

Reuse the testbed image file of the current live-deployment figure. Place the source in the Hardware testbed paragraph of §5.3 (layout rule 5 of v4.15 for a right-column float).

```latex
\begin{figure}[t]
\centering
\includegraphics[width=\columnwidth]{<SAME FILE AS THE CURRENT TESTBED IMAGE>}
\caption{Hardware testbed. Three Jetson AGX Orins and 13 emulated devices on an A6000 workstation share the H100 server over an emulated wireless link.}
\label{fig:testbed}
\end{figure}
```

If the image carries its own panel letter, crop it off.

### Figure 7 (figure*)

```latex
\begin{figure*}[t]
\centering
\lgbar{ccovex}{\textbf{COVEX (ours)}}\lgsep
\lgbar{cmoon}{Mooncake}\lgsep
\lgbar{ccasc}{Confidence cascade}\lgsep
\lgbar{cllf}{LLF}\lgsep
\lgfull{Full memory}\lgsep
\lghatch{Half memory}\lgsep\lgsep
\lgpanel{(d)}\lgsolid{cblack}{Alert}\lgsep
\lgdash{cmid}{Assistance}\lgsep
\lgdot{cblack}{Recall}\par\vspace{-4pt}
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig7_a.pgf}\end{minipage}\hfill
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig7_b.pgf}\end{minipage}\hfill
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig7_c.pgf}\end{minipage}\hfill
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig7_d.pgf}\end{minipage}
\caption{(a) Gain with 32 devices as mechanisms are added, under full and halved memory, and with the planner replaced by eager warming. The dashed line marks Mooncake. (b) Prefill tokens by outcome and (c) cache hit rate with 16 and 32 devices. (d) Absolute error of the predicted first-token time of admitted queries with 32 devices.}
\label{fig:row2}
\end{figure*}
```

If the legend overflows one line, break it with `\par` before `\lgpanel{(d)}`.

### Figure 8 (figure*)

```latex
\begin{figure*}[t]
\centering
\lgline{ccovex}{\textbf{COVEX (ours)}}\lgsep
\lgline{cmoon}{Mooncake}\lgsep
\lgline{ccasc}{Confidence cascade}\lgsep
\lgline{cllf}{LLF}\lgsep
\lgfull{No outage}\lgsep
\lghatch{Outage}\par\vspace{-4pt}
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig8_a.pgf}\end{minipage}\hfill
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig8_b.pgf}\end{minipage}\hfill
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig8_c.pgf}\end{minipage}\hfill
\begin{minipage}[t]{0.245\textwidth}\vspace{0pt}\centering\input{figures/paper/panels/Fig8_d.pgf}\end{minipage}
\caption{(a,b) Gain over device-only responses and median first-token time as the fleet grows. (c) Gain across recall deadlines with 16 devices. (d) Gain with 20 devices without and with an outage that disconnects 14 recall devices for 300\,s, mean of two seeds. Panels (a) to (c) are means of three seeds.}
\label{fig:row3}
\end{figure*}
```

---

## C. Appendix

- Appendix B (model characterization) and Appendix C (policy timeline): unchanged from v4.15.
- New appendix section "Prediction Accuracy" (Appendix X), one single-column figure:

```latex
\begin{figure}[t]
\centering
\lgsolid{cblack}{Alert}\lgsep\lgdot{cblack}{Recall}\par\vspace{-4pt}
\input{figures/paper/panels/AppX_belief.pgf}
\caption{Absolute difference between the residency belief of \sys{} and the fraction of the history that the engine reports as cached, for admitted queries with 32 devices. Alert values come from one instrumented run (seed 4). The alert curve starts at the 11\% of alerts with no error.}
\label{fig:app-belief}
\end{figure}
```

- New appendix section "Memory Pressure" (Appendix Z), one single-column figure:

```latex
\begin{figure}[t]
\centering
\lgbar{ccovex}{\textbf{COVEX (ours)}}\lgsep\lgbar{cmoon}{Mooncake}\lgsep
\lgbar{ccasc}{Confidence cascade}\lgsep\lgbar{cllf}{LLF}\par
\lgfull{Full memory}\lgsep\lghatch{Half memory}\par\vspace{-4pt}
\input{figures/paper/panels/AppZ_memory.pgf}
\caption{Gain over device-only responses with 16 devices under full and halved cloud memory, mean of three seeds.}
\label{fig:app-memory}
\end{figure}
```

Do NOT use: `Fig11_c.pgf`, `AppDev_*`, `AppPred_*`, `Fig7_ablation_full/half.pgf`, `Fig08_d_eager_alt.pgf` (all superseded by the files above), any `*_row_legend.pgf`.

---

## D. Text references

| place | reference |
|---|---|
| §5.3 headline (84 against 6) | `Figure~\ref{fig:row3}a` |
| §5.3 per-device sentence | `Figure~\ref{fig:row1}b,c` |
| §5.3 Impact (first-token time) | `Figure~\ref{fig:row1}a` |
| §5.3 Hardware testbed | `Figure~\ref{fig:testbed}` |
| §5.3 testbed Impact | `Figure~\ref{fig:row1}d` |
| §5.4 ablation | `Figure~\ref{fig:row2}a` |
| §5.5 prefill, cache hit | `Figure~\ref{fig:row2}b`, `c` |
| §5.5 prediction error | `Figure~\ref{fig:row2}d`; residency belief `Appendix~\ref{app:prediction}` |
| §5.6.1 scaling | `Figure~\ref{fig:row3}a,b`; Impact `Figure~\ref{fig:row3}b` |
| §5.6.2 deadlines | `Figure~\ref{fig:row3}c` |
| §5.6.3 outages | `Figure~\ref{fig:row3}d` |
| §5.4 memory sentence | `Appendix~\ref{app:memory}` |
