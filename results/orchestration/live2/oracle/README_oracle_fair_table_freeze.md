# FAIR oracle table: freeze record (2026-11-27)

**Frozen file:** `results/orchestration/live2/oracle/oracle_fair_table.json`
- sha256: `f67be762b15762e44d0cb1bbad9924599f896cc07e3bb4b6cf0c91c4b408c562`
- git blob hash: `947ad92a102581a9fcf0e30f7ac936832a15f511`
- last changed in commit `d6b24cb9` (2026-11-25 12:44, "StudyORACLE D268 corrected: FAIR table conditioned on context sent, not cache state"); written by `experiments/analysis/oracle/oracle_fair_table.py` (a51c219a), model qwen3vl32b.

**Class accuracies (pooled across arms, seeds 4 to 7, n16 cells at 1x and `_kv0.5r`; WITH_HISTORY iff prompt_tokens >= 2,000):** recall|cloud|WITH_HISTORY 0.568799 (7,201 of 12,660); recall|cloud|WITHOUT_HISTORY 0.212222 (639 of 3,011); recall|device|NA 0.257732 (250 of 970); single_shot|cloud|COLD 0.621881 (648 of 1,042); single_shot|device|NA 0.547985 (571 of 1,042).

**Oracle total used by the scoring scripts:** robot rows x (0.568799 - 0.257732) + SS rows x (0.621881 - 0.547985), with the FULL row counts of the cell (SS rows, not the SS on-time count). Verified against the reported totals: n16 s4 67.44 (132 robot, 357 SS rows), n20 s4 105.55 (283, 237), n32 s4 164.82 (417, 475), B2 s4 88.82 (229, 238), n20 s5 86.79 (222, 240).

**FREEZE (user ruling, 2026-11-27):** the definition is unchanged (option (a)). Seeds 1 to 3 (post-freeze held-out) are scored with THESE EXACT dev-seed constants. The table must NOT be regenerated once held-out cells exist; if anything triggers a regeneration, STOP and report. Scoring scripts read the constants from this file (not hard-coded rounded values) and print the constants, this source path with its git hash and the robot and SS row counts used for the oracle total.


## D345 amendment (2026-11-28, user-approved): v2 SS constants for HELD-OUT scoring

The v1 table above is KEPT UNCHANGED and is SUPERSEDED FOR HELD-OUT SCORING ONLY. Dev results keep v1 (the letter-template SS constants) and are documented as such. The robot constants are unchanged, bit for bit.

`oracle_fair_table_v2.json` (sha256 `b7261deaf9e89953d53b82bf08e8dba52f8576f168ab1debff493710b9d7161f`) replaces ONLY the two `single_shot` accuracies, with cloud-B and device-B accuracy on identical JPEG bytes (q90 staged frames, sha16 matched 1,042 of 1,042), harness wrap, SS format B (RefSpatial one point; RWQ MCQ and free-form with the A content), headline over the 730 EVAL questions the harness samples: cloud 0.712329 (520/730), device 0.615068 (449/730), gap +0.097260 [+0.0658, +0.1315]. All-1,042 beside it: 735/1,042 vs 638/1,042, gap +0.093090 [+0.0643, +0.1209]. v1 values: 0.621881, 0.547985, gap 0.073896. Selection: `fair_const.load()` still returns v1; `load_v2()` verifies the v2 sha256 (hard error on mismatch); `FAIR_TABLE=v1|v2` via `table_choice` (default v1). This is a new file, not a regeneration of v1.
