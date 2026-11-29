#!/usr/bin/env python3
"""`mooncake-v3` unit tests (prediction-based early rejection). CPU only. Run: python -I test_mooncake_v3.py"""
import sys
import types
import unittest
from pathlib import Path

L = Path(__file__).resolve().parents[1]
for p in (L, L / "hybrid", L / "tests", L / ".." / "baselines", L / ".." / "sim"):
    sys.path.insert(0, str(p))

import run_live2_real  # noqa: F401,E402
import arms as A  # noqa: E402
import arms_mooncake_v3 as M3  # noqa: E402
import d249_queue_visibility as QV  # noqa: E402
from interface import InFlightWork, RecallQuery  # noqa: E402

RATE = M3.PREFILL_TOK_S


def _row(i, tok, qtype="recall"):
    return InFlightWork(request_id="r%d" % i, device_id="d", qtype=qtype, kind="whole",
                        uncached_tokens=tok, slack_s=1.0)


def _obs(now=10.0, rows=(), recall=(), streams=("dash000",), epoch="stream_arrival", gpu=()):
    cloud = types.SimpleNamespace(queued_by_class={}, gpu_warm_sessions=tuple(gpu), host_warm_sessions=(),
                                  in_flight_work=tuple(rows))
    return types.SimpleNamespace(now_s=now, epoch=epoch, cloud=cloud, recall=tuple(recall),
                                 streams=tuple(types.SimpleNamespace(stream_id=s) for s in streams))


def _q(sid, slack=3.0, tok=1000, ready="COLD", now=10.0):
    return RecallQuery(query_id="q" + sid, session_id=sid, category="recall", arrival_s=now,
                       deadline_s=now + slack, evidence=(), readiness=ready, readiness_tokens=tok)


def _mk(name="mooncake-v3"):
    a = A.make_arm(name)
    a.gpu_warm_slots = 4
    return a


def _dec(act):
    return {r.query_id: r.decision for r in act.recall}


def _modes(act):
    return {s.stream_id: s.mode for s in act.streams}


