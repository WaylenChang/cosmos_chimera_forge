"""Run without the project archives, browser or private motion inputs."""
import json
import struct
import unittest

from check_poles_handoff import check_take, digest, check_cut, check_grip, check_routes, check_sources


class PoleChecks(unittest.TestCase):
    def test_windows_and_wrong_destination(self):
        clips = {name: dict(event=dict(tick=6), frames=14) for name in ("a", "b")}
        link = dict(combo=True, attack="a", target="b", depart=8, resume=3)
        check_cut("join", link, "a", "b", clips)
        for change in [dict(depart=6), dict(depart=13), dict(resume=0), dict(resume=6),
                       dict(target="a"), dict(combo=False)]:
            with self.assertRaises(ValueError):
                check_cut("join", link | change, "a", "b", clips)

    def test_unreachable_connector(self):
        take = dict(id="id", route="advance", start="low", end="low",
                    event=dict(tick=6), frames=14)
        join = dict(transition=True, combo=True, attack="a", target="a", depart=8, resume=3)
        table = {"a": {"a": "join"}}
        check_routes({"a": take, "join": join}, table, {"a"})
        with self.assertRaisesRegex(ValueError, "Unreachable"):
            check_routes({"a": take, "join": join, "duplicate": join}, table, {"a"})

    def test_sliding_hand_does_not_excuse_tail_drift(self):
        clip = dict(route="atk_front", method="release", frames=3, id="front", guideOpen=[0, 1, 0])
        report = dict(rearCmRange=[7.2, 7.2], release=dict(clearMm=90))
        check_grip("spear_2h", clip, report)
        with self.assertRaises(ValueError):
            check_grip("spear_2h", clip, report | dict(rearCmRange=[7.2, 19]))
        with self.assertRaises(ValueError):
            check_grip("spear_2h", clip | dict(guideOpen=[0, 1, 1]), report)

    def test_filename_cannot_certify_a_take(self):
        payload = json.dumps(dict(nodes=[{}] * 67, animations=[dict(name="Golf_Drive")])).encode()
        data = struct.pack("<4sIII4s", b"glTF", 2, len(payload) + 20, len(payload), b"JSON") + payload
        check_take(data, "Golf_Drive", digest(data))
        with self.assertRaisesRegex(ValueError, "Embedded take"):
            check_take(data, "Scythe_Reap", digest(data))

    def test_reference_only_and_wrong_embedded_take(self):
        track = dict(pack="Mesh2Motion", license="CC0-1.0", sha256="sample", clock=[0, 1],
                     name="Spear_Thrust", file="spear.glb")
        motion = dict(tracks=[track], video=None)
        clip = dict(id="stab", frames=2, motion=motion)
        row = dict(inputHashes="sample", movieInput="", timingReferenceOnly="rush")
        self.assertEqual(check_sources(clip, motion, row), ({"sample"}, 0))
        with self.assertRaisesRegex(ValueError, "movie"):
            check_sources(clip, motion, row | dict(movieInput="rush"))
        for change in [dict(name="Greatsword"), dict(clock=[])]:
            with self.assertRaises(ValueError):
                check_sources(clip | dict(motion=motion | dict(tracks=[track | change])), motion, row)


if __name__ == "__main__":
    unittest.main()
