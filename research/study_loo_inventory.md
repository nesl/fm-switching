LOO inventory (origin/main extract at ./t). See SubagentHandback report for the table.
cand-tl = make_rung3(predictive_belief, book_belief, la_arrival, engine_resync, pb_wire_tokens, pb_host_engine_model, pb_touch_guard) arms_v6cfr3.py:r3candtl; + `_qp` cell tag (driver v45, run_live2_real.py:828, fleet/links.py:158).
rung3 defaults ON: release_recheck, deficit_feed, ordering, split, planner_reads_feed, qcache_key_fix (arms_final_ladder.py:475).
Dependency chain enforced at coordinator.py:381,399,402,464-477 and arms_final_ladder.py make_rung3: tl->host->er->pb ; wire->pb ; 0b->pb (+d162 pricing) ; B->pb+0b.
