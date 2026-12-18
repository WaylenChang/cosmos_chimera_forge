import unittest
from unittest.mock import patch

import numpy as np

import motion_source_coverage as coverage


class MotionCoverageTests(unittest.TestCase):
    def test_finger_names(self):
        for name in ("LeftRingDistal", "ThumbIP.R", "Index.L", "LittleDIP.L"):
            self.assertIsNotNone(coverage.FINGER.fullmatch(name))
        for name in ("Swing_HairLockFringe", "Spring", "RightHand", "MiddleSpine"):
            self.assertIsNone(coverage.FINGER.fullmatch(name))

    def test_sign_and_interior_peak(self):
        q = np.array([[0., 0., 0., 1.], [0., 1., 0., 0.], [0., 0., 0., -1.]])
        q.setflags(write=False)
        self.assertEqual(coverage.excursion(q), 180)
        self.assertEqual(coverage.excursion(q[::2]), 0)
        for value in (0, np.nan, 2):
            with self.assertRaises(ValueError):
                coverage.excursion([[0, 0, 0, value]])

    @patch.object(coverage, "measure")
    def test_source_and_lod_contract(self, measure):
        data = {"walk": {"rotation_span_deg": {"Index.L": 12, "Swing_HairLockFringe": 22}}}
        measure.return_value = ("hash", ["Index.L", "Swing_HairLockFringe"], data)
        with self.assertRaises(ValueError):
            coverage.audit("main", "lod", {})
        result = coverage.audit("main", "lod", {"walk": {}})
        self.assertEqual(result["clips"]["walk"]["active_finger_bones"], ["Index.L"])
        self.assertIn("file", result["clips"]["walk"]["missing_evidence"])
        measure.side_effect = [measure.return_value, ("hash2", ["Index.L"], data)]
        with self.assertRaises(ValueError):
            coverage.audit("main", "lod", {"walk": {}})


if __name__ == "__main__":
    unittest.main()
