import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
import compact_review as compact
from quality_gate import adjustment_status, main
from review_iterations import stop_reason


class ShortReview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        change = patch.object(compact, "CURRENT", root)
        change.start()
        self.addCleanup(change.stop)
        self.root = root / "hero"
        self.qa = self.root / "qa"
        self.qa.mkdir(parents=True)
        self.path = self.qa / "review.json"
        candidate = self.root / "candidate"
        candidate.mkdir()
        for name in ("hero.blend", "hero.glb", "texture.png"):
            (candidate / name).write_text(name)
        for name in ("reference.png", "overall.png", "worst.jpg", "technical.json", "playback.mp4"):
            (self.qa / name).write_text(name)

    def run_gate(self, *args):
        with patch.object(sys, "argv", ["gate", *map(str, args)]), contextlib.redirect_stdout(io.StringIO()) as out:
            with contextlib.redirect_stderr(out):
                code = main()
        self.output = out.getvalue()
        return code

    def prepare(self, scope="look"):
        self.assertEqual(self.run_gate("review", "hero", "--prepare", scope), 0, self.output)
        self.card = compact.read(self.path)
        self.card.update(reviewer="test reviewer", coverage="full")
        for key, row in self.card["review"].items():
            row.update(result="pass", note="comparison for " + key)
        self.save()

    def save(self):
        self.path.write_text(json.dumps(self.card), encoding="utf8")

    def test_original_speed_is_separate(self):
        self.prepare("motion")
        self.card["motion_checks"].update(body_crossings=0, wrist_violations=0, finger_faults=0,
                                          held=False, wrist_reference="rest vs. walk", switches="walk to run",
                                          mesh="evaluated", loadouts="unarmed gait")
        self.save()
        self.assertEqual(self.run_gate("review", "hero", "--release"), 1)
        self.assertIn("playback=待驗", self.output)
        self.assertIn("技術 通過", self.output)
        self.card["review"]["playback"]["watched_1x"] = True
        self.save()
        self.assertEqual(self.run_gate("review", "hero", "--release"), 0)

    def test_motion_evidence_and_grip_exception(self):
        self.prepare("motion")
        self.card["review"]["playback"]["watched_1x"] = True
        self.save()
        self.assertEqual(self.run_gate("review", "hero"), 1)
        checks = self.card["motion_checks"]
        checks.update(held=True, wrist_reference="arm calibration A", switches="sword to shield at 0.42s",
                      loadouts="sword and shield", mesh="evaluated", finger_exceptions=1)
        for key in compact.MOTION_CHECKS + compact.HELD_CHECKS:
            checks[key] = 0
        self.save()
        self.assertEqual(self.run_gate("review", "hero", "--release"), 1)
        checks["exception_evidence"] = "technical #3 right index pad on grip during hold"
        self.save()
        self.assertEqual(self.run_gate("review", "hero", "--release"), 0, self.output)
        for key in compact.MOTION_CHECKS + compact.HELD_CHECKS:
            with self.subTest(key=key):
                checks[key] = 1
                self.save()
                self.assertEqual(self.run_gate("review", "hero"), 1)
                self.assertIn("待修", self.output)
                checks[key] = 0
        for key, bad in [("mesh", "proxy"), ("switches", ""), ("held", False),
                         ("wrist_reference", ""), ("finger_exceptions", -1), ("grip_faults", False)]:
            with self.subTest(key=key):
                old, checks[key] = checks[key], bad
                self.save()
                self.assertEqual(self.run_gate("review", "hero"), 1)
                self.assertIn("待驗", self.output)
                checks[key] = old

    def test_local_and_full(self):
        self.prepare()
        self.card["coverage"] = "local"
        self.save()
        self.assertEqual(self.run_gate("review", "hero"), 0)
        self.assertEqual(self.run_gate("review", "hero", "--release"), 1)
        self.card["review"]["overall"]["note"] = " "
        self.save()
        self.assertEqual(self.run_gate("review", "hero"), 1)
        self.card["review"].pop("overall")
        self.save()
        self.assertEqual(self.run_gate("review", "hero"), 2)

    def test_candidate_and_proof_changes_invalidate(self):
        self.prepare()
        self.assertEqual(self.run_gate("review", "hero", "--prepare", "look"), 2)
        for p in [self.qa / "overall.png", self.root / "candidate/texture.png"]:
            old = p.read_bytes()
            p.write_text("new")
            self.assertEqual(self.run_gate("review", "hero"), 2)
            p.write_bytes(old)
        self.assertEqual(self.run_gate("review", "../hero"), 2)

    def test_second_candidate_and_recycled_evidence(self):
        self.prepare()
        candidate = self.root / "candidate"
        (candidate / "old.glb").write_bytes(b"old")
        self.assertEqual(self.run_gate("review", "hero", "--prepare", "look"), 2)
        (candidate / "old.glb").rename(self.qa / "old.glb")
        (candidate / "hero.glb").write_bytes(b"revision")
        self.assertEqual(self.run_gate("review", "hero", "--prepare", "look"), 2)
        (self.qa / "overall.png").write_bytes(b"revision render")
        (self.qa / "technical.json").write_bytes(b"revision report")
        self.assertEqual(self.run_gate("review", "hero", "--prepare", "look"), 0)
        self.assertEqual(self.run_gate("review", "hero"), 1)

    def test_missing_reference(self):
        (self.qa / "reference.png").rename(self.qa / "other.png")
        self.prepare()
        self.assertEqual(self.run_gate("review", "hero", "--release"), 1)

    def test_repair_uses_shared_history(self):
        self.prepare()
        self.card["review"]["overall"].update(result="fail", note="dark face")
        self.card["repair_defects"] = {"overall": {"tone": "dark face"}}
        self.save()
        self.assertEqual(self.run_gate("pre-repair", self.path, "overall", "tone", "1", "--method",
                                      "albedo", "--condition", "front", "--target", "match", "--begin"), 0, self.output)
        self.assertEqual(self.run_gate("record-round", self.path, "overall", "1", "no_improvement",
                                      "--defect", "tone", "--evidence", self.qa / "overall.png",
                                      "--note", "dark", "--alternative", "check shadows"), 0, self.output)
        self.assertEqual(len(compact.read(self.qa / "adjustment-rounds.json")), 1)

    def test_historical_four_rounds_are_readable_but_stopped(self):
        rounds = [dict(item="overall", defect="tone", round=str(i), result="no_improvement",
                       evidence="old", method="tone") for i in range(4)]
        self.assertTrue(adjustment_status(rounds)["overall"]["defects"]["tone"]["skip"])
        self.assertIsNotNone(stop_reason(dict(item="overall", defect="tone"), rounds))
