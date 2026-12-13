"""Structural fixtures only. No private models or binary GLB chunks required."""
import importlib.util
import json
import unittest
from copy import deepcopy
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "acg-character" / "character_wardrobe.py"
spec = importlib.util.spec_from_file_location("character_wardrobe", TOOL)
wardrobe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wardrobe)
audit = wardrobe.audit_wardrobe


def mesh():
    return {"primitives": [{"attributes": {"POSITION": 0, "JOINTS_0": 1, "WEIGHTS_0": 2}}]}


def garment(name, slot, index, **kwargs):
    return {"name": name, "mesh": index, "skin": 0,
            "extras": {"wardrobeSlot": slot, "wardrobeMeshes": [index, index + 1], **kwargs}}


def fixture():
    return {
        "nodes": [
            garment("Top", "shirt", 0),
            garment("Badge", "badge", 2, wardrobeOwnerSlot="shirt"),
            {"name": "Body", "mesh": 4, "skin": 0,
             "extras": {"coveredBySlot": "shirt", "uncoveredMesh": 5}},
            {"name": "Socket_Chest"},
            {"name": "Hair", "mesh": 6, "skin": 0,
             "extras": {"reviewLayer": "hair", "wardrobeMeshes": [6, 6]}},
        ],
        "skins": [{"joints": [3]}],
        "meshes": [mesh() for _ in range(7)],
    }


PROFILE = {"slots": {"shirt": {"physics": "skinned"},
                     "badge": {"owner": "shirt", "socket": "Socket_Chest", "physics": "rigid"}},
           "masks": {"Body": "shirt"}}


