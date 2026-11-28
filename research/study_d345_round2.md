SS2 PROMPT PROFILE 2 (D345 job 2, round 2). Staged under scratchpad/ssprof2/. Read-only on the repo (git show origin/main
c0bf89b9), no GPU, no server, no Orin/H100 run, nothing pushed. Previous notes: out_prev_ssprof.txt.

FILES
  ss2_prompt_profile.py          UPDATED runner (copy; original kept as ss2_prompt_profile.orig.py)
  run_plan.sh h100_recipe.sh orin_recipe.sh   order of work and the exact commands (NOT run)
  ss_first_token_report.txt      first-token vs completion investigation (answer 1)
  eval_vs_full_report.txt        EVAL vs all-1,042 question set (answer 2), eval_vs_full.py / .txt
  ss_ft_analysis.py / _out.txt   the 35-cell join (7,379 SS answers), cells/ = the staged outcomes and request logs
  selftest2/t.py                 synthetic summarize test with the committed answers as the offline control (passes)
  dry_new_{harness,offline}.txt  --dry after the edits

RUNNER CHANGES
  1. headline 2 s metric = completion: frac_within_2s_completion; first-line figure renamed DIAGNOSTIC_NOT_HEADLINE.
  2. summarize: gaps computed for the EVAL part and for all 1,042 (table_eval_part / table_all_1042, pooled_*), the
     pooled gap now has a paired-bootstrap CI; headline_A_gap_harness_wrap = A, harness wrap both tiers, EVAL headline,
     all-1,042 beside it, offline-wrap numbers listed as reproduction_control_offline_wrap; frozen constant noted as ALL.
  3. reproduction control now also checks observed k against 648 / 571 per subset (reproduces_committed_k).
  4. new --image-audit (CPU): per-question sha16 of staged files vs manifest PNGs, so the Orin image source is decided
     by data, not by assumption.
  5. wrap default stays harness for every format; offline is for the A control only; --part default stays all
     (every run profiles all 1,042, so EVAL and ALL both come from one pass).
  6. prompts and bodies unchanged: --dry for A, B, C in both wraps is byte-identical to the staged dry_harness.txt and
     dry_offline.txt (positive control, cmp clean, re-run after the last edit).

FLAGS
  * Orin image bytes: the committed 4B ran q90 re-encodes under default mm-processor kwargs (min_pixels floor 65,536; no SS2
    image is under it). The harness wrap sends raw bytes; the Orin has only manifest PNGs, the H100 the staged files.
    summarize REFUSES a mixed-bytes pair. If the audit shows differing sha16, copy the staged files (about 1,042 files)
    to the Orin: recipe in orin_recipe.sh. This is a deviation from the "manifest" instruction only if the audit forces it.
  * D345 said H100 GPU 2; HOST_H100.md says GPU 3 preferred. Left to flash.
  * No E-id for this job in research/EXPERIMENTS.md (CLAUDE.md requires one before running). Results dir
    results/fidelity/ss2_prompt_profile_2026-11-28 (user wrote results/ss2_prompt_profile_...; CLAUDE.md forbids).
  * Model slugs qwen3vl32b/qwen3vl4b are not in the CLAUDE.md slug table.
