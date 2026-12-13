import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from character_review_scope import compare, queue


class ScopeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "source"
        self.target = self.root / "target"
        self.source.mkdir()
        self.target.mkdir()

    def model(self, folder, key=0., time=0., mesh=b"xxxx", event=1, lod=False,
              alias=False, overlap=False, shared=False):
        path = folder / ("body_LOD1.glb" if lod else "body.glb")
        payload = struct.pack("<5f", time, key, 0., 0., 1.) + mesh
        views = [{"buffer": 0, "byteOffset": start, "byteLength": length}
                 for start, length in [(0, 4), (4, 16), (20, 4), (20, 4)]]
        if overlap:
            views.append({"buffer": 0, "byteOffset": 6, "byteLength": 8})
        clip = dict(name="turn", samplers=[dict(input=0, output=1)],
                    channels=[dict(sampler=0, target=dict(node=0, path="rotation"))])
        doc = dict(asset=dict(version="2.0"), buffers=[dict(byteLength=len(payload))],
                   nodes=[dict(name="wrist")], bufferViews=views,
                   accessors=[dict(bufferView=0, type="SCALAR", componentType=5126, count=1),
                              dict(bufferView=1, type="VEC4", componentType=5126, count=1,
                                   min=[key, 0., 0., 1.])],
                   animations=[clip], extras=dict(event=event))
        if alias:
            doc["skins"] = [dict(inverseBindMatrices=1)]
        if shared:
            doc["animations"].append(dict(clip, name="return"))
        data = json.dumps(doc).encode()
        data += b" " * (-len(data) % 4)
        path.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 28+len(data)+len(payload),
                                     len(data), b"JSON") + data +
                         struct.pack("<I4s", len(payload), b"BIN\0") + payload)
        return path

    def test_only_sampler_changed(self):
        before = self.model(self.source, shared=True)
        trial = self.model(self.target, key=.2, shared=True)
        result = compare(before, trial)
        self.assertEqual(result["scope"], "motion")
        self.assertEqual([x["clip"] for x in result["tracks"]], ["return", "turn"])
        self.assertEqual(compare(before, before)["scope"], "identical")

    def test_unknown_changes_require_full_checks(self):
        for changes in (dict(alias=True), dict(overlap=True), dict(time=1.),
                        dict(event=2), dict(mesh=b"abcd")):
            with self.subTest(changes=changes):
                old = self.model(self.source, alias="alias" in changes, overlap="overlap" in changes)
                new = self.model(self.target, key=.1, **changes)
                self.assertEqual(compare(old, new)["scope"], "full")

    def test_lod_escalates_and_never_signs_off(self):
        self.model(self.source)
        self.model(self.source, lod=True)
        self.model(self.target, key=.2)
        self.model(self.target, lod=True, time=1.)
        result = queue(self.source, self.target, "body")
        self.assertEqual(result["priority_clips"], ["turn"])
        self.assertEqual(result["scope"], "full")
        self.assertFalse(result["art_approved"])
        self.assertFalse(result["native_checked"])
        with self.assertRaises(ValueError):
            queue(self.source, self.target, "../body")
