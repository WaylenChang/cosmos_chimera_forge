import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from character_timeline import audit_file, audit_pair, audit_timeline


class Fixture:
    def __init__(self, name="walk"):
        self.raw = bytearray()
        self.clip = {"name": name, "samplers": [], "channels": []}
        self.doc = {"asset": {"version": "2.0"}, "nodes": [], "animations": [self.clip],
                    "accessors": [], "bufferViews": []}

    def accessor(self, kind, values):
        data = struct.pack("<" + "f" * len(values), *values)
        index = len(self.doc["accessors"])
        self.doc["bufferViews"].append(dict(buffer=0, byteOffset=len(self.raw), byteLength=len(data)))
        self.doc["accessors"].append(dict(type=kind, componentType=5126, bufferView=index,
                                          count=len(values)//{"SCALAR": 1, "VEC4": 4, "VEC3": 3}[kind]))
        self.raw.extend(data)
        return index

    def add(self, times, values, path="weights", mode="LINEAR", name="shirt"):
        kind = {"weights": "SCALAR", "translation": "VEC3", "rotation": "VEC4"}[path]
        sampler = {"input": self.accessor("SCALAR", [x/30 for x in times]),
                   "output": self.accessor(kind, values), "interpolation": mode}
        i = len(self.doc["nodes"])
        self.doc["nodes"].append({"name": name})
        self.clip["samplers"].append(sampler)
        self.clip["channels"].append({"sampler": i, "target": {"node": i, "path": path}})
        return self

    def audit(self, **settings):
        return audit_timeline(self.doc, self.raw, settings)

    def write(self, path):
        self.doc["buffers"] = [{"byteLength": len(self.raw)}]
        body = json.dumps(self.doc).encode()
        body += b" " * (-len(body) % 4)
        path.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 28+len(body)+len(self.raw),
                                     len(body), b"JSON") + body +
                         struct.pack("<I4s", len(self.raw), b"BIN\x00") + self.raw)
        return path


