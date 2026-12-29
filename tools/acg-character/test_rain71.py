"""Failure cases for local fitting verification. No browser, server or Art required."""
from copy import deepcopy
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import verify_rain71 as audit
from stage_rain71 import INPUTS, stage


def candidate():
    return dict(subject=audit.SUBJECT, version="astra_fit", path=audit.ROUTE,
                references=[dict(path=f"{audit.SUBJECT}_01_portrait_{v}.png") for v in audit.VIEWS])


class Checks(unittest.TestCase):
    def test_reference_contract(self):
        item = candidate()
        self.assertEqual(len(audit.reference_paths([item])), 4)
        for entries in ([], [item, item], [dict(item, path="other.glb")]):
            with self.assertRaises(ValueError):
                audit.reference_paths(entries)
        refs = item["references"]
        for invalid in ([], refs[:-1], refs[:-1] + refs[:1], refs + [dict(path="legacy.png")]):
            with self.assertRaises(ValueError):
                audit.reference_paths([dict(item, references=invalid)])

    def test_misassigned_attachment(self):
        groups = [str(i) for i in range(22)]
        owners = {f"mesh{i}": groups[i % 22] for i in range(473)}
        parts = {g: {"names": [name for name in owners if owners[name] == g]} for g in groups}
        audit.check_parts(groups, owners, parts)
        parts["1"]["names"].append(parts["0"]["names"].pop())
        with self.assertRaises(ValueError):
            audit.check_parts(groups, owners, parts)

    def test_source_drift(self):
        src = dict(animations=[1], skins=[2], accessors=[], bufferViews=[], meshes=[0]*1178, nodes=[])
        for key in ("skins", "animations", "meshes", "buffer"):
            changed = deepcopy(src)
            if key != "buffer":
                changed[key][-1] = 99
            with self.assertRaises(ValueError):
                audit.check_model((src, b"a"), (changed, b"b" if key == "buffer" else b"a"))

    def test_live_wrong_bytes(self):
        with patch.object(audit, "served", side_effect=[b'{"candidates":[]}', b"wrong"]), \
             patch.object(audit, "reference_paths", return_value=[]), patch.object(audit, "digest", return_value="expected"):
            with self.assertRaisesRegex(ValueError, "Live mismatch"):
                audit.check_live(12345, Path("."))

    def test_stage_isolation(self):
        with TemporaryDirectory() as root:
            src = Path(root)
            for name in INPUTS:
                (src / name).write_text("Sumiha71.blend "*2 if name == "editable.py" else "18671")
            dest = src / "copy"
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                sock.listen()
                port = sock.getsockname()[1]
                with self.assertRaises(OSError):
                    stage(src, dest, port)
                self.assertFalse(dest.exists())
            stage(src, dest, port)
            self.assertEqual((dest / "start.py").read_text(), str(port))
            (dest / "build.py").write_text("edited")
            with self.assertRaises(FileExistsError):
                stage(src, dest, port)
            self.assertEqual((src / "build.py").read_text(), "18671")
            self.assertEqual((dest / "build.py").read_text(), "edited")


if __name__ == "__main__":
    unittest.main()
