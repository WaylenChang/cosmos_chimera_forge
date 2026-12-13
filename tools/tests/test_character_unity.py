"""Exercise the Unity packaging boundary with simulated Blender output only."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
import character_unity as unity
from character_roster import INDEX


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bind_and_takes(model, clips):
    model.parent.mkdir(parents=True, exist_ok=True)
    for name in [None, *clips]:
        dest = model if name is None else model.with_name(f"{model.stem}@{name}.fbx")
        dest.write_bytes(b"Kaydara FBX Binary  \x00\x1a\x00" + (name or "bind").encode())
    return {"bones": 22, "meshes": 3, "skinned": 2, "model_actions": 0,
            "takes": {name: [name, [1, 31]] for name in clips}}


class UnityPackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "Unity 測試"
        self.source = self.root / "source file.glb"
        self.source.write_bytes(b"mock source")
        self.identity = "chr_protagonist_yeh_chengxi"
        self.clips = ["chr_run", "Run to standing idle", "停步"]
        self.blender = self.root / "fake blender.exe"
        mock = patch.object(unity.subprocess, "run", side_effect=self.fake_blender)
        self.run_blender = mock.start()
        self.addCleanup(mock.stop)

    def fake_blender(self, command, *, stdout, stderr):
        self.assertIs(stderr, subprocess.STDOUT)
        self.assertEqual(command[0], str(self.blender))
        self.assertIn("-b", command)
        self.assertIn("--disable-autoexec", command)
        self.assertEqual(Path(command[command.index("-P") + 1]).name, "character_fbx.py")
        args = command[command.index("--") + 1:]
        model = Path(args[args.index("--out") + 1])
        source = Path(args[args.index("--source") + 1])
        clips = read(Path(args[args.index("--clips-json") + 1]))
        self.assertEqual(source, self.source)
        self.assertEqual(clips, self.clips)
        self.assertEqual(model, unity.model_path(self.out, self.identity))
        details = {"source": str(source), "model": str(model),
                   "clips": {key: {"frames": [1, 31], "fps": 30} for key in clips},
                   "readback": bind_and_takes(model, clips)}
        model.with_suffix(".fbx.json").write_text(json.dumps(details), encoding="utf8")
        stdout.write(b"mock log")
        return subprocess.CompletedProcess(command, 0)

    def package(self, rig="Generic"):
        return unity.package(self.source, self.identity, self.clips, rig, self.blender, self.out)

    def test_entire_offline_roster_has_distinct_portable_paths(self):
        ids = [row["id"] for row in read(INDEX)["characters"]]
        self.assertGreaterEqual(len(ids), 80)
        seen = set()
        for key in ids:
            with self.subTest(key=key):
                model = unity.model_path(self.out, key)
                folder = self.out / "Assets/_Project/Art/Characters" / key / "ACG"
                self.assertEqual(model, folder / f"{key}_acg.fbx")
                for path in (model, *unity.paths(model, self.clips).values()):
                    self.assertEqual(path.parent, folder)
                    self.assertNotIn(path.as_posix().casefold(), seen)
                    seen.add(path.as_posix().casefold())
        self.assertFalse(self.out.exists())

    def test_invalid_identity(self):
        for key in ("", "chr_", "chr_One", "chr_a/b", "chr_a\\b", "../chr_a",
                    "chr_a@idle", "chr_x..", "chr_ab__01", "chr_q\n"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                unity.model_path(self.out, key)

    def test_inventory_hash_order_and_sizes(self):
        model = self.root / "bind.fbx"
        info = bind_and_takes(model, self.clips)
        files = unity.inventory(model, self.clips, info)
        self.assertEqual([f["name"] for f in files], [None, *self.clips])
        for entry in files:
            p = self.root / entry["file"]
            self.assertEqual(entry["bytes"], p.stat().st_size)
            self.assertEqual(entry["sha256"], digest(p))

    def test_inventory_rejects_incomplete_bind_or_takes(self):
        model = self.root / "bind.fbx"
        info = bind_and_takes(model, self.clips)
        for change in ({"bones": 0}, {"meshes": 0}, {"skinned": 0}, {"model_actions": 1},
                       {"takes": {}}, {"takes": {**info["takes"], "extra": []}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                unity.inventory(model, self.clips, {**info, **change})

    def test_inventory_checks_binary_headers_and_missing_companions(self):
        model = self.root / "bind.fbx"
        take = self.root / "bind@chr_run.fbx"
        for path in (model, take):
            with self.subTest(path=path):
                info = bind_and_takes(model, self.clips)
                path.write_bytes(b"not binary FBX")
                with self.assertRaisesRegex(ValueError, "header"):
                    unity.inventory(model, self.clips, info)
        take.unlink()
        with self.assertRaises(FileNotFoundError):
            unity.inventory(model, self.clips, info)

    def test_packages_preserve_input_and_publish_unverified_receipts(self):
        for rig, suffix, clips in (("Generic", ".glb", self.clips), ("Humanoid", ".blend", [])):
            with self.subTest(rig=rig):
                self.out = self.root / rig
                self.source = self.source.with_suffix(suffix)
                self.source.write_bytes(b"mock model")
                self.clips = clips
                before = digest(self.source)
                report = self.package(rig)
                self.assertEqual(read(self.out / "receipt.json"), report)
                self.assertEqual(digest(self.source), before)
                self.assertEqual(report["source_sha256"], before)
                self.assertEqual(report["id"], self.identity)
                self.assertFalse(report["unity_verified"])
                self.assertFalse(report["art_approved"])
                self.assertEqual(report["animation_scope"], "bone transforms")
                model = unity.model_path(self.out, self.identity)
                self.assertEqual(self.out / report["directory"], model.parent)
                self.assertFalse(model.with_suffix(".fbx.json").exists())
                details = read(self.out / "blender-readback.json")
                self.assertEqual(set(details["readback"]["takes"]), set(clips))
                metadata = read(model.with_suffix(".unity.json"))
                self.assertEqual(metadata["rig"], rig)
                self.assertEqual(metadata["model"], model.name)
                self.assertEqual(metadata["model_sha256"], digest(model))
                self.assertEqual(metadata["clips"], report["assets"][1:])
                self.assertFalse(metadata["unity_verified"])
                self.assertEqual((self.out / "export.log").read_bytes(), b"mock log")
        self.assertEqual(self.run_blender.call_count, 2)

    def test_invalid_inputs_fail_before_export(self):
        other = self.root / "other.obj"
        other.touch()
        for source, rig, clips in ((other, "Generic", []), (self.root / "missing.glb", "Generic", []),
                                   (self.source, "Unknown", []), (self.source, "Generic", ["../bad"]),
                                   (self.source, "Generic", ["idle", "IDLE"])):
            with self.subTest(source=source, rig=rig, clips=clips), self.assertRaises(ValueError):
                unity.package(source, self.identity, clips, rig, self.blender, self.out)
        self.assertFalse(self.out.exists())
        self.run_blender.assert_not_called()

    def test_existing_package_is_never_overwritten(self):
        self.out.mkdir()
        saved = self.out / "receipt.json"
        saved.write_bytes(b"prior")
        with self.assertRaises(FileExistsError):
            self.package()
        self.assertEqual(saved.read_bytes(), b"prior")
        self.run_blender.assert_not_called()

    def test_export_failures_never_publish_a_receipt(self):
        def simulate(command, **kwargs):
            if failure == "nonzero":
                return subprocess.CompletedProcess(command, 1)
            if failure == "missing":
                return subprocess.CompletedProcess(command, 0)
            result = self.fake_blender(command, **kwargs)
            if failure == "changed":
                self.source.write_bytes(b"changed")
            else:
                path = unity.model_path(self.out, self.identity).with_suffix(".fbx.json")
                data = read(path)
                data["clips"] = {}
                path.write_text(json.dumps(data), encoding="utf8")
            return result

        self.run_blender.side_effect = simulate
        for failure, error, message in (("nonzero", ValueError, "export failed"),
                                        ("missing", FileNotFoundError, "fbx.json"),
                                        ("changed", ValueError, "source changed"),
                                        ("mismatch", ValueError, "clip set mismatch")):
            with self.subTest(failure=failure):
                self.out = self.root / failure
                with self.assertRaisesRegex(error, message):
                    self.package()
                self.assertFalse((self.out / "receipt.json").exists())
                self.assertFalse(unity.model_path(self.out, self.identity).with_suffix(".unity.json").exists())


if __name__ == "__main__":
    unittest.main()
