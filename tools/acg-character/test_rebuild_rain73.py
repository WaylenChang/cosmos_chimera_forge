"""Integration test using verified local inputs. Only temporary copies are built."""
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from stage_rain73 import MODEL, digest, stage, verify


class Rebuild(unittest.TestCase):
    def test_rebuild(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for study in (72, 73):
                source = verify(study)
                dest = root / source.name
                with socket.socket() as sock:
                    sock.bind(("127.0.0.1", 0))
                    port = sock.getsockname()[1]
                stage(source, dest, study, port)
                if study == 73:
                    subprocess.run([sys.executable, "-B", "apply73.py"], cwd=dest, check=True)
                    self.assertEqual(digest(dest / "studio.js"), digest(source / "studio.js"))
                subprocess.run([sys.executable, "-B", "build.py"], cwd=dest, check=True)
                self.assertEqual(digest(dest / MODEL), digest(source / MODEL))


if __name__ == "__main__":
    unittest.main()
