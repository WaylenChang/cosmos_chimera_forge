"""Regression tests for playback receipts. No local art or browser required."""
import unittest

from check_astra22 import check_rows


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.ledger = [(str(i), 13, 1.0) for i in range(158)]
        self.tools = [dict(tool_id=str(i), mapped_clips=[str(i)]) for i in range(13)]
        self.switches = [dict(tool=str(i), covered=1, gripVertices=2) for i in range(13)]
        self.pairs = [dict(name=str(i), frames=31, visibleFaces=1, totalFaces=2, vertices=4,
                           tool=str(i) if i < 13 else None, activeGrip=int(i < 13)) for i in range(158)]
        self.rows = []
        for layer in ("body", "dressed"):
            for i, pair in enumerate(self.pairs):
                interrupt = i % 8 == 4
                row = dict(name=str(i), layer=layer, entry=True, frames=30, duration=1.0,
                           tool=pair["tool"], prop=pair["tool"], interrupt=interrupt,
                           loopMM=1, entryMM=2, peakMM=3, maxStep=0.04, edges=[["sleeve", 1.1]])
                row["from"] = str((i + (37 if interrupt else -1)) % 158)
                self.rows.append(row)

    def audit(self):
        return check_rows(self.ledger, self.pairs, self.switches, self.rows, self.tools)

    def test_complete(self):
        self.assertEqual(self.audit()[0], 158 * 31)

    def test_truncated_run(self):
        del self.rows[249:]
        with self.assertRaises(ValueError):
            self.audit()

    def test_bad_evidence(self):
        for row, field, value in [
            (self.rows[0], "prop", None), (self.rows[4], "from", "3"),
            (self.rows[158], "layer", "body"), (self.rows[159], "edges", []),
            (self.rows[160], "loopMM", float("nan")), (self.rows[161], "name", "4"),
            (self.pairs[1], "frames", 30), (self.pairs[0], "activeGrip", 0),
            (self.switches[1], "tool", "0"), (self.switches[1], "covered", 0),
        ]:
            original = row[field]
            with self.subTest(field=field):
                row[field] = value
                with self.assertRaises(ValueError):
                    self.audit()
                row[field] = original


if __name__ == "__main__":
    unittest.main()
