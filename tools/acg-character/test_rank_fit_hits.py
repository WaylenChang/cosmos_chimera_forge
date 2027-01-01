"""Offline regressions for the dressed-scan reader."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from rank_fit_hits import rank

SHA = "a" * 64


class FitHits(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        views = [[0, 0, 1, {"hips": [5, [0] * 3, [1] * 3], "face": [80]}],
                 [180, 0, 2, {"hips": [2, [0] * 3, [1] * 3]}]]
        self.clip = dict(sha256=SHA, size=128, angles=[[0, 0]], clip="chr_run", keys=3, tested=1,
                         peak=dict(hips=5, face=80), results=[[1, 0.2, views]])
        self.summary = dict(sha256=SHA, alternative=False, angles=[[0, 0]], dimensions=[128, 128],
                            opposite_views_included=True, expected_skin=["face"], clips=1,
                            peak_by_clip=dict(rest={}, chr_run=dict(self.clip["peak"])), keys=3, tested=1)
        self.save("rest", dict(self.clip, clip="rest", keys=1, peak={}, results=[[0, 0, []]]))
        self.save("summary", self.summary)
        self.save("chr_run", self.clip)

    def save(self, name, data):
        (self.root / (name + ".json")).write_text(json.dumps(data), encoding="utf-8")

    def test_physical_area_and_sparse_hits(self):
        data = rank(self.root, SHA, "default")
        self.assertEqual(data["coverage"], "sampled")
        self.assertEqual([r[0] for r in data["hits"]], [8])
        self.assertEqual(len(rank(self.root, SHA, "default", "hips", True)["hits"]), 2)

    def test_wrong_outfit_and_candidate(self):
        with self.assertRaisesRegex(ValueError, "outfit"):
            rank(self.root, SHA, "alternate")
        self.save("chr_run", dict(self.clip, sha256="b" * 64))
        with self.assertRaisesRegex(ValueError, "mixed"):
            rank(self.root, SHA, "default")

    def test_duplicate_keys_and_inflated_coverage(self):
        self.save("chr_run", dict(self.clip, results=self.clip["results"] * 2))
        with self.assertRaisesRegex(ValueError, "bad key"):
            rank(self.root, SHA, "default")
        self.save("chr_run", self.clip)
        self.save("summary", dict(self.summary, tested=3))
        with self.assertRaisesRegex(ValueError, "coverage"):
            rank(self.root, SHA, "default")

    def test_stale_peaks(self):
        self.clip["results"][0][2][0][3]["hips"][0] = 3
        self.save("chr_run", self.clip)
        with self.assertRaisesRegex(ValueError, "peak"):
            rank(self.root, SHA, "default")
