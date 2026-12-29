"""Regression tests for matched sleeve motion, independent of a browser."""

import unittest
import numpy as np
from resume_silk114 import compare, residual


class MotionTests(unittest.TestCase):
    def setUp(self):
        self.p = np.random.default_rng(114).normal(size=(4, 28, 3)) * 0.1

    def test_each_panel_has_its_own_rigid_motion(self):
        q = self.p.copy()
        q[1] = q[1] @ np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]])
        q += np.arange(4)[:, None, None]
        np.testing.assert_allclose(residual(np.stack([self.p, q])), 0, atol=1e-9)

    def test_local_bend_and_reflection_survive_alignment(self):
        q = self.p.copy()
        q[0, -1, 2] += 0.02
        q[2, :, 0] *= -1
        mm = residual(np.stack([self.p, q]))
        self.assertGreater(mm[0], 1)
        self.assertGreater(mm[2], 10)
        np.testing.assert_allclose(mm[[1, 3]], 0, atol=1e-9)

    def test_nonfinite_rejected(self):
        self.p[0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            residual(np.stack([self.p, self.p]))

    def test_mismatched_loads_and_panels_rejected(self):
        row = dict(
            name="walk",
            j=0,
            t=0,
            bones=[1],
            loads=[2],
            values=[dict(n=i) for i in range(4)],
        )
        for key, val in [
            ("loads", [0]),
            ("bones", [0]),
            ("t", 0.1),
            ("values", row["values"][::-1]),
        ]:
            with self.assertRaisesRegex(ValueError, "drift"):
                compare([row], [dict(row, **{key: val})])


if __name__ == "__main__":
    unittest.main()
