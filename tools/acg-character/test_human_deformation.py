import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from human_deformation import (
    distribute_twist,
    multiply,
    read,
    regional_weights,
    screen,
    swing_twist,
    topology,
    unit,
)


class TestDeformation(unittest.TestCase):
    def test_rotation_decomposition(self):
        rng = np.random.default_rng(101)
        q = unit(rng.normal(size=(200, 4)))
        axis = unit(rng.normal(size=(200, 3)))
        swing, twist = swing_twist(q, axis)
        np.testing.assert_allclose(multiply(swing, twist), q, atol=1e-10)
        np.testing.assert_allclose(np.sum(swing[:, :3] * axis, axis=1), 0, atol=1e-10)
        seq = distribute_twist(twist, [0, 0.25, 0.5, 0.75, 1])
        np.testing.assert_allclose(seq[:, -1], twist, atol=1e-10)
        np.testing.assert_allclose(np.linalg.norm(seq, axis=-1), 1, atol=1e-10)
        with self.assertRaises(ValueError):
            swing_twist(np.array([1, 0, 0, 0]), np.array([0, 1, 0]))
        with self.assertRaises(ValueError):
            distribute_twist(twist, [1, 0.5])

    def test_forbidden_weights(self):
        w = regional_weights([[0.1, 0.5, 0.2, 0.2]], [[True, False, True, True]])
        np.testing.assert_allclose(w, [[0.2, 0, 0.4, 0.4]])
        with self.assertRaises(ValueError):
            regional_weights(w, False)

    def test_mesh(self):
        v = np.array([[0.0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
        f = np.array([[0, 1, 2], [0, 1, 3], [1, 2, 3], [0, 2, 3]])
        self.assertEqual(topology(v, f), dict(boundary=0, nonmanifold=0, degenerate=0))
        self.assertEqual(topology(v, f[:-1])["boundary"], 3)
        bad = topology(v, np.vstack([f, [0, 1, 0]]))
        self.assertTrue(bad["nonmanifold"])
        self.assertEqual(bad["degenerate"], 1)

    def test_world_flex_and_length(self):
        nodes = []
        for side in ("Left", "Right"):
            for triplet in [
                ("UpperArm", "LowerArm", "Hand"),
                ("UpperLeg", "LowerLeg", "Foot"),
            ]:
                for i, k in enumerate(triplet):
                    nodes.append(
                        dict(
                            name=side + k,
                            translation=[0, 1, 0],
                            children=[len(nodes) + 1] if i < 2 else [],
                        )
                    )
        tracks = [
            np.array([0, 1]),
            unit([[0, 0, 0, 1], [0, 0, 1, 1]]),
            np.array([[0, 1, 0], [0, 1.12, 0]]),
        ]
        clip = dict(
            name="bend",
            samplers=[dict(input=0, output=i) for i in (1, 2)],
            channels=[
                dict(target=dict(node=1, path=k), sampler=i)
                for i, k in enumerate(("rotation", "translation"))
            ],
        )
        doc = dict(nodes=nodes, skins=[dict(joints=list(range(12)))], animations=[clip])
        row = screen(doc, tracks.__getitem__, {"Leftelbow": 85})[1]["joints"][
            "Leftelbow"
        ]
        self.assertAlmostEqual(row["max_flex"], 90)
        self.assertAlmostEqual(row["length_drift"], 0.12)
        self.assertEqual(row["outside"], [1])

    def test_unknown_or_invalid_limit(self):
        for spec in [
            {"right_arm": 145},
            {"Leftelbow": float("nan")},
            {"Rightknee": 181},
        ]:
            with self.assertRaises(ValueError):
                screen({}, None, spec)

    def test_refuse_non_glb(self):
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "invalid.glb"
            f.write_bytes(bytes(50))
            with self.assertRaises(ValueError):
                read(f)


if __name__ == "__main__":
    unittest.main()
