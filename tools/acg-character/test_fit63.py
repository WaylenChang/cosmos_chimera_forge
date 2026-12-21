"""Small failure cases for the fitting archive checker. No local room required."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

import verify_fit63 as audit


def gait():
    return [{"mode": mode, "time": i / 4, "start": i + 4 * j, "gap": 0,
             "outfit": {"outer": "original", "middle": "original",
                        "pack": "original" if j else "off"},
             "seen": ["Blouse", "Underlayer"], "widths": [34, 74, 84, 96]}
            for j, mode in enumerate(("dressed", "loaded")) for i in range(4)]


def contacts():
    return [{"mode": mode, "i": i, "hits": {}, "info": {"ear/Tip": [1, 2, 3]}}
            for mode in ("off", "on") for i in audit.PHASES[137]]


class FittingChecks(unittest.TestCase):
    key = audit.YEH, "original", 137

    def test_garment(self):
        self.assertEqual(audit.garment(self.key, gait(), True), (8, 8))
        for field, bad in (("gap", .001), ("gap", None), ("gap", float("nan")),
                           ("widths", [34, 74, 84, 0]), ("widths", []),
                           ("time", .25), ("seen", ["Underlayer"])):
            with self.subTest(field=field, value=bad):
                rows = gait()
                rows[0][field] = bad
                with self.assertRaises(ValueError):
                    audit.garment(self.key, rows, True)

    def test_pack_and_missing_pose(self):
        rows = gait()
        rows[-1]["outfit"]["pack"] = "off"
        for case in (rows, rows[:-1]):
            with self.assertRaises(ValueError):
                audit.garment(self.key, case, True)

    def test_missing_strap(self):
        rows = gait()
        for sample in rows[4:]:
            sample["seen"].extend(["Shoulder strap", "Shoulder strap.001"])
        audit.garment(self.key, rows, True, replay=True)
        rows[-1]["seen"].pop()
        with self.assertRaisesRegex(ValueError, "Visible straps"):
            audit.garment(self.key, rows, True, replay=True)

    def test_equal_total_transfers(self):
        a, b = contacts(), contacts()
        pair = "ear/Tip|middle/Kosode"
        a[0]["hits"][pair] = b[2]["hits"][pair] = 10
        diff = list(audit.changes((audit.RAIN, "original", 137), a, b))
        self.assertEqual([(r[4], r[-1]) for r in diff], [(0, "cleared"), (17, "new")])

    def test_earcup_and_mount_regressions(self):
        a = contacts()
        for field, bad in (("hits", {"outer/Monitor.002|-/Fitting surface": 1}),
                           ("i", 17), ("info", {})):
            b = deepcopy(a)
            b[0][field] = bad
            with self.assertRaises(ValueError):
                list(audit.changes((audit.ROEN, "alternate", 137), a, b))

    def test_asset_drift(self):
        with TemporaryDirectory() as tmp:
            room = Path(tmp)
            file = room / "studio.js"
            file.write_bytes(b"original")
            pins = {"studio.js": audit.digest(file)}
            file.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Drift"):
                audit.check_inputs(room, (), pins)


if __name__ == "__main__":
    unittest.main()

