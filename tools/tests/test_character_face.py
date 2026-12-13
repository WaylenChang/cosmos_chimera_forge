import importlib.util
import json
import unittest
from copy import deepcopy
from pathlib import Path


source = Path(__file__).resolve().parents[1] / "acg-character/character_face.py"
spec = importlib.util.spec_from_file_location("character_face", source)
face = importlib.util.module_from_spec(spec)
spec.loader.exec_module(face)

EMOTIONS = ["Smile", "Surprise", "Angry", "Sad"]
ORAL = ["Viseme_A", "Viseme_I", "Viseme_U", "Viseme_E", "Viseme_O", "Viseme_MBP"] + EMOTIONS
STANDARD = {
    "Head": ORAL + ["Blink", "Wink_L", "Wink_R"],
    "Eye globe L": EMOTIONS + ["Blink", "Wink_L"],
    "Eye globe R": EMOTIONS + ["Blink", "Wink_R"],
    "Brow L": EMOTIONS + ["Wink_L"],
    "Brow R": EMOTIONS + ["Wink_R"],
    "Upper teeth": ORAL, "Tongue": ORAL,
}
SIMPLE = {
    "Face • malar planes and jaw": ["Speech · open A"],
    "Eyelid L": ["Blink"], "Eyelid R": ["Blink"],
    "Articulated oral lining": ["Speech · open A"],
}
HAIR = {"hair": [{"node": "Hair", "roots": ["Head"]}]}


def fixture(parts=STANDARD):
    # The real GLBs contain both a Head bone and a Head mesh node.
    doc = {
        "nodes": [{"name": "Head"}], "meshes": [], "skins": [{"joints": [0]}],
        "accessors": [
            {"type": "VEC3", "count": 3, "componentType": 5126},
            {"type": "VEC4", "count": 3, "componentType": 5123},
            {"type": "VEC4", "count": 3, "componentType": 5126},
            {"type": "VEC3", "count": 3, "componentType": 5126},
        ],
    }
    for name, controls in parts.items():
        doc["nodes"].append({"name": name, "mesh": len(doc["meshes"])})
        doc["meshes"].append({
            "extras": {"targetNames": list(controls)},
            "primitives": [{"attributes": {"POSITION": 0},
                            "targets": [{"POSITION": 3} for _ in controls]}],
        })
    doc["nodes"].append({"name": "Hair", "mesh": len(doc["meshes"]), "skin": 0})
    doc["meshes"].append({"primitives": [
        {"attributes": {"POSITION": 0, "JOINTS_0": 1, "WEIGHTS_0": 2}},
    ]})
    return doc


