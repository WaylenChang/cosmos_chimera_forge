"""Exercise the Amemori handoff guards without changing the archived rooms."""

import shutil
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import stage_strap76 as stage
from check_strap76 import ROUTE, capture, contacts, motion_metrics, verify_receipt


class StrapChecks(unittest.TestCase):
    def test_independent_receipts(self):
        good = {
            ROUTE: stage.pins[stage.model],
            "studio.js": stage.evidence["strap76/studio.js"],
        }
        verify_receipt(good, False)
        for key, wrong in [
            (ROUTE, "stale-63c"),
            ("studio.js", stage.pins["studio.js"]),
            ("studio.js", stage.evidence["strap75/studio.js"]),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify_receipt({**good, key: wrong}, False)

    def test_missing_frame_and_rigid_translation(self):
        frames = [
            dict(frame=i, time=i / 30, tracks=np.full((2, 61, 2, 3), i).tolist())
            for i in range(3)
        ]
        with self.assertRaisesRegex(ValueError, "frames"):
            motion_metrics(frames[::2], 2 / 30)
        with self.assertRaisesRegex(ValueError, "chord"):
            motion_metrics(frames, 2 / 30)
        for band in range(2):
            for edge in range(2):
                frames[2]["tracks"][band][15][edge][0] += 20
        self.assertEqual(motion_metrics(frames, 2 / 30)["station"], 15)

    def test_inner_sheet_and_bad_count(self):
        sample = [1, [532], [[532, 0, 0, 0]]]
        frame = {"frame": 8, "results": {"Shoulder strap/Lapel": sample}}
        self.assertEqual(contacts([frame])[0]["first_vertex_rows"], [15])
        sample[0] = 2
        with self.assertRaises(ValueError):
            contacts([frame])

    def test_refuse_previous_output(self):
        with (
            tempfile.TemporaryDirectory() as temp,
            patch.object(stage, "BASE", Path(temp)),
        ):
            target = stage.BASE / "strap76_repeat"
            target.mkdir()
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            with self.assertRaises(FileExistsError):
                stage.fresh(target, port)
            with self.assertRaises(ValueError):
                stage.validate_target(stage.BASE / "strap76", port)
            with self.assertRaises(ValueError):
                stage.validate_target(target, 18676)
            self.assertEqual(list(target.iterdir()), [])


@unittest.skipUnless(stage.study.exists(), "Needs local strap76 archive")
class HandoffReplay(unittest.TestCase):
    def test_real_archive(self):
        stage.check_archive()
        data = capture("motion")
        for (_, _, clip), record in data.items():
            if clip == "chr_run":
                self.assertEqual([item["frame"] for item in record["hits"]], [8, 9])
                self.assertEqual(record["frames"], [9, 10])
                self.assertEqual(record["peak_step_mm"], 41.82)
            else:
                self.assertFalse(record["hits"])

    def test_copy_and_stale_player(self):
        with (
            tempfile.TemporaryDirectory() as temp,
            patch.object(stage, "BASE", Path(temp)),
        ):
            target = stage.BASE / "strap76_test"
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            stage.fresh(target, port)
            self.assertEqual(stage.verify_copy(target.name), (target, port))
            for label in ("final", "motion"):
                (target / label).mkdir()
                for file in ("served.json", "amemori_sumiha.json", "rows.jsonl"):
                    shutil.copyfile(stage.study / label / file, target / label / file)
                self.assertEqual(capture(label, room=target), capture(label))
            (target / "motion" / "amemori_sumiha.json").write_bytes(b"[]")
            with self.assertRaisesRegex(ValueError, "catalog"):
                capture("motion", room=target)
            (target / "studio.js").write_bytes((stage.rain / "studio.js").read_bytes())
            with self.assertRaisesRegex(ValueError, "studio.js drift"):
                stage.verify_copy(target.name)


if __name__ == "__main__":
    unittest.main()