class TimelineTests(unittest.TestCase):
    def test_fixed_lead_and_interior_motion(self):
        x = Fixture().add([0], [1, 2]).add([1, 2, 30], [0, 1, 0], name="leg")
        report = x.audit()
        self.assertFalse(report["errors"])
        self.assertTrue(report["warnings"])
        c = report["facts"]["clips"]["walk"]
        self.assertEqual((c["start_frame"], c["active_start"], c["end_frame"]), (0, 1, 30))
        self.assertEqual((c["span_frames"], c["grid_samples"]), (30, 31))
        self.assertEqual(c["fixed_starts"], {"0": 1})
        self.assertEqual(c["active_starts"], {"1": 1})
        self.assertEqual(c["fixed_before_active"], ["shirt.weights"])

    def test_active_track_at_zero_keeps_its_first_key_even_if_held(self):
        x = Fixture().add([0, 1, 2], [0, 0, 1]).add([1], [0], name="jaw")
        c = x.audit()["facts"]["clips"]["walk"]
        self.assertEqual(c["active_start"], 0)
        self.assertFalse(c["fixed_lead"])
        self.assertEqual(c["fixed_before_active"], [])

    def test_clip_coverage_and_bad_settings(self):
        x = Fixture().add([0, 1], [0, 1])
        self.assertTrue(x.audit(end_frames={"absent": 1})["errors"])
        self.assertTrue(x.audit(nominal_frames={"absent": 1})["warnings"])
        with self.assertRaises(ValueError):
            x.audit(nominal_frames={"walk": True})
        x.doc["animations"].append(x.clip)
        self.assertTrue(x.audit()["errors"])


    def test_antipodes_and_constant_weight_vectors(self):
        f = Fixture().add([0, 1], [0, 0, 0, 1, 0, 0, 0, -1], "rotation")
        f.add([0, 3], [.1, .3, .1, .3], mode="STEP", name="coat")
        row = f.audit()["facts"]["clips"]["walk"]
        self.assertIsNone(row["active_start"])
        self.assertEqual(row["fixed_starts"], {"0": 2})

    def test_cubic_tangent_changes_between_equal_values(self):
        x = Fixture().add([1, 2], [0, 1, 1, 0, 1, 0], mode="CUBICSPLINE")
        self.assertEqual(x.audit()["facts"]["clips"]["walk"]["active_start"], 1)
        y = Fixture().add([1, 2], [1, 0, 0, 0, 0, 1], mode="CUBICSPLINE")
        self.assertIsNone(y.audit()["facts"]["clips"]["walk"]["active_start"])

    def test_nominal_lengths_and_explicit_end(self):
        for start, end in [(0, 30), (1, 30), (0, 29)]:
            f = Fixture().add([start, end], [1, 0])
            self.assertFalse(f.audit(nominal_frames={"walk": 30})["warnings"])
        f = Fixture().add([0, 40], [1, 0])
        self.assertTrue(f.audit(nominal_frames={"walk": 30})["warnings"])
        self.assertTrue(f.audit(end_frames={"walk": 30})["errors"])
        self.assertFalse(f.audit(fps=15, end_frames={"walk": 20})["errors"])
        self.assertEqual(f.audit(fps=24)["facts"]["clips"]["walk"]["end_frame"], 32)

    def test_fixed_pose_and_fractional_keys(self):
        f = Fixture().add([0], [0])
        c = f.audit()["facts"]["clips"]["walk"]
        self.assertEqual(c["grid_samples"], 1)
        self.assertFalse(c["fixed_lead"])
        self.assertIsNone(Fixture().add([.25, 2.5], [1, 0]).audit()
                          ["facts"]["clips"]["walk"]["grid_samples"])

    def test_sparse_weight(self):
        x = Fixture().add([0, 1], [1])
        i = len(x.doc["bufferViews"])
        x.doc["bufferViews"].append(dict(buffer=0, byteOffset=len(x.raw), byteLength=1))
        x.raw.extend(b"\x03")
        del x.doc["accessors"][1]["bufferView"]
        x.doc["accessors"][1].update(count=4, sparse=dict(
            count=1, indices=dict(bufferView=i, componentType=5121), values=dict(bufferView=1)))
        self.assertEqual(x.audit()["facts"]["clips"]["walk"]["active_starts"], {"0": 1})
        x.raw[-1] = 4
        self.assertTrue(x.audit()["errors"])

    def test_stride(self):
        f = Fixture().add([0, 1], [1, 2, 3, 0, 4, 5, 6, 0], "translation")
        f.doc["bufferViews"][1]["byteStride"] = 16
        self.assertFalse(f.audit()["errors"])

    def test_reject_bad_data(self):
        for times, values in [([1, 1], [1, 2]), ([-1, 2], [0, 1]), ([0, 1], [0]),
                              ([0, float("nan")], [0, 1]), ([0, 1], [0, float("inf")])]:
            self.assertTrue(Fixture().add(times, values).audit()["errors"])
        x = Fixture().add([0], [1])
        x.doc["accessors"][0]["byteOffset"] = 8
        self.assertTrue(x.audit()["errors"])
        with self.assertRaises(ValueError):
            x.audit(fps=0)

    def test_compare_pairs_and_reordered_channels(self):
        with tempfile.TemporaryDirectory() as temp:
            a, b = Path(temp)/"full.glb", Path(temp)/"lod.glb"
            x = Fixture().add([0, 1], [0, 1]).add([1], [0], name="hair")
            x.write(a)
            x.clip["channels"].reverse()
            x.write(b)
            self.assertFalse(audit_pair(a, b)["facts"]["differences"])
            Fixture().add([0, .5, 1], [0, 1, 0]).add([1], [0], name="hair").write(b)
            pair = audit_pair(a, b)
            self.assertFalse(pair["errors"])
            self.assertTrue(pair["warnings"])
            self.assertEqual(pair["facts"]["track_differences"]["walk"]["lod"][0]["keys"], 3)
            Fixture().add([0, 2], [0, 1]).write(b)
            self.assertTrue(audit_pair(a, b)["errors"])
            Fixture("run").add([0, 1], [1, 0]).write(b)
            self.assertTrue(audit_pair(a, b)["errors"])
            b.write_bytes(b.read_bytes()[:-1])
            with self.assertRaises(ValueError):
                audit_file(b)


if __name__ == "__main__":
    unittest.main()