class FaceAuditTest(unittest.TestCase):
    def test_standard_structure_and_scope(self):
        doc = fixture()
        before = deepcopy(doc)
        result = face.audit_face(doc, HAIR)
        self.assertEqual([], result["errors"])
        self.assertTrue(result["warnings"])
        facts = result["facts"]
        self.assertEqual("json_structure_only", facts["scope"])
        self.assertEqual(55, sum(len(p["indices"]) for p in facts["parts"].values()))
        self.assertEqual(13, len(facts["parts"]["head"]["indices"]))
        self.assertFalse(facts["parts"]["head"]["weight_channel_declared"])
        self.assertEqual({"Hair": {"binding": "skin", "roots": ["Head"]}}, facts["hair"])
        self.assertEqual(result, json.loads(json.dumps(result, allow_nan=False)))
        self.assertEqual(before, doc)

    def test_simplified_aliases_and_declared_channels(self):
        doc = fixture(SIMPLE)
        doc["animations"] = [{"channels": [{"target": {"node": 4, "path": "weights"}}]}]
        profile = {
            "mode": "simplified",
            "nodes": dict(zip(["head", "eye_l", "eye_r", "mouth"], SIMPLE)),
            "aliases": {"Viseme_A": "Speech · open A"},
        }
        result = face.audit_face(doc, profile)
        self.assertEqual([], result["errors"])
        self.assertTrue(any("Simplified" in text for text in result["warnings"]))
        self.assertEqual({"Viseme_A": 0}, result["facts"]["parts"]["mouth"]["indices"])
        self.assertTrue(result["facts"]["parts"]["mouth"]["weight_channel_declared"])
        self.assertFalse(result["facts"]["parts"]["head"]["weight_channel_declared"])
        self.assertTrue(face.audit_face(doc, {})["errors"])

    def test_lod_signature_uses_semantics_not_order_or_alias(self):
        doc = fixture()
        baseline = face.audit_face(doc, HAIR)["facts"]
        doc["nodes"][1]["name"] = "Face"
        names = doc["meshes"][0]["extras"]["targetNames"]
        for mesh in doc["meshes"][:3]:
            controls = mesh["extras"]["targetNames"]
            controls[controls.index("Blink")] = "EyesClosed"
        names.reverse()
        profile = {**HAIR, "nodes": {"head": "Face"}, "aliases": {"Blink": "EyesClosed"}}
        result = face.audit_face(doc, profile)
        self.assertEqual([], result["errors"])
        self.assertEqual(baseline["signature"], result["facts"]["signature"])
        self.assertNotEqual(baseline["parts"]["head"]["indices"], result["facts"]["parts"]["head"]["indices"])
        doc["meshes"][1]["extras"]["targetNames"][-1] = "Wink_R"
        wrong_side = face.audit_face(doc, profile)
        self.assertTrue(any("Wink_L" in e for e in wrong_side["errors"]))
        self.assertNotEqual(baseline["signature"], wrong_side["facts"]["signature"])

    def test_bad_targets_and_defaults(self):
        for change in (
            lambda m: m.pop("extras"),
            lambda m: m["extras"]["targetNames"].__setitem__(1, "Viseme_A"),
            lambda m: m["primitives"][0]["targets"].pop(),
            lambda m: m["primitives"][0]["targets"][1].pop("POSITION"),
            lambda m: m.update(weights=[1]),
            lambda m: m["primitives"].append({"attributes": {"POSITION": 0}, "targets": []}),
        ):
            with self.subTest(change=change):
                doc = fixture()
                change(doc["meshes"][0])
                self.assertTrue(face.audit_face(doc, HAIR)["errors"])

    def test_bad_accessor_reference(self):
        for index in (-1, 1, True, 8, None, []):
            with self.subTest(index=index):
                doc = fixture()
                doc["meshes"][0]["primitives"][0]["targets"][0]["POSITION"] = index
                self.assertTrue(face.audit_face(doc, {})["errors"])
        doc = fixture()
        doc["accessors"][3]["count"] = 4
        self.assertTrue(face.audit_face(doc, {})["errors"])

    def test_invalid_alias_or_ambiguous_node(self):
        for profile in (
            {"mode": "none"}, {"aliases": {"Blink": "Smile"}},
            {"aliases": {"unknown": "A"}}, {"nodes": {"eye_l": "Eye globe R"}},
            {"hair": [{}]}, {"hair": [{"node": "Hair", "roots": []}]},
        ):
            with self.subTest(profile=profile):
                self.assertTrue(face.audit_face(fixture(), profile)["errors"])
        doc = fixture()
        doc["nodes"].append({"name": "Head", "mesh": 0})
        self.assertTrue(face.audit_face(doc, {})["errors"])

    def test_skin_and_rigid_hair_dependencies(self):
        doc = fixture()
        doc["skins"][0]["joints"] = []
        self.assertTrue(face.audit_face(doc, HAIR)["errors"])
        doc = fixture()
        doc["meshes"][-1]["primitives"][0]["attributes"].pop("WEIGHTS_0")
        self.assertTrue(face.audit_face(doc, HAIR)["errors"])
        doc = fixture()
        doc["nodes"][-1].pop("skin")
        self.assertTrue(face.audit_face(doc, HAIR)["errors"])
        hair = len(doc["nodes"]) - 1
        doc["nodes"][0]["children"] = [hair]
        result = face.audit_face(doc, HAIR)
        self.assertEqual([], result["errors"])
        self.assertEqual("parent", result["facts"]["hair"]["Hair"]["binding"])
        doc["nodes"][hair]["children"] = [0]
        self.assertTrue(face.audit_face(doc, HAIR)["errors"])


if __name__ == "__main__":
    unittest.main()
