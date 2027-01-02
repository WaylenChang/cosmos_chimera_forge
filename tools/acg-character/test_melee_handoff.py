"""Synthetic motion and parry regressions. No local actors or browser required."""
import unittest

from check_melee_handoff import check_beats, check_pair, peaks, support, unique


class MeleeChecks(unittest.TestCase):
    def test_actor_aliases(self):
        records = [dict(stem="spear", name="idle"), dict(stem="staff", name="idle")]
        self.assertEqual(len(unique(records, "stem", "name")), 2)
        with self.assertRaises(ValueError):
            unique(records + records, "stem", "name")

    def test_primary_marker_cannot_hide_skipped_accents(self):
        clips = dict(series=dict(beats=[64, 512, 569], event=dict(tick=512), frames=641))
        link = dict(combo=True, attack="series", target="series", depart=580, resume=37)
        check_beats(dict(clips, join=link))
        for bad in (dict(resume=501), dict(depart=520), dict(resume=64),
                    dict(depart=569), dict(depart=640)):
            with self.assertRaises(ValueError):
                check_beats(dict(clips, join=dict(link, **bad)))

    def test_native_tick_groups_ignore_midpoints(self):
        frames = []
        for t, value in enumerate((0, 0, 0, 0.02, 0, 0, 0, 0, 0.021)):
            row = {"J_" + joint + axis: 0 for joint in
                   ("rearElbow", "rearWrist", "guideElbow", "guideWrist") for axis in "XYZ"}
            row["J_rearWristX"] = value
            row["J_armD3Mm"] = (0, 20, 60, 60, 20, 0, 21, 0, 0)[t]
            frames.extend([row, {"J_rearWristX": 10}])
        self.assertEqual(peaks(frames[:-1], "J"), [(1, 4, 2), (6, 6, 6)])
        frames[4]["J_armD3Mm"] = 0
        with self.assertRaisesRegex(ValueError, "D3 disagreement"):
            peaks(frames[:-1], "J")

    def test_both_support_masks(self):
        row = {v + "_" + side + col: 1 for v in "JK" for side in ("left", "right")
               for col in ("Loaded", "DriftMm", "OldMaskMm")}
        row["tick"] = 19.5
        case = dict(case="34", jSlipMm=1, kSlipMm=1, fixedSlipMm=1)
        self.assertEqual(support([row], case), 0)
        self.assertEqual(support([dict(row, J_leftLoaded=0)], case), 1)
        for bad in (dict(K_leftLoaded=0), dict(K_rightOldMaskMm=2), dict(K_leftDriftMm=2)):
            with self.assertRaises(ValueError):
                support([dict(row, **bad)], case)

    def test_delay_changes_only_a_confirmed_parry(self):
        old = dict(gap=0, offset=0, outcome="parry", second="hit", decision=1, freeze=0.1,
                   stopped=0, wall=1, at=dict(local=57.6, hit=None))
        hit = dict(frame=58.5, pos=[1, 0, 0])
        new = dict(old, at=dict(local=58.5, hit=hit["pos"]), hits=[hit], wall=1.0075)
        check_pair(old, new)
        for bad in (dict(wall=1), dict(freeze=0.08), dict(second="miss"), dict(outcome="block"),
                    dict(at=dict(local=58.5, hit=[0, 0, 0]))):
            with self.assertRaises(ValueError):
                check_pair(old, dict(new, **bad))
        miss = dict(old, outcome="miss", gap=0.45, hits=[hit], freeze=0)
        check_pair(miss, miss.copy())
        with self.assertRaises(ValueError):
            check_pair(miss, dict(miss, wall=1.0075))


if __name__ == "__main__":
    unittest.main()
