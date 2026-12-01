# pre_d356 archive (written, NOT yet moved)

This working tree is at commit 17bdf159 and does not contain figures/paper, reports/figdata or experiments/analysis, which exist only on origin/main. The archive move therefore could not be run here. Run MOVE_ON_SYNCED_TREE.sh from a tree synced to origin/main, then commit.

What moves and why: all of figures/paper/E*, F*, M*, P*, preview/, contact_sheet*, GALLERY*, selected/legacy/, selected/P*, selected/F_collapse_timeline and selected/d356_data were built on pilot, pre-D356 or partial-seed cells. reports/figdata/F*.csv, F*.schema.json, F1_units.* and selected/ hold pre-D356 figdata rows and move to reports/figdata/archive/pre_d356/. Nothing is deleted. The new code refuses archived sources (fdata.guard) and refuses any cell that is not in experiments/analysis/figures/final/cells/.

## Moved (done on the synced tree, filesystem mv only, nothing deleted)
All of figures/paper/* except final/ moved to figures/archive/pre_d356/paper/. In reports/figdata/ only F*.csv, F*.csv.gz, F*.schema.json and selected/ moved to reports/figdata/archive/pre_d356/. reports/figdata/d356/ (the D356 cell table) and READINESS.md were NOT moved: the first is current data, the second is a status note. The earlier MOVE_ON_SYNCED_TREE.sh would have moved reports/figdata/d356 and was not run.

figM1 to figM7b (figures/motivation/figM*): earlier drafts of the motivation set, superseded by M1 to M8 and P2; moved here on the owner's ruling (2026-12-01), filesystem mv only. Their scripts (plots/motivation/figM*.py) were not moved.
