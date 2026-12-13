import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from character_shell import shell_permutation, clearance_bounds, protected_faces


class ShellTest(unittest.TestCase):
    def setUp(self):
        self.faces = np.array([[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1]])

    def test_both_layers_all_starting_corners(self):
        for keep_inner in (False, True):
            for offset in range(4):
                f = self.faces.copy()
                f[1] = np.roll(f[1], offset)
                order = shell_permutation(f, 4, keep_inner=keep_inner)
                new = f.ravel()[order].reshape(f.shape)
                np.testing.assert_array_equal(np.sort(order), np.arange(12))
                np.testing.assert_array_equal(new[2], f[2])
                np.testing.assert_array_equal(new[int(keep_inner)], f[int(keep_inner)])
                self.assertEqual(set(new[0, ::2]), set(new[1, ::2] - 4))
                for a, b in zip(f, new):
                    self.assertTrue(any(np.array_equal(np.roll(a, i), b) for i in range(4)))
                np.testing.assert_array_equal(shell_permutation(new, 4), np.arange(12))

    def test_exclude_from_either_side(self):
        for face in (0, 1):
            order = shell_permutation(self.faces, 4, preserve_faces=[face])
            np.testing.assert_array_equal(order, np.arange(12))

    def test_bad_correspondence(self):
        for faces in (self.faces[:1], self.faces[:, :3], np.vstack([self.faces, self.faces[0]]),
                      [self.faces[0], [4, 5, 6, 7]], [self.faces[0], [6, 7, 5, 4]],
                      [self.faces[0], [8, 6, 5, 4]], [self.faces[0], [6, 6, 5, 4]]):
            with self.assertRaises(ValueError):
                shell_permutation(faces, 4)
        with self.assertRaises(ValueError):
            shell_permutation(self.faces, 4, preserve_faces=[-1])

    def test_clearance_bounds_cover_both_splits(self):
        rng = np.random.default_rng(702)
        quads = rng.normal(size=(40, 4, 3))
        quads[:, :, 2] += 4.
        bounds = clearance_bounds(quads, lambda p: abs(p[2]))
        for omitted in range(4):
            weights = rng.dirichlet([1., 1., 1.], size=40)
            z = (np.delete(quads[:, :, 2], omitted, axis=1) * weights).sum(axis=1)
            self.assertTrue(np.all(abs(z) >= bounds - 1e-12))
        self.assertGreater(bounds.max(), 0.)

    def test_clearance_uses_original_ids_and_worst_pose(self):
        self.assertEqual(protected_faces([22, 8, 3], [[3, 2, 4], [-1, 5, 3]], 2), [22, 8])
        for bad in ([], [[np.nan]], [[1, 2]]):
            with self.assertRaises(ValueError):
                protected_faces([1], bad, 0.)
        for bad in (None, np.inf, -1.):
            with self.assertRaises(ValueError):
                clearance_bounds(np.zeros((1, 4, 3)), lambda point: bad)
