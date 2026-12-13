import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from split_motion_reviews import FILES, generate


class SplitReviewsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "sheets"
        self.card = self.root / "grouped-review.json"
        self.handoff = self.root / "handoff" / "character.json"
        self.handoff.parent.mkdir()
        self.sha = {}
        for filename, clips in [("full.glb", ["chr_run", "Run to jump", "Idle_Art", "pet_xs"]),
                                ("lod.glb", ["chr_run", "Run to jump", "Idle_Art"])]:
            content = json.dumps({"animations": [{"name": c} for c in clips]}).encode()
            content += b" " * (-len(content) % 4)
            blob = struct.pack("<4sIIII", b"glTF", 2, 20 + len(content), len(content), 0x4e4f534a) + content
            (self.root / filename).write_bytes(blob)
            self.sha[filename] = hashlib.sha256(blob).hexdigest()
        self.data = {"assets": self.sha, "review": {"motion/chr_run": {
            "temporal": {"minimum": 9, "score": 8, "note": "seam", "evidence": ["movie.mp4"]}},
            "motion.transition": {}, "regression.clearance": {}},
            "repair_defects": {"motion/chr_run": {"temporal": ["run seam"]}},
            "blocked_by": {"regression.clearance": ["motion/pet_xs"]}}
        self.card.write_text(json.dumps(self.data))
        self.handoff.write_text(json.dumps({"requested": ["special_action"], "clips": {
            "special_action": {"gaps": ["missing spell"], "evidence": ["trace.json"]},
            "chr_run": {"fit": ["wardrobe checked"]}}}))

    def test_botw_independent_rows_do_not_inherit_prior_pass(self):
        self.data["work_units"] = {"run": {"members": {"motion/chr_run": {"status": "通過"}}}}
        (self.root / "body.mp4").touch()
        self.data["body_review"] = {"pet_xs": {
            "natural": "通過", "coordinated": "通過", "continuous": "通過", "evidence": ["body.mp4"]}}
        self.card.write_text(json.dumps(self.data))
        generate(self.card, self.out, self.handoff)
        first, second = [(self.out / name).read_text(encoding="utf8") for name in FILES]
        art, history = first.split("## 舊判與技術證據")
        self.assertIn("BOTW-1", art)
        self.assertIn("意圖輪廓 | 承重接觸 | 動力傳遞 | 節奏餘勢 | 銜接控制", art)
        self.assertIn("1× 實看範圍 | 參照片段與時間 | 問題幀及下一步 | 裁定", art)
        self.assertIn("| 跑步 | chr_run | 通過 |", history)
        self.assertIn("| pet_xs | 通過 | 通過 | 通過 | 通過 |", history)
        ids = {"基本": ["chr_idle", "chr_run", "chr_jump", "squat_to_stand", "chr_roll_dodge"],
               "必要轉場": ["Run to jump"], "擴充": ["pet_xs", "special_action"]}
        technical = second.split("## 第二梯次排程")[0]
        for kind, names in ids.items():
            for name in names:
                self.assertEqual(art.count(f"| {kind} | {name} |" + " 待驗 |" * 9), 1)
                self.assertEqual(technical.count(f"| {name} |"), 1)
        self.assertNotIn("Idle_Art", art + technical)
        self.assertNotIn("意圖輪廓", second)
        self.assertIn("首尾還原 | 穿戴與接觸 | 適用事件 | 第一表美術依賴 | 換版回歸證據", technical)
        self.assertIn("BOTW-1", technical)
        self.assertIn("缺證均不得放行", technical)
        self.assertIn("| pet_xs | 待驗 | 待驗 | 待驗 | 待驗 | 待驗 |", technical)

    def test_regeneration_preserves_manual_edits_to_either_sheet(self):
        for index, name in enumerate(FILES):
            with self.subTest(name=name):
                out = self.out / str(index)
                generate(self.card, out, self.handoff)
                generate(self.card, out, self.handoff)
                path = out / name
                text = path.read_text(encoding="utf8").replace("待驗", "人工註記 F12", 1)
                path.write_text(text, encoding="utf8")
                before = [(out / f).read_bytes() for f in FILES]
                with self.assertRaisesRegex(ValueError, "--outdir"):
                    generate(self.card, out)
                self.assertEqual(before, [(out / f).read_bytes() for f in FILES])

    def test_unmarked_legacy_sheet_is_not_overwritten(self):
        self.out.mkdir()
        old = self.out / FILES[1]
        old.write_text("舊版判讀", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "--outdir"):
            generate(self.card, self.out)
        self.assertFalse((self.out / FILES[0]).exists())
        self.assertEqual(old.read_text(encoding="utf8"), "舊版判讀")

    def test_required_transition_only_in_spec_gets_its_own_art_row(self):
        spec = self.handoff.parent / "spec.json"
        spec.write_text(json.dumps({"source": "source", "revision": "1", "actions": [
            {"id": "Roll to standing idle", "section": "1", "description": "test", "frames": 15}]}))
        self.handoff.write_text(json.dumps({"motion_spec": spec.name}))
        generate(self.card, self.out, self.handoff)
        first = (self.out / FILES[0]).read_text(encoding="utf8")
        self.assertIn("| 必要轉場 | Roll to standing idle | 待驗 |", first)
        self.assertNotIn("| 擴充 | Roll to standing idle |", first)

    def test_independent_scopes_and_paths(self):
        generate(self.card, self.out, self.handoff)
        basic, extended = [(self.out / k).read_text(encoding="utf8") for k in FILES]
        self.assertIn("### Run to jump", basic)
        self.assertIn("run seam", basic)
        self.assertIn("wardrobe checked", basic)
        self.assertIn("| pet_xs | 待驗 | 待驗 | 待驗 | 待驗 |", basic)
        self.assertIn("| special_action | 待驗 | 待驗 | 待驗 | 待交付 |", basic)
        self.assertNotIn("### Idle_Art", extended)
        self.assertIn("展示定格不計入任一梯次", extended)
        self.assertIn("### pet_xs", extended)
        self.assertIn("lod.glb　缺片段", extended)
        self.assertIn("special_action", extended)
        self.assertIn("missing spell", extended)
        self.assertIn("../handoff/trace.json", extended)
        self.assertIn("../movie.mp4", basic)
        self.assertNotIn("### chr_run", extended)

    def test_version_bound_recheck_stays_in_first_stage(self):
        handoff = json.loads(self.handoff.read_text())
        handoff["basic_recheck"] = "../recheck.json"
        self.handoff.write_text(json.dumps(handoff))
        names = ["chr_idle", "chr_run", "chr_jump", "squat_to_stand", "chr_roll_dodge", "Run to jump"]
        receipt = self.root / "recheck.json"
        proof = self.root / "primary-review.json"
        proof.write_text("{}")
        record = {"assets": self.sha, "clips": {
            name: {"status": "複驗中", "evidence": [proof.name]} for name in names}}
        receipt.write_text(json.dumps(record))
        generate(self.card, self.out, self.handoff)
        self.assertIn("最新候選版主驗收", (self.out / FILES[0]).read_text(encoding="utf8"))
        self.assertNotIn("最新候選版主驗收", (self.out / FILES[1]).read_text(encoding="utf8"))
        proof.unlink()
        with self.assertRaisesRegex(ValueError, "Missing recheck evidence"):
            generate(self.card, self.out, self.handoff)
        proof.write_text("{}")
        record["assets"]["full.glb"] = "0" * 64
        receipt.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            generate(self.card, self.out, self.handoff)

    def test_formal_summary_and_independent_schedule(self):
        self.data["work_units"] = {"run": {"members": {"motion/chr_run": {"status": "通過"}}}}
        self.card.write_text(json.dumps(self.data))
        generate(self.card, self.out, self.handoff)
        basic, ext = [(self.out / n).read_text(encoding="utf8") for n in FILES]
        self.assertIn("| 跑步 | chr_run | 通過 |", basic)
        self.assertIn("| Run to jump | 待驗 |", basic)
        self.assertIn("第二梯次未啟動", ext)
        self.assertIn("1 個已交付擴充片段待排", ext)
        self.assertIn("1 個已指定片段待交付", ext)
        hand = json.loads(self.handoff.read_text())
        hand["schedule"] = {"extended": "進行中"}
        self.handoff.write_text(json.dumps(hand))
        generate(self.card, self.out, self.handoff)
        self.assertIn("第二梯次進行中", (self.out / FILES[1]).read_text(encoding="utf8"))

    def test_body_verdict_needs_three_criteria_and_evidence(self):
        proof = self.root / "body.mp4"
        proof.touch()
        record = {"natural": "通過", "coordinated": "通過", "continuous": "待修", "evidence": [proof.name]}
        self.data["body_review"] = {"pet_xs": record}
        self.card.write_text(json.dumps(self.data))
        generate(self.card, self.out, self.handoff)
        basic = (self.out / FILES[0]).read_text(encoding="utf8")
        self.assertIn("| pet_xs | 通過 | 通過 | 待修 | 待修 |", basic)
        self.assertIn("其他動作骨架通過 0/2", basic)
        proof.unlink()
        with self.assertRaisesRegex(ValueError, "Missing body playback evidence"):
            generate(self.card, self.out, self.handoff)

    def test_binding_fails_before_publication(self):
        (self.root / "lod.glb").write_bytes(b"stale")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            generate(self.card, self.out)
        self.assertFalse(self.out.exists())

    def test_native_readback_and_mixed_transition(self):
        blend = self.root / "model.blend"
        blend.write_bytes(b"native model")
        expected = hashlib.sha256(blend.read_bytes()).hexdigest()
        self.data["assets"][blend.name] = expected
        self.card.write_text(json.dumps(self.data))
        (self.handoff.parent / "readback.json").write_text("{}")
        self.handoff.write_text(json.dumps({"native": {blend.name: {"sha256": expected,
            "clips": ["chr_run", "jump_to_pet"], "evidence": ["readback.json"]}},
            "transitions": {"jump_to_pet": ["chr_jump", "pet_xs"]}}))
        generate(self.card, self.out, self.handoff)
        basic, extended = [(self.out / k).read_text(encoding="utf8") for k in FILES]
        self.assertIn("model.blend　有片段", basic)
        self.assertIn("| jump_to_pet | 待驗 | 待驗 | 待驗 | 待驗 |", basic)
        self.assertIn("### jump_to_pet", extended)
        self.assertIn("../handoff/readback.json", extended)


if __name__ == "__main__":
    unittest.main()


