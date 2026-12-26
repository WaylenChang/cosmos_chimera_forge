"""Regression tests for the read-only playback audit. No local rooms required."""

import unittest

from audit_playback import LANES, check_marks, expected_draws


def capture():
    def workers(n):
        return {k: dict(errors=0, sent=n, done=n) for k in LANES}

    marks = [dict(now=i * 1000 / 30, debt=0, initial=1, paints=i, steps=i,
                  t=i / 30, body=i, weight=0) for i in range(601)]
    return dict(marks=marks, start=workers(0), end=workers(600))


class TimingTest(unittest.TestCase):
    def test_correct_average_can_hide_a_stall(self):
        run = capture()
        for i in range(1, 10):
            run["marks"][10+i]["now"] += 30 * (10-i)
            run["marks"][10+i]["debt"] = .03 * (10-i)
        row = check_marks(run)
        self.assertTrue(row["passed"])
        self.assertEqual(row["longGaps"], 1)
        self.assertGreater(row["worst"], 300)
        self.assertAlmostEqual(row["peak"], .27)

    def test_draining_debt(self):
        run = capture()
        for mark in run["marks"]:
            mark["debt"] = 7 - mark["t"] / 20
            mark["now"] *= .95
        row = check_marks(run)
        self.assertGreater(row["fps"], 30)
        self.assertEqual(row["failures"], ["short", "rate", "debt"])
        self.assertIsNone(row["recovery"])

    def test_unrecovered_debt(self):
        run = capture()
        run["marks"][-1]["debt"] = .002
        self.assertEqual(check_marks(run)["failures"], ["debt"])

    def test_ui_redraw_does_not_advance_physics(self):
        run = capture()
        marks = run["marks"]
        marks.insert(1, dict(marks[0], now=10))
        for i, mark in enumerate(marks):
            mark["paints"] = i
        with self.assertRaises(ValueError):
            check_marks(run)
        run["inputs"] = [[0, "run"]]
        row = check_marks(run)
        self.assertEqual(row["frames"], 600)
        self.assertEqual(row["failures"], ["redraw"])
        self.assertAlmostEqual(row["worst"], 1000 / 30)

    def test_worker_and_clock_drift(self):
        for key in ("body", "steps", "paints", "t", "initial", "now", "debt"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                run = capture()
                run["marks"][10][key] = float("nan") if key == "debt" else 0
                check_marks(run)
        for key in ("errors", "done", "sent"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                run = capture()
                run["end"]["waist"][key] += 1
                check_marks(run)

    def test_geometry_changes(self):
        self.assertEqual(expected_draws(423, "chr_climb_move"), (432, 768056))
        self.assertEqual(expected_draws(426, "chr_walk"), (431, 767308))
        self.assertEqual(expected_draws(427, "chr_walk"), (427, 752588))
        self.assertEqual(expected_draws(428, "chr_walk"), expected_draws(427, "chr_walk"))
        with self.assertRaises(ValueError):
            expected_draws(428, "unsupported")


if __name__ == "__main__":
    unittest.main()
