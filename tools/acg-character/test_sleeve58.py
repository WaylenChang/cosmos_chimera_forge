"""Negative tests on in-memory copies of the frozen Amemori evidence."""

import json
import unittest

import numpy as np
import verify_sleeve58 as gate


class HandoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.targets = {}
        for style in ("original", "alternate"):
            name = f"chr_run-{style}.bin"
            cls.source = gate.grid(gate.control.ROOT / name, 22)
            cls.cloth = gate.grid(gate.ROOM / name, 88)
            cls.rest = (
                np.fromfile(
                    gate.BASE / f"tailor53/final/{style}.bin",
                    "<f4",
                    count=np.prod(gate.SPAN),
                )
                .reshape(gate.SPAN)
                .astype(float)
            )
            cls.targets[style] = gate.dimensions(cls.cloth, cls.source, cls.rest)

    def setUp(self):
        self.rows = json.loads((gate.REVIEW / "live.json").read_bytes())
        self.rows += json.loads((gate.PRIOR / "combined.json").read_bytes())[24:]

    def test_reference(self):
        gate.capture(self.rows, self.targets)

    def test_external_pass_cannot_hide_self_contact(self):
        for value in (None, [0], [0, 1]):
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(ValueError, "self-contact"),
            ):
                self.rows[0]["self"] = value
                gate.capture(self.rows, self.targets)

    def test_external_scope(self):
        self.rows[0]["hits"] = [{}, {}]
        with self.assertRaisesRegex(ValueError, "scope"):
            gate.capture(self.rows, self.targets)

    def test_duplicate_clock(self):
        self.rows[1]["time"] = self.rows[0]["time"]
        with self.assertRaisesRegex(ValueError, "Clock"):
            gate.capture(self.rows, self.targets)

    def test_remount_drift(self):
        self.rows[16]["data"][2]["width"] += 0.003
        with self.assertRaisesRegex(ValueError, "Remount"):
            gate.capture(self.rows, self.targets)

    def test_mounted_rim(self):
        self.rows[8]["data"][0]["rim"] *= 0.8
        with self.assertRaisesRegex(ValueError, "Mounted rim"):
            gate.capture(self.rows, self.targets)

    def test_crown_loss_with_same_free_panel(self):
        bad = self.cloth.copy()
        bad[0, 0, :, :10] = bad[0, 0, :, 10:11]
        with self.assertRaisesRegex(ValueError, "Whole sleeve"):
            gate.dimensions(bad, self.source, self.rest)

    def test_wrap_rim(self):
        bad = self.cloth.copy()
        bad[-1, 1, 1, 20, 56] = bad[-1, 1, 1, 10, 56]
        with self.assertRaisesRegex(ValueError, "Loaded hem or rim"):
            gate.dimensions(bad, self.source, self.rest)

    def test_wrong_rate(self):
        with self.assertRaisesRegex(ValueError, "clocks"):
            gate.dimensions(self.cloth[::4], self.source, self.rest)


if __name__ == "__main__":
    unittest.main()
