"""Negative cases for the read-only collar archive checker."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from check_collar_handoff import ledger, paired


class CollarEvidence(unittest.TestCase):
    def setUp(self):
        self.off = dict(key="roen-original-92", index=92, clip="idle", fit=[
            dict(mode=mode, outfit={"pack": "off"}, time=0, gap=0)
            for mode in ("dressed", "inner", "outer")
        ])
        self.on = dict(clip="idle", fit=[dict(
            t=0, drift=0, recovered=True, on=0, off=0, results={},
            contact=[[[4, 1, 2, 1]], [[4, 3, 4, 3]]],
        )])

    def test_preserve_both_edges(self):
        self.assertEqual(paired(self.off, self.on), [1, 2, 3, 4])

    def test_bad_mount_or_phase(self):
        for change in (dict(t=.4), dict(drift=.01), dict(recovered=False),
                       dict(on=.01), dict(off=.01), dict(contact=[[]]),
                       dict(results={"strap/blouse": [1]})):
            with self.subTest(change=change), self.assertRaises(ValueError):
                paired(self.off, dict(self.on, fit=[self.on["fit"][0] | change]))

    def test_hidden_layer_or_wrong_pack(self):
        for change in (dict(mode="outer"), dict(outfit={"pack": "original"}), dict(gap=.1)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                views = self.off["fit"].copy()
                views[1] = views[1] | change
                paired(dict(self.off, fit=views), self.on)

    def test_incomplete_duplicate_or_wrong_role(self):
        item = self.off | dict(role="roen", style="original")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.jsonl"
            for rows in ([], [item, item], [item | dict(role="yeh_chengxi")]):
                path.write_text("\n".join(map(json.dumps, rows)), encoding="utf8")
                with self.assertRaises(ValueError):
                    ledger(path, {item["key"]})


if __name__ == "__main__":
    unittest.main()
