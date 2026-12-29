"""Reject damaged recovery evidence using in-memory mutations only."""

import unittest
from copy import deepcopy
from resume_amemori import evidence
from resume_silk92 import validate


class SleeveRecovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dense = evidence(92, "check")
        cls.hits = evidence(92, "checkhit")["results"]

    def test_control(self):
        validate(self.dense, self.hits)

    def test_frame_order(self):
        rows = self.dense["results"]
        for bad in (rows[:-1], rows[:95] + [rows[96]] + rows[96:]):
            with self.assertRaisesRegex(ValueError, "dense grid"):
                validate(dict(self.dense, results=bad), self.hits)

    def test_forge(self):
        for key in ("wrap", "side", "seam", "drop", "loads", "points", "bands", "edge"):
            with self.subTest(key=key):
                rows = self.dense["results"].copy()
                row = rows[-1] = deepcopy(rows[-1])
                p = row["values"][0]
                if key == "wrap":
                    row["t"] = 0
                elif key == "side":
                    p["side"] = "Left"
                elif key == "seam":
                    p["seam"] = 0.001
                elif key == "drop":
                    p["columns"][-1]["drop"] *= -1
                elif key == "loads":
                    row["loads"].pop()
                elif key == "points":
                    p["points"][0] = float("nan")
                elif key == "bands":
                    p["bands"][1] *= 1.1
                else:
                    p["maxEdge"] = 0.01
                with self.assertRaises(ValueError):
                    validate(dict(self.dense, results=rows), self.hits)

    def test_contacts(self):
        for key in ("phase", "subset", "count", "missing"):
            with self.subTest(key=key):
                rows = deepcopy(self.hits)
                pairs = rows[-1]["hits"]
                if key == "phase":
                    rows[-1]["t"] = rows[-2]["t"]
                elif key == "subset":
                    pairs["separate:Draped silk|Draped silk.001"] = (
                        pairs["Draped silk|Draped silk.001"] + 1
                    )
                elif key == "count":
                    pairs["Draped silk"] = -1
                else:
                    del pairs["Draped silk"]
                with self.assertRaises(ValueError):
                    validate(self.dense, rows)


if __name__ == "__main__":
    unittest.main()
