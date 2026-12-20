"""Regression checks for the Tailor 53 room evidence. Requires the local archive."""
import json
import unittest

from verify_sleeve53 import FRAMES, ROOM, verify_samples


class SleeveEvidence(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOM / "live53.json").read_bytes())

    def test_missing_remount(self):
        with self.assertRaisesRegex(ValueError, "remount"):
            verify_samples(self.rows[:-len(FRAMES)])

    def test_wrong_style_order(self):
        self.rows[len(FRAMES)]["style"] = "original"
        with self.assertRaisesRegex(ValueError, "order"):
            verify_samples(self.rows)

    def test_stale_geometry(self):
        self.rows[len(FRAMES)]["data"] = self.rows[0]["data"]
        with self.assertRaisesRegex(ValueError, "Wrong cut"):
            verify_samples(self.rows)

    def test_lip_rotation(self):
        self.rows[0]["angle"] = 10
        with self.assertRaisesRegex(ValueError, "Lip axis"):
            verify_samples(self.rows)

    def test_interpolated_hem_rebound(self):
        self.rows[FRAMES.index(48.5)]["data"][0]["height"][-1] += .05
        with self.assertRaisesRegex(ValueError, "Hem rebound"):
            verify_samples(self.rows)


if __name__ == "__main__":
    unittest.main()
