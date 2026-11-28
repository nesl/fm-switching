"""USER RULING D: the single-type composition keys 1:0:0 (all dashcam), 0:1:0 (all robot), 0:0:1 (all
assistive) in trace.RATIOS_3, tags `_c1-0-0`, `_c0-1-0`, `_c0-0-1` (dashcam:robot:assistive). CPU only."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

FLEET = Path(__file__).resolve().parent.parent
if str(FLEET) not in sys.path:
    sys.path.insert(0, str(FLEET))

import trace as TR  # noqa: E402

SINGLE = {"1:0:0": 0, "0:1:0": 1, "0:0:1": 2}
KW = dict(robot_question_set="lh_req", ss_question_set="ss2", dashcam_format="epg", dashcam_min_frames=3,
          robot_upload="per-frame", robot_reask_mean_s=30.0)


class SingleTypeKeys(unittest.TestCase):
    def test_split_puts_every_device_in_one_class(self):
        for key, idx in SINGLE.items():
            for n in (4, 16, 20, 24, 32):
                got = TR._split_fleet3(n, key)
                want = [0, 0, 0]
                want[idx] = n
                self.assertEqual(list(got), want, (key, n))

    def test_existing_splits_unchanged(self):
        self.assertEqual(TR._split_fleet3(16, "40:40:20"), (6, 7, 3))
        self.assertEqual(TR._split_fleet3(16, "3:11:2"), (3, 11, 2))
        self.assertEqual(TR._split_fleet3(16, "10:4:2"), (10, 4, 2))
        self.assertEqual(TR._split_fleet3(16, "50:50"), (8, 8, 0))

    def test_unknown_key_still_raises(self):
        for bad in ("1:1", "2:0:0", "0:0:0", "foo", ""):
            with self.assertRaises(ValueError):
                TR._split_fleet3(16, bad)

    def test_trace_has_only_the_expected_device_type(self):
        prefix = {"1:0:0": "dash", "0:1:0": "robo", "0:0:1": "asst"}
        for key, pre in prefix.items():
            b = TR.generate_trace(4, 16, key, 120.0, "A", **KW)
            regs = [r for r in b["records"] if r.get("kind") == "device_register"]
            self.assertEqual(len(regs), 16, key)
            self.assertTrue(all(str(r["device_id"]).startswith(pre) for r in regs), key)


if __name__ == "__main__":
    unittest.main()
