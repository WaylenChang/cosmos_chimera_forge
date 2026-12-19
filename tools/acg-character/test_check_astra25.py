"""Regression checks for the Astra fitting handoff. No browser or art required."""
import copy
import json
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_astra25 as audit
from check_garment_delta import check
from watch_astra25 import publish


class EvidenceTests(unittest.TestCase):
    def test_pose_identity(self):
        rows = [dict(name="run", clock=.25, yaw=1, visible=["trousers"],
                     outfit=[["pack", "original" if tag == "gear" else "off"],
                             ["bottoms", "alternate" if tag.startswith("alt") else "original"]])
                for tag in audit.SHOTS]
        other = copy.deepcopy(rows)
        other[0]["outfit"].reverse()
        audit.check_shots(rows, other)
        for key, value in (("clock", .5), ("yaw", 2), ("name", "idle"), ("visible", []),
                           ("outfit", [["pack", "original"], ["bottoms", "original"]])):
            bad = copy.deepcopy(other)
            bad[0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                audit.check_shots(rows, bad)

    def test_default_coverage(self):
        data = dict(initial=[10, 2], restored=[10, 2],
                    totals=[["outer", 20, 2], ["bottoms", 30, 0], ["footwear", 25, 2], ["pack", 10, 2]])
        audit.check_wardrobe(data)
        data["initial"][0] = 30
        with self.assertRaises(ValueError):
            audit.check_wardrobe(data)

    def test_knee_samples(self):
        pair = [dict(low=76, high=98, step=3)] * 2
        audit.check_knees([dict(knees=pair)])
        for invalid in [pair[:1], [*pair[:1], dict(low=80, high=72, step=1)],
                        [dict(low=72, high=90, step=float("nan"))] * 2]:
            with self.assertRaises(ValueError):
                audit.check_knees([dict(knees=invalid)])

    def test_contact_uncertainty(self):
        stats = {d: dict(hits=0, mm=.5, inside=0, uncertain=1) for d in audit.DIGITS}
        tools = [dict(tool=str(i), stats=stats) for i in range(13)]
        self.assertEqual(audit.contacts(tools), (0, 0, 65))
        del stats["Thumb"]
        with self.assertRaises(ValueError):
            audit.contacts(tools)

    def test_stage_isolated(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder).resolve()
            src = base / "review25"
            src.mkdir()
            files = {}
            for name in audit.INPUTS:
                path = src / name
                path.write_bytes(b"http://127.0.0.1:18355/")
                files["review25/" + name] = audit.sha(path)
            snapshot = base / "evidence.json"
            snapshot.write_text(json.dumps(dict(files=files)))
            with patch.object(audit, "SNAPSHOT", snapshot):
                audit.stage(base, "copy", 18356)
                self.assertIn(":18356/", (base / "copy/verify.cjs").read_text())
                audit.verify_files(base, files)
                with self.assertRaises(FileExistsError):
                    audit.stage(base, "copy", 18356)
                for bad in ["..", "../escape", ""]:
                    with self.assertRaises(ValueError):
                        audit.stage(base, bad, 18356)
                (src / "studio.js").write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    audit.verify_files(base, files)

    def test_recovery_needs_matching_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            page = run / "status.html"
            page.write_text("Playback completed after monitor recovery")
            (run / "playback.json").touch()
            with self.assertRaises(FileNotFoundError):
                audit.recovered(run, 948)
            failure = run / "failure.txt"
            failure.write_text("status error")
            self.assertFalse(audit.recovered(run, 948))
            shows = [run / (r + "-show.jsonl") for r in audit.ROLES]
            for f in shows:
                f.write_text("sample")
            (run / "recovery.json").write_text(json.dumps(dict(
                failure=audit.sha(failure), shows=[audit.sha(f) for f in shows])))
            self.assertTrue(audit.recovered(run, 948))
            with self.assertRaises(ValueError):
                audit.recovered(run, 947)
            page.write_text("STOPPED")
            with self.assertRaises(ValueError):
                audit.recovered(run, 948)
            page.write_text("Playback completed after monitor recovery")
            shows[0].write_text("other")
            with self.assertRaises(ValueError):
                audit.recovered(run, 948)

    def test_status_lock(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "status.html"
            path.write_text("old")
            with patch("watch_astra25.time.sleep"), patch.object(
                    Path, "replace", side_effect=[PermissionError(), None]) as replace:
                publish(path, "new")
                self.assertEqual(replace.call_count, 2)
            publish(path, "complete")
            self.assertEqual(path.read_text(), "complete")


class GarmentTests(unittest.TestCase):
    def setUp(self):
        self.ref = dict(nodes=[dict(name="trim", mesh=0, extras=dict(
            wardrobeSlot="outer", wardrobeMeshes=[0], wardrobeLabel="coat", reviewGarment="coat"))],
            meshes=[dict(primitives=[dict(attributes={"POSITION": 0})])],
            bufferViews=[dict(byteLength=12), dict(byteOffset=12, byteLength=4)],
            accessors=[dict(bufferView=0, count=1, componentType=5126, type="VEC3",
                            min=[0, 0, 0], max=[0, 0, 0]), dict(bufferView=1)])
        self.edited = copy.deepcopy(self.ref)
        self.edited["accessors"][0].update(min=[1, 0, 0], max=[1, 0, 0])
        self.data = struct.pack("<3fI", 1, 0, 0, 0)

    def verify(self):
        return check(copy.deepcopy(self.ref), self.edited, bytes(16), self.data, {})

    def test_valid(self):
        self.assertEqual(self.verify(), 1)

    def test_motion_byte(self):
        self.data = self.data[:-1] + b"x"
        with self.assertRaises(ValueError):
            self.verify()

    def test_node_drift(self):
        self.edited["nodes"][0]["translation"] = [1, 0, 0]
        with self.assertRaises(ValueError):
            self.verify()

    def test_shared_skin_stream(self):
        for doc in (self.ref, self.edited):
            doc["nodes"].append(dict(mesh=0))
        with self.assertRaises(ValueError):
            self.verify()

    def test_overlap(self):
        for doc in (self.ref, self.edited):
            doc["bufferViews"][1]["byteOffset"] = 8
        with self.assertRaises(ValueError):
            self.verify()


if __name__ == "__main__":
    unittest.main()
