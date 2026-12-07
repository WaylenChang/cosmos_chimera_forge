import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from tools.character_candidates import archive_candidate, character_candidates, verified_backup_model


class CharacterCandidatesTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name).resolve() / "repo"
        self.drive = Path(temp.name).resolve() / "drive"
        self.role = Path("Art/_incoming/task-1/chr_example")
        self.model = self.role / "candidate/chr_example.glb"

    def put(self, path, data=b"candidate"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def test_archive_keeps_original_bytes_and_excludes_nonstandard_candidates(self):
        self.put(self.repo / self.model)
        self.put(self.repo / self.role / "candidate/chr_example_front.png", b"reference")
        self.put(self.repo / self.role / "candidate/chr_example_LOD1.glb")
        self.put(self.repo / "Art/_incoming/Bad/chr_other/candidate/chr_other.glb")
        self.put(self.repo / "Art/_incoming/task-1/chr_other/candidate/chr_example.glb")
        self.put(self.repo / "Art/_incoming/task-2/chr_upper/candidate/chr_Upper.glb")
        self.put(self.repo / self.role / "qa/arbitrary/chr_example.glb")

        folder = archive_candidate(self.repo, "task-1", "chr_example", "first-pass")
        self.put(self.repo / self.model, b"updated")
        with self.assertRaisesRegex(ValueError, "already exists"):
            archive_candidate(self.repo, "task-1", "chr_example", "first-pass")
        with self.assertRaisesRegex(ValueError, "lowercase"):
            archive_candidate(self.repo, "task-1", "chr_example", "../bad")
        self.assertEqual((folder / "chr_example.glb").read_bytes(), b"candidate")
        self.assertEqual((folder / "chr_example_front.png").read_bytes(), b"reference")
        sources = character_candidates(self.repo, self.drive)
        self.assertEqual({(item["version"],item["snapshot"]) for item in sources},
                         {("task-1", ""), ("task-1", "first-pass")})
        self.assertEqual(len(sources), 2)

    def test_mounted_delivery_and_verified_backup_are_distinct_versions(self):
        mounted = self.drive / "characters/chr_example"
        self.put(mounted / "chr_example_03b_blender.glb")
        self.put(mounted / "chr_example_03b_blender (1).glb")
        self.put(self.drive / "characters/chr_other/chr_other_03b_blender (1).glb")
        bundle = self.drive / "characters" / "20261207_全角色接手備份"
        model = b"b" * 24
        sha = hashlib.sha256(model).hexdigest()
        volume = bundle / "data/part-001.zip"
        volume.parent.mkdir(parents=True)
        row = {"path":self.model.as_posix(), "size":len(model), "sha256":sha, "part":volume.name}
        self.put(bundle / "manifest.json", json.dumps({"files":[row, {**row,"path":"README.md"}]}).encode())
        with ZipFile(volume, "w") as archive:
            archive.writestr(sha, model)
        sources = character_candidates(self.repo, self.drive)
        self.assertEqual([(item["origin"],item["subject"]) for item in sources],
                         [("mounted", "chr_example"), ("backup", "chr_example")])
        with verified_backup_model(self.drive, "20261207", row["path"]) as (stream, size):
            self.assertEqual((stream.read(),size), (model,len(model)))
        with self.assertRaises(FileNotFoundError), verified_backup_model(self.drive, "20261207", "README.md"):
            pass
        with ZipFile(volume, "w") as archive:
            archive.writestr(sha, b"x" * len(model))
        with self.assertRaisesRegex(OSError, "SHA-256"), verified_backup_model(self.drive, "20261207", row["path"]):
            pass


if __name__ == "__main__":
    unittest.main()
