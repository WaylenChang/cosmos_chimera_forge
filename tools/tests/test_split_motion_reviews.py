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


