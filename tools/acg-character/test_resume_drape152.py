"""Exercise handoff failures and rebuild 148 through 152 without touching source rooms."""

import json
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

import resume_amemori
from resume_drape152 import HERE, ROOT, PINS, MOUNT, check_receipt, check_cycle, digest


class HandoffTests(unittest.TestCase):
    def test_mismatched_control(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            shutil.copyfile(
                ROOT / "rain82drape152/control/served.json", d / "served.json"
            )
            (d / "mount.json").write_text(json.dumps(MOUNT))
            check_receipt(d, PINS["join151"]["studio.js"])
            with self.assertRaises(ValueError):
                check_receipt(d, PINS["drape152"]["studio.js"])
            (d / "mount.json").write_text("{}")
            with self.assertRaises(ValueError):
                check_receipt(d, PINS["join151"]["studio.js"])

    def test_missing_step(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "result.json").write_text(
                json.dumps({"results": [{"j": i} for i in range(81) if i != 18]})
            )
            with self.assertRaisesRegex(ValueError, "Cycle gap"):
                check_cycle(d)

    def test_rebuild_from_standard_147(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "rain82silk147"
            src.mkdir()
            for file in ("studio.js", "amemori_sumiha.glb", "motion.js", "verify.cjs"):
                shutil.copyfile(ROOT / src.name / file, src / file)
            for name in ("hem148", "hem149", "fall150", "join151", "drape152"):
                script = HERE / (name + ".py")
                with (
                    patch.object(resume_amemori, "ROOT", root),
                    patch.object(sys, "argv", [str(script)]),
                ):
                    runpy.run_path(str(script), run_name="__main__")
                for file, h in PINS[name].items():
                    if "/" not in file:
                        self.assertEqual(
                            digest(root / ("rain82" + name) / file), h, f"{name}/{file}"
                        )


if __name__ == "__main__":
    unittest.main()
