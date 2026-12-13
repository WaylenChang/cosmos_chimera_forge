"""Fixtures for half-turn detection in weighted parent/child pairs."""
import math
import struct
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "acg-character"))
from character_skin_turns import audit, bind_rotation, crossing_windows, blended


def q(deg):
    a = math.radians(deg/2)
    return np.array([0., 0., math.sin(a), math.cos(a)])


class SkinTurnTest(unittest.TestCase):
    def test_relative_bind_and_quaternion_sign(self):
        parent = np.eye(4)
        child = np.eye(4)
        child[:2, :2] = [[0, 1], [-1, 0]]
        bind = bind_rotation(parent, child)
        self.assertAlmostEqual(abs(bind @ q(90)), 1.)
        for sign in (1, -1):
            self.assertEqual(crossing_windows([2, 3], [q(269), sign*q(271)], bind), [[2, 3]])
            self.assertFalse(crossing_windows([2, 3], [q(179), sign*q(181)], bind))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            bind_rotation(np.diag([1, 2, 1, 1]), np.eye(4))
        for t, v in [([0, 0], [q(0), q(90)]), ([0], [[0]*4]), ([0], [q(float('nan'))])]:
            with self.assertRaises(ValueError):
                crossing_windows(t, v, q(0))

    def test_pair_requires_positive_shared_weights_and_direct_ancestry(self):
        doc = dict(nodes=[dict(children=[1]), dict(children=[2]), {}],
                   accessors=[dict(type="VEC4", count=1, componentType=k, bufferView=i)
                              for i, k in enumerate([5121, 5126])],
                   bufferViews=[dict(buffer=0, byteOffset=0, byteLength=4),
                                dict(buffer=0, byteOffset=4, byteLength=16)])
        p = dict(attributes=dict(JOINTS_0=0, WEIGHTS_0=1))
        def run(one, two):
            buf = struct.pack("<4B4f", one, two, 1, 0, .6, .4, 0., 0.)
            return blended(doc, buf, p, [0, 1, 2])
        self.assertEqual(run(1, 0), {(0, 1)})
        self.assertFalse(run(0, 2))


    def test_screen_sampler_modes_and_implicit_identity_bind(self):
        buf = struct.pack("<4B4f2f16f", 0, 1, 0, 0, .5, .5, 0., 0., 0., 1.,
                          *q(179), *q(181), *q(0), *-q(0))
        doc = dict(nodes=[dict(children=[1]), {}, dict(mesh=0, skin=0)],
                   meshes=[dict(primitives=[dict(attributes=dict(JOINTS_0=0, WEIGHTS_0=1))])],
                   skins=[dict(joints=[0, 1])], animations=[], accessors=[], bufferViews=[])
        for i, (start, length) in enumerate([(0, 4), (4, 16), (20, 8), (28, 32), (60, 32)]):
            doc["bufferViews"].append(dict(buffer=0, byteOffset=start, byteLength=length))
            doc["accessors"].append(dict(bufferView=i, count=1 if i < 2 else 2,
                                         componentType=5121 if i == 0 else 5126,
                                         type="SCALAR" if i == 2 else "VEC4"))
        for mode, output in [("LINEAR", 3), ("STEP", 3), ("STEP", 4), ("LINEAR", 4)]:
            doc["animations"].append(dict(name=f"{mode}{output}",
                channels=[dict(target=dict(node=1, path="rotation"), sampler=0)],
                samplers=[dict(input=2, output=output, interpolation=mode)]))
        result = audit(doc, buf)
        self.assertFalse(result["skipped"])
        self.assertEqual((result["pairs"], result["fixed_steps"], result["variable_steps"]), (1, 1, 1))
        self.assertEqual([len(a["hits"]) for a in result["clips"]], [1, 1, 0, 0])
        doc["nodes"][0].clear()
        self.assertTrue(audit(doc, buf)["skipped"])
        with self.assertRaises(ValueError):
            bind_rotation(np.eye(3), np.eye(4))
