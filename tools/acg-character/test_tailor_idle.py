"""Regression checks for the idle handoff without browser or production assets."""
import contextlib
import copy
import io
import unittest

from tailor_idle import check, compare_arm


def sleeve(z=-100, x=-8):
    grid = [[[[0] * 6 for _ in range(41)] for _ in range(4)] for _ in range(2)]
    return dict(full=[[[[x, 0, z]] * 41 for _ in range(57)] for _ in range(2)],
                axis=[1, 0, 0], lengths=[[150, 150, 0]] * 228, tape=[0] * 20,
                grid=grid, seam=0, lipAngle=0, error=0, min=1, crosses=[])


class IdleTests(unittest.TestCase):
    def test_rear_and_opening_are_independent(self):
        self.assertEqual(compare_arm(sleeve(-200, 50), sleeve()), ((200, 50), (100, -8)))
        for candidate in (sleeve(-201), sleeve(x=1)):
            with self.assertRaisesRegex(ValueError, "protrusion"):
                compare_arm(sleeve(-200, 50), candidate)

    def test_changed_outline(self):
        new = sleeve()
        new["grid"][1][-1][18][4] = 7
        with self.assertRaisesRegex(ValueError, "rim"):
            compare_arm(sleeve(), new)

    def test_refined_tape_drift(self):
        new = sleeve()
        new["tape"][3] = 11.08
        with self.assertRaisesRegex(ValueError, "length"):
            compare_arm(sleeve(), new)

    def test_missing_grid(self):
        new = sleeve()
        new["full"][1].pop()
        with self.assertRaisesRegex(ValueError, "grid"):
            compare_arm(sleeve(), new)

    def test_garment_contact_survives_empty_wrist_candidates(self):
        row = dict(rims=[sleeve(), sleeve()], loaded={},
                   hand=dict(hands=["hand"], cloth=[], results={}),
                   contact=dict(hands=["body"], cloth=["silk"], results={}),
                   outfit=dict(hands=["skirt"], cloth=["silk"], results={"skirt/silk": 3}))
        rows = {"original": row}
        other = copy.deepcopy(rows)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(check(rows, rows, other))
            other["original"]["outfit"]["results"] = {}
            self.assertFalse(check(rows, rows, other))
            other["original"]["rims"][0]["seam"] = 1
            with self.assertRaisesRegex(ValueError, "Unmatched"):
                check(rows, rows, other)
