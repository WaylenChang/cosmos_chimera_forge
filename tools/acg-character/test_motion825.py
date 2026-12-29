"""Analytic checks independent of the fitted model and playback clock."""

import unittest
import numpy as np
from motion825_arc import contact, falling, G, GAP, turn


class Sweep(unittest.TestCase):
    def test_drop(self):
        t = np.arange(-14, 12.01, 0.25)
        for height in [1.10, 1.22, 1.34, 1.38, 1.42, 1.44, 1.53, 1.55]:
            for jump in [False, True]:
                land = contact(jump)
                y = falling(t, land, height + 0.49 * jump)
                self.assertTrue(np.all(np.diff(y) <= 1e-12))
                self.assertTrue(np.all(y[t >= land] == GAP))
                a = 120**2 * np.diff(y[(t >= -4) & (t <= 6)], n=2)
                np.testing.assert_allclose(a, -G, atol=1e-8)

    def test_lead_and_follow(self):
        t = np.arange(-16, 25, 0.125)
        for right in [True, False]:
            sign = -1 if right else 1
            yaw, hips = turn(t, right, True)
            self.assertAlmostEqual(float(yaw[t == 0][0]), 0)
            self.assertGreater(float(sign * hips[t == 0][0]), 0)
            self.assertGreater(float(sign * yaw[t == 7][0]), 0)
            np.testing.assert_array_equal(yaw[(t <= -15) | (t >= 23)], 0)
            np.testing.assert_array_equal(hips[(t <= -15) | (t >= 23)], 0)
            self.assertTrue((sign * np.diff(yaw[(t >= -4) & (t <= 4)]) > 0).all())


if __name__ == "__main__":
    unittest.main()
