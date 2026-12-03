#!/usr/bin/env python3
"""E45b: preparation tokens left out of the ALERT re-check's W. NOTHING HERE IS A MEASUREMENT.

The real coordinator, the committed arms, one alert instant, W filled through `WTracker.on_submit`.
"""
import gzip
import json
import tempfile
import types
import unittest
from pathlib import Path

from test_release_recheck import (A, CK, CS, DEV, GPU_KV, HOST_GIB, HOST_TOK, ROBO,  # noqa: F401
                                  Live2Coordinator, _Fixture)
import d162_price as DP
import e45_prep_w as E45
import la_arrival_admission as LA
import share_admission as SA

CAND = "covex-v6-fair-final-cand-tl"
NEW = "covex-v6-fair-final-cand-tl-noprepw"


def _arm(name):
    arm = A.make_arm(name)
    arm.live2_configure(gpu_kv_tokens=GPU_KV, host_tier_gib=HOST_GIB,
                        host_tier_tokens=HOST_TOK, targets=CS.TARGETS)
    return arm


class _Fx(_Fixture):
    def __init__(self, tmp, name):
        self.tmp = tmp
        self.frames = tmp / "frames"
        self.frames.mkdir(parents=True, exist_ok=True)
        self.co = Live2Coordinator(_arm(name), None, [], gpu_kv_tokens=GPU_KV,
                                   host_tier_gib=HOST_GIB, host_tier_tokens=HOST_TOK,
                                   upload_mode="A", window_s=600.0, drain_s=5.0, seed=1,
                                   dry_run=True, run_tag=CK.run_tag(1, "e45"),
                                   frames_root=self.frames)
        self.co._ingest(dict(kind="device_register", device_id=DEV, type="dashcam",
                             uplink_mbps=13.6, rtt_ms=50.0, start_t=0.0), 0.0)
        self.dev = DEV

    def one(self, queue):
        """One instant with `queue` = [(id, device, tokens, kind)] already in W."""
        oid, _ = self.episode(0, 2, t_capture=10.0)
        for rid, dev, tok, kind in queue:
            self.co._w.on_submit(rid, SA.type_of_device(dev), tok, background=SA.is_background(kind))
        n = len(self.co.futures)
        self.serve(10.0 + 0.1)
        return oid, len(self.co.futures) - n


class TestTracker(unittest.TestCase):
    def test_background_total_follows_submit_and_first_token(self):
        w = SA.WTracker()
        for rid, tok, kind in (("a", 100, "monitor"), ("p", 6000, "piece"),
                               ("t", 5, "touch"), ("w", 700, "whole"), ("q", 900, "recall")):
            w.on_submit(rid, "recall", tok, background=SA.is_background(kind))
        self.assertEqual((w.total(), w.total_background()), (7705, 6705))
        w.on_first_token("q")
        self.assertEqual((w.total(), w.total_background()), (6805, 6705))
        w.on_first_token("p")
        w.on_settled_without_first_token("p")
        self.assertEqual((w.total(), w.total_background()), (805, 705))


class TestSwitchRead(unittest.TestCase):
    def test_default_off_and_types(self):
        self.assertIs(E45.arm_enables(types.SimpleNamespace()), False)
        for bad in (1, 0, "True", None):
            with self.assertRaises(E45.PrepWSwitchError):
                E45.arm_enables(types.SimpleNamespace(**{E45.SWITCH: bad}))
        k = type("K", (), {E45.SWITCH: True})
        with self.assertRaises(E45.PrepWSwitchError):
            E45.arm_enables(k())

    def test_arms(self):
        import arms_v6ablate as AB
        a, b = _arm(CAND), _arm(NEW)
        self.assertIs(E45.arm_enables(a), False)
        self.assertIs(E45.arm_enables(b), True)
        self.assertEqual(AB.read_switches(a), AB.read_switches(b))
        self.assertIs(LA.arm_enables(b), True)

    def test_refused_without_alert_recheck(self):
        arm = A.make_arm("always-cloud-fcfs")
        arm.live2_configure(gpu_kv_tokens=GPU_KV, host_tier_gib=HOST_GIB,
                            host_tier_tokens=HOST_TOK, targets=CS.TARGETS)
        setattr(arm, E45.SWITCH, True)
        with self.assertRaises(E45.PrepWSwitchError):
            Live2Coordinator(arm, None, [], gpu_kv_tokens=GPU_KV, host_tier_gib=HOST_GIB,
                             host_tier_tokens=HOST_TOK, upload_mode="A", window_s=60.0,
                             drain_s=5.0, seed=1, dry_run=True, run_tag=CK.run_tag(1, "e45"))


