"""Filesystem fixtures for version, coverage and readback checks without Unity."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
import character_unity_freshness as gate


def write(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def change(path, edit):
    doc = json.loads(path.read_bytes())
    edit(doc)
    write(path, doc)


def glb(path, names):
    data = json.dumps({"animations": [{"name": n} for n in names]}).encode()
    data += b" " * (-len(data) % 4)
    path.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 20 + len(data), len(data), b"JSON") + data)


class FreshnessTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.pkg, self.models = root / "package", root / "models"
        self.models.mkdir()
        self.identity = "chr_example"
        self.blend, self.full, self.lod = (
            self.models / (self.identity + ext) for ext in (".blend", ".glb", "_LOD1.glb"))
        self.blend.write_bytes(b"current blend")
        for p in self.full, self.lod:
            glb(p, ["Run to jump", "Idle_Art"])
        self.pins = {p.name: gate.sha(p) for p in self.models.iterdir()}
        self.model = gate.model_path(self.pkg, self.identity)
        self.model.parent.mkdir(parents=True)
        self.clip = "Run to jump"
        self.take = gate.paths(self.model, [self.clip])[self.clip]
        assets = []
        for name, p in [(None, self.model), (self.clip, self.take)]:
            p.write_bytes(gate.FBX_MAGIC + p.stem.encode())
            assets.append(dict(file=p.name, name=name, bytes=p.stat().st_size, sha256=gate.sha(p)))
        self.manifest = self.model.with_suffix(".unity.json")
        self.receipt = self.pkg / "receipt.json"
        self.readback = self.pkg / "blender-readback.json"
        write(self.pkg / "clips.json", [self.clip])
        write(self.receipt, dict(version=1, id=self.identity, source=self.blend.name,
                                 source_sha256=gate.sha(self.blend), assets=assets,
                                 directory=self.model.parent.relative_to(self.pkg).as_posix()))
        write(self.manifest, dict(version=1, id=self.identity, model=self.model.name,
                                  model_sha256=gate.sha(self.model), clips=assets[1:], rig="Generic"))
        write(self.readback, dict(source=str(self.blend), model=str(self.model),
                                  clips={self.clip: dict(fps=30, frames=[0, 32])},
                                  readback=dict(bones=12, meshes=2, skinned=2, weighted_vertices=20,
                                                model_actions=0, model_fbx=dict(animation_stacks=[]),
                                                takes={self.clip: ["rig|" + self.clip, [0, 32]]})))

    def audit(self, **kwargs):
        kwargs.setdefault("exclude", ["Idle_Art"])
        return gate.audit(self.pkg, self.identity, self.models, self.pins, **kwargs)

    def test_matching_package_never_claims_engine_or_art_approval(self):
        report = self.audit(readback_sha256=gate.sha(self.readback))
        self.assertTrue(report["ok"], report)
        self.assertTrue(report["facts"]["readback_pinned"])
        self.assertFalse(report["facts"]["unity_verified"])
        self.assertFalse(report["facts"]["art_approved"])

    def test_mixed_same_name_source_despite_current_trio(self):
        self.blend.write_bytes(b"later revision")
        self.pins[self.blend.name] = gate.sha(self.blend)
        report = self.audit()
        self.assertIn("stale FBX source SHA-256", report["errors"])
        self.assertTrue(report["facts"]["fbx_integrity"])

    def test_mixed_unexported_lod(self):
        self.lod.write_bytes(self.full.read_bytes() + b" changed")
        self.assertIn("model evidence mismatch", self.audit()["errors"][0])

    def test_current_pins_do_not_mask_glb_scope_difference(self):
        glb(self.lod, ["another clip"])
        self.pins[self.lod.name] = gate.sha(self.lod)
        self.assertIn("animation sets differ", self.audit()["errors"][0])

    def test_explicit_exclusion_only(self):
        report = self.audit(exclude=[])
        self.assertFalse(report["ok"])
        self.assertEqual(report["facts"]["missing"], ["Idle_Art"])
        self.assertFalse(self.audit(exclude=["not present"])["ok"])

    def test_same_size_fbx_substitution(self):
        self.take.write_bytes(self.take.read_bytes()[:-1] + b"X")
        self.assertIn("FBX digest mismatch", self.audit()["errors"][0])

    def test_extra_fbx(self):
        (self.model.parent / "other.FBX").write_bytes(b"leftover")
        self.assertFalse(self.audit()["ok"])

    def test_untrusted_inventory_cannot_redirect(self):
        change(self.receipt, lambda doc: doc.update(directory="../old"))
        self.assertIn("identity or directory", self.audit()["errors"][0])

    def test_wrong_manifest(self):
        change(self.manifest, lambda doc: doc["clips"][0].update(file="../elsewhere.fbx"))
        self.assertFalse(self.audit()["ok"])

    def test_missing_and_malformed_documents(self):
        self.readback.unlink()
        self.assertFalse(self.audit()["ok"])
        self.readback.write_bytes(b'{"source":1,"source":2}')
        self.assertIn("duplicate key", self.audit()["errors"][0])

    def test_same_name_readback_from_old_directory(self):
        change(self.readback, lambda doc: doc.update(source=str(self.pkg / self.blend.name)))
        self.assertIn("readback source path differs from current model", self.audit()["errors"])

    def test_readback_pin_detects_metadata_only_change(self):
        digest = gate.sha(self.readback)
        change(self.readback, lambda doc: doc["readback"].update(bones=55))
        self.assertIn("readback SHA-256 mismatch", self.audit(readback_sha256=digest)["errors"])

    def test_receipt_digest_also_checked_with_external_pin(self):
        digest = gate.sha(self.readback)
        change(self.receipt, lambda doc: doc.update(readback_sha256=digest))
        self.assertTrue(self.audit()["facts"]["readback_pinned"])
        change(self.readback, lambda doc: doc["readback"].update(bones=55))
        self.assertIn("readback SHA-256 mismatch", self.audit()["errors"])
        self.assertIn("readback SHA-256 mismatch", self.audit(
            readback_sha256=gate.sha(self.readback))["errors"])

    def test_static_pose_and_timing_mismatch(self):
        facts = {}
        full = dict(sha256="source", fps=30, clips={
            "pose": dict(start_frame=0, end_frame=0),
            "walk": dict(start_frame=1, end_frame=20)})
        timeline = dict(errors=[], timeline=dict(full=full))
        rb = dict(clips={"pose": dict(fps=30, frames=[0, 1]),
                         "walk": dict(fps=30, frames=[1, 20])})
        gate.check_timeline(timeline, rb, "source", facts)
        self.assertEqual(facts, dict(timing_checked=2, extended_static=["pose"]))
        with self.assertRaises(ValueError):
            gate.check_timeline(timeline, rb, "old", facts)
        rb["clips"]["walk"]["frames"] = [0, 20]
        with self.assertRaises(ValueError):
            gate.check_timeline(timeline, rb, "source", facts)

    def test_bad_take_or_timing(self):
        for take in [["rig|wrong", [0, 32]], ["rig|Run to jump", [1, 33]], ["rig|Run to jump", [1, 1]]]:
            with self.subTest(take=take):
                change(self.readback, lambda doc: doc["readback"].update(takes={self.clip: take}))
                self.assertFalse(self.audit()["ok"])

    def test_glb_source_evidence_and_cli(self):
        change(self.receipt, lambda doc: doc.update(source=self.full.name, source_sha256=gate.sha(self.full)))
        change(self.readback, lambda doc: doc.update(source=str(self.full)))
        args = ["--id", self.identity, "--models", str(self.models), "--package", str(self.pkg), "--evidence"]
        for i, model in enumerate((self.blend, self.full, self.lod)):
            entry = self.pkg / f"evidence{i}.json"
            write(entry, {"sha" if i else "output": gate.sha(model)})
            args.append(str(entry))
        with redirect_stdout(io.StringIO()):
            self.assertEqual(gate.main(args), 1)
            self.assertEqual(gate.main(args + ["--exclude", "Idle_Art"]), 0)

    def test_receipt_pins(self):
        entry = self.pkg / "models.json"
        for section, key in [("formats", "sha256"), ("files", "after")]:
            write(entry, {section: {n: {key: h} for n, h in self.pins.items()}})
            self.assertEqual(gate.references(self.identity, entry, None), self.pins)


if __name__ == "__main__":
    unittest.main()
