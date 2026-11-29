#!/usr/bin/env python3
"""`kvflow-prefetch-livefix-v3` unit tests. CPU only. Run: python -I test_kvprefetch_v3.py"""
import sys
from pathlib import Path
from types import SimpleNamespace as NS

L = Path(__file__).resolve().parents[1]
for p in (L, L / "hybrid", L / "tests", L / ".." / "baselines", L / ".." / "sim"):
    sys.path.insert(0, str(p))
import arms as A  # noqa: E402
from interface import CloudState, Observation  # noqa: E402

LIVE, DEAD = ["live%d" % i for i in range(3)], ["dead0"]


def _obs(now, gpu=(), host=(), live="auto"):
    cloud = NS(gpu_warm_sessions=tuple(gpu), host_warm_sessions=tuple(host))
    o = NS(now_s=now, epoch="x", streams=(), recall=(), cloud=cloud, budget_remaining_gpu_s=1e6)
    if live != "none":
        o.live_sessions = tuple(LIVE) if live == "auto" else tuple(live)
    return o


def _real(now, gpu, host, live):
    cl = CloudState({}, {}, 0.0, 0.0, tuple(gpu), tuple(host), {})
    return Observation(now_s=now, epoch="steady" if False else _epoch(), streams=(), recall=(),
                       cloud=cl, budget_remaining_gpu_s=1e6, live_sessions=tuple(live))


def _epoch():
    from interface import EPOCH_KINDS
    return sorted(EPOCH_KINDS)[0]


def _acts(act):
    return sorted((s.session_id, s.action) for s in act.sessions)


def _mk(name, cap=None):
    a = A.make_arm(name)
    a.live2_roster({"session_device": {s: "d" for s in LIVE + DEAD}})
    if cap is not None:
        a._base.cap = cap
    return a


def test_registry():
    assert "kvflow-prefetch-livefix-v3" in A.ARMS and "outage" not in "kvflow-prefetch-livefix-v3"
    a = A.make_arm("kvflow-prefetch-livefix-v3")
    assert a.name == "kvflow-prefetch-livefix-v3"
    assert a.live2_describe()["kv_prefetch_v3"]["skip_ended_sessions"] is True
    assert A.make_arm("kvflow-prefetch-livefix").name == "kvflow-prefetch-livefix"


def test_ended_session_not_addressed():
    v, d = _mk("kvflow-prefetch-livefix-v3"), _mk("kvflow-prefetch-livefix")
    o = _obs(10.0, gpu=LIVE + DEAD)
    av, ad = _acts(v.decide(o)), _acts(d.decide(o))
    assert ("dead0", "KEEP_GPU_WARM") in ad
    assert all(s != "dead0" for s, _a in av), av
    assert av == [x for x in ad if x[0] != "dead0"]
    assert v.stats["v3_ended_filtered"] == 1


def test_identity_while_all_open():
    v, d = _mk("kvflow-prefetch-livefix-v3"), _mk("kvflow-prefetch-livefix")
    for i, (g, h) in enumerate([(LIVE, ()), (LIVE[:2], LIVE[2:]), ((), LIVE), (LIVE[:1], LIVE[1:])]):
        o = _obs(1.0 + i, gpu=g, host=h)
        assert _acts(v.decide(o)) == _acts(d.decide(o)), i
    assert v.stats.get("v3_ended_filtered", 0) == 0


def test_empty_live_sessions_is_identity():
    v, d = _mk("kvflow-prefetch-livefix-v3"), _mk("kvflow-prefetch-livefix")
    o2 = _obs(11.0, gpu=LIVE + DEAD, live=())
    assert _acts(v.decide(o2)) == _acts(d.decide(o2))


def test_real_dataclasses():
    v = _mk("kvflow-prefetch-livefix-v3")
    o = _real(10.0, LIVE + DEAD, (), LIVE)
    acts = _acts(v.decide(o))
    assert acts and all(s in LIVE for s, _a in acts)
    assert tuple(o.cloud.gpu_warm_sessions) == tuple(LIVE + DEAD)


def test_capacity_effect_is_the_only_live_difference():
    # an ended resident node is 11,000 tokens inside `evict`'s total; when capacity binds it can
    # displace a live session's OFFLOAD. This documents the one channel through which v3 may differ
    # from livefix for a LIVE session.
    cap = 3 * 11000
    v, d = _mk("kvflow-prefetch-livefix-v3", cap), _mk("kvflow-prefetch-livefix", cap)
    for a in (v, d):
        for s in LIVE + DEAD:
            a._base._gap[s] = 50.0 if s == "dead0" else 1.0
            a._base._last[s] = 9.0
    o = _obs(10.0, gpu=LIVE + DEAD)
    av, ad = dict(_acts(v.decide(o))), dict(_acts(d.decide(o)))
    assert ad["dead0"] == "OFFLOAD_TO_HOST" and av.get("dead0") is None
    assert all(av[s] == ad[s] == "KEEP_GPU_WARM" for s in LIVE)


if __name__ == "__main__":
    n = 0
    for k, f in sorted(globals().items()):
        if k.startswith("test_"):
            f(); n += 1; print("ok", k)
    print("%d passed" % n)
