"""Two project tools and a matching original anvil and workpiece in meters."""

import hashlib
import numpy as np
from motion429_rig import require
import motion429_hands as h
from human_deformation import read
from motion433_guard import rot

HASHES = {
    "ForgeHammer": "ce9a8697ff924aa11e13b15cb137c7f30b7a3d5bde8ed391733801c7866b5bbe",
    "ForgeTongs": "a42c92cede8f52ececd08f7371c6ff6ab7c712d0ab17458fc5f03bec599b46e5",
}
STRIKE = np.array([-0.124, 0.956, 0.306])
RIM = STRIKE + rot(0, 90) @ np.array([0, 0.32442892, 0.11659164])
BED = RIM - [0, 0.028, 0]
FORWARD = rot(-35, 90, 0) @ rot(80)
JAW = 0.37352929
LENGTH = 0.177
TONGS = RIM - [0, 0.014, 0] - FORWARD[:, 1] * (JAW + LENGTH)
BASIS = rot(-35)
WIDTH = 0.0029825348


def existing(name):
    raw, doc, a = read(h.BASE / ("release-room/routes/media/" + name + ".glb"))
    require(hashlib.sha256(raw).hexdigest() == HASHES[name], "Unexpected " + name)
    pr = doc["meshes"][0]["primitives"][0]
    return (
        a(pr["attributes"]["POSITION"]).astype(float),
        a(pr["attributes"]["COLOR_0"])[:, :3].astype(float),
        a(pr["indices"]).reshape(-1, 3).astype(np.int32),
    )


def square(width, depth):
    return np.array(
        [[-width, -depth], [-width, depth], [width, depth], [width, -depth]]
    )


class Mesh:
    def __init__(self):
        self.xyz = []
        self.colors = []
        self.index = []

    def block(self, points, tint):
        start = len(self.xyz)
        self.xyz.extend(points)
        self.colors.extend([tint] * 4)
        if start > 0:
            for i in range(4):
                a = start - 4 + i
                b = start - 4 + (i + 1) % 4
                self.index.extend([[a, b, b + 4], [a, b + 4, a + 4]])

    def cap(self):
        n = len(self.xyz)
        self.index.extend(
            [[0, 2, 1], [0, 3, 2], [n - 4, n - 3, n - 2], [n - 4, n - 2, n - 1]]
        )
        return (
            np.array(self.xyz),
            np.array(self.colors),
            np.array(self.index, dtype=np.int32),
        )


def geometry():
    anvil = Mesh()
    iron = [0.137, 0.179, 0.213]
    gold = [0.759, 0.356, 0.063]
    wood = [0.303, 0.157, 0.068]
    top = [0.36, 0.418, 0.48]
    for y, w, z0, z1, tint in [
        (-BED[1], 0.163, -0.161, 0.175, wood),
        (-0.760, 0.162, -0.161, 0.175, wood),
        (-0.744, 0.168, -0.165, 0.181, iron),
        (-0.719, 0.168, -0.165, 0.181, iron),
        (-0.704, 0.154, -0.153, 0.167, wood),
        (-0.334, 0.142, -0.132, 0.163, wood),
        (-0.318, 0.148, -0.136, 0.165, gold),
        (-0.302, 0.148, -0.136, 0.165, gold),
        (-0.289, 0.142, -0.132, 0.163, wood),
        (-0.267, 0.143, -0.131, 0.157, wood),
        (-0.260, 0.148, -0.131, 0.158, iron),
        (-0.229, 0.148, -0.131, 0.158, iron),
        (-0.172, 0.086, -0.080, 0.079, iron),
        (-0.139, 0.077, -0.071, 0.070, iron),
        (-0.097, 0.086, -0.091, 0.107, iron),
        (-0.070, 0.105, -0.130, 0.171, iron),
        (-0.056, 0.117, -0.144, 0.221, iron),
        (-0.012, 0.117, -0.144, 0.221, top),
        (0, 0.106, -0.136, 0.210, top),
    ]:
        row = square(w, (z1 - z0) / 2)
        anvil.block(
            np.column_stack([row[:, 0], np.full(4, y), row[:, 1] + (z1 + z0) / 2])
            @ BASIS.T,
            tint,
        )
    # A thin, tilted tongue matches both jaw points. The shoulder broadens only
    # beyond their ends, then the lower face lies flat on the anvil.
    stock = Mesh()
    for z, w, b, tilt, c in [
        (-LENGTH - 0.026, 0.006, WIDTH, -10, [0.26, 0.21, 0.181]),
        (-LENGTH + 0.009, 0.006, WIDTH, -10, [0.33, 0.199, 0.16]),
        (-LENGTH + 0.024, 0.032, 0.011, 0, [0.57, 0.134, 0.055]),
        (-LENGTH + 0.039, 0.049, 0.014, 0, [0.76, 0.119, 0.029]),
        (-0.072, 0.049, 0.014, 0, [0.94, 0.14, 0.017]),
        (0, 0.049, 0.014, 0, [1.0, 0.478, 0.061]),
        (0.067, 0.049, 0.014, 0, [1.0, 0.257, 0.031]),
        (0.099, 0.040, 0.014, 0, [0.90, 0.124, 0.019]),
    ]:
        row = square(w, b)
        points = np.column_stack([row, np.full(4, z)]) @ rot(0, 0, tilt).T
        points[:, 1] += 0.014
        stock.block(points @ BASIS.T, c)
    points, colors, faces = stock.cap()
    return dict(
        hammer=existing("ForgeHammer"),
        tongs=existing("ForgeTongs"),
        anvil=anvil.cap(),
        stock=(points, colors, faces[:, ::-1].copy()),
    )
