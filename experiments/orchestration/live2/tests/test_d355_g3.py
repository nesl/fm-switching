"""D355 group 3: unit proofs for `eco-llm-slo` (the three corrected inputs) and its off-switch."""
import sys
import unittest
from pathlib import Path

_L = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_L))
import arms as A                                                            # noqa: E402
import costs as C                                                           # noqa: E402
import d162_price as DP                                                     # noqa: E402
import d249_queue_visibility as QV                                          # noqa: E402
from interface import (CloudState, DeviceLink, InFlightWork, Observation,    # noqa: E402
                       RecallQuery)

SID = "robo007|s000|probe"


def _obs(now=10.0, slack=3.0, tokens=6000, ready="GPU-WARM", ahead=0, links=(), n_q=1,
         budget=1e6):
    from interface import EvidenceItem
    qs = tuple(RecallQuery(
        query_id="q%d" % i, session_id=SID, category="recall", arrival_s=now - 0.1,
        deadline_s=now + slack,
        evidence=(EvidenceItem("RECENT", "device", 467, 467 * 4),
                  EvidenceItem("D2", "gpu", tokens, tokens * 4)),
        readiness=ready, readiness_tokens=tokens) for i in range(n_q))
    rows = ()
    if ahead:
        rows = (InFlightWork(request_id="r0", device_id="dash000", qtype="alert", kind="monitor",
                             uncached_tokens=int(ahead), slack_s=5.0),)
    cloud = CloudState(queued_by_class={"recall": n_q, "episodic": 0},
                       running_by_class={"recall": 0, "episodic": 0}, gpu_kv_fraction=0.1,
                       host_kv_fraction=0.0, gpu_warm_sessions=(), host_warm_sessions=(),
                       latency_estimate_s={}, in_flight_work=rows)
    return Observation(now_s=now, epoch="recall_arrival", streams=(), recall=qs, cloud=cloud,
                       budget_remaining_gpu_s=budget, live_sessions=(SID,),
                       device_links=tuple(links))


def _dec(arm, obs):
    return [(r.query_id, r.decision, r.representation) for r in arm.decide(obs).recall]


class TestEcoLlmSlo(unittest.TestCase):
    def setUp(self):
        self.base = A.make_arm("eco-llm")
        self.slo = A.make_arm("eco-llm-slo")

    def test_registry_and_name(self):
        self.assertEqual(self.slo.name, "eco-llm-slo")
        self.assertEqual(self.base.name, "eco-llm")
        self.assertNotIn("outage", self.slo.name)

    def test_off_when_idle_and_connected_equals_base(self):
        o = _obs()
        self.assertEqual(_dec(self.base, o), _dec(self.slo, o))
        self.assertEqual(_dec(self.slo, o)[0][1], "CLOUD")

    def test_queue_ahead_flips_cloud_to_device(self):
        ahead = 40000
        self.assertGreater(DP.PER_QUEUE_S * ahead, 3.0)
        o = _obs(ahead=ahead)
        self.assertEqual(_dec(self.base, o)[0][1], "CLOUD")
        self.assertEqual(_dec(self.slo, o)[0][1], "DEVICE")
        self.assertEqual(self.slo.stats["device_picks_queue"], 1)

    def test_link_down_flips_cloud_to_device(self):
        o = _obs(links=(DeviceLink(device_id="robo007", connected=False, offline_since=5.0),))
        self.assertEqual(_dec(self.base, o)[0][1], "CLOUD")
        self.assertEqual(_dec(self.slo, o)[0][1], "DEVICE")
        self.assertEqual(self.slo.stats["device_picks_link_down"], 1)
        up = _obs(links=(DeviceLink(device_id="robo007", connected=True),))
        self.assertEqual(_dec(self.slo, up)[0][1], "CLOUD")

    def test_negative_control_collapses_to_base(self):
        ctl = A.make_arm("eco-llm-slo", queue_term=False, link_term=False)
        for o in (_obs(ahead=40000),
                  _obs(links=(DeviceLink(device_id="robo007", connected=False,
                                         offline_since=5.0),))):
            self.assertEqual(_dec(ctl, o), _dec(self.base, o))
        self.assertFalse(QV.arm_enables(ctl))

    def test_device_point_uses_committed_quality_and_latency(self):
        import cascade_routing_adapted as CR
        import arms_d355_g3 as G3
        self.assertEqual(G3.Q_DEVICE_R1, CR.Q_DEVICE)
        self.assertAlmostEqual(G3.Q_DEVICE_R1, 0.3278)
        # a slack shorter than the device answer charge: the device point is then infeasible too,
        # and with the cloud queue-blocked the device is still the least-violating point
        o = _obs(slack=0.3, ahead=40000)
        self.assertEqual(_dec(self.slo, o)[0][1], "DEVICE")
        self.assertGreater(C.DEV_LAT_S, 0.3)

    def test_epoch_queue_accumulates_over_cloud_picks(self):
        o = _obs(slack=1.0, n_q=3, tokens=5000)
        picks = [d[1] for d in _dec(self.slo, o)]
        self.assertEqual(picks[0], "CLOUD")
        self.assertIn("DEVICE", picks)

    def test_switch_is_instance_scoped(self):
        self.assertTrue(QV.arm_enables(self.slo))
        self.assertFalse(QV.arm_enables(self.base))
        self.assertNotIn(True, [bool(k.__dict__.get(QV.D249_SWITCH, False))
                                for k in type(self.slo).__mro__])


if __name__ == "__main__":
    unittest.main()
