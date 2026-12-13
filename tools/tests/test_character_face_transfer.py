import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "acg-character"
sys.path.insert(0, str(TOOLS))
try:
    import numpy as np
    import character_face_transfer as transfer
except ModuleNotFoundError as exc:
    if exc.name != "numpy":
        raise
    np = None
finally:
    sys.path.pop(0)


@unittest.skipIf(np is None, "NumPy is required for mesh transfer")
class FaceTransferTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.source = root / "source.glb"
        self.profile = root / "profile.json"
        self.mapping = root / "map.npz"
        self.out = root / "trial.glb"
        self.meta = dict(id="chr_trial", source_sha256="0" * 64,
                         node="Head", version=1, jaw_width=.03)
        self.config = dict(id="chr_trial", face={}, variant={"jaw_width": .03},
                           outfit_defaults={"hat": "alternate"})
        self.profile.write_text(json.dumps(self.config))
        self.base = np.array([[0, 0, 0], [.1, 0, 0], [.1, .1, 0], [0, .1, 0]], dtype="<f4")
        self.delta = np.zeros_like(self.base)
        self.delta[2, 0] = .001
        self.sizes = np.array([4], dtype="<i4")
        self.corners = np.arange(4, dtype="<i4")
        np.savez(self.mapping, metadata=json.dumps(self.meta), base=self.base, delta=self.delta,
                 sizes=self.sizes, corners=self.corners)
        self.binary = bytearray()
        self.doc = {
            "asset": {"version": "2.0"}, "bufferViews": [], "accessors": [],
            "nodes": [{"name": "Head"}, {"name": "Head", "skin": 0, "mesh": 0},
                      {"name": "Hat", "skin": 0, "mesh": 1,
                       "extras": {"wardrobeSlot": "hat", "wardrobeMeshes": [1, 2]}}],
            "skins": [{"joints": [0]}],
            "animations": [{"channels": [{"target": {"node": 1, "path": "weights"}}]}],
        }

        def add(a, kind, code):
            i = len(self.doc["accessors"])
            self.doc["accessors"].append(dict(bufferView=i, type=kind, count=len(a), componentType=code))
            self.doc["bufferViews"].append(dict(buffer=0, byteOffset=len(self.binary), byteLength=a.nbytes))
            self.binary.extend(a.tobytes())
            return i

        # The exported seam duplicates the third vertex. Both copies must move identically.
        exported = self.base[[0, 1, 2, 3, 2]]
        attrs = {
            "POSITION": add(exported, "VEC3", 5126),
            "NORMAL": add(np.tile(np.array([0, 0, 1], "<f4"), (5, 1)), "VEC3", 5126),
            "WEIGHTS_0": add(np.tile(np.array([1, 0, 0, 0], "<f4"), (5, 1)), "VEC4", 5126),
            "JOINTS_0": add(np.zeros((5, 4), "u1"), "VEC4", 5121),
        }
        primitive = dict(attributes=attrs, indices=add(np.array([0, 1, 2, 0, 4, 3], "<u2"), "SCALAR", 5123),
                         targets=[{"POSITION": add(np.zeros_like(exported), "VEC3", 5126)}])
        self.doc["meshes"] = [{"primitives": [primitive], "extras": {"targetNames": ["Blink"]},
                               "weights": [0]} for _ in range(3)]
        self.doc["buffers"] = [{"byteLength": len(self.binary)}]
        self.save()

    def save(self):
        payload = json.dumps(self.doc).encode()
        payload += b" " * (-len(payload) % 4)
        header = struct.pack("<4sIIII", b"glTF", 2, 28 + len(payload) + len(self.binary),
                             len(payload), 0x4e4f534a)
        self.source.write_bytes(header + payload + struct.pack("<I4s", len(self.binary), b"BIN\0") + self.binary)

    def generate(self):
        return transfer.generate(self.source, self.profile, self.mapping, self.out)

    def test_seam_outfit_and_binary_preservation(self):
        source = self.source.read_bytes()
        result = self.generate()
        self.assertEqual("alternate", result["defaults"]["hat"])
        self.assertEqual(2, result["face_transfer"]["changed_vertices"])
        self.assertEqual(source, self.source.read_bytes())
        with self.out.open("rb") as stream:
            doc, _ = transfer._read(stream)
            offset = stream.tell() + 8
            stream.seek(offset)
            self.assertEqual(self.binary, stream.read(len(self.binary)))
            for key in ("skins", "animations"):
                self.assertEqual(self.doc[key], doc[key])
            self.assertEqual(self.doc["meshes"][1:], doc["meshes"][1:])
            self.assertEqual(2, doc["nodes"][2]["mesh"])
            prim = doc["meshes"][0]["primitives"][0]
            old = self.doc["meshes"][0]["primitives"][0]
            self.assertEqual(old["targets"], prim["targets"])
            for key in ("JOINTS_0", "WEIGHTS_0"):
                self.assertEqual(old["attributes"][key], prim["attributes"][key])
            actual = transfer.accessor(doc, stream, offset, prim["attributes"]["POSITION"], "VEC3")
            np.testing.assert_array_equal(actual, (self.base + self.delta)[[0, 1, 2, 3, 2]])
        with self.assertRaises(FileExistsError):
            self.generate()
        with self.assertRaises(ValueError):
            transfer.generate(self.out, self.profile, self.mapping, self.out.with_name("again.glb"))

    def test_polygon_diagonal_can_change_but_winding_and_coverage_cannot(self):
        valid = np.array([[1, 2, 3], [3, 0, 1]])
        transfer.check_topology(self.corners, self.sizes, valid)
        for triangles in (valid[:, ::-1], valid[:1], valid[[0, 0]], np.array([[0, 0, 1], [1, 2, 3]])):
            with self.assertRaises(ValueError):
                transfer.check_topology(self.corners, self.sizes, triangles)

    def test_wrong_identity_or_width_rejected_before_output(self):
        for change in ({"id": "other"}, {"variant": {"jaw_width": .01}},
                       {"face": {"nodes": {"head": "Other"}}}):
            self.profile.write_text(json.dumps({**self.config, **change}))
            with self.assertRaises(ValueError):
                self.generate()
            self.assertFalse(self.out.exists())

    def test_float_rounding_and_ambiguous_correspondence(self):
        perturbed = self.base.copy()
        perturbed[0, 0] += 1e-8
        np.testing.assert_array_equal(transfer.match_vertices(self.base, perturbed), range(4))
        for wrong in (self.base[:3], self.base + .001):
            with self.assertRaises(ValueError):
                transfer.match_vertices(self.base, wrong)
        ambiguous = self.base.copy()
        ambiguous[1, 0] = 2e-8
        with self.assertRaises(ValueError):
            transfer.match_vertices(ambiguous, perturbed)

    def test_shared_mesh_and_invalid_accessors(self):
        self.doc["nodes"].append({"name": "Other", "mesh": 0})
        self.save()
        with self.assertRaises(ValueError):
            self.generate()
        self.doc["nodes"].pop()
        self.doc["bufferViews"][0]["byteLength"] -= 1
        self.save()
        with self.assertRaises(ValueError):
            self.generate()
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
