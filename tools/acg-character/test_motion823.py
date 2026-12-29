"""Geometry tests and a regression gate for the paired, reopened studies."""

import os
import unittest
import numpy as np
from motion823_arms import project
from motion823_fair import free_turn
from motion822_body import norm


class Geometry(unittest.TestCase):
    def test_projection(self):
        rng = np.random.default_rng(821)
        C = np.zeros((200, 3))
        A = np.broadcast_to([0.099, 0, 0], C.shape)
        E = A + [0.14, -0.11, 0.05]
        P = E + [0.166, 0.03, 0.08]
        lengths = (norm(A - C), norm(E - A), norm(P - E))
        B, D = [x + rng.normal(0, 0.005, C.shape) for x in (A, E)]
        for _ in range(8):
            B, D = project(C, B, D, P, lengths)
        np.testing.assert_allclose(
            [norm(B - C), norm(D - B), norm(P - D)], lengths, atol=1.0e-9
        )

    def test_nullspace(self):
        rng = np.random.default_rng(823)
        joints = rng.normal(0, 0.16, (256, 4, 3))
        inc = free_turn(rng.normal(0, 0.03, joints.shape), joints)
        np.testing.assert_allclose(inc.sum(axis=1), 0, atol=1.0e-12)
        moment = np.cross(inc, joints[:, -1:] - joints).sum(axis=1)
        np.testing.assert_allclose(moment, 0, atol=1.0e-8)

    @unittest.skipUnless(os.getenv("ROOM823"), "Set ROOM823 to a packed study")
    def test_regression(self):
        from motion823_stage import OUT, read, base, digest, STAGE, m

        summary = read(OUT / "summary.json")
        details = read(OUT / "wrists.json")
        old = read(base.OUT / "pairs.json")
        new = read(OUT / "pairs.json")
        self.assertEqual(summary["model"], digest(STAGE / m.MODEL))
        self.assertEqual(
            (summary["clips"], summary["samples"], summary["keys"]),
            (1653, 406466, 34876),
        )
        self.assertEqual(read(OUT / "plans.json"), read(base.OUT / "plans.json"))
        self.assertEqual(set(old), set(new))
        for k, v in new.items():
            self.assertEqual(old[k]["after"], v["before"], k)
            self.assertLessEqual(
                (v["after"]["drift"] or 0), (v["before"]["drift"] or 0) + 0.001, k
            )
        for key in ("radial", "flex", "elbow", "jump", "slip", "high", "cross", "wrap"):
            self.assertEqual(summary[key][2], 0, key)
        self.assertFalse(
            any(
                r["after"]["flag"] and not r["before"]["flag"]
                for r in read(OUT / "seams.json").values()
            )
        )
        for key in ("ExcessDeg", "DegSeconds"):
            self.assertEqual(details[key]["improved"], 570)
        self.assertLess(details["palmMm"], 0.005)
        self.assertLess(details["palmDeg"], 0.001)
        self.assertLess(details["speedDiffMps"], 0.001)


if __name__ == "__main__":
    unittest.main()
