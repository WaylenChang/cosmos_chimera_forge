"""Regression tests for ordered playback evidence. No local Art files required."""
import tempfile
import unittest
from pathlib import Path

from inspect_character_room import compare, inspect, validate_rows

ORDER = (1, 2, 1)


def sample(counts=(0, 0, 0)):
    return [
        dict(index=i, row=scene, clip=str(scene), time=0.0,
             body=[["Body/Chest", "LeftArm", count, 0.003]] if count else [])
        for i, (scene, count) in enumerate(zip(ORDER, counts, strict=True))
    ]


class PlaybackEvidenceTests(unittest.TestCase):
    def test_identical_time_distinct_visits(self):
        result = compare(sample((8, 0, 0)), sample((0, 1, 1)), ORDER)
        self.assertEqual(result["cleared"], [(1, 1, "1", 0.0)])
        self.assertEqual(result["added"], [(2, 2, "2", 0.0), (3, 1, "1", 0.0)])
        self.assertEqual(result["current"]["positive"], 2)
        self.assertEqual(result["current"]["chest"], 2)
        self.assertEqual(result["previous"]["pairs"], 8)

    def test_visit_order_and_coverage(self):
        for rows in (sample()[:-1], sample()[::-1], [], sample() + sample()):
            with self.assertRaises(ValueError):
                validate_rows(rows, ORDER)
        with self.assertRaises(ValueError):
            validate_rows(sample(), (2, 1, 1))

    def test_clip_or_time_changed(self):
        rows = sample()
        rows.append(dict(rows[-1], index=3, time=0.1))
        for change in (dict(time=0.2), dict(clip="walk"), dict(time=0), dict(index=0)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                compare(rows, rows[:-1] + [dict(rows[-1], **change)], ORDER)

    def test_malformed_sample(self):
        for change in (dict(time=float("nan")), dict(time=-1), dict(body=None),
                       dict(body=[["a", "b", True, 0]]), dict(body=[["a", "b", -1, 0]]),
                       dict(body=[["a", "b", 2, float("inf")]])):
            rows = sample()
            rows[0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_rows(rows, ORDER)

    def test_missing_and_changed_inputs_do_not_fall_back(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            results, errors = inspect(root)
            self.assertFalse(results)
            self.assertTrue(errors)
            self.assertEqual(list(root.iterdir()), [])
            (root / "character-viewer.js").write_bytes(b"wrong")
            results, errors = inspect(root)
            self.assertFalse(results)
            self.assertIn("Changed input: character-viewer.js", errors)


if __name__ == "__main__":
    unittest.main()
