"""Behavioral checks for the Amemori sleeve handoff. Never restage a source room."""

import json
import os
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch, MagicMock

import numpy as np
import resume_amemori
import resume_drape155 as study
from resume_drape152 import verify_room


class HandoffTests(unittest.TestCase):
    def test_archive_and_fresh_names(self):
        self.assertEqual(
            study.captures("settle"), ("settle", "cycleSlip", "armsSettle")
        )
        self.assertEqual(
            study.captures("fresh1"), ("fresh1", "cycleFresh1", "armsFresh1")
        )
        for name in ("../outside", "", "Fresh", "test-2"):
            with self.assertRaises(ValueError):
                study.captures(name)

    def test_contaminated_environment(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(study, "ROOM", Path(tmp)),
            patch.object(study, "check_receipt"),
            patch.object(study, "urlopen") as api,
            patch.object(study.subprocess, "run") as runner,
            patch.dict(
                os.environ, FAST="1", DENSE="1", SLEEVE="1", CYCLE="1", BASE154="1"
            ),
        ):
            response = MagicMock()
            response.read.return_value = json.dumps(
                {"webSocketDebuggerUrl": "ws://127.0.0.1"}
            ).encode()
            api.return_value.__enter__.return_value = response
            study.capture("fresh", 19383)
            flags = {"FAST", "DENSE", "SLEEVE", "CYCLE", "BASE154"}
            calls = [call.kwargs["env"] for call in runner.call_args_list]
            self.assertEqual(
                [flags.intersection(env) for env in calls],
                [set(), {"CYCLE"}, {"SLEEVE"}],
            )
            self.assertEqual(
                tuple(env["OUT"] for env in calls), study.captures("fresh")
            )
            (Path(tmp) / "armsFresh").mkdir()
            with self.assertRaises(ValueError):
                study.capture("fresh", 19383)
            self.assertEqual(runner.call_count, 3)

    def test_wrong_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("served.json", "mount.json"):
                shutil.copyfile(study.ROOM / "settle" / name, folder / name)
            with self.assertRaisesRegex(ValueError, "Wrong player"):
                study.check_receipt(folder, study.PINS["154"]["studio.js"])
            (folder / "mount.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "Wrong outfit"):
                study.check_receipt(folder, study.PINS["155"]["studio.js"])

    def test_exit_turn(self):
        grid = np.zeros((1, 4, 41, 57, 3))
        grid[:, :, :8, :, 1] = np.arange(7, -1, -1)[:, None]
        grid[:, :, 8:, :, 0] = np.arange(1, 34)[:, None]
        turns = study.turns_from_row_three(grid)
        self.assertEqual(turns.max(), 90)
        self.assertEqual(turns[0, 0, 7 - 3, 0], 90)
        self.assertEqual(turns[:, :, 5:].max(), 0)
        grid[:, :, 8] = grid[:, :, 7]
        with self.assertRaises(ValueError):
            study.turns_from_row_three(grid)

    def test_tapered_tip(self):
        grid = np.zeros((4, 2, 2, 3))
        grid[:, 0, 1] = [-60, 200, 40]
        grid[:, 1, 0] = [60, 200, -40]
        np.testing.assert_allclose(study.tip_offset(grid, 120), 0)
        grid[:, -1, -1] = [10, 0, -5]
        np.testing.assert_allclose(study.tip_offset(grid, 120), [[6, -3], [6, -3]])
        with self.assertRaises(ValueError):
            study.tip_offset(grid, 250)

    def test_rebuild(self):
        verify_room("drape152")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "rain82drape152"
            src.mkdir()
            for name in (
                "studio.js",
                "amemori_sumiha.glb",
                "mineHold.js",
                "mineJoin.js",
                "sleeve.js",
                "verify.cjs",
            ):
                shutil.copyfile(study.ROOT / src.name / name, src / name)
            for v in study.PINS:
                script = study.HERE / f"drape{v}.py"
                with (
                    patch.object(resume_amemori, "ROOT", root),
                    patch.object(sys, "argv", [str(script)]),
                ):
                    runpy.run_path(str(script), run_name="__main__")
                for name, digest in study.PINS[v].items():
                    if "/" not in name:
                        self.assertEqual(
                            study.digest(root / f"rain82drape{v}" / name),
                            digest,
                            f"{v}/{name}",
                        )


if __name__ == "__main__":
    unittest.main()
