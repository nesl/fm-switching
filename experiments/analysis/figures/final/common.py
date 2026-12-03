"""Shared access for the figure builders: seed-aware condition lookup and metric extraction."""
import fdata
import conds
import dlog

_C = {}


def cond(seed):
    if seed not in _C:
        _C[seed] = conds.conditions(seed)
    return _C[seed]


def cell(seed, cname, arm):
    d = cond(seed)[cname]
    if arm not in d:
        raise KeyError(f"no cell for {arm} in {cname} seed {seed}")
    return d[arm]


def sc(seed, cname, arm):
    return fdata.score(cell(seed, cname, arm))


def metric(seeds, cname, arm, fn, rows=None, panel=None, x=None, series=None, label=None):
    """fn(score dict, cell name) -> value. Returns the list over seeds and records provenance."""
    out = []
    for s in seeds:
        c = cell(s, cname, arm)
        v = fn(fdata.score(c), c)
        out.append(v)
        if rows is not None:
            rows.add(panel, series or arm, x, v, cell=c, seed=s, metric=label)
    return out


def gain(s, c):
    return s["gain"]


def recall_frac(s, c):
    return s["core"]["robot_correct"] / s["core"]["robot_n"]


def assist_frac(s, c):
    return s["core"]["ss_correct"] / s["core"]["ss_n"]


def alert_att(s, c):
    return s["core"]["dash_attain_per_episode"]


def median_ttft(s, c):
    return dlog.median([r["ttft"] for r in dlog.requests(c) if r["ttft"] is not None])


def dev_recall_frac(s, c):
    return s["dev"]["robot_correct"] / s["dev"]["robot_n"]


def dev_assist_frac(s, c):
    return s["dev"]["ss_correct"] / s["dev"]["ss_n"]
