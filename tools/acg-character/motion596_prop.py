"""Original AGC capture items. All vertices use projectile-centred metres."""

import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial import ConvexHull


def geometry():
    result = {}
    for name, col in [
        ("card", [0.04, 0.14, 0.29]),
        ("bead", [0.12, 0.75, 0.73]),
        ("cube", [0.16, 0.07, 0.26]),
    ]:
        xyz = []
        colors = []
        faces = []

        def add(v, c):
            for f in ConvexHull(v).simplices:
                a, b, d = v[f]
                if np.dot(np.cross(b - a, d - a), a - v.mean(0)) < 0:
                    f = f[::-1]
                faces.append(f + len(xyz))
            xyz.extend(v)
            colors.extend([c] * len(v))

        def box(p, h, c):
            add(np.array(p) + (np.indices((2, 2, 2)).reshape(3, -1).T * 2 - 1) * h, c)

        gold = [1, 0.64, 0.14]
        ice = [0.35, 0.98, 1]
        if name == "card":
            box([0] * 3, [43, 26, 1.2], col)
            for s in [-1, 1]:
                for y in [-23, 23]:
                    box([0, y, s * 1.3], [40, 0.75, 0.14], gold)
                for x in [-40, 40]:
                    box([x, 0, s * 1.3], [0.75, 23, 0.14], gold)
                for j in [-1, 1]:
                    for i in [-1, 1]:
                        v = (np.indices((2, 2, 2)).reshape(3, -1).T * 2 - 1) * [
                            8,
                            0.85,
                            0.14,
                        ]
                        add(
                            v
                            @ R.from_euler("z", -j * i * 45, degrees=True).as_matrix().T
                            + [10 + j * 5.6, i * 5.6, s * 1.3],
                            ice,
                        )
                box([10, 0, s * 1.3], [2, 2, 0.14], gold)
        if name == "bead":
            v = np.array(
                [
                    [
                        26 * np.sin(t) * np.cos(a),
                        26 * np.cos(t),
                        26 * np.sin(t) * np.sin(a),
                    ]
                    for t in np.linspace(0, np.pi, 13)
                    for a in np.arange(20) * np.pi / 10
                ]
            )
            add(v, col)
            colors = [
                np.array(col) * (0.45 + 0.4 * (a[1] / 26 + 1) / 2)
                + np.array([0.16, 0.04, 0.26])
                * (1 + np.cos(a[0] * 0.22 + a[1] * 0.13))
                * 0.5
                for a in v
            ]
        if name == "cube":
            box([0, -1, 0], [21, 21, 21], col)
            for s in [-1, 1]:
                for x in [-6, 6]:
                    box([x, -1, s * 21.5], [0.65, 20, 0.48], gold)
                    box([s * 21.5, -1, x], [0.48, 20, 0.65], ice)
                for y in [-9, 6]:
                    box([0, y, s * 21.5], [20, 0.6, 0.48], ice)
                    box([s * 21.5, y, 0], [0.48, 0.6, 20], gold)
            box([0, 21, 0], [13, 1, 13], gold)
            box([0, 22.1, 4], [9, 0.1, 1.7], col)
            box([4, 22.1, -1], [1.7, 0.1, 5], col)
        result[name] = (
            np.array(xyz) / 1000,
            np.array(colors),
            np.array(faces, dtype=np.int32),
        )
    return result


def turn(v, grid):
    u = np.clip(grid / 4, 0, 1)
    xyz = np.tile(v, (len(u), 1, 1))
    xyz[:, -24:] = v[-24:] @ R.from_euler(
        "y", (90 * u * u * (3 - 2 * u))[:, None], degrees=True
    ).as_matrix().transpose(0, 2, 1)
    return xyz
