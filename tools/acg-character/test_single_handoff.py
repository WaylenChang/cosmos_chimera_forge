"""Synthetic regressions for the January 2 handoff. No assets or servers required."""
import hashlib
import math
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import check_single_handoff as motion
import check_trim_handoff as fitting


def orbit(start, end):
    return [(math.sin(math.radians(t)), math.cos(math.radians(t))) for t in range(start, end+1)]


class Motion(unittest.TestCase):
    def test_only_the_attack_interval_counts(self):
        points = orbit(-110, 255)
        self.assertAlmostEqual(motion.winding(points), 365)
        self.assertLess(motion.winding(points[15:-15]), 360)

    def test_reversal_or_stall_is_not_a_turn(self):
        for bad in ((0, 0), (0, 1), orbit(-1, -1)[0], (0, math.nan)):
            with self.assertRaises(ValueError):
                motion.winding([(0, 1), bad] + orbit(2, 375))

    def test_both_queue_cuts_are_protected(self):
        edge = dict(first="spin", last="spin", mode="queue", depart=148, resume=80)
        motion.phase_check(edge, "spin", 80, 148)
        for change in (dict(depart=147), dict(resume=81)):
            with self.assertRaises(ValueError):
                motion.phase_check(edge | change, "spin", 80, 148)

    def test_sign_change_is_not_a_half_turn(self):
        q = [0, 0, 0, 1]
        self.assertEqual(motion.midpoint(q, [0, 0, 0, -1], True), q)
        self.assertEqual(motion.midpoint([1, 0, 1], [-1, 0, -1], False), [0, 0, 0])

    def test_each_connector_uses_its_own_clock(self):
        stride = 215 + 2*10
        first = dict(offset=0, frames=3, density=2, swaps=[])
        last = dict(offset=5*stride, frames=3, density=4, swaps=["left"])
        self.assertEqual(motion.packed_length(dict(b=last, a=first), 2), 14*stride)
        for change in (dict(offset=6*stride), dict(density=2), dict(frames=0)):
            with self.assertRaises(ValueError):
                motion.packed_length(dict(a=first, b=last | change), 2)

    def test_same_side_fingers_fail(self):
        row = dict(slot="pivot", minDigits=4, minDeg=101, underTwo=0, under90=0)
        motion.check_grasp(row)
        for change in (dict(minDeg=25), dict(under90=1), dict(minDigits=1)):
            with self.assertRaises(ValueError):
                motion.check_grasp(row | change)


class Archive(unittest.TestCase):
    def test_enforce_both_manifest_and_actual_bytes(self):
        sha = hashlib.sha256(b"a").hexdigest()
        expected = {"actor": {"sha256": sha, "bytes": 1}}
        with tempfile.TemporaryDirectory() as d:
            for data, line, extra in ((b"a", sha, False), (b"b", sha, False),
                                      (b"a", "wrong", False), (b"a", sha, True)):
                path = Path(d) / "example.zip"
                with ZipFile(path, "w") as z:
                    z.writestr("actor", data)
                    z.writestr("SHA256SUMS.txt", line + "  actor\n")
                    if extra:
                        z.writestr("stale", "other")
                if data == b"a" and line == sha and not extra:
                    fitting.members(path, expected)
                else:
                    with self.assertRaises(ValueError):
                        fitting.members(path, expected)


if __name__ == "__main__":
    unittest.main()
