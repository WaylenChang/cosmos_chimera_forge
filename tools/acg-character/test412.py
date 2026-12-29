"""Exercise the integrated receipts and watchdog failure path without user alerts."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from focus412 import validate_fit
from deep412 import order_delta
from stage412 import ROOM, inputs, release
import watch407


class Receipts(unittest.TestCase):
    def test_fit(self):
        clean = dict(prepared412=1, accepted412=1, retry412=0, pushes412=0, earlyMs412=4)
        validate_fit(clean)
        validate_fit(dict(clean, accepted412=0, retry412=1, pushes412=234))
        for key, value in [
            ("prepared412", 0),
            ("accepted412", 0),
            ("retry412", 1),
            ("pushes412", 1),
            ("pushes412", -1),
            ("earlyMs412", 0),
        ]:
            with self.subTest(key=key), self.assertRaises((RuntimeError, AssertionError, ValueError)):
                validate_fit(dict(clean, **{key: value}))

    def test_order_and_multiplicity(self):
        a = dict(meshes=[["a"], ["b"]], order=[[0, 1], [1, 2], [0, 1]])
        b = dict(meshes=[["b"], ["a"]], order=[[0, 2], [1, 1], [1, 1]])
        self.assertEqual(order_delta(a, b), dict(draws=[3, 3], sameMultiset=True, differentOrder=2))
        b["order"].pop()
        self.assertFalse(order_delta(a, b)["sameMultiset"])

    def test_private(self):
        self.assertNotEqual(ROOM, release.DEST)
        manifest, writes = inputs()
        for name, content in writes.items():
            self.assertEqual(content, (ROOM / name).read_bytes())
        self.assertEqual(
            release.digest(ROOM / "amemori_sumiha.glb"), manifest["inputs"]["amemori_sumiha.glb"]
        )
        self.assertEqual(
            release.digest(release.DEST / "studio.js"), release.MANIFEST["generated"]["studio.js"]
        )

    def test_worker_failure(self):
        with (
            TemporaryDirectory(dir=ROOM) as tmp,
            patch.object(watch407.ctypes, "windll") as win,
            patch.object(watch407.traceback, "print_exc"),
        ):
            folder = Path(tmp)
            watch407.guard(folder, "test", test=True)
            for name in ("alarm.txt", "status.html"):
                self.assertIn("exited (7)", (folder / name).read_text(encoding="utf8"))
            win.user32.MessageBeep.assert_called_once()
            watch407.alarm(folder, "Mock interruption")
            win.user32.MessageBoxW.assert_called_once()


if __name__ == "__main__":
    unittest.main()
