"""Regression cases for the 822 audit (no server or browser needed)."""

import unittest
import numpy as np
from scipy.spatial.transform import Rotation
from motion822_body import BONES, runs, slip
from motion822_check import boundary, score
from motion822_stage import OUT, read
from unittest.mock import patch


class AuditTests(unittest.TestCase):
    def test_quaternion_sign_and_velocity(self):
        q = np.tile([0.0, 0.0, 0.0, 1.0], (6, len(BONES), 1))
        q[1::2] *= -1
        p = np.zeros((6, 3))
        self.assertFalse(boundary(q, p)["flag"])
        self.assertEqual(score(q)[0][0], 0)
        q[4, 2] = Rotation.from_rotvec([0, 0, 1]).as_quat()
        self.assertTrue(boundary(q, p)["flag"])
        self.assertEqual(score(q)[0][1], BONES[2])
        self.assertGreater(score(q)[1][0], 100)

    def test_treadmill(self):
        belt = np.arange(9)[:, None] * np.array([[0.0, 0.0, 0.05]])
        foot = np.zeros((9, 2, 3)) - belt[:, None, :]
        mask = np.ones(9, dtype=bool)
        mask[4] = False
        self.assertEqual(runs(mask).tolist(), [[0, 4], [5, 9]])
        foot[4, :, 2] = 10.0
        with patch("motion822_body.sole", return_value=foot):
            self.assertEqual(slip(None, None, belt, [mask], 30)[0][3], 0)
            foot[6, 1, 0] += 0.024
            out = slip(None, None, belt, [mask], 30)
            self.assertEqual(out[1][3:], [24.0, 24.0, 6.0, "ball"])

    def test_reopened_catalog(self):
        summary = read(OUT / "summary.json")
        self.assertEqual(
            [summary[n] for n in ("clips", "samples", "routes", "keys")],
            [1653, 406466, 668, 34876],
        )
        for key in ("slip", "jump", "wrap", "outside", "elbow", "radial", "flex"):
            old, new, extra = summary[key]
            self.assertLessEqual(new, old, key)
            self.assertEqual(extra, 0, key)
        for key in ("high", "cross"):
            self.assertEqual(summary[key][1], 0, key)
        self.assertLess(summary["maxHandMm"], 0.001)
        self.assertLess(summary["maxHandDeg"], 0.001)
        self.assertEqual(len(read(OUT / "props.json")["errors"]), 653)
        self.assertFalse(read(OUT / "props.json")["review"])
        self.assertEqual(len(read(OUT / "directions.json")["events"]), 430)
        self.assertFalse(read(OUT / "directions.json")["directionFlags"])
        self.assertFalse(read(OUT / "directions.json")["floorFlags"])


if __name__ == "__main__":
    unittest.main()
