"""Writes panels/<name>.rows.json for every panel exported from a multi-panel figure, as the subset of the figure's rows that the panel draws."""
import json
import os

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../figures/paper/selected_v4"))
MAP = {
    "Fig02_accuracy_ttft": {"Fig02_a": ["a"], "Fig02_b": ["b"]},
    "Fig05_row_e2e_scale_deadline": {"Fig05_a": ["a"], "Fig05_b": ["b"], "Fig05_c": ["c"], "Fig05_d": ["d"]},
    "Fig08_row_outage_efficiency_ablation": {"Fig08_a": ["a", "summary_a"], "Fig08_b": ["b"], "Fig08_c": ["b"], "Fig08_d": ["d", "summary_d"]},
    "Fig11_live": {"Fig11_b": ["(b)"], "Fig11_c": ["(c)"]},
    "AppB_characterization": {"AppB_a": ["a"], "AppB_b": ["b"], "AppB_c": ["c"]},
    "AppC2_policy_timeline": {"AppC2_a": ["queries", "events"], "AppC2_b": ["tier", "events"], "AppC2_c": ["admission", "events"], "AppC2_d": ["planner", "events"], "AppC2_e": ["first token", "events"]},
    "AppB3_ap_time": {"AppB3_a": None},
    "AppC_all_baselines": {"AppC_all_a": None},
    "AppC1_half_memory": {"AppC1_a": None},
}

for stem, panels in MAP.items():
    d = json.load(open(f"{OUT}/{stem}.rows.json"))
    for name, keys in panels.items():
        rows = [r for r in d["rows"] if keys is None or r["panel"] in keys or (r.get("kind") == "event" and "events" in keys)]
        if not rows:
            raise RuntimeError(f"no rows for {name}")
        cells = sorted({r["cell"] for r in rows if r.get("cell")})
        sources = sorted({r["source"] for r in rows if r.get("source")})
        note = "Fig08_c (cache hit rate) draws the cache_hit_rate field of these rows" if name == "Fig08_c" else None
        seeds = sorted({r["seed"] for r in rows if r.get("seed") is not None}) or d["seeds"]
        m = dict(panel_file=name, figure=stem, origin_main_sha=d["origin_main_sha"], seeds=seeds, source_cells=cells or d.get("source_cells", []), sources=sources, notes=(d["notes"] or []) + ([note] if note else []), rows=rows)
        json.dump(m, open(f"{OUT}/panels/{name}.rows.json", "w"), indent=1, default=str)
        print(name, "rows", len(rows), "cells", len(m["source_cells"]), "seeds", seeds)
