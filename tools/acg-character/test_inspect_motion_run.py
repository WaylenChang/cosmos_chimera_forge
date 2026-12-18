import json
import tempfile
import unittest
from pathlib import Path

from inspect_motion_run import body_indices, describe, inspect, verify_sources


class MotionEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "pass36"
        self.folder = self.root / "finalinterrupt" / "yeh_chengxi"
        self.folder.mkdir(parents=True)
        self.labels = [dict(row=i // 2, clip="test", time=i / 30, equipment=[], **{"from": "idle"})
                       for i in range(76)]
        self.body = [dict(index=i, clip="test", time=i / 30, body=[]) for i in range(76)]
        self.labels[0]["equipment"] = [["Shield", "Left", []]]
        self.write("labels", self.labels)
        self.write("browser", self.body)
        self.write("physical", dict(tested=1, hits=[[0, 0, "Shield", "skin", ["LeftHand"]]]))
        self.write("digits", [])

    def write(self, name, value):
        (self.folder / (name + ".json")).write_text(json.dumps(value))

    def test_shield_only_is_not_grip_coverage(self):
        data = {}
        describe(self.folder, data)
        self.assertEqual((data["visible_weapon_or_tool"], data["raw_body_item_frames"]), (0, 1))
        self.assertTrue(data["review"])

    def test_unknown_and_known_failure_coexist(self):
        self.body[0]["body"] = ["crossing"]
        self.write("browser", self.body)
        result = inspect(self.root)
        self.assertEqual(result["acceptance"], "violations reported")
        self.assertIsNone(result["scans"]["dense/roen"]["body_frames"])
        self.assertTrue(result["issues"])

    def test_illegal_loadout_even_if_digit_data_missing(self):
        self.labels[0]["equipment"].append(["Pickaxe", "Right", []])
        self.write("labels", self.labels)
        data = {}
        with self.assertRaisesRegex(ValueError, "digit"):
            describe(self.folder, data)
        self.assertEqual(data["shared_with_shield"], [0])

    def test_reused_timeline(self):
        self.body[1]["time"] = 4
        self.write("browser", self.body)
        with self.assertRaisesRegex(ValueError, "timeline"):
            describe(self.folder, {})

    def test_manifest_rejects_drift_and_escape(self):
        (self.root / "dense").mkdir()
        path = self.root / "dense/version.json"
        for name, message in [(r"pass36\finalinterrupt\yeh_chengxi\labels.json", "Changed"),
                              ("../outside", "Outside")]:
            path.write_text(json.dumps({name: "wrong"}))
            with self.assertRaisesRegex(ValueError, message):
                verify_sources(self.root)

    def test_distinct_body_frames_and_bounds(self):
        data = {"total": 2, "hits": [[1, {}, []], [1, {}, []]]}
        self.assertEqual(body_indices(data, "amemori_sumiha", 2), [1])
        with self.assertRaises(ValueError):
            body_indices({"samples": 1, "reports": [{"name": "frame9"}]}, "roen", 1)

    def test_physical_scope_mismatch(self):
        self.write("physical", {"tested": 0, "hits": []})
        with self.assertRaisesRegex(ValueError, "equipment"):
            describe(self.folder, {})


if __name__ == "__main__":
    unittest.main()
