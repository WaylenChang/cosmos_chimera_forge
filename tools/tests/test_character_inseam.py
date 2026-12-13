import importlib.util
import itertools
from pathlib import Path
import unittest

import numpy as np


path = Path(__file__).resolve().parents[1] / "acg-character" / "character_inseam.py"
spec = importlib.util.spec_from_file_location("character_inseam", path)
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)


class PanelTests(unittest.TestCase):
    def test_clearance_direction_and_invariance(self):
        rng = np.random.default_rng(414)
        for share in (0., .25, .5, 1.):
            for _ in range(20):
                left, right = rng.normal(size=(11, 3)), rng.normal(size=(14, 3))
                axis = rng.normal(size=3)
                axis /= np.linalg.norm(axis)
                rotate, _ = np.linalg.qr(rng.normal(size=(3, 3)))
                opts = dict(width=20., clearance=.2, left_share=share)
                dl, dr = api.separate_panels(left, right, axis, **opts)
                self.assertGreaterEqual(min((left + dl) @ axis) - max((right + dr) @ axis),
                                        .2 - 1e-10)
                self.assertTrue(np.all(dl @ axis >= 0))
                self.assertTrue(np.all(dr @ axis <= 0))
                if share == 0:
                    self.assertFalse(dl.any())
                if share == 1:
                    self.assertFalse(dr.any())
                a, b = api.separate_panels(left @ rotate + 7, right @ rotate + 7,
                                           5 * axis @ rotate, **opts)
                np.testing.assert_allclose(a, dl @ rotate, atol=1e-10)
                np.testing.assert_allclose(b, dr @ rotate, atol=1e-10)

    def test_clear_and_out_of_band_vertices_are_fixed(self):
        a, b = [[-1, 0, 0], [8, 0, 0]], [[1, 0, 0]]
        opts = dict(width=5., clearance=1., left_share=1.)
        dl, dr = api.separate_panels(a, b, [1, 0, 0], **opts)
        np.testing.assert_array_equal(dl, [[3, 0, 0], [0, 0, 0]])
        dl2, dr2 = api.separate_panels(a + dl, b + dr, [1, 0, 0], **opts)
        self.assertFalse(dl2.any() or dr2.any())

    def test_invalid_geometry(self):
        for axis, width, share in (([0, 0, 0], 3, .5), ([0, np.nan, 0], 3, .5),
                                   ([1, 0, 0], 1, 1), ([1, 0, 0], 5, -1)):
            with self.assertRaises(ValueError):
                api.separate_panels([[0, 0, 0]], [[1, 0, 0]], axis, width=width,
                                    clearance=.2, left_share=share)

    def test_global_minimum_against_exhaustive_search(self):
        rng = np.random.default_rng(75)
        for _ in range(12):
            frames = [rng.normal(size=(k, 3, 3)) for k in [2, 1, 3, 4, 2]]
            def cost(path):
                v = np.array([frame[i] for frame, i in zip(frames, path)])
                return np.sum(v**2) + 7 * np.sum(np.diff(v, axis=0)**2)
            paths = itertools.product(*(range(len(f)) for f in frames))
            self.assertEqual(api.choose_sequence(frames, smoothness=7),
                             list(min(paths, key=cost)))

    def test_missing_or_mismatched_candidates(self):
        for frames in ([], [[[0]], []], [[[1]], [[2, 3]]], [[[np.inf]]]):
            with self.assertRaises(ValueError):
                api.choose_sequence(frames)

    def test_bad_interpolation_changes_the_whole_path(self):
        options = [[[0], [4]], [[0], [4]], [[0], [4]]]
        path = api.choose_sequence(options, smoothness=5, blocked=[(2, 0, 0)])
        self.assertEqual(path, [1, 1, 1])
        for bad in [[(0, 0, 0)], [(1, -1, 0)], [(1, 0, 2)], [(3, 1, 1)],
                    [(2, a, b) for a in range(2) for b in range(2)]]:
            with self.assertRaises(ValueError):
                api.choose_sequence(options, blocked=bad)
