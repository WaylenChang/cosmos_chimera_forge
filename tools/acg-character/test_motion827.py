"""Fast checks for the event clock without mounting a GLB or launching a browser."""

import unittest
import numpy as np
from motion827_drive import timing


class SweepClock(unittest.TestCase):
    def test_marker_and_recovery(self):
        for kind in ("hammer", "sword", "staff", "scythe", "banner", "axe"):
            for branch, start, end in (
                ("sweep_l", -30, 29),
                ("sweep_r", -30, 29),
                ("dash", -12.75, 34),
                ("jump_right", -16, 32),
                ("roll_left", -20, 26),
                ("roll_right", -18, 26),
            ):
                with self.subTest(kind=kind, branch=branch):
                    k = f"chr_atk_{kind}_2h_{branch}"
                    t = np.arange(-128, 4 * end + 1) / 4
                    info = dict(
                        held=kind,
                        right=branch.endswith(("_r", "_right")),
                        land=8.75 if "jump" in branch else 7.75,
                    )
                    grid = timing(t, info, end, k)
                    self.assertTrue(np.all(np.diff(grid) > 0))
                    unchanged = (t <= start) | (t == 0) | (t >= end - 1)
                    np.testing.assert_array_equal(grid[unchanged], t[unchanged])
                    self.assertLess(grid[t == -1].item(), -1)
                    tick = round(info["land"])
                    self.assertLess(abs(grid[t == tick].item() - tick), 0.15)
                    self.assertLess(grid[t == tick + 3].item(), tick + 2.4)


if __name__ == "__main__":
    unittest.main()
