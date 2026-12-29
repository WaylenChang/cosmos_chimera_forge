"""Regression checks for archival recovery and sleeve measurements."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
import shoulder139
import resume_silk147 as study


class SleeveRecovery(unittest.TestCase):
    def setUp(self):
        self.grid = np.zeros((3, 4, 9, 15, 3))

    def test_face_and_region(self):
        self.grid[0, 0, 6, 5, 1] = -0.012
        self.grid[0, 1, 6, 5, 1] = 0.012
        self.grid[1, 2, 6, 6, 1] = -0.002
        _, m = study.panel_metrics(self.grid)
        self.assertEqual((m["near_up"], m["full_up"], m["peak_mm"]), (1, 2, 12))

    def test_root_wrap(self):
        self.grid[:, 0, 1, 0, 0] = [0, 0.01, 0.02]
        self.assertAlmostEqual(study.panel_metrics(self.grid)[1]["root_step_mm"], 20)

    def test_broken_seams(self):
        for row in (0, 8):
            grid = self.grid.copy()
            grid[0, 1, row, 8, 0] = 0.001
            with self.assertRaisesRegex(ValueError, "Open sampled"):
                study.panel_metrics(grid)

    def test_wrong_shoulder(self):
        pose = dict(name="sample", j=0, t=0, bones=[])
        ref = dict(pose, shoulder=[np.ones((2137, 3)), np.zeros((2140, 3))])
        frame = dict(
            pose, hold=False, values=[dict(side="Right", points=self.grid[0, 0])]
        )
        actual = shoulder139.distances([ref], [frame])
        np.testing.assert_allclose(actual["sample"], 1000 * np.sqrt(3))
        frame["j"] = 1
        with self.assertRaisesRegex(ValueError, "pose mismatch"):
            shoulder139.distances([ref], [frame])

    def test_probe_rebuild_and_overwrite_guard(self):
        with (
            tempfile.TemporaryDirectory() as out,
            patch.object(shoulder139, "room", Path(out)),
            patch("sys.argv", ["shoulder139.py", "--prepare"]),
        ):
            with self.assertRaises(SystemExit):
                shoulder139.main()
            self.assertEqual(
                (Path(out) / "contact.js").read_text(),
                (study.ROOT / "rain82silk134/contact.js").read_text(),
            )
            with self.assertRaises(FileExistsError):
                shoulder139.main()

    def test_corrupted_frame(self):
        with (
            patch.object(study, "CLIPS", {"chr_walk": 1}),
            patch.object(study, "compare", return_value={"chr_walk": [{}, {}]}),
            patch.object(shoulder139, "distances", return_value={"chr_walk": [0]}),
        ):

            def frame():
                return [
                    dict(
                        name="chr_walk",
                        hold=False,
                        values=[
                            dict(side=s, points=self.grid[0, 0].copy(), hits=[])
                            for s in ("Right", "Right", "Left", "Left")
                        ],
                    )
                ]

            trial = frame()
            trial[0]["values"][0]["points"][1, 2, 1] = 0.01
            with self.assertRaisesRegex(ValueError, "Walking changed"):
                study.audit(frame(), trial, [])
            del trial[0]["values"][0]["hits"]
            with self.assertRaisesRegex(ValueError, "Missing arm probe"):
                study.audit(frame(), trial, [])

    def test_archive(self):
        before = {
            f: study.digest(f)
            for f in (study.ROOM / "review.html", study.ROOM / "metrics.json")
        }
        report = study.verify()
        self.assertEqual(report["chr_mine_pick"][1]["near_up"], 69)
        self.assertEqual(report["chr_run"][1]["full_up"], 0)
        self.assertEqual(report["chr_walk"][1]["near_up"], 66)
        for f, pin in before.items():
            self.assertEqual(study.digest(f), pin)


if __name__ == "__main__":
    unittest.main()
