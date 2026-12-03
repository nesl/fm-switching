{"gain": 2.0, "gain_ruling": "D178 (2), corrected by flash addendum 12 item 2", "form": "w_d = 1 + gain * (shortfall_d / target_d), floored at 1, PER DEVICE", "targets": {"alert": 0.25, "recall": 0.9, "assistance": 0.9}, "target_source": "D178 (1), spec v6 sections 2 and 8", "units": {"alert": "device-episode", "recall": "device", "assistance": "device"}, "currency": "on-time CLOUD answers only (D177, D178 (1)); device_on_time recorded, never added to the numerator", "alert_decision_instants_per_episode": 19, "n_offers": 26151, "n_completions": 6228, "per_device": {"asst000": {"type": "assistance", "shortfall": 0.47265, "weight": 2.050332, "episodes_closed": null, "offered": 117, "cloud_on_time": 50}, "asst001": {"type": "assistance", "shortfall": 0.130769, "weight": 1.290598, "episodes_closed": null, "offered": 117, "cloud_on_time": 90}, "asst002": {"type": "assistance", "shortfall": 0.115517, "weight": 1.256705, "episodes_closed": null, "offered": 116, "cloud_on_time": 91}, "asst003": {"type": "assistance", "shortfall": 0.378992, "weight": 1.842204, "episodes_closed": null, "offered": 119, "cloud_on_time": 62}, "asst004": {"type": "assistance", "shortfall": 0.130769, "weight": 1.290598, "episodes_closed": null, "offered": 117, "cloud_on_time": 90}, "asst005": {"type": "assistance", "shortfall": 0.069492, "weight": 1.154426, "episodes_closed": null, "offered": 118, "cloud_on_time": 98}, "dash000": {"type": "alert", "shortfall": 0.0, "weight": 1.0, "episodes_closed": 1, "offe
| counter | arm | s4 full | s5 full | s7 full | s4 half | s5 half | s7 half |
|---|---|---|---|---|---|---|---|
| session_MATERIALIZE | fair-final | 306 | 309 | 289 | 344 | 348 | 323 |
| submitted_piece | fair-final | 298 | 301 | 283 | 332 | 332 | 311 |
| touch_issued | fair-final | 2728 | 3261 | 1269 | 423 | 450 | 392 |
| touch_refused_guard | fair-final | 1172 | 810 | 569 | 1193 | 2003 | 502 |
| state_priced_build | fair-final | 298 | 301 | 283 | 332 | 332 | 311 |
| state_priced_build_gpu | fair-final | 154 | 175 | 163 | 68 | 74 | 76 |
| state_priced_build_cold | fair-final | 144 | 126 | 120 | 264 | 258 | 235 |
| belief_corrections_changed | base | 37 | 29 | 20 | 19 | 16 | 13 |
| belief_corrections_changed | fair-final | 115 | 114 | 111 | 136 | 147 | 138 |
| belief_corrections_observed_only | base | 37 | 29 | 20 | 19 | 16 | 13 |
| belief_to_cold | fair-final | 50 | 50 | 46 | 64 | 67 | 65 |
| belief_to_gpu | base | 37 | 29 | 20 | 19 | 16 | 13 |
| belief_to_gpu | fair-final | 65 | 64 | 65 | 72 | 80 | 73 |
| release_infeasible_alert | fair-final | 6418 | 5446 | 5810 | 9387 | 8372 | 8281 |
| budget_refusal | base | 872 | 427 | 25 | - | - | - |
| budget_refusal_monitor | base | 859 | 419 | 25 | - | - | - |
| budget_refusal_recall | base | 13 | 8 | - | - | - | - |
| warm_ahead_emitted | fair-final | 313 | 315 | 300 | 351 | 355 | 335 |
| chunk_trigger_size | fair-final | 247 | 271 | 259 | 240 | 260 | 252 |
| chunk_trigger_horizon | fair-final | 243 | 205 | 223 | 220 | 178 | 198 |
| guard_active_epochs | fair-final | 1884 | 1322 | 1272 | 5841 | 5862 | 5591 |
| guard_shed_warming_epochs | fair-final | 1884 | 1322 | 1272 | 5841 | 5862 | 5591 |
| state_deferred_to_guard_epochs | fair-final | 1884 | 1322 | 1272 | 5841 | 5862 | 5591 |
| state_decisions | fair-final | 101948 | 101459 | 102137 | 56856 | 53078 | 55563 |
| state_chosen_TOUCH | fair-final | 3901 | 4071 | 1839 | 1616 | 2453 | 894 |
| state_chosen_WARM | fair-final | 7 | 5 | 2 | 8 | 10 | 5 |
| state_chosen_HOLD_BACK | fair-final | 7 | 6 | 11 | 7 | 7 | 12 |
| state_hold_back_enacted | fair-final | 7 | 6 | 11 | 7 | 7 | 12 |
| harm_warm_priced | fair-final | 7769 | 6625 | 7703 | 4407 | 3169 | 4201 |
| c5_attr_suppressed_decrease | fair-final | 1616 | 2086 | 1541 | 3528 | 3336 | 2856 |
| c5_decrease | base | 1101 | 1085 | 1097 | 1104 | 1109 | 1095 |
| c5_decrease | fair-final | 4 | 5 | 3 | 3 | 6 | 5 |
| deficit_feed_completions | fair-final | 9351 | 10191 | 8561 | 5097 | 5128 | 5198 |
| cf_planner_decisions | fair-final | 101948 | 101459 | 102137 | 56856 | 53078 | 55563 |
| budget spent GPU-s | base | 1200 | 1200 | 1200 | 1188 | 1178 | 1180 |
| first budget refusal s | base | 1180.76 | 1189.6 | 1199.22 | - | - | - |
| valid | base | True | True | True | True | True | True |
| budget spent GPU-s | fair-final | 875 | 906 | 919 | 681 | 685 | 672 |
| first budget refusal s | fair-final | - | - | - | - | - | - |
| valid | fair-final | True | True | True | True | True | True |
{'state_priced_build': 298, 'state_priced_build_cold': 144, 'state_priced_build_gpu': 154}
mem {"kv_capacity_enforced": true, "gpu_kv_tokens": 62944, "pressure": {"epochs": 11994, "epochs_over_cap": 5, "peak_tokens": 63882, "intervals": [1, 1, 1, 1, 1], "host_peak_tokens": 19819, "host_epochs_over_cap": 0, "intervals_n": 5}, "enact_placement_totals": {"calls": 11994, "offloaded": 0, "kept_warm": 8382, "evicted": 6, "resident": 42}}
