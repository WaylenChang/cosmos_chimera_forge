"""Guard against writing child receipts into a parent or changing a dense timeline."""

import unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import motion450_replace as grid
import motion466_stage as build


class EndOfCheck(Exception):
    pass


class Sibling(unittest.TestCase):
    def test_output_owner(self):
        parent = SimpleNamespace(
            STAGE=Path("fit/motion1"), OUT=Path("evidence/motion1")
        )
        for path in ["motion1", "motion3"]:
            child = SimpleNamespace(
                STAGE=Path("fit/motion2"),
                OUT=Path("evidence") / path,
                META=Path("fit/motion2/2.json"),
            )
            with self.assertRaisesRegex(ValueError, "folders"):
                build.build(child, parent, "2", "", "", {}, None, None, [], 213)

    def check_clock(self, source, dest, expected):
        doc = {"animations": [dict(name="guard", samplers=[dict(input=0)])]}
        with (
            patch.object(grid, "read", return_value=(b"", doc, lambda _: source)),
            patch.object(grid, "append_glb", side_effect=EndOfCheck),
        ):
            # The replacement reaches serialization exactly when all sampler times agree.
            with self.assertRaises(EndOfCheck if expected else ValueError):
                grid.replace(None, {"guard": (dest,)}, "2", substeps=4)

    def test_clock(self):
        t = np.arange(141, dtype="<f4") / 120
        self.check_clock(t[::4], t, True)
        self.check_clock(t, t, True)
        self.check_clock(t[::2], t, False)
        self.check_clock(t, t[:-1], False)
        shifted = t.copy()
        shifted[51] += 0.0002
        self.check_clock(shifted, t, False)
        self.check_clock(t[::4], shifted, False)
        self.check_clock(shifted, shifted, False)
        self.check_clock(t[::4] + 0.001, t, False)


if __name__ == "__main__":
    unittest.main()
