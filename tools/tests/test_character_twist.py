"""Rotation convention and fixed-chain invariants for twist candidates."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from character_twist import redistribute


def rotation(q):
    w, x, y, z = q
    cross = np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])
    return np.eye(3) + 2 * (w * cross + cross @ cross)


class TwistTests(unittest.TestCase):
    def setUp(self):
        self.times = np.linspace(0, 12, 97)
        self.q = np.zeros((len(self.times), 3, 4))
        self.q[:, :, 0] = 1
        self.axes = np.array([[1., 0, 0], [0., -1, 0], [0., 1, 0], [0., 0, -1]])
        self.rest = [np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]]),
                     np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])]

    def chain(self, row):
        world = rotation(row[0])
        elbow = world @ self.axes[0]
        world = world @ self.rest[0] @ rotation(row[1])
        wrist = elbow + world @ self.axes[2]
        return np.vstack((elbow, wrist, world @ self.rest[1] @ rotation(row[2])))

    def test_branch_and_forward_kinematics(self):
        for joint, axis in [(0, 1), (1, 2), (2, 3)]:
            with self.subTest(joint=joint):
                q = self.q.copy()
                phase = np.radians(68 + 31 * np.sin(self.times * np.pi / 12))
                q[:, joint, 0], q[:, joint, axis] = np.cos(phase), np.sin(phase)
                q[::3] *= -1
                z, offsets = redistribute(q, self.axes, self.times)
                self.assertGreater(z[:, :, 0].min(), .035)
                np.testing.assert_array_equal(offsets[[0, -1]], np.zeros((2, 2)))
                np.testing.assert_allclose(np.linalg.norm(z, axis=2), 1., atol=1e-10)
                np.testing.assert_allclose(list(map(self.chain, q)), list(map(self.chain, z)), atol=1e-10)

    def test_no_change_on_feasible_input(self):
        z, offsets = redistribute(self.q, self.axes, self.times)
        np.testing.assert_array_equal(z, self.q)
        self.assertFalse(offsets.any())

    def test_bad_inputs_and_impossible_boundary(self):
        for axes, t in [(self.axes * 2, self.times), (self.axes, self.times[::-1])]:
            with self.assertRaises(ValueError):
                redistribute(self.q, axes, t)
        for key in [[0, 0, 0, 0], [0, 1, 0, 0], [np.nan, 0, 0, 1]]:
            self.q[-1, 0] = key
            with self.assertRaises(ValueError):
                redistribute(self.q, self.axes, self.times)
        self.q[:, 0, 0] = np.cos(self.times * np.pi / 12)
        self.q[:, 0, 1] = np.sin(self.times * np.pi / 12)
        self.q[:, 0, 3] = 0
        with self.assertRaisesRegex(ValueError, "fixed endpoints"):
            redistribute(self.q, self.axes, self.times)
