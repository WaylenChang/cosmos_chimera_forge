"""Contract and current fitted-model checks. Never write to the review room."""

import unittest
from copy import deepcopy
from unittest.mock import patch

import numpy as np
from scipy.spatial.transform import Rotation

import shared_motion as m
import shared_motion_room as room
from human_deformation import read


class SharedMotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, cls.bank, cls.config = room.collect()

    def test_invalid_edits(self):
        for clip, bone, values in [
            ("chr_typo", "Head", [[0, 0, 0, 0], [1, 0, 0, 0]]),
            ("chr_idle", "Typo", [[0, 0, 0, 0], [1, 0, 0, 0]]),
            ("chr_idle", "Head", [[0, 0, 0, 0], [0, 1, 0, 0], [1, 0, 0, 0]]),
        ]:
            config = deepcopy(self.config)
            config["shared"] = {clip: {bone: values}}
            with (
                patch.object(m, "parse", return_value=config),
                self.assertRaises(ValueError),
            ):
                m.settings(self.bank.keys(), room.CORE)

    def test_shared_and_local(self):
        t, base, _ = self.bank["chr_idle"]
        master = base.copy()
        m.edit(master, t, {"Head": [[0, 0, 0, 0], [0.5, 0, 5, 0], [1, 0, 0, 0]]})
        for role in m.ROLES:
            local = (
                {"Head": [[0, 0, 0, 0], [0.5, 0, -2, 0], [1, 0, 0, 0]]}
                if role == "roen"
                else {}
            )
            result = m.transfer(
                "chr_idle", t, master, self.source, self.source, np.ones(3), local
            )
            key = ("Head", "rotation")
            change = Rotation.from_quat(base[key]).inv() * Rotation.from_quat(
                result[key]
            )
            angles = change.as_rotvec(degrees=True)
            self.assertAlmostEqual(
                angles[len(t) // 2, 1], 3 if role == "roen" else 5, places=4
            )
            np.testing.assert_allclose(angles[[0, -1]], 0, atol=1e-5)
            np.testing.assert_array_equal(
                result["RightHand", "rotation"], base["RightHand", "rotation"]
            )

    def test_custom_profile_curve(self):
        name = "chr_talk_gesture"
        t, base, _ = self.bank[name]
        key = ("LeftUpperArm", "rotation")
        curves = {"height_cm": {name: {"LeftUpperArm": [[0, 0, 0, 0], [1, 0, 0, 0.5]]}}}
        for role in m.ROLES:
            styled = base.copy()
            master = m.body(m.MASTER)
            target = m.body(role)
            m.apply_profile(styled, t, name, master, target, curves)
            diff = Rotation.from_quat(base[key]).inv() * Rotation.from_quat(styled[key])
            self.assertAlmostEqual(
                diff.as_rotvec(degrees=True)[-1, 2],
                0.5 * (target["height_cm"] - master["height_cm"]),
            )
            np.testing.assert_array_equal(
                styled["RightUpperArm", "rotation"], base["RightUpperArm", "rotation"]
            )

    def test_parameters(self):
        base = m.body(m.MASTER)
        gait = self.config["gait"]
        np.testing.assert_array_equal(m.gait_scale(base, base, 1, gait), np.ones(3))
        for field in base:
            target = base.copy()
            target[field] += 1 if field == "height_cm" else 0.1
            change = m.gait_scale(base, target, 1.1, gait) - m.gait_scale(
                base, base, 1.1, gait
            )
            self.assertEqual(np.count_nonzero(change), 1)
            self.assertEqual(change[2], 0)

    def test_generated_catalog(self):
        for role in m.ROLES:
            _, doc, array = read(room.DEST / (role + ".glb"))
            rig = m.Rig(doc, array)
            self.source.compatible(rig)
            catalog = room.catalog(doc)
            self.assertEqual(list(catalog), list(self.bank))
            for name, clip in catalog.items():
                t, data = m.tracks(doc, array, clip, room.CORE)
                grid, original, dense = self.bank[name]
                self.assertTrue(np.array_equal(grid, t))
                self.assertEqual(data.keys(), original.keys())
                self.assertEqual(len(clip["channels"]) > len(data), dense)
                changes = self.config["roles"][role].get(name, {})
                styled = original.copy()
                m.apply_profile(
                    styled,
                    t,
                    name,
                    m.body(m.MASTER),
                    m.body(role),
                    self.config["by_profile"],
                )
                for (bone, kind), v in data.items():
                    if kind == "rotation" and bone not in changes:
                        self.assertTrue(
                            np.array_equal(v, styled[bone, kind].astype("<f4")),
                            (role, name, bone),
                        )
                    if kind == "translation" and name not in m.GAITS:
                        np.testing.assert_allclose(
                            v - rig.offset(bone),
                            original[bone, kind] - self.source.offset(bone),
                            atol=1e-6,
                        )


if __name__ == "__main__":
    unittest.main()
