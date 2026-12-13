"""Numerical checks for garment displacements applied before skinning."""
import importlib.util
import unittest
from pathlib import Path

import numpy as np

path = Path(__file__).resolve().parents[1] / "acg-character/garment_glb_tracks.py"
spec = importlib.util.spec_from_file_location(path.stem, path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
solve = module.preskin_offsets


class PreskinTests(unittest.TestCase):
    def test_arbitrary_rotations_and_per_vertex_transforms(self):
        rng = np.random.default_rng(591)
        matrix, _ = np.linalg.qr(rng.normal(size=(4, 8, 3, 3)))
        target = rng.normal(size=(4, 8, 3))
        result = solve(matrix, target, damping=0.1)
        np.testing.assert_allclose((matrix @ result[..., None])[..., 0], target / 1.01)

    def test_collapsed_axis_is_not_amplified(self):
        matrix = np.diag([0, 1e-8, 1])
        result = solve(matrix, [1, 1, 1], damping=0.1)
        np.testing.assert_allclose(result, [0, 1e-6, 1 / 1.01])

    def test_reject_invalid_inputs(self):
        for bad in (0, -1, np.nan, np.inf):
            with self.assertRaises(ValueError):
                solve(np.eye(3), [1, 2, 3], damping=bad)
        for bad in ([1, 2], [[1, 2, 3]], [0, 0, np.nan]):
            with self.assertRaises(ValueError):
                solve(np.eye(3), bad, damping=1)
