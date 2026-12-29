"""Synthetic failure cases and a read-only archive regression."""

import unittest

import numpy as np

from resume_silk133 import compare, measure, verify


class MotionChecks(unittest.TestCase):
    def setUp(self):
        self.grid = np.zeros((35, 4, 9, 15, 3))
        self.grid[..., 1] = -np.arange(9)[:, None] * 0.01
        self.grid[..., 0] = np.arange(15) * 0.01
        self.bones = np.zeros((35, 4416))

    def result(self):
        return measure(self.grid, 4, self.bones)

    def test_one_face_can_hide_an_upturn(self):
        self.grid[1, 0, 6, 7, 1] = -0.085
        row = self.result()
        self.assertGreater(row["drop_mm"], 0)
        self.assertEqual(row["steps"], [1])
        self.assertEqual(row["up_by_panel"], [1, 0, 0, 0])

    def test_motion_without_bending(self):
        self.grid[:4, ..., 0] += np.arange(4)[:, None, None, None]
        self.assertLess(self.result()["lower_mm"], 1e-9)
        self.assertTrue(self.result()["hold_valid"])

    def test_hold_checks_both_inputs(self):
        self.bones[-1, 0] = 0.1
        self.assertFalse(self.result()["hold_valid"])
        self.bones.fill(0)
        self.grid[-1, 0, 2, 7, 0] += 0.001
        self.assertFalse(self.result()["hold_valid"])

    def test_invalid_capture(self):
        with self.assertRaises(ValueError):
            compare([], [])
        self.grid[1, 0, 8, 5, 1] += 0.01
        with self.assertRaisesRegex(ValueError, "Open seam"):
            self.result()
        self.grid[1, 0, 8, 5, 1] = np.nan
        with self.assertRaisesRegex(ValueError, "Bad panel"):
            self.result()

    def test_archive(self):
        data = verify()
        self.assertEqual(
            [(a["up"], b["up"], b["hold_valid"]) for a, b in data.values()],
            [(8, 0, False), (6, 0, True), (179, 52, False)],
        )
        self.assertEqual(len(data["chr_run"][1]["steps"]), 13)


if __name__ == "__main__":
    unittest.main()
