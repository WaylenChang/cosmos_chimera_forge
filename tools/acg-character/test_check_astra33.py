"""Review33 regression checks without the local art archive or a browser."""
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_astra33 as review


def sweep():
    rows = []
    for i in range(181):
        t = i / 60
        phase = max(0, min(1, (t-.25)/.9, (2.4-t)/.9))
        rows.append([t, .66*(1-math.cos(math.pi*phase))] + [math.sin(t)]*12)
    return rows


class Review33Tests(unittest.TestCase):
    def test_malformed_sweep(self):
        review.lift(sweep(), 60)
        for col, value in [(0, .42), (1, .01), (13, float("nan"))]:
            rows = sweep()
            rows[45][col] = value
            with self.assertRaises(ValueError):
                review.lift(rows, 60)
        with self.assertRaises(ValueError):
            review.lift(sweep()[:-1], 60)

    def test_rigid_return(self):
        rows = sweep()
        for row in rows:
            row[2:] = [row[1]] * 12
        with self.assertRaisesRegex(ValueError, "tip history"):
            review.lift(rows, 60)

    def test_hood_pairs(self):
        keys = review.hood_keys()
        self.assertEqual(len(keys), 18)
        zero = {k: dict.fromkeys(review.HOOD, 0) for k in keys}
        review.hood(zero)
        key = "roen-original-run-1"
        for bad in ({"hair": 0}, dict(zero[key], phones=36), dict(zero[key], hairPhones=False)):
            with self.assertRaises(ValueError):
                review.hood(dict(zero, **{key: bad}))
        zero.pop(key)
        with self.assertRaises(ValueError):
            review.hood(zero)

    def test_default_layers_and_equipment(self):
        names = ["Studio_hat", "Draped_silk", "Fitting_surface"]
        data = dict(style="alternate", clip="idle", ledger=[
            dict(pack="alternate", meshes=names+["Rucksack"], bounds=[1]),
            dict(pack="off", meshes=names, bounds=[1])])
        review.check_pose(data, review.RAIN, "alternate", "idle")
        for bad in ["Rucksack", "Studio_outer"]:
            names.append(bad)
            with self.assertRaises(ValueError):
                review.check_pose(data, review.RAIN, "alternate", "idle")
            names.pop()

    def test_stage_is_exclusive(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(review, "BASE", Path(tmp)):
            source = Path(tmp) / "review33"
            source.mkdir()
            (source / "verify.cjs").write_text("http://127.0.0.1:18363/")
            for name in ("studio.js", "probe32.js", *(r+".glb" for r in review.ROLES)):
                (source / name).write_bytes(b"input")
            for invalid in ["../escape", "..", "child/path"]:
                with self.assertRaises(ValueError):
                    review.stage(invalid, 18364)
            review.stage("fresh", 18364)
            self.assertIn("18364", (Path(tmp)/"fresh/verify.cjs").read_text())
            with self.assertRaises(FileExistsError):
                review.stage("fresh", 18364)
            self.assertIn("18363", (source/"verify.cjs").read_text())
