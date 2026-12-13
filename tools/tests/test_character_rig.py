import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from character_rig import CORE_PARENTS, DEFAULT_CLIPS, audit_rig


def channel(node, path="rotation"):
    return {"target": {"node": node, "path": path}, "sampler": 0}


def fixture():
    indices = {bone: i for i, bone in enumerate(CORE_PARENTS)}
    nodes = [{"name": bone, "children": []} for bone in indices]
    for key, parent in CORE_PARENTS.items():
        if parent:
            nodes[indices[parent]]["children"].append(indices[key])
    return {
        "nodes": nodes,
        "skins": [{"joints": list(indices.values())}],
        "animations": [{"name": name, "channels": [channel(indices["Hips"])]}
                       for name in DEFAULT_CLIPS],
    }


class CharacterRigTests(unittest.TestCase):
    def setUp(self):
        self.doc = fixture()
        self.nodes = self.doc["nodes"]
        self.joints = self.doc["skins"][0]["joints"]
        self.ids = {row["name"]: i for i, row in enumerate(self.nodes)}

    def audit(self, **profile):
        result = audit_rig(self.doc, profile)
        json.dumps(result, allow_nan=False)
        return result

    def test_structure_is_not_dynamics_and_inputs_are_unchanged(self):
        before = json.dumps(self.doc)
        result = self.audit()
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["facts"]["joints"], 22)
        self.assertEqual(result["facts"]["covered_clips"], sorted(DEFAULT_CLIPS))
        self.assertFalse(result["facts"]["dynamics_verified"])
        self.assertIn("人體動力", "".join(result["warnings"]))
        self.assertEqual(before, json.dumps(self.doc))

    def test_rig_specific_aliases_and_shared_names(self):
        self.nodes[self.ids["Hips"]]["name"] = "Pelvis"
        self.nodes[self.ids["LeftUpperLeg"]]["name"] = "LeftUpLeg"
        self.assertIn("Hips", "".join(self.audit()["errors"]))
        result = self.audit(aliases={"Hips": ["Pelvis", "hips"]})
        self.assertFalse(result["errors"])
        self.assertEqual(result["facts"]["bones"]["LeftUpperLeg"], "LeftUpLeg")
        self.assertFalse(self.audit(aliases={"Hips": "Pelvis"})["errors"])
        self.assertTrue(self.audit(aliases={"Hips": "Root"})["errors"])

    def test_duplicate_name_and_unskinned_joint(self):
        self.nodes.append({"name": "Head"})
        self.assertFalse(self.audit()["errors"])
        self.joints.append(len(self.nodes) - 1)
        self.assertIn("不唯一", "".join(self.audit()["errors"]))
        self.joints.pop()
        self.joints.remove(self.ids["Head"])
        self.assertIn("缺少蒙皮骨 Head", "".join(self.audit()["errors"]))

    def test_intermediate_bone_allowed_but_wrong_side_rejected(self):
        chest = self.nodes[self.ids["Chest"]]
        self.nodes.append({"name": "UpperChest", "children": chest["children"]})
        chest["children"] = [len(self.nodes) - 1]
        self.doc["skins"].append({"joints": [len(self.nodes) - 1, self.ids["Chest"]]})
        self.assertFalse(self.audit()["errors"])
        left, right = (self.nodes[self.ids[side + "LowerLeg"]] for side in ("Left", "Right"))
        left["children"], right["children"] = right["children"], left["children"]
        self.assertIn("LeftFoot 最近核心父骨", "".join(self.audit()["errors"]))

    def test_cycles_invalid_indices_and_multiple_parents(self):
        for bad in [True, -1, 5000, self.ids["Root"], self.ids["LeftToes"]]:
            with self.subTest(bad=bad):
                self.nodes[self.ids["Head"]]["children"] = [bad]
                self.assertTrue(self.audit()["errors"])

    def test_clip_needs_a_core_transform_and_unique_name(self):
        first = self.doc["animations"][0]
        first["channels"] = [channel(self.ids["Hips"], "weights")]
        self.assertIn("無核心骨", "".join(self.audit()["errors"]))
        self.assertFalse(self.audit(required_clips=[])["errors"])
        first["name"] = "chr_jump"
        errors = "".join(self.audit()["errors"])
        self.assertIn("缺少片段 chr_idle", errors)
        self.assertIn("重複片段 chr_jump", errors)

    def test_secondary_structure_and_partial_channels(self):
        self.assertTrue(self.audit(required_secondary=["cloth"])["errors"])
        n = len(self.nodes)
        self.nodes.extend([{"name": "Swing_HairLockNape"}, {"name": "Tag"}, {"mesh": 0}])
        self.doc["skins"].append({"joints": [n, n + 1]})
        self.doc["meshes"] = [{"extras": {"targetNames": ["RunDrape", "Pendant"]},
                               "primitives": [{"targets": [{"POSITION": 7}]}]}]
        self.doc["animations"][0]["channels"].extend([channel(n), channel(n + 2, "weights")])
        result = self.audit(required_secondary=["hair", "cloth", "accessory"],
                            secondary_patterns={"accessory": "^tag$"})
        self.assertFalse(result["errors"])
        groups = result["facts"]["secondary"]
        self.assertEqual(groups["accessory"]["bones"], ["Tag"])
        self.assertFalse(groups["accessory"]["clips"])
        self.assertEqual(groups["cloth"]["morphs"], ["RunDrape"])
        self.assertEqual(groups["hair"]["clips"], ["chr_idle"])
        self.assertIn("1/4", "".join(result["warnings"]))
        self.assertFalse(self.audit()["facts"]["secondary"]["accessory"]["morphs"])

    def test_invalid_profile_and_documents_report_errors(self):
        for profile in ({"aliases": {"Hip": "Pelvis"}}, {"aliases": {"Head": []}},
                        {"secondary_patterns": {"cloth": "("}}, {"required_secondary": ["tail"]},
                        {"required_clips": "run"}, {"required_clips": ["run", "run"]}):
            with self.subTest(profile=profile):
                self.assertTrue(self.audit(**profile)["errors"])
        for bad in ({}, {"skins": [None]}, {"nodes": [None]}, {"skins": [{"joints": [-1]}]}):
            self.assertTrue(audit_rig(bad, {})["errors"])


if __name__ == "__main__":
    unittest.main()
