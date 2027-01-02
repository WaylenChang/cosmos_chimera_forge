"""Offline failure cases for the greatsword review handoff."""
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from check_greatsword_handoff import (catalog_ids, check_pose, glb, route_steps, summarize,
                                      verify_bundle, verify_identity)


def metrics(value=1., peak=.1):
    return {"mm": [value, 0.], "peak": [peak, 0.]}


def scores(before=4., after=1., peak=.1):
    return {"parent": metrics(before), "fixed": metrics(2.), "contact": metrics(after, peak)}


def pose():
    return dict(scores(), samples=21, floorMm=2., bodyMm=1., limbs={}, contacts={},
                grip=[0., .4], edge=1.)


class TestReview(unittest.TestCase):
    def test_stale_player_and_unchanged_parent(self):
        meta = dict(revision=10, rate=120, motionParent="r9")
        report = dict(parent="r9", sha256="r10")
        player = dict(sha256="r10", duel=dict(sha="r10"))
        verify_identity("r10", "r9", meta, report, player, "r10")
        for parent, expected in [("r10", "r10"), ("r9", "new")]:
            with self.assertRaises(ValueError):
                verify_identity("r10", parent, meta, report, player, expected)
        player["duel"]["sha"] = "old"
        with self.assertRaisesRegex(ValueError, "mismatched"):
            verify_identity("r10", "r9", meta, report, player, "r10")

    def test_duplicate_ids_with_correct_count(self):
        ids = [f"chr_atk_sword_2h_{k}" for k in range(40)]
        self.assertEqual(len(catalog_ids(dict(actions=ids, combo=ids))), 40)
        ids[-1] = ids[0]
        with self.assertRaises(ValueError):
            catalog_ids(dict(actions=ids, combo=ids))

    def test_native_pass_masks_interpolated_peak(self):
        row = dict(scores(), interpolated=scores(peak=.7))
        with self.assertRaisesRegex(ValueError, "interpolated"):
            summarize({"jump": row}, {"jump"}, True)

    def test_smaller_average_can_hide_a_regression(self):
        rows = {"a": dict(interpolated=scores(12., 1.)),
                "b": dict(interpolated=scores(2., 2.2))}
        old, fixed, new, _, worse = summarize(rows, set(rows))
        self.assertLess(new, old)
        self.assertNotEqual(fixed, new)
        self.assertEqual(worse, [("b", .2)])

    def test_zero_slip_does_not_prove_transfer(self):
        clip = dict(frames=11, combo=True)
        row = dict(pose(), contact=metrics(0., 0.), weight=[.4, .65], doubleMm=1.)
        check_pose("link", clip, row)
        for change in [dict(weight=[.2, .4]), dict(doubleMm=14.), dict(bodyMm=-.1),
                       dict(samples=11), dict(limbs={"hand/knee": [5]}),
                       dict(contacts={"forearm/guard": [3]}), dict(grip=[0., 2.])]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_pose("link", clip, dict(row, **change))

    def test_route_names_and_spin_phases(self):
        def attack(route, start="low", end="high"):
            return dict(route=route, id="chr_" + route, start=start, end=end, event={"tick": 120})

        clips = {"attack": attack("atk_sweep_r"),
                 "loop": attack("atk_whirlwind_loop", "spin", "spin"),
                 "start": attack("atk_whirlwind_start", end="spin"),
                 "finish": attack("atk_whirlwind_finish", start="spin"),
                 "enter": dict(transition=True, depart=170, resume=60),
                 "exit": dict(transition=True, depart=144, resume=78)}
        table = {"attack": {"start": "enter"}, "finish": {"attack": "exit"}}
        steps = route_steps(clips, table, ["atk_sweep_r", "loop", "loop", "chr_atk_sweep_r"])
        self.assertEqual(len(steps), 5)
        self.assertIn("depart 170, resume 60", steps[0])
        self.assertIn("loop -> loop", steps[2])
        self.assertIn("strike 42 ticks", steps[-1])
        with self.assertRaisesRegex(ValueError, "Unknown attack"):
            route_steps(clips, table, ["enter", "attack"])

    def test_loaded_recovery(self):
        clip = dict(frames=11, route="atk_jump", landing=dict(push=1, touch=4, absorb=6))
        land = dict(ticks=[1, 4, 6], bothDown=5, pelvisMm=[650, 550], kneeDeg=[[60, 70], [90, 95]])
        row = dict(pose(), landing=land, recovery=dict(lift=[7, 9], leftShare=[.42, .62]))
        check_pose("jump", clip, row)
        for change in [dict(bothDown=7), dict(pelvisMm=[500, 600]),
                       dict(kneeDeg=[[60, 70], [80, 65]]), dict(ticks=[1, 3, 6])]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_pose("jump", clip, dict(row, landing=dict(land, **change)))
        row["recovery"]["leftShare"] = [.6, .45]
        with self.assertRaisesRegex(ValueError, "solo"):
            check_pose("jump", clip, row)

    def test_incomplete_bank_and_stale_zip(self):
        with self.assertRaises(ValueError):
            glb(bytes(24))
        archive = io.BytesIO()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.glb"
            path.write_bytes(b"old")
            with zipfile.ZipFile(archive, "w") as package:
                package.write(path, path.name)
            verify_bundle(archive, [path])
            path.write_bytes(b"new")
            with self.assertRaisesRegex(ValueError, "Stale"):
                verify_bundle(archive, [path])


if __name__ == "__main__":
    unittest.main()
