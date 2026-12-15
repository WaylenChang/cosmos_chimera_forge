import copy
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "acg-character"
sys.path.insert(0, str(ROOT))
import character_profile as cp


class CharacterProfileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.example = ROOT / "specs/profiles/yeh.json"
        self.profile = cp.parse(self.example.read_bytes())

    def test_presets_preserve_original_parameters(self):
        for file in (ROOT / "specs/profiles").glob("*.json"):
            p = cp.parse(file.read_bytes())
            base = cp.parse((cp.SPECS / (p["preset"] + ".json")).read_bytes())
            spec, plan = cp.resolve(p)
            self.assertEqual(spec, dict(base, id=p["id"]))
            self.assertEqual(plan["build_sha256"], hashlib.sha256(cp.encode(spec)).hexdigest())
            self.assertFalse(plan["art_approved"])

    def test_clone_edit_and_prepare(self):
        dest = self.folder / "traveler.json"
        cp.main(["init", "chr_yeh_chengxi", "chr_test_a", str(dest), "--like", str(self.example)])
        p = cp.parse(dest.read_bytes())
        p["build"] = {"height_cm": 166, "face": {"eye_w": 1.05}, "outfit": []}
        dest.write_bytes(cp.encode(p))
        out = self.folder / "plan"
        cp.main(["prepare", str(dest), "--out", str(out)])
        spec = cp.parse((out / "build.json").read_bytes())
        self.assertEqual(spec["height_cm"], 166)
        self.assertEqual(spec["face"]["eye_w"], 1.05)
        self.assertIn("eye_h", spec["face"])
        self.assertEqual(spec["id"], "chr_test_a")
        self.assertEqual(spec["outfit"], [])
        self.assertEqual(p["wardrobe"], self.profile["wardrobe"])
        with self.assertRaises(FileExistsError):
            cp.main(["prepare", str(dest), "--out", str(out)])

    def test_reject_unknown_or_out_of_bounds(self):
        for bad in ({"id": "chr_a/../b"}, {"preset": "../chr_yeh_chengxi"}, {"version": True},
                    {"build": {"height_cm": -1}}, {"build": {"id": "chr_test"}},
                    {"build": {"face": {"typo": 1}}}, {"build": {"height_cm": True}},
                    {"build": {"outfit": {}}}, {"variant": {"jaw_width": .06}},
                    {"outfit_defaults": {"shirt": "hidden"}}, {"rig": {"required_clip": []}},
                    {"face": {"mod": "simple"}}, {"wardobe": {}}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                cp.resolve({**self.profile, **bad})

    def test_duplicate_and_nan(self):
        for raw in (b'{"a":1,"a":2}', b'{"x":NaN}', b'{"x":1e999}'):
            with self.assertRaises(ValueError):
                cp.parse(raw)

    def test_glb_header_digest_and_truncation(self):
        path = self.folder / "example.glb"
        data = b'{"asset":{"version":"2.0"}} '
        blob = struct.pack("<4sIII4s", b"glTF", 2, len(data)+20, len(data), b"JSON") + data
        path.write_bytes(blob)
        doc, sha = cp.read_glb(path)
        self.assertEqual(doc["asset"]["version"], "2.0")
        self.assertEqual(sha, cp.digest(blob))
        for invalid in (blob[:10], blob[:-1], b"xxxx" + blob[4:]):
            path.write_bytes(invalid)
            with self.assertRaises(ValueError):
                cp.read_glb(path)

    def test_lod_contract_ignores_mesh_indices(self):
        full = {k: {"facts": dict.fromkeys(names, ["example"])} for k, names in cp.SIGNATURES.items()}
        lod = copy.deepcopy(full)
        lod["face"]["facts"]["index"] = 42
        self.assertEqual(cp.compare(full, lod), [])
        del lod["rig"]["facts"]["clips"]
        lod["wardrobe"]["facts"]["lod_signature"] = {}
        self.assertEqual(len(cp.compare(full, lod)), 2)

    def test_missing_structure_never_approves_art(self):
        _, plan = cp.resolve(self.profile)
        data = b'{"asset":{"version":"2.0"}} '
        for suf in (".glb", "_LOD1.glb"):
            (self.folder / (plan["id"] + suf)).write_bytes(
                struct.pack("<4sIII4s", b"glTF", 2, len(data)+20, len(data), b"JSON") + data)
        report = cp.check(plan, self.folder)
        self.assertFalse(report["structure_ok"])
        self.assertFalse(report["art_approved"])
        self.assertTrue(report["errors"])
        self.assertTrue(report["pending"])
        full = self.folder / (plan["id"] + ".glb")
        (self.folder / (plan["id"] + "_LOD1.glb")).unlink()
        single = cp.check(plan, None, single_glb=full)
        self.assertEqual(set(single["assets"]), {"single"})
        self.assertEqual(single["assets"]["single"], report["assets"]["full"])
        self.assertFalse(single["structure_ok"])

    def test_empty_or_incompatible_trial_does_not_write(self):
        for config in ({}, {"variant": {"jaw_width": .03}},
                       {"build": {"height_cm": 158}, "outfit_defaults": {"boots": "alternate"}}):
            _, plan = cp.resolve({**self.profile, **config})
            target = self.folder / "output"
            with self.assertRaises(ValueError):
                cp.trial(plan, self.folder, target, None)
            self.assertFalse(target.exists())

    def test_angular_screen_sign_and_time(self):
        from character_motion_screen import detours
        identity = [0, 0, 0, 1]
        flip = [1, 0, 0, 0]
        times = [0, .033, .067]
        keys = [identity, flip, identity]
        self.assertEqual(list(detours(times, keys))[0]["in_deg"], 180.)
        self.assertEqual(list(detours([0, .15, .3], keys)), [])
        self.assertEqual(list(detours(times, [identity, [0, 0, 0, -1], identity])), [])
        with self.assertRaises(ValueError):
            list(detours([0, 0, .067], keys))
        with self.assertRaises(ValueError):
            list(detours(times, [identity, [0, 0, 0, 0], identity]))

    def test_baked_turn_survives_subdivision(self):
        import math
        from character_motion_screen import detours
        times = [i / 120 for i in range(7)]
        angles = [math.radians(29 * i) for i in range(7)]
        keys = [(0, 0, math.sin(a), math.cos(a)) for a in angles]
        self.assertEqual(list(detours(times, keys)), [
            dict(time_s=.025, in_deg=174., out_deg=174., direct_deg=12.)])
        self.assertEqual(list(detours([t * 5 for t in times], keys)), [])
        self.assertEqual(list(detours(times[:4], keys[:4])), [])
        self.assertEqual(len(list(detours(times, [keys[0]] * 3 + [keys[3]] + [keys[0]] * 3))), 1)

    def test_cubic_values_and_bounds(self):
        from character_motion_screen import screen
        doc = {"skins": [{"joints": [0]}], "nodes": [{"name": "Hips"}],
               "animations": [{"name": "test", "channels": [{"target": {"node": 0, "path": "rotation"},
                                                               "sampler": 0}],
                               "samplers": [{"input": 0, "output": 1, "interpolation": "CUBICSPLINE"}]}],
               "accessors": [{"bufferView": 0, "count": 3, "componentType": 5126, "type": "SCALAR"},
                             {"bufferView": 1, "count": 9, "componentType": 5126, "type": "VEC4"}],
               "bufferViews": [{"buffer": 0, "byteLength": 12},
                               {"buffer": 0, "byteOffset": 12, "byteLength": 144}]}
        raw = struct.pack("<3f", 0, .03, .06)
        for q in ((0, 0, 0, 1), (1, 0, 0, 0), (0, 0, 0, 1)):
            raw += bytes(16) + struct.pack("<4f", *q) + bytes(16)
        p = self.folder / "test.glb"
        p.write_bytes(bytes(20) + struct.pack("<I4s", len(raw), b"BIN\x00") + raw)
        self.assertEqual(screen(p, doc, {"Hips"})["review"][0]["time_s"], .03)
        doc["bufferViews"][1]["byteLength"] -= 1
        with self.assertRaises(ValueError):
            screen(p, doc, {"Hips"})
