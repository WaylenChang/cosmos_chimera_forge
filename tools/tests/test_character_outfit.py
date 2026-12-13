import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "acg-character"
sys.path.insert(0, str(TOOLS))
try:
    from character_outfit import MARKER, apply_outfit, generate
finally:
    sys.path.pop(0)


def fixture():
    def part(name, slot, index, **extras):
        return {"name": name, "skin": 0, "mesh": index, "extras": {
            "wardrobeSlot": slot, "wardrobeMeshes": [index, index + 1], **extras}}
    return {
        "asset": {"version": "2.0"},
        "extras": {"character": "fixture"},
        "nodes": [
            part("Bag", "bag", 0),
            part("Strap", "strap", 2, wardrobeOwnerSlot="bag"),
            part("Hat", "hat", 4),
            {"name": "Head", "children": [2]},
        ],
        "skins": [{"joints": [3]}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "WEIGHTS_0": 1, "JOINTS_0": 2}}]}
                   for _ in range(6)],
        "animations": [{"channels": [{"target": {"node": 3, "path": "rotation"}}]}],
    }


def choose(doc, **changes):
    return apply_outfit(doc, {"outfit_defaults": changes})


def glb(doc):
    data = json.dumps(doc).encode()
    data += b" " * (-len(data) % 4)
    tail = struct.pack("<I4s", 8, b"BIN\0") + b"12345678" + struct.pack("<I4s", 4, b"TEST") + b"abcd"
    return struct.pack("<4sIII4s", b"glTF", 2, 20 + len(data) + len(tail), len(data), b"JSON") + data + tail


