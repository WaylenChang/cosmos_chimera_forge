"""Project field device with two outside carrying grips in its local XZ plane."""

import numpy as np
from motion558_prop import concatenate
from motion429_hands import BASE, check
from human_deformation import read
from hashlib import sha256
from motion433_guard import rot

SOURCE = BASE / "astraArt18/fitting/props/tryon_action_FieldTrap.glb"
HASH = "68c7c4a5808692c3d785427809caa0e39b9e0ead22ef8d8a0dd60d09e151bf6e"
ANGLE = 57
HEIGHT = 0.5271180224428184 - 0.314 - 0.066 * np.sin(np.deg2rad(ANGLE))
SPAN = 0.211


def grip(s):
    return np.array([s * SPAN, HEIGHT, 0])


def geometry():
    raw, doc, arr = read(SOURCE)
    check(sha256(raw).hexdigest() == HASH, "Changed trap")
    p = doc["meshes"][0]["primitives"][0]
    v = arr(p["attributes"]["POSITION"]) @ rot(90).T
    v[:, 1] -= v[:, 1].min()
    c = arr(p["attributes"]["COLOR_0"])
    f = arr(p["indices"]).reshape(-1, 3)
    parts = [(v, c, f)]

    def bar(a, b, r):
        a, b = np.array(a), np.array(b)
        axis = (b - a) / np.linalg.norm(b - a)
        y = (
            rot(0, ANGLE)[:, 2]
            if abs(axis[0]) < 0.1
            else np.cross(axis, [1.0, 0.0, 0.0])
        )
        y = y / np.linalg.norm(y)
        x = np.cross(y, axis)
        angle = np.arange(20) * np.pi / 10
        offsets = (np.outer(np.sin(angle), y) + np.outer(np.cos(angle), x)) * r
        f = []
        for i in range(20):
            j = (i + 1) % 20
            f.extend([[i, j, i + 20], [i + 20, j, j + 20]])
        return (
            np.vstack([a + offsets, b + offsets]),
            np.tile([0.36, 0.28, 0.18], (40, 1)),
            np.array(f),
        )

    for s in (1, -1):
        a = grip(s) - rot(0, ANGLE)[:, 1] * 0.064
        b = grip(s) + rot(0, ANGLE)[:, 1] * 0.064
        parts.extend(
            [
                bar(a, b, 0.0164),
                bar(a, [s * 0.137, 0.024, -0.064], 0.009),
                bar(b, [s * 0.137, 0.024, 0.064], 0.009),
            ]
        )
    return dict(trap=concatenate(parts))
