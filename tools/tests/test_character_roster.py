import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from character_profile import digest, encode, parse, resolve, write_new
from character_roster import FEATURES, INDEX, build_roster, export_roster, snapshot


class CharacterRosterTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        tmp = Path(temp.name)
        self.root, self.specs, self.out = tmp / "characters", tmp / "specs", tmp / "out"
        self.a, self.b, self.c = "chr_protagonist_a", "chr_quest_b_01", "chr_blackhole_c"
        write_new(self.root / FEATURES, {"characters": [{"id": self.a, "private": "secret"},
                                                         {"id": self.b}]})
        write_new(self.specs / "chr_base.json", {"id": "chr_base", "height_cm": 170})
        write_new(self.specs / "profiles" / "a.json",
                  {"version": 1, "id": self.a, "preset": "chr_base",
                   "rig": {"required_clips": ["idle", "jump"], "aliases": {"Hips": "Pelvis"}}})
        for key in (self.c, self.a, self.b):
            (self.root / key).mkdir()
        (self.root / self.b / "chr_quest_b.prompt.md.gdoc").touch()
        (self.root / self.b / "old.zip").touch()
        (self.root / self.b / "missing.glb").touch()
        (self.root / self.a / "candidate").mkdir()
        (self.root / self.a / "candidate" / "full.glb").write_bytes(b"not validation")
        write_new(self.root / self.a / "目前採用版本.json", {"character": self.a})

    def build(self, **kwargs):
        return build_roster(self.root, specs=self.specs, **kwargs)

    def test_union_and_privacy_and_no_assumptions(self):
        roster, profiles = self.build()
        self.assertEqual(list(profiles), sorted((self.a, self.b, self.c)))
        self.assertNotIn("secret", json.dumps(roster))
        self.assertEqual(roster["counts"]["assets"], {"model_files": 1, "unmodeled": 2})
        by_id = {r["id"]: r for r in roster["characters"]}
        self.assertEqual(by_id[self.c]["source"], "directory")
        self.assertIn("adoption_record", by_id[self.a]["assets"])
        self.assertTrue(by_id[self.b]["assets"]["prompts"][0].endswith("chr_quest_b.prompt.md.gdoc"))
        starter = profiles[self.b]
        self.assertEqual(starter["face"], {})
        self.assertNotIn("preset", starter)
        spec, plan = resolve(starter, self.specs, require_preset=False)
        self.assertIsNone(spec)
        self.assertFalse(plan["art_approved"])
        with self.assertRaises(ValueError):
            resolve(starter, self.specs)

    def test_archives_and_preset_changes_are_visible(self):
        archive = self.root / self.b / "old.zip"
        archive.write_bytes(b"inventory only")
        def entries():
            return {row["id"]: row for row in self.build()[0]["characters"]}

        before = entries()
        assets = before[self.b]["assets"]
        self.assertEqual(assets["status"], "archives_only")
        self.assertEqual(assets["archives"], [archive.relative_to(self.root).as_posix()])
        self.assertIsNone(before[self.b]["preset_sha256"])
        preset = self.specs / "chr_base.json"
        preset.write_bytes(encode({"id": "chr_base", "height_cm": 171}))
        after = entries()
        self.assertEqual(before[self.a]["profile_sha256"], after[self.a]["profile_sha256"])
        for field in ("preset_sha256", "build_sha256"):
            self.assertNotEqual(before[self.a][field], after[self.a][field])

    def test_overrides_are_per_id_and_keep_unmodified_settings(self):
        overrides = {self.a: {"rig": {"required_clips": ["custom"]}},
                     self.b: {"face": {"mode": "簡化"}},
                     self.c: {"preset": "chr_base", "build": {"height_cm": 152},
                              "face": {"mode": "standard"}}}
        roster, profiles = self.build(overrides=overrides)
        self.assertEqual(profiles[self.a]["rig"],
                         {"required_clips": ["custom"], "aliases": {"Hips": "Pelvis"}})
        self.assertEqual(profiles[self.b]["face"]["mode"], "simplified")
        self.assertEqual(overrides[self.b]["face"]["mode"], "簡化")
        self.assertEqual(profiles[self.c]["face"]["mode"], "standard")
        self.assertEqual(resolve(profiles[self.c], self.specs)[0]["height_cm"], 152)
        self.assertEqual(roster["counts"]["modes"], {"preset": 2, "starter": 1})

    def test_offline_roundtrip_hashes_and_no_overwrite(self):
        index = self.specs / "roster.json"
        result = export_roster(self.root, self.out, specs=self.specs, index_out=index)
        self.assertEqual(parse(index.read_bytes()), snapshot(self.root))
        self.assertEqual(parse((self.out / "roster.json").read_bytes()), result)
        self.assertNotIn("secret", index.read_text(encoding="utf8"))
        offline, profiles = build_roster(specs=self.specs)
        self.assertEqual(offline["counts"]["assets"], {"unknown": 3})
        for row in result["characters"]:
            path = self.out / row["profile"]
            self.assertEqual(row["profile_sha256"], digest(path.read_bytes()))
            self.assertEqual(path.read_bytes(), encode(profiles[row["id"]]))
        changed = self.out / "profiles" / (self.b + ".json")
        changed.write_bytes(b"hand edited")
        with self.assertRaises(FileExistsError):
            export_roster(None, self.out, specs=self.specs)
        self.assertEqual(changed.read_bytes(), b"hand edited")

    def test_fail_before_writing_on_invalid_settings(self):
        for override in ({"chr_bad": {}}, {self.b: {"id": self.a}}, {self.b: {"version": 1}},
                         {self.b: {"face": {"mode": "guess"}}}, {self.b: {"build": {"height_cm": 5}}},
                         {self.b: {"rig": {"typo": []}}}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                export_roster(self.root, self.out, specs=self.specs, overrides=override)
            self.assertFalse(self.out.exists())

    def test_duplicates_outside_paths_and_missing_directory(self):
        (self.root / self.a).rename(self.root / "archived")
        roster, _ = self.build()
        self.assertEqual(roster["counts"]["assets"]["directory_missing"], 1)
        for ids in ([self.a, self.a], ["chr_a/../b"], [None], []):
            (self.root / FEATURES).write_bytes(encode({"characters": [{"id": i} for i in ids]}))
            with self.assertRaises(ValueError):
                self.build()

    def test_project_offline_index_all_profiles_resolve_for_check(self):
        index = parse(INDEX.read_bytes())
        roster, profiles = build_roster()
        self.assertGreaterEqual(len(profiles), 80)
        self.assertEqual(len(profiles), len(index["characters"]))
        self.assertEqual(roster["counts"]["total"], len(profiles))
        self.assertTrue(all(set(row) == {"id", "source"} for row in index["characters"]))
        for key, profile in profiles.items():
            with self.subTest(key=key):
                spec, plan = resolve(profile, require_preset=False)
                self.assertEqual(plan["id"], key)
                self.assertFalse(plan["art_approved"])
                self.assertEqual(spec is None, "preset" not in profile)


if __name__ == "__main__":
    unittest.main()
