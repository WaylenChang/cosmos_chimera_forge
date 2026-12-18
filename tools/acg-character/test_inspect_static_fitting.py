"""Exercise audit failures without modifying a study or launching a browser."""
import unittest
from unittest.mock import patch

import inspect_static_fitting as audit
import check_astra40b as handoff


class FittingChecks(unittest.TestCase):
    def test_slot_membership(self):
        doc = {"meshes": [{}, {}], "nodes": [
            {"name": slot, "extras": {"reviewLayer": "clothes", "wardrobeSlot": slot,
                                       "wardrobeMeshes": [0, 1]}} for slot in audit.SLOTS]}
        self.assertEqual(set(audit.wardrobe(doc)), audit.SLOTS)
        doc["nodes"][0]["extras"]["wardrobeMeshes"][1] = -1
        with self.assertRaises(ValueError):
            audit.wardrobe(doc)
        doc["nodes"].pop(0)
        with self.assertRaisesRegex(ValueError, "slot mismatch"):
            audit.wardrobe(doc)

    def test_release_contract(self):
        flights, world = [], []
        for item, frame in audit.EVENTS.items():
            cut = frame / 30
            trace = []
            for dt in (-cut, -.07, -.001, 0, .001, .09, .18, -.07, .18):
                trace.append(dict(time=cut+dt, parent="flight" if dt >= 0 else "Socket_HandR_Prop",
                                  pos=[0, 1-4.905*max(dt, 0)**2, dt]))
            flights.append(dict(suffix=item, meshes=5, velocity=[0, 0, 1], trace=trace))
            world.append((item, [(t, {i: [1., .3] for i in range(5)}) for t in (-.1, -.025, -.001, .02, .07)]))

        def check():
            with patch.object(audit, "load", side_effect=[flights, world]):
                return audit.check_throws("synthetic")

        self.assertEqual(check(), .3)
        trace = flights[0]["trace"]
        for i, field, bad, message in [(3, "parent", "socket", "attachment"),
                                       (5, "pos", [0, 0, 0], "flight drift"),
                                       (7, "pos", [0, 0, 0], "seek drift"),
                                       (2, "time", 0, "timing")]:
            with self.subTest(message), patch.dict(trace[i], {field: bad}):
                with self.assertRaisesRegex(ValueError, message):
                    check()
        world[0][1][0][1].pop(0)
        with self.assertRaisesRegex(ValueError, "incomplete probe"):
            check()

    def test_missing_endpoint(self):
        ledger = [('jump', 13, 1.0)]
        handoff.check_frames([dict(name='jump', frames=31)], ledger)
        with self.assertRaisesRegex(ValueError, 'endpoint'):
            handoff.check_frames([dict(name='jump', frames=30)], ledger)
        with self.assertRaisesRegex(ValueError, 'endpoint'):
            handoff.check_frames([dict(name='jump', frames=31)], [('jump', 12, 1.0)])

    def test_face_coverage(self):
        data = dict(sha256='model', actions=1, frames=13, shoulderMm=dict.fromkeys(['85','105','125'], 50),
                    gear={k:dict(framesOver1mm=0, peakRadialMm=0) for k in handoff.GEAR})
        ledger = [('jump', 13, 1.0)]
        handoff.check_neck(data, 'model', ledger)
        with self.assertRaisesRegex(ValueError, 'Stale'):
            handoff.check_neck(data, 'replacement', ledger)
        del data['gear']['Headband']
        with self.assertRaisesRegex(ValueError, 'Missing face'):
            handoff.check_neck(data, 'model', ledger)

    @unittest.skipUnless((audit.FIT / "roen-cloth-reviewed.json").exists(), "Requires local Astra evidence")
    def test_local_drift(self):
        read = audit.load

        def altered(path):
            data = read(path)
            if path.name == target:
                corrupt(data)
            return data

        for target, corrupt, message in (
            ("roen-articulation.json", lambda d: d['joints']['LeftThumbDistal'].update(direct=0), "Unbound digit"),
            ("roen-articulation.json", lambda d: d['tips']['dressed']['RightIndex'].update(rangeMm=[0]*158), "Stationary digit"),
            ("roen-cloth-reviewed.json", lambda d: d.update(sha256="changed"), "Cloth report drift"),
            ("roen-motion.json", lambda d: d.reverse(), "Motion order"),
            ("wardrobe-owners.json", lambda d: d["roen"]["slots"].pop("inner"), "Owner inventory"),
            ("roen.seal.json", lambda d: d.clear(), "Seal mismatch"),
        ):
            with self.subTest(target), patch.object(audit, "load", side_effect=altered):
                with self.assertRaisesRegex(ValueError, message):
                    audit.inputs("roen")
                    audit.review("roen")


if __name__ == "__main__":
    unittest.main()
