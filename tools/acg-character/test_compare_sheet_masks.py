"""Synthetic masks only. No character art or running viewer is needed."""

import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

import compare_sheet_masks as masks


class CompareMasks(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.out = self.root / "report"
        self.reference = np.zeros((32, 24), dtype=bool)
        self.reference[2:30, 6:18] = True
        self.known = np.ones_like(self.reference)

    def save(self, name, mask):
        path = self.root / f"{name}.png"
        Image.fromarray(mask).save(path)
        return str(path)

    def arguments(self, current):
        return [self.save("ref", self.reference), self.save("candidate", current),
                "--view", "front", "--part", "jaw", "--out", str(self.out)]

    def reject(self, args):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as ctx:
            masks.main(args)
        self.assertEqual(ctx.exception.code, 2)

    def test_improved_total_can_hide_a_regression(self):
        old = self.reference.copy()
        old[3:8, 6] = False
        current = self.reference.copy()
        current[12, 5] = True
        current[12, 17] = False
        current[20, 1] = True
        self.known[20, 1] = False
        args = self.arguments(current) + ["--before", self.save("old", old),
                "--valid", self.save("known", self.known), "--front-face", "12", "2", "22"]
        masks.main(args)
        raw = (self.out / "report.json").read_bytes()
        result = json.loads(raw)
        self.assertEqual(result["inputs"]["reference"]["sha256"],
                         hashlib.sha256(Path(args[0]).read_bytes()).hexdigest())
        self.assertGreater(result["change"]["iou_delta"], 0)
        self.assertEqual(result["change"]["fixed_px"], 5)
        self.assertEqual(result["change"]["new_error_px"], 2)
        self.assertAlmostEqual(result["current"]["iou"], 335 / 337)
        rows = result["current"]["sections"]
        self.assertEqual([r["y"] for r in rows], [12, 15, 17, 19, 21])
        self.assertEqual(rows[0]["outward_px"], {"image_left": 1, "image_right": -1})
        with Image.open(self.out / "current.png") as image:
            for x, y, color in [(1, 20, "excluded"), (5, 12, "excess"), (17, 12, "missing"),
                                (12, 12, "overlap"), (0, 0, "background")]:
                self.assertEqual(list(image.getpixel((x, y))), result["colors_rgb"][color])
        self.reject(args)
        self.assertEqual((self.out / "report.json").read_bytes(), raw)

    def test_first_delivery_and_unmeasured_rows(self):
        current = self.reference.copy()
        current[12, :6] = True
        current[15, 14] = False
        self.known[17, 5] = False
        masks.main(self.arguments(current) + ["--front-face", "12", "2", "22",
                   "--valid", self.save("known", self.known)])
        report = json.loads((self.out / "report.json").read_text())
        self.assertNotIn("before", report)
        self.assertNotIn("change", report)
        self.assertFalse((self.out / "change.png").exists())
        rows = report["current"]["sections"]
        self.assertTrue(all(row["outward_px"] is None for row in rows[:3]))
        self.assertEqual(rows[3]["outward_px"]["image_left"], 0)

    def test_change_map_distinguishes_fixed_new_and_persistent(self):
        old = self.reference.copy()
        current = self.reference.copy()
        old[12, 6:8] = False
        current[12, 7:9] = False
        self.known[12, 9] = False
        masks.main(self.arguments(current) + ["--before", self.save("old", old),
                   "--valid", self.save("valid", self.known)])
        change = json.loads((self.out / "report.json").read_text())["change"]
        self.assertEqual(change["iou_delta"], 0)
        self.assertEqual(change["persistent_error_px"], 1)
        with Image.open(self.out / "change.png") as image:
            labels = ("fixed", "persistent_error", "new_error", "excluded", "unchanged_match")
            for x, label in enumerate(labels, 6):
                self.assertEqual(list(image.getpixel((x, 12))), change["colors_rgb"][label])

    def test_invalid_inputs_leave_no_report(self):
        for current in [np.zeros_like(self.reference), self.reference[:-1],
                        np.full(self.reference.shape, 127, dtype=np.uint8),
                        np.zeros((32, 24, 3), dtype=np.uint8)]:
            self.reject(self.arguments(current))
        for extra in [["--valid", self.save("unknown", ~self.known)],
                      ["--front-face", "12", "15", "12"], ["--front-face", "12", "2", "3"]]:
            self.reject(self.arguments(self.reference) + extra)
        self.assertFalse(self.out.exists())

    def test_iou_matches_sets_and_does_not_realign(self):
        rng = np.random.default_rng(42)
        for _ in range(32):
            a, b, known = rng.random((3, 16, 20)) > 0.45
            left, right = (set(np.flatnonzero(x & known)) for x in (a, b))
            data, _ = masks.compare(a, b, known)
            self.assertAlmostEqual(data["iou"], len(left & right) / len(left | right))
            self.assertEqual(data["pixels"]["excess"], len(right - left))
            self.assertEqual(data["pixels"]["missing"], len(left - right))
        for shift, expected in [(0, 1), (1, 11 / 13), (12, 0)]:
            data, _ = masks.compare(self.reference, np.roll(self.reference, shift, axis=1), self.known)
            self.assertAlmostEqual(data["iou"], expected)


if __name__ == "__main__":
    unittest.main()
