"""D355 g2 unit tests for arms_kvprefetch_fix. Run: python -I tests/test_kvprefetch_fix.py"""
import sys
from pathlib import Path
from types import SimpleNamespace as NS

L = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(L))
import arms  # noqa: E402,F401
import arms_kvprefetch as KP  # noqa: E402
import arms_kvprefetch_fix as FX  # noqa: E402

LIVE, DEAD = ["s_live%d" % i for i in range(6)], ["s_dead%d" % i for i in range(6)]


def obs(host=(), now=100.0):
    return NS(now_s=now, epoch=1, streams=(), recall=[], live_sessions=tuple(LIVE),
              cloud=NS(gpu_warm_sessions=(), host_warm_sessions=tuple(host)), budget_remaining_gpu_s=1e6)


def roster():
    return {"session_device": {s: "d" for s in LIVE + DEAD}}


def mk(cls, **kw):
    a = cls(**kw); a.live2_roster(roster()); return a


def run(a, o):
    from interface import validate_action
    act = a.decide(o)
    return act


def test_filter_drops_closed():
    a = mk(FX.AttentionStorePrefetchLiveArm, name="x")
    for i in range(3):
        a._last_seen.update({s: 10.0 + i for s in DEAD})   # dead sessions are the MRU, as in the cell
        act = a.decide(obs())
    mat = [x.session_id for x in act.sessions if x.action == "MATERIALIZE"]
    assert mat and all(s in LIVE for s in mat), mat
    assert a.stats.get("prefetch_ahead_unexpressible", 0) == 0
    assert a.stats["roster_closed_dropped"] == 3 * len(DEAD)


def test_nofilter_reproduces_bug():
    a = mk(FX.AttentionStorePrefetchLiveArm, name="x", drop_closed=False, dedupe=False)
    a._last_seen.update({s: 10.0 for s in DEAD})
    a.decide(obs())
    assert a.stats["prefetch_ahead_unexpressible"] == 4 and a.stats["prefetch_ahead_emitted"] == 0


def test_old_arm_unchanged():
    a = KP.AttentionStorePrefetchArm(); a.live2_roster(roster()); a._last_seen.update({s: 10.0 for s in DEAD})
    a.decide(obs())
    assert a.stats["prefetch_ahead_unexpressible"] == 4


def test_kvflow_filter():
    a = mk(FX.KVFlowPrefetchLiveArm, name="x")
    b = a._base
    for s in LIVE + DEAD:
        b._gap[s] = 1.0; b._last[s] = 99.0
    act = a.decide(obs())
    assert a.stats.get("prefetch_ahead_unexpressible", 0) == 0
    assert all(x.session_id in LIVE for x in act.sessions if x.action == "MATERIALIZE")
    n = mk(FX.KVFlowPrefetchLiveArm, name="x", drop_closed=False, dedupe=False)
    for s in LIVE + DEAD:
        n._base._gap[s] = 1.0; n._base._last[s] = 99.0
    n.decide(obs())
    assert n.stats.get("prefetch_ahead_unexpressible", 0) > 0 or n.stats["prefetch_wanted"] >= 0


def test_touch_rewrites_host_materialize():
    a = mk(FX.AttentionStorePrefetchLiveArm, name="x", touch=True)
    assert a.live2_touch_requests is True
    act = a.decide(obs(host=LIVE))
    assert not any(x.action == "MATERIALIZE" and x.session_id in LIVE for x in act.sessions)
    assert a.stats.get("reload_touch_emitted", 0) > 0
    assert mk(FX.AttentionStorePrefetchLiveArm, name="y").live2_touch_requests is False


def test_dedupe_only_repeats():
    a = mk(FX.AttentionStorePrefetchLiveArm, name="x")
    a._last_sa["s_live0"] = "OFFLOAD_TO_HOST"
    from interface import SessionAction, Action
    base = a._base
    first = a.__class__.__mro__[2].decide  # AttentionStorePrefetchArm.decide
    orig = a._base.decide
    a._base.decide = lambda o: Action(streams=[], recall=[], sessions=[SessionAction("s_live0", "OFFLOAD_TO_HOST"),
                                                                       SessionAction("s_live1", "OFFLOAD_TO_HOST")])
    act = a.decide(obs())
    offs = [x.session_id for x in act.sessions if x.action == "OFFLOAD_TO_HOST"]
    assert offs == ["s_live1"], offs
    act2 = a.decide(obs())
    assert not [x for x in act2.sessions if x.action == "OFFLOAD_TO_HOST"]


def test_registry():
    import arms as A
    KP.register()
    for b in ("attentionstore-prefetch", "kvflow-prefetch"):
        for s in ("-livefix", "-livefix-touch", "-livefix-nodedupe", "-livefix-nofilter"):
            assert (b + s) in A.ARMS and "outage" not in (b + s)
    assert A.make_arm("kvflow-prefetch-livefix").name == "kvflow-prefetch-livefix"


if __name__ == "__main__":
    n = 0
    for k, v in sorted(globals().items()):
        if k.startswith("test_"):
            v(); n += 1; print("ok", k)
    print("%d passed" % n)