class OutfitTest(unittest.TestCase):
    def test_alternate_preserves_both_styles_and_cascades(self):
        doc = fixture()
        made, info = choose(doc, bag="alternate", hat="off")
        self.assertEqual(doc, fixture())
        self.assertEqual(info["defaults"], {"bag": "alternate", "strap": "alternate", "hat": "off"})
        self.assertEqual(info["viewer_to_source"]["bag"]["alternate"], "original")
        self.assertEqual(info["reset_to_source"], {"bag": "alternate", "strap": "alternate", "hat": "original"})
        for part, index in zip(made["nodes"][:2], (0, 2)):
            self.assertEqual(part["mesh"], index + 1)
            self.assertEqual(part["extras"]["wardrobeMeshes"], [index + 1, index])
        hat = made["nodes"][2]
        self.assertNotIn("mesh", hat)
        self.assertNotIn("skin", hat)
        self.assertEqual(hat["extras"]["wardrobeSkin"], 0)
        self.assertEqual(hat["extras"]["wardrobeDefault"], "off")
        self.assertEqual(hat["extras"]["wardrobeMeshes"], [4, 5])
        self.assertEqual(made["extras"]["character"], "fixture")

    def test_repeat_and_reset_do_not_swap_source_identity(self):
        doc = fixture()
        for with_extras in (True, False):
            if not with_extras:
                doc.pop("extras")
            made, report = choose(doc, bag="alternate", hat="off")
            self.assertEqual(choose(made, bag="alternate")[0], made)
            self.assertEqual(choose(made)[0], made)
            other, info = choose(made, bag="off", hat="alternate")
            self.assertEqual(info["defaults"]["strap"], "off")
            self.assertEqual(other["nodes"][2]["skin"], 0)
            self.assertEqual(other["nodes"][0]["extras"]["wardrobeMeshes"], [0, 1])
            self.assertEqual(choose(other, **report["source_defaults"])[0], doc)

    def test_reverting_keeps_new_unrelated_metadata(self):
        src = fixture()
        src.pop("extras")
        made, _ = choose(src, hat="alternate")
        made["extras"]["tag"] = "retained"
        reset, _ = choose(made, hat="original")
        self.assertEqual(reset["extras"], {"tag": "retained"})

    def test_existing_hidden_item_can_be_restored(self):
        doc = fixture()
        hat = doc["nodes"][2]
        del hat["mesh"], hat["skin"]
        hat["extras"].update(wardrobeSkin=0, wardrobeDefault="off")
        made, info = choose(doc, hat="alternate")
        self.assertEqual(made["nodes"][2]["mesh"], 5)
        self.assertEqual(made["nodes"][2]["skin"], 0)
        self.assertEqual(info["reset_to_source"]["hat"], "off")
        self.assertEqual(choose(made, hat="off")[0], doc)

    def test_explicit_child_allowed_except_for_hidden_parent(self):
        _, report = choose(fixture(), strap="original", bag="alternate")
        self.assertEqual(report["defaults"]["strap"], "original")
        with self.assertRaisesRegex(ValueError, "without bag"):
            choose(fixture(), strap="original", bag="off")

    def test_masks_refuse_unsafe_removal_but_allow_restyle(self):
        doc = fixture()
        doc["nodes"].append({"name": "Skin", "mesh": 0, "skin": 0,
                             "extras": {"coveredBySlot": "bag", "uncoveredMesh": 1}})
        with self.assertRaisesRegex(ValueError, "covered/uncovered"):
            choose(doc, bag="off")
        self.assertEqual(choose(doc, bag="alternate")[0]["nodes"][-1], doc["nodes"][-1])

    def test_morph_animation_is_never_orphaned(self):
        doc = fixture()
        doc["animations"][0]["channels"][0]["target"] = {"node": 1, "path": "weights"}
        with self.assertRaisesRegex(ValueError, "morph weights"):
            choose(doc, bag="off")
        self.assertEqual(choose(doc, bag="alternate")[0]["animations"], doc["animations"])
        doc["nodes"][2]["weights"] = [0.5]
        with self.assertRaisesRegex(ValueError, "morph weights"):
            choose(doc, hat="off")

    def test_unequal_primitives_cannot_be_swapped_safely(self):
        doc = fixture()
        doc["meshes"][0]["primitives"] *= 2
        with self.assertRaisesRegex(ValueError, "unequal primitive"):
            choose(doc, bag="alternate")
        self.assertTrue(choose(doc, hat="off")[1]["warnings"])

    def test_invalid_input_and_stale_mapping_fail_closed(self):
        for profile in ({}, {"outfit_defaults": []}, {"outfit_defaults": {"missing": "off"}},
                        {"outfit_defaults": {"hat": False}}):
            with self.assertRaises(ValueError):
                apply_outfit(fixture(), profile)
        made, _ = choose(fixture(), bag="alternate")
        made["extras"][MARKER]["defaults"]["bag"] = "original"
        with self.assertRaisesRegex(ValueError, "stale"):
            choose(made)

    def test_generate_new_only_and_preserve_tail(self):
        with TemporaryDirectory() as root:
            source, profile, out = [Path(root) / name for name in ("a.glb", "p.json", "b.glb")]
            original = glb(fixture())
            source.write_bytes(original)
            profile.write_text('{"outfit_defaults":{"hat":"off"}}')
            generate(source, profile, out)
            data = out.read_bytes()
            size, length = struct.unpack_from("<II", data, 8)
            self.assertEqual(size, len(data))
            self.assertEqual(length % 4, 0)
            self.assertEqual(data[20 + length:], original[20 + struct.unpack_from("<I", original, 12)[0]:])
            result = json.loads(data[20:20 + length])
            for key in ("skins", "animations", "meshes"):
                self.assertEqual(result[key], fixture()[key])
            for path in (source, out):
                with self.assertRaises(FileExistsError):
                    generate(source, profile, path)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(out.read_bytes(), data)

    def test_invalid_glb_does_not_create_output(self):
        with TemporaryDirectory() as root:
            source, profile, out = [Path(root) / name for name in ("a.glb", "p.json", "b.glb")]
            profile.write_text('{"outfit_defaults":{}}')
            raw = glb(fixture())
            for data in (b"", raw[:-1], raw[:-12] + struct.pack("<I", 80) + raw[-8:]):
                source.write_bytes(data)
                with self.assertRaises(ValueError):
                    generate(source, profile, out)
                self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
