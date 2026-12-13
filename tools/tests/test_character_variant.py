import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

try:
    import numpy as np
except ImportError:
    np = None

source = Path(__file__).resolve().parents[1] / "acg-character/character_variant.py"
spec = importlib.util.spec_from_file_location("character_variant", source)
variant = importlib.util.module_from_spec(spec)
spec.loader.exec_module(variant)


class CharacterVariantTest(unittest.TestCase):
    def test_settings_boundaries(self):
        for value in (0, -.05, .03, .05):
            profile = {"id": "chr_test", "face": {"nodes": {"head": "Face"}},
                       "variant": {"jaw_width": value}}
            self.assertEqual((profile["face"], value), variant.settings(profile))

    def test_reject_unsafe_settings(self):
        for value in (True, "0.03", None, .050001, -.06, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                variant.settings({"id": "chr_test", "variant": {"jaw_width": value}})
        profile = {"id": "chr_test", "variant": {"jaw_width": .03}}
        for invalid in ({"variant": {}}, {"variant": {"jaw_width": 0, "jaw": 1}},
                        {"face": {"mode": "simplified"}}, {"face": {"nodes": []}},
                        {"id": " "}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                variant.settings({**profile, **invalid})

    def test_existing_source_or_report_cannot_be_overwritten(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            model, profile = root / "source.blend", root / "test.json"
            model.write_bytes(b"keep")
            profile.write_bytes(b"{}")
            self.assertEqual(root / "trial.json", variant.check_paths(model, profile, root / "trial.blend"))
            for target in (model, root / "test.blend"):
                with self.assertRaises(FileExistsError):
                    variant.check_paths(model, profile, target)
            with self.assertRaises(ValueError):
                variant.check_paths(model, profile, root / "invalid.glb")
            self.assertEqual(model.read_bytes(), b"keep")
            self.assertEqual(profile.read_bytes(), b"{}")


@unittest.skipIf(np is None, "Run geometry tests with Blender Python or NumPy")
class JawFieldTest(unittest.TestCase):
    def setUp(self):
        self.eyes = (np.array([.04, 0., 0.]), np.array([-.04, 0., 0.]))
        self.points = np.array([
            [0., -.025, -.08], [.048, -.020, -.056], [-.048, -.020, -.056],
            [.04, -.02, 0.], [.005, -.03, -.05], [.05, .02, -.05],
            [.05, -.015, -.055], [-.05, -.015, -.055],
        ])
        self.clearance = np.full(len(self.points), .04)
        self.clearance[6] = .002
        self.protected = np.zeros(len(self.points), dtype=bool)
        self.protected[7] = True

    def field(self):
        return variant.jaw_field(self.points, *self.eyes, self.clearance, self.protected)

    def test_bilateral_and_fixed_regions(self):
        shift, facts = self.field()
        self.assertEqual(facts["chin_index"], 0)
        self.assertAlmostEqual(facts["eye_distance_mm"], 80)
        self.assertAlmostEqual(shift[1, 0], .048 * .05)
        np.testing.assert_allclose(shift[1], -shift[2])
        np.testing.assert_array_equal(shift[[0, 3, 4, 5, 6, 7]], 0)
        np.testing.assert_array_equal(shift[:, 1:], 0)

    def test_scale_and_translation(self):
        before, _ = self.field()
        offset = np.array([1., 2., 3.])
        self.points = self.points * .9 + offset
        self.eyes = tuple(p * .9 + offset for p in self.eyes)
        self.clearance *= .9
        after, _ = self.field()
        np.testing.assert_allclose(after, before * .9, atol=1e-12)

    def test_reject_bad_landmarks_or_one_sided_mask(self):
        self.protected[1] = True
        with self.assertRaises(ValueError):
            self.field()
        self.protected[1] = False
        self.eyes = self.eyes[::-1]
        with self.assertRaises(ValueError):
            self.field()
        self.eyes = (self.eyes[0], self.eyes[0])
        with self.assertRaises(ValueError):
            self.field()


if __name__ == "__main__":
    unittest.main()