class WardrobeTests(unittest.TestCase):
    def setUp(self):
        self.doc = fixture()
        self.top = self.doc["nodes"][0]
        self.extra = self.top["extras"]
        self.meshes = self.doc["meshes"]

    def assertIssue(self, text, profile=None):
        result = audit(self.doc, profile or {})
        json.dumps(result)
        self.assertIn(text, "\n".join(result["errors"]))

    def test_contract_and_fixed_hair(self):
        before = deepcopy(self.doc)
        result = audit(self.doc, PROFILE)
        self.assertEqual(set(result), {"errors", "warnings", "facts"})
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["warnings"], [])
        facts = result["facts"]
        self.assertEqual(facts["slots"], {"shirt": ["Top"], "badge": ["Badge"]})
        self.assertEqual(facts["owners"], {"badge": "shirt"})
        self.assertEqual(facts["masks"], {"Body": "shirt"})
        self.assertEqual(facts["sockets"], ["Socket_Chest"])
        self.assertEqual(facts["physics"], {"shirt": "skinned", "badge": "rigid"})
        self.assertIn("physics", facts["unverified"])
        self.assertEqual(facts["hair"], ["Hair"])
        self.assertEqual(json.loads(json.dumps(result)), result)
        self.assertEqual(before, self.doc)
        self.assertIssue("hair_slot", {"hair_slot": "hair"})

    def test_shared_index_diagnostic_is_local_and_informational(self):
        signature = audit(self.doc, {})["facts"]["lod_signature"]
        for i in (0, 1, 4, 5):
            primitive = self.meshes[i]["primitives"][0]
            primitive["indices"] = 0
            primitive["attributes"]["POSITION"] = i + 1
        result = audit(self.doc, {})
        self.assertEqual(result["errors"] + result["warnings"], [])
        self.assertEqual(result["facts"]["lod_signature"], signature)
        self.assertEqual(result["facts"]["shared_indices"], [
            dict(node="Top", meshes=[0, 1], primitives=[0, 0], indices=0, positions=[1, 2])
        ])
        self.meshes[0]["primitives"].insert(0, mesh()["primitives"][0])
        self.assertEqual(audit(self.doc, {})["facts"]["shared_indices"][0]["primitives"], [1, 0])

    def test_shared_indices_skip_missing_invalid_and_unchanged_references(self):
        for left, right, pos in [(None, None, 5), (False, 0, 5), (-1, -1, 5), (3, 4, 5), (3, 3, 0)]:
            with self.subTest(left=left, right=right, pos=pos):
                self.meshes[0]["primitives"][0]["indices"] = left
                other = self.meshes[1]["primitives"][0]
                other["indices"] = right
                other["attributes"]["POSITION"] = pos
                self.assertEqual(audit(self.doc, {})["facts"]["shared_indices"], [])

    def test_optional_masks_and_custom_hair(self):
        self.doc["nodes"][2].pop("extras")
        self.doc["nodes"][4] = garment("Hair", "wig", 5, reviewLayer="hair")
        result = audit(self.doc, {"hair_slot": "wig", "slots": {"wig": {"physics": "hair"}}})
        self.assertFalse(result["errors"])
        self.assertEqual(result["facts"]["masks"], {})
        self.assertIssue("expected coveredBySlot", PROFILE)

    def test_missing_slots_are_only_required_by_profile(self):
        self.doc = {}
        result = audit(self.doc, {})
        self.assertFalse(result["errors"])
        self.assertTrue(result["warnings"])
        self.assertIssue("missing required wardrobe slot", PROFILE)

    def test_indices_reject_bool_negative_same_and_incomplete(self):
        for pair in ([0], [0, False], [-1, 1], [0, 7], [0, 1, 2], None, [0, 0], [1, 2]):
            with self.subTest(pair=pair):
                self.extra["wardrobeMeshes"] = pair
                self.assertTrue(audit(self.doc, {})["errors"])

    def test_dormant_slot_recovers_original_and_skin(self):
        del self.top["mesh"], self.top["skin"]
        self.extra.update(wardrobeDefault="off", wardrobeSkin=0)
        self.assertEqual(audit(self.doc, PROFILE)["errors"], [])
        self.extra["wardrobeSkin"] = False
        self.assertIssue("invalid skin index")
        self.extra.pop("wardrobeSkin")
        self.assertIssue("requires a skin", PROFILE)

    def test_depends_on_host(self):
        self.extra["wardrobeOwnerSlot"] = "absent"
        self.assertIssue("unknown wardrobeOwnerSlot")
        self.extra["wardrobeOwnerSlot"] = "badge"
        self.assertIssue("cycle")
        self.extra["wardrobeOwnerSlot"] = "shirt"
        self.assertIssue("cycle")

    def test_per_slot_choices_must_be_consistent(self):
        self.doc["nodes"].append(garment("Patch", "badge", 2, wardrobeDefault="off"))
        self.assertIssue("inconsistent wardrobeOwnerSlot")
        self.assertIssue("inconsistent wardrobeDefault")

    def test_masks_require_valid_pairs_and_slot(self):
        mask = self.doc["nodes"][2]["extras"]
        mask["coveredBySlot"] = "off"
        self.assertIssue("unknown coveredBySlot")
        mask["uncoveredMesh"] = -1
        self.assertIssue("uncoveredMesh")
        self.extra.update(mask)
        self.assertIssue("mask overrides wardrobe")

    def test_variant_has_fewer_primitives_but_skin_mask_cannot(self):
        self.meshes[0]["primitives"] *= 2
        report = audit(self.doc, {})
        self.assertFalse(report["errors"])
        self.assertIn("alternate hides", report["warnings"][0])
        self.meshes[4]["primitives"] *= 2
        self.assertIssue("Body: incompatible primitive")
        self.meshes[1]["primitives"] *= 3
        self.assertIssue("Top: incompatible primitive")

    def test_variants_preserve_skin_and_target_order(self):
        for i in [0, 1]:
            self.meshes[i]["primitives"][0]["targets"] = [{"POSITION": 3}, {"POSITION": 4}]
            self.meshes[i]["extras"] = {"targetNames": ["a", "b"]}
        self.assertFalse(audit(self.doc, {})["errors"])
        self.meshes[1]["extras"]["targetNames"].reverse()
        self.assertIssue("targetNames differ")
        self.meshes[1]["primitives"][0]["targets"].pop()
        self.assertIssue("inconsistent morph")
        del self.meshes[1]["primitives"][0]["attributes"]["WEIGHTS_0"]
        self.assertIssue("WEIGHTS_0")

    def test_lod_ignores_mesh_address_but_preserves_defaults(self):
        signature = audit(self.doc, {})["facts"]["lod_signature"]
        self.meshes.extend([mesh(), mesh()])
        self.extra["wardrobeMeshes"] = [7, 8]
        self.top["mesh"] = 7
        self.assertEqual(signature, audit(self.doc, {})["facts"]["lod_signature"])
        self.extra["wardrobeDefault"] = "off"
        self.assertNotEqual(signature, audit(self.doc, {})["facts"]["lod_signature"])

    def test_socket_physics_and_owner_requirements(self):
        self.assertIssue("unknown physics", {"slots": {"shirt": {"physics": "magic"}}})
        self.assertIssue("expected owner", {"slots": {"badge": {"owner": "boots"}}})
        self.doc["nodes"][3]["name"] = "Missing"
        self.assertIssue("missing or ambiguous socket", PROFILE)
        self.doc["nodes"].extend([{"name": "Socket_Chest"}] * 2)
        self.assertIssue("missing or ambiguous socket", PROFILE)

    def test_unknown_profile_fields_cannot_silently_skip_requirements(self):
        self.assertIssue("unknown wardrobe profile key", {"slot": {"missing": {}}})
        self.assertIssue("unknown slot profile key", {"slots": {"shirt": {"soket": "bad"}}})

    def test_unskinned_rigid_accessory_and_skin_joint_bounds(self):
        self.doc["nodes"][1].pop("skin")
        for i in (2, 3):
            self.meshes[i]["primitives"][0]["attributes"] = {"POSITION": 0}
        self.assertFalse(audit(self.doc, PROFILE)["errors"])
        self.doc["skins"][0]["joints"] = [False]
        self.assertIssue("invalid skin joints")

    def test_malformed_profile_and_glb_are_reported(self):
        for doc, profile in [({}, None), (None, {}), ({"nodes": [None]}, {}),
                             ({}, {"slots": []}), ({}, {"slots": {"shirt": None}}),
                             ({"nodes": None, "meshes": 1}, {})]:
            with self.subTest(doc=doc, profile=profile):
                report = audit(doc, profile)
                json.dumps(report)
                self.assertTrue(report["errors"])


if __name__ == "__main__":
    unittest.main()
