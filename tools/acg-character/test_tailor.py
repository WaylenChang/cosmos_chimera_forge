"""Regression tests for the frozen clothing handoff. No browser or worker required."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import inspect_tailor as audit
import stage_tailor35 as recovery


class TailorTests(unittest.TestCase):
    def test_prefix_mid_style(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            catalog = [[i, f"clip{i}", 1] for i in range(158)]
            catalog[12][1] = "chr_run"
            (path / "roen.json").write_text(json.dumps(catalog))
            rows = list(audit.expected(path, 3))
            self.assertEqual([(r[1], r[2]) for r in rows],
                             [("original", 12), ("alternate", 12), ("original", 0)])
            with self.assertRaises(ValueError):
                audit.validate({"key": "roen-original-0"}, rows[0], 35)

    def test_independent_clearance_and_crossing(self):
        sample = dict(contact=[[30] * 5] * 2, cloth=[[2] * 5] * 2, results={})
        self.assertFalse(audit.fit_flags(sample, "roen"))
        sample["cloth"][0] = [11] * 5
        self.assertEqual(audit.fit_flags(sample, "roen"), {"clearance"})
        sample["results"]["hood"] = [1, [2]]
        self.assertEqual(audit.fit_flags(sample, "roen"), {"clearance", "crossing"})
        sample["contact"] = []
        with self.assertRaises(ValueError):
            audit.fit_flags(sample, "roen")

    def test_sleeve(self):
        sample = dict(widths=[86, 18], open=[113, 113])
        self.assertEqual(audit.fit_flags(sample, "amemori_sumiha"), {"sleeve"})
        sample["widths"][1] = float("nan")
        with self.assertRaises(ValueError):
            audit.fit_flags(sample, "amemori_sumiha")

    def test_tail_window_and_stop(self):
        for fps in (30, 60):
            row = dict(role="roen", D=1, step=fps, stop=19 * fps // 30, t=19 / 30,
                       names=list("abcdef"), joins=[dict(name=k, min=2, max=2) for k in "LR"],
                       history=[[0, 0] for _ in range(2 * fps)], peak=0, tail=0, fps=fps)
            row["history"][0] = [1, 1]
            row["peak"] = 1
            self.assertFalse(audit.check_sample(row, 34, fps))
            row["history"][-1] = [1, 1]
            with self.assertRaises(ValueError):
                audit.check_sample(row, 34, fps)
            row["tail"] = 1
            self.assertEqual(audit.check_sample(row, 34, fps), {f"settle{fps}"})
            row["t"] = 0
            with self.assertRaises(ValueError):
                audit.check_sample(row, 34, fps)

    def test_stage_refuses_reuse(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(recovery, "BASE", Path(tmp)):
            dest = Path(tmp) / "candidate"
            files = {"audit.cjs": b"http://127.0.0.1:18377/"}
            with self.assertRaises(ValueError):
                recovery.stage(files, dest, 18375)
            recovery.stage(files, dest, 18378)
            self.assertIn(b"127.0.0.1:18378/", (dest / "verify.cjs").read_bytes())
            with self.assertRaises(FileExistsError):
                recovery.stage(files, dest, 18379)


if __name__ == "__main__":
    unittest.main()
