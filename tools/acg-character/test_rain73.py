"""Offline regression tests for wardrobe handoff checks."""
from base64 import b64encode
from copy import deepcopy
import json
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
import unittest

import verify_rain73 as v
from stage_rain73 import COMMON, EXTRA, stage


class Checks(unittest.TestCase):
    def test_sample_keys_and_names(self):
        with TemporaryDirectory() as folder:
            file = Path(folder) / "audit.jsonl"
            row = [0, "idle", "0.4", {}]
            for data in ([row], [], [row, row], [[0, "run", "0.4", {}]], [[0, "idle", "0", {}]]):
                file.write_text("".join(json.dumps(r) + "\n" for r in data))
                if data == [row]:
                    self.assertEqual(len(v.rows(file, [[0, "idle"]])), 1)
                else:
                    with self.assertRaises(ValueError):
                        v.rows(file, [[0, "idle"]])
        self.assertEqual(v.phases(94, 72) - v.phases(94, 73), {"1"})
        self.assertEqual(v.phases(94, 73) - v.phases(94, 72), {"0.99"})

    def test_new_hits_even_when_total_falls(self):
        data = {i: {k: 0 for fields in v.GROUPS.values() for k in fields} for i in range(2)}
        other = deepcopy(data)
        data[0]["Left sleeve"] = 100
        other[1]["Right sleeve"] = 1
        self.assertEqual(next(v.compare(data, other)), ("sleeve", 1, 1, 1, 1, 100, 1))
        for bad in (-1, 1.2, None, True):
            other[1]["Right sleeve"] = bad
            with self.assertRaises(ValueError):
                list(v.compare(data, other))
        del other[1]["Right sleeve"]
        with self.assertRaises(ValueError):
            list(v.compare(data, other))

    def test_matrix_padding(self):
        def frame(raw):
            return {"name": "idle", "frames": {"0.4": {"bones": b64encode(raw).decode()}}}
        raw = bytes(65536)
        v.check_frames(frame(raw), frame(raw), "idle", 92)
        for invalid in (raw[:-1], bytes(64), b"x" + raw[1:]):
            with self.assertRaises(ValueError):
                v.check_frames(frame(raw), frame(invalid), "idle", 92)
        with self.assertRaises(ValueError):
            v.check_frames(frame(bytes(64)), frame(bytes(64)), "idle", 92)

    def test_stale_morph(self):
        p = dict(attributes=dict(POSITION=0), targets=[dict(POSITION=1)])
        model = dict(meshes=[dict(primitives=[p])], accessors=[dict(count=10), dict(count=9)])
        with self.assertRaises(ValueError):
            v.check_attributes(model)

    def test_new_room(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for version in EXTRA:
                for name in COMMON + EXTRA[version]:
                    (root / name).write_text(str(18600 + version))
                dest = root / str(version)
                with socket.socket() as sock:
                    sock.bind(("127.0.0.1", 0))
                    port = sock.getsockname()[1]
                stage(root, dest, version, port)
                self.assertEqual((dest / "start.py").read_text(), str(port))
                self.assertFalse((dest / v.MODEL).exists())
                with self.assertRaises(FileExistsError):
                    stage(root, dest, version, port)
                (root / "start.py").write_text("changed")
                with self.assertRaises(ValueError):
                    stage(root, root / "unused", version, port)
                self.assertFalse((root / "unused").exists())


if __name__ == "__main__":
    unittest.main()
