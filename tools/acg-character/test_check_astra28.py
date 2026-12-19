"""Exercise Review28 diagnostics without Chrome or the local art archive."""
import unittest

from check_astra28 import FRAMES, GUIDES, HEAD, LOW, RAIN, motion, shots


def ledger(role):
    return [dict(style=style, clip=clip, frames=count, faces=36981 if role == RAIN else 0,
                 error=0, renderError=0, cuff=0, drift=0, reset=0, peak={"hair": 2},
                 travel={"hair": 1}, bend=dict.fromkeys(GUIDES[role], 2))
            for style in ("original", "alternate") for clip, count in FRAMES.items()]


def camera(role):
    return [dict(tag=t, clip="run" if t == "lowRun" else "idle",
                 clock=.25 if t == "lowRun" else .3, visible=["body"], body=100,
                 dir=[0, 0, 1], outfit=[["pack", "off"],
                     ["bottoms", "alternate" if t == "lowAlt" else "original"],
                     ["hat", "original" if t == "hat" and role != "roen" else "off"]])
            for t in HEAD + (LOW if role == RAIN else ())]


class Review28Tests(unittest.TestCase):
    def test_controls(self):
        for role in GUIDES:
            self.assertEqual(motion(role, ledger(role)), 374)
            shots(role, camera(role), camera(role))

    def test_moving_board_and_missing_guide(self):
        for bend in ({}, dict.fromkeys(GUIDES["roen"], 0)):
            rows = ledger("roen")
            rows[2].update(bend=bend, travel={"hair": 5, "LeftTape": 40})
            with self.assertRaises(ValueError):
                motion("roen", rows)

    def test_invalid_measurements(self):
        for key, value in (("faces", 36980), ("drift", .01), ("reset", .01),
                           ("error", float("nan")), ("renderError", .02), ("cuff", -.1)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                rows = ledger(RAIN)
                rows[-1][key] = value
                motion(RAIN, rows)

    def test_repeated_clip(self):
        rows = ledger(RAIN)
        rows[-1] = rows[0]
        with self.assertRaises(ValueError):
            motion(RAIN, rows)

    def test_stale_camera(self):
        rows = camera(RAIN)
        rows[-1]["dir"] = [1, 0, 0]
        with self.assertRaises(ValueError):
            shots(RAIN, camera(RAIN), rows)

    def test_both_captures_silently_default(self):
        rows = camera(RAIN)
        rows[-3]["outfit"][1][1] = "original"
        with self.assertRaises(ValueError):
            shots(RAIN, rows, rows)
