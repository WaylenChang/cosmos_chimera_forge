"""Exercise rollback checks without a real room or browser."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import resume_tailor as resume


class ResumeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "stage.json").write_text(json.dumps({"port": resume.PORT}))
        self.files = {"studio.js": b"control"}
        self.hashes = {"studio.js": hashlib.sha256(b"control").hexdigest()}
        for role in resume.ROLES:
            self.files[role + ".glb"] = role.encode()
            self.hashes[role + "-astra_fit.glb"] = hashlib.sha256(role.encode()).hexdigest()
        for name, data in self.files.items():
            (self.root / name).write_bytes(data)
        for folder in ("final30", "final60", "others"):
            (self.root / folder).mkdir()
            (self.root / folder / "served.json").write_text(json.dumps(self.hashes))
        self.enterContext(patch.object(resume, "ROOM", self.root))
        self.enterContext(patch.object(resume.control, "check"))
        self.enterContext(patch.object(resume, "live_digest", self.hashes.__getitem__))

    def test_live(self):
        with patch("builtins.print") as output:
            resume.verify(self.files, True)
        self.assertIn("18381/character-skill-demo.html", output.call_args_list[0].args[0])

    def test_stale_model(self):
        (self.root / "roen.glb").write_bytes(b"wrong")
        with self.assertRaisesRegex(ValueError, "roen.glb"):
            resume.verify(self.files)

    def test_missing_model_receipt(self):
        (self.root / "final60" / "served.json").write_text(json.dumps({"studio.js": self.hashes["studio.js"]}))
        with self.assertRaisesRegex(ValueError, "final60.*amemori"):
            resume.verify(self.files)

    def test_wrong_live_studio(self):
        self.hashes["studio.js"] = "stale"
        with self.assertRaisesRegex(ValueError, "Wrong live build: studio"):
            resume.verify(self.files, True)
