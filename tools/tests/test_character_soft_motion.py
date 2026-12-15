import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from secondary_motion import soft_response
from contact_review import assess, fingerprint


class Response(unittest.TestCase):
    def solve(self, anchors, **kw):
        return soft_response(anchors, fps=60, frequency_hz=3, damping_ratio=.32, travel_m=.04, **kw)

    def test_acceleration_and_rest(self):
        a = np.zeros((121, 3))
        np.testing.assert_array_equal(self.solve(a), a)
        a[1:, 0] = .02
        offset = self.solve(a)
        self.assertLess(offset[1, 0], 0)
        self.assertGreater(offset[:, 0].max(), .001)
        self.assertLess(abs(offset[-1, 0]), 1e-5)
        self.assertLessEqual(np.linalg.norm(offset, axis=1).max(), .04)
        np.testing.assert_allclose(offset, self.solve(a + 3), atol=1e-10)

    def test_moving_contact_and_release(self):
        a = np.zeros((121, 3))
        wall = a.copy()
        wall[:, 2] = -.01
        wall[1:31, 2] = np.linspace(-.01, .015, 30)
        offset = self.solve(a, planes=[([0, 0, 1], wall)])
        self.assertTrue(np.all(offset[:, 2] >= wall[:, 2] - 1e-9))
        self.assertAlmostEqual(offset[30, 2], .015)
        self.assertLess(abs(offset[-1, 2]), 1e-5)
        wall[10, 2] = .2
        with self.assertRaises(ValueError):
            self.solve(a, planes=[([0, 0, 1], wall)])

    def test_friction(self):
        a = np.zeros((40, 3))
        wall = a.copy()
        wall[:, 0] = np.linspace(0, .04, len(a))
        wall[:, 2] = .01
        plane = [([0, 0, 1], wall)]
        self.assertGreater(self.solve(a, planes=plane)[-1, 0], 0)
        self.assertEqual(self.solve(a, planes=plane, friction=0)[-1, 0], 0)


class ContactPolicy(unittest.TestCase):
    def test_clip_scope_and_evidence(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            scan, report, clip = [Path(d) / name for name in ("scan.json", "review.json", "run.mp4")]
            clip.write_bytes(b"fixture")
            data = dict(sha256="model", pairs=[["coat", "body"], ["bag", "coat"], ["cape", "cape"]],
                        clips={"run": [[3, 12, 1]], "jump": [[0, 0, 0]]})
            row = dict(clip="run", result="minor", watched_1x=True, note="inside fold",
                       evidence=clip.name, evidence_sha256=fingerprint(clip))

            def judge():
                scan.write_text(json.dumps(data))
                report.write_text(json.dumps(dict(model_sha256="model", scan_sha256=fingerprint(scan), playback=[row])))
                return assess(scan, report)

            self.assertTrue(judge())
            self.assertFalse(assess(scan))
            row["result"] = "visible_defect"
            self.assertFalse(judge())
            row["result"] = "minor"
            data["clips"]["jump"][0][1] = 1
            self.assertFalse(judge())
            row["watched_1x"] = False
            with self.assertRaises(ValueError):
                judge()
            row["watched_1x"] = True
            clip.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                judge()