class TestDecision(unittest.TestCase):
    PIECE = ("rp", ROBO, 6578, "piece")
    FRONT = ("ra", "dash001", 3126, "monitor")

    def _run(self, name, queue):
        with tempfile.TemporaryDirectory() as d:
            fx = _Fx(Path(d), name)
            _oid, sent = fx.one(queue)
            fx.co.logs = types.SimpleNamespace(out_dir=Path(d))
            fx.co.write_e45_log()
            f = Path(d) / E45.LOG_NAME
            rows = [json.loads(l) for l in gzip.open(f, "rt")] if f.exists() else None
            return sent, rows, dict(fx.co.counts)

    def test_piece_refuses_cand_and_not_new(self):
        sent, rows, c = self._run(CAND, [self.PIECE])
        self.assertEqual(sent, 0)
        self.assertIsNone(rows)
        self.assertEqual(c["release_infeasible_alert"], 1)
        self.assertFalse([k for k in c if k.startswith("e45_")])
        sent, rows, c = self._run(NEW, [self.PIECE])
        self.assertEqual(sent, 1)
        self.assertEqual(c.get("release_infeasible_alert", 0), 0)
        self.assertEqual((c["e45_alert_recheck_flipped"], c["e45_alert_released_old_w_refused"]),
                         (1, 1))
        r = rows[0]
        self.assertEqual((r["w_with_prep"], r["w_prep"], r["w_used"]), (6578, 6578, 0))
        self.assertFalse(r["feasible_old_w"])
        self.assertTrue(r["feasible_used"] and r["released"])
        self.assertAlmostEqual(r["est_with_prep_s"], DP.first_token_s(r["uncached"], 6578))

    def test_negative_control_foreground_queue_still_refuses(self):
        for name in (CAND, NEW):
            sent, _rows, c = self._run(name, [("ra", "dash001", 9704, "monitor")])
            self.assertEqual((sent, c["release_infeasible_alert"]), (0, 1))
        _s, rows, c = self._run(NEW, [("ra", "dash001", 9704, "monitor")])
        self.assertEqual((c["e45_alert_recheck_flipped"], rows[0]["w_prep"], rows[0]["w_used"]),
                         (0, 0, 9704))

    def test_no_prep_same_decision(self):
        for name in (CAND, NEW):
            sent, _r, c = self._run(name, [self.FRONT])
            self.assertEqual(sent, 1)

    def test_published_rows_keep_preparation(self):
        """The recall arrival gate reads these rows; the switch must not thin them."""
        with tempfile.TemporaryDirectory() as d:
            fx = _Fx(Path(d), NEW)
            fx.co.futures.append((None, types.SimpleNamespace(request_id="rp", opportunity_id=None,
                                                              device_id=ROBO, sent_s=10.0,
                                                              kind="piece")))
            fx.co._w.on_submit("rp", "recall", 6578, background=True)
            rows = fx.co._d249_inflight_rows(10.1)
            obs = types.SimpleNamespace(cloud=types.SimpleNamespace(in_flight_work=rows))
            self.assertEqual(LA.queued_ahead(obs), 6578)


if __name__ == "__main__":
    unittest.main()