class V3(unittest.TestCase):
    def test_registry_and_switch_scope(self):
        for n in ("mooncake-v3", "mooncake-v3-noreject"):
            self.assertIn(n, A.ARMS)
            self.assertNotIn("outage", n)
        self.assertTrue(QV.arm_enables(_mk("mooncake-v3")))
        self.assertFalse(QV.arm_enables(_mk("mooncake-v3-noreject")))
        self.assertFalse(QV.arm_enables(_mk("mooncake-v2-dedup")))
        self.assertIn("mooncake-v2-dedup", A.ARMS)

    def test_iii_no_load_nothing_rejected(self):
        a = _mk()
        act = a.decide(_obs(recall=[_q("a"), _q("b", slack=3.0, tok=500)], streams=("dash000", "dash001")))
        self.assertEqual(_dec(act), {"qa": "CLOUD", "qb": "CLOUD"})
        self.assertEqual(_modes(act), {"dash000": "cloud", "dash001": "cloud"})
        self.assertEqual(a.stats["recall_REJECT"] + a.stats["monitor_REJECT"], 0)

    def test_i_monitor_rejected_when_predicted_ttft_over_deadline(self):
        a = _mk()
        tok = int(1.2 * RATE)
        act = a.decide(_obs(rows=[_row(1, tok)]))
        self.assertEqual(_modes(act), {"dash000": "local"})
        self.assertEqual(a.stats["monitor_REJECT"], 1)
        self.assertEqual(a.reject_by_class["monitor"], 1)
        act = a.decide(_obs(rows=[_row(1, int(0.5 * RATE))]))
        self.assertEqual(_modes(act), {"dash000": "cloud"})

    def test_ii_recall_rejected_when_predicted_ttft_over_slack(self):
        a = _mk()
        q = _q("a", slack=3.0, tok=1000)
        own = M3.C.recall_ttft_s(1000, "COLD")
        tok = int((3.0 - own + 0.5) * RATE)
        act = a.decide(_obs(rows=[_row(1, tok)], recall=[q], streams=()))
        self.assertEqual(_dec(act), {"qa": "REJECT"})
        self.assertEqual(a.reject_by_class["recall"], 1)
        tok = int((3.0 - own - 0.5) * RATE)
        act = a.decide(_obs(rows=[_row(1, tok)], recall=[q], streams=()))
        self.assertEqual(_dec(act), {"qa": "CLOUD"})

    def test_every_type_uses_its_own_deadline(self):
        a = _mk()
        tok = int(2.0 * RATE)
        act = a.decide(_obs(rows=[_row(1, tok)], recall=[_q("a", slack=3.0, tok=500)]))
        self.assertEqual(_dec(act), {"qa": "CLOUD"})
        self.assertEqual(_modes(act), {"dash000": "local"})

    def test_iv_load_estimate_monotone_in_queue(self):
        a = _mk()
        seen = []
        for tok in (0, 1000, 5000, 20000, 60000):
            a2 = _mk()
            a2.decide(_obs(rows=[_row(1, tok)], recall=[_q("a", slack=1e9)]))
            seen.append(a2.stats["pred_ttft_max_s"])
            self.assertAlmostEqual(a2.queue_ahead_tokens(_obs(rows=[_row(1, tok)])), tok)
        self.assertEqual(seen, sorted(seen))
        self.assertLess(seen[0], seen[-1])
        r = [_row(i, 4000) for i in range(6)]
        v = []
        for k in range(len(r) + 1):
            a3 = _mk()
            a3.decide(_obs(rows=r[:k], streams=("d0",)))
            v.append(a3.stats["pred_ttft_max_s"])
        self.assertEqual(v, sorted(v))

    def test_admitted_recalls_load_later_ones_in_epoch(self):
        a = _mk()
        own = M3.C.recall_ttft_s(11000, "COLD")
        qs = [_q("a", slack=own * 1.5, tok=11000), _q("b", slack=own * 1.5, tok=11000)]
        act = a.decide(_obs(recall=qs, streams=()))
        self.assertEqual(sorted(_dec(act).values()), ["CLOUD", "REJECT"])

    def test_monitor_slack_decays_between_arrival_epochs(self):
        a = _mk()
        rows = [_row(1, int(0.6 * RATE))]
        self.assertEqual(_modes(a.decide(_obs(now=10.0, rows=rows, epoch="stream_arrival"))), {"dash000": "cloud"})
        self.assertEqual(_modes(a.decide(_obs(now=10.5, rows=rows, epoch="tick"))), {"dash000": "local"})
        self.assertEqual(_modes(a.decide(_obs(now=10.5, rows=[], epoch="tick"))), {"dash000": "cloud"})

    def test_alert_token_mean_is_learned_from_rows_seen(self):
        a = _mk()
        self.assertEqual(a._alert_tokens(), M3.MONITOR_PRIOR_TOKENS)
        a.decide(_obs(rows=[_row(1, 1000, "alert"), _row(2, 3000, "alert"), _row(2, 3000, "alert")]))
        self.assertEqual(a._alert_tokens(), 2000.0)

    def test_noreject_equals_parent_exactly(self):
        n, p = _mk("mooncake-v3-noreject"), _mk("mooncake-v2-dedup")
        for t, rows in ((10.0, []), (11.0, [_row(1, 10 ** 6)]), (12.0, [_row(1, 10 ** 6)])):
            o = _obs(now=t, rows=rows, recall=[_q("a", slack=0.01, now=t), _q("b", now=t)], gpu=["a", "b"])
            x, y = n.decide(o), p.decide(o)
            self.assertEqual(_dec(x), _dec(y))
            self.assertEqual([(s.session_id, s.action) for s in x.sessions],
                             [(s.session_id, s.action) for s in y.sessions])
            self.assertEqual(_modes(x), _modes(y))
        self.assertEqual(n.stats["recall_REJECT"], 0)

    def test_pool_and_dedup_are_inherited(self):
        a = _mk()
        o = _obs(recall=[_q("a")], gpu=["a", "b"], streams=())
        first = sorted((s.session_id, s.action) for s in a.decide(o).sessions)
        self.assertEqual(first, [("a", "KEEP_GPU_WARM"), ("b", "KEEP_GPU_WARM")])
        self.assertEqual(a.decide(o).sessions, [])
        self.assertEqual(a.pool_stats["dedup_KEEP_GPU_WARM"], 2)

    def test_reset_clears_and_describe(self):
        a = _mk()
        a.decide(_obs(rows=[_row(1, 10 ** 6)], recall=[_q("a")]))
        d = a.live2_describe()["mooncake_v3"]
        self.assertEqual(d["reject_by_class"]["recall"], 1)
        self.assertEqual(d["prefill_tok_s"], 5600.0)
        a.reset(0)
        self.assertEqual(a.stats["recall_REJECT"], 0)
        self.assertEqual(a.reject_by_class, {})


if __name__ == "__main__":
    unittest.main()
