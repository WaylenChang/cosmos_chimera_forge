"""Offline bridge checks for Blender shape naming and Unity timing."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
import character_unity_morph as morph


class MorphBridgeTests(unittest.TestCase):
    def setUp(self):
        self.node = {"name": "Sleeve", "mesh": 0}
        self.mesh = {"extras": {"targetNames": ["fold", "fold"]},
                     "primitives": [{"attributes": {"POSITION": 0}, "targets": [{}, {}]}]}
        self.doc = {"nodes": [self.node], "meshes": [self.mesh], "accessors": [{"count": 5}]}
        self.animation = {"name": "wave", "samplers": [{"input": 1, "output": 2}],
                          "channels": [{"target": {"node": 0, "path": "weights"}, "sampler": 0}]}
        self.names = {"Sleeve.001": ["fold", "fold.001"]}
        self.counts = {"Sleeve.001": 5}

    def tracks(self, times=(1, 1.5), values=(0, .25, 0, 1)):
        with patch.object(morph, "_rows", side_effect=[list(zip(times)), list(zip(values))]):
            return morph.tracks(self.doc, b"", self.animation, 1, 2, self.names, self.counts)

    def test_renamed_duplicate_and_held_tail(self):
        self.assertEqual(self.tracks(), [dict(node="Sleeve.001", shape="fold.001",
                                               times=[0, .5, 1], weights=[25, 100, 100])])

    def test_ambiguous_names_are_not_guessed(self):
        self.names["Sleeve.002"] = ["fold", "fold.001"]
        self.counts["Sleeve.002"] = 5
        with self.assertRaises(ValueError):
            self.tracks()

    def test_reject_unrepresentable_curves(self):
        for times in [(1, 1), (1, 3), (.5, 1.5), (1, float("nan"))]:
            with self.assertRaises(ValueError):
                self.tracks(times)
        self.animation["samplers"][0]["interpolation"] = "STEP"
        with self.assertRaises(ValueError):
            self.tracks()
        self.assertEqual(self.tracks([0], [0, .75])[0]["weights"], [75, 75])
