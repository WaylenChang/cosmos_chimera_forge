"""Negative controls for the Body 84 sample and replay checks."""
import unittest
from copy import deepcopy

from verify_body84 import OUTFIT, check_clip, check_mount, match_pose


class BodySamples(unittest.TestCase):
    def setUp(self):
        self.clip = ["clip:7:test", "test", 1.0]
        self.row = dict(index=7, id=self.clip[0], D=1.0, samples=[0, .5],
                        rows=[{}, {"joint:Body-LUpperArm": [15]}],
                        wrists=[[[0, 0, 0], [1, 1, 1]], [[2, 2, 2], [3, 3, 3]]])

    def test_accepted_fold(self):
        check_clip(self.row, self.clip, 7, 2)
        match_pose({}, [[1e-15, 0, 0], [1, 1, 1]], self.row, 0)

    def test_bad_samples(self):
        for patch in [dict(id="other"), dict(D=2), dict(index=8), dict(samples=[0, 0]),
                      dict(rows=[{}]), dict(wrists=[]), dict(rows=[{}, {"joint:Head-RHand": [1]}]),
                      dict(rows=[{"Body-RHand": [1, 500, [5, 6]]}, {}])]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                check_clip(self.row | patch, self.clip, 7, 2)

    def test_initial_mount(self):
        mount = dict(role="amemori_sumiha", layer="dressed", bend=True, outfit=OUTFIT)
        check_mount(mount)
        for patch in [dict(layer="body"), dict(bend=False), dict(role="roen"),
                      dict(outfit=OUTFIT | {"pack": "off"}), dict(outfit=OUTFIT | {"outer": "original"})]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                check_mount(mount | patch)

    def test_pose_drift(self):
        hands = deepcopy(self.row["wrists"][0])
        with self.assertRaises(ValueError):
            match_pose({}, hands, self.row, 1)
        for bad in [[], hands[:1], [[1], [2]], [[float("nan"), 0, 0], hands[1]],
                    [[.002, 0, 0], hands[1]]]:
            with self.subTest(wrists=bad), self.assertRaises(ValueError):
                match_pose({}, bad, self.row, 0)


if __name__ == "__main__":
    unittest.main()
