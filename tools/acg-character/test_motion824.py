"""Check the event shape and the arm screens on the reopened 824G receipts."""

import unittest
import json
from pathlib import Path
import numpy as np
from motion824_clock import phase, _sample
from motion824_heavy import profile as heavy
from motion824_blades import profile as blades
from motion824_ranged import profile as ranged

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion824/824g"


def receipt(key):
    return json.loads((OUT / (key + ".json")).read_text(encoding="utf8"))


class Motion824(unittest.TestCase):
    def test_clock(self):
        for hits in [[14], [12, 12, 15], [10, 11, 15, 20]]:
            t = np.arange(0, 24.01, 0.005)
            u = phase(t, hits, 7, dict(end=24, drive=0.45, brake=0.45))
            self.assertTrue(np.all(np.diff(u) > 0))
            self.assertTrue(np.array_equal(u[:1601], t[:1601]))
            self.assertTrue(np.array_equal(u[-201:], t[-201:]))
            for hit in hits:
                self.assertEqual(u[hit * 200], hit)
        time = phase(np.arange(25), [14], 7, dict(end=24, drive=0.36, brake=0.36))
        self.assertGreater(time[14] - time[13], 1)
        self.assertLess(time[15] - time[14], 1)
        q = np.tile([0.0, 0.0, 0.0, 1.0], (25, 1))
        q[::2] *= -1
        self.assertTrue(np.allclose(np.abs(_sample(q, time, True)[:, 3]), 1))

    def test_release_and_exceptions(self):
        for k, r in [
            ("chr_atk_bow_line", dict(family="mobile", mode="attack", stem="bow_line")),
            ("chr_atk_dual_flurry", dict(family="dual", stem="dual")),
            ("chr_atk_spear_2h_whirlwind", dict(family="heavy", stem="spear_2h")),
        ]:
            rows = [
                v
                for module in (heavy, blades, ranged)
                if (v := module(k, r)) is not None
            ]
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["drive"], 0)

    def test_receipts(self):
        report = receipt("report")
        self.assertEqual(
            (report["armed"], report["grips"], report["routes"], report["keys"]),
            (1469, 2022, 668, 34876),
        )
        for key in [
            "reversed",
            "end",
            "pole",
            "cap",
            "both",
            "rev",
            "frame",
            "delta",
            "native",
        ]:
            self.assertFalse(report[key], key)
        arms = receipt("arms")
        self.assertEqual(len(arms), 1469)
        for k, row in arms.items():
            for side in ["Left", "Right"]:
                self.assertLess(row[side]["end"], 0, k)
                self.assertLessEqual(row[side]["pole"], 0, k)
                self.assertLess(row[side]["cap"], 0, k)
        self.assertFalse(receipt("props")["review"])
        self.assertFalse(receipt("directions")["directionFlags"])
        pulses = receipt("clock")
        self.assertEqual(len(pulses), 519)
        for k, r in pulses.items():
            t = np.arange(r["samples"]) * (r["end"] / (r["samples"] - 1))
            u = phase(t, r["events"], r["cut"], r["profile"])
            self.assertTrue((np.diff(u) > 0).all(), k)
            self.assertTrue(np.array_equal(u[t <= r["cut"] + 1], t[t <= r["cut"] + 1]))
            self.assertTrue(set(r["events"]).issubset(u))
            if "airborne" in r:
                extra = r["airborne"]
                x = phase(t, extra["events"], extra["cut"], extra["profile"])
                self.assertTrue(np.all(np.diff(x) > 0))
                self.assertTrue(np.array_equal(x[t <= 20], t[t <= 20]))
                self.assertTrue(np.array_equal(x[t >= 30], t[t >= 30]))
        middle = receipt("midpoints")
        self.assertEqual(middle["samples"], 384700)
        self.assertTrue(all(v[0] <= 0 and v[2] < 0 for v in middle["rows"].values()))
        impact = receipt("impact")
        self.assertEqual(len(impact["before"]), 105)
        for k, a in impact["before"].items():
            b = impact["after"][k]
            self.assertTrue(
                np.allclose(a["position"], b["position"], rtol=0, atol=1e-8)
            )
            self.assertGreater(b["mps"][2], a["mps"][2], k)
            self.assertLess(b["mps"][3], a["mps"][3], k)
