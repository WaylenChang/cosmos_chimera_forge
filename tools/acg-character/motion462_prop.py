"""462. Original stoneware mug and table, metre Y-up, actor's right at -X."""

import numpy as np
from motion429_hands import rig
from motion430_fist import hand_pose
from motion439_grip import bar

TABLE = 0.917
GRIP = np.array([-0.101, 0.076, 0.0])


def merge(parts):
    pts = []
    colors = []
    index = []
    for p, c, tri in parts:
        index.append(tri + sum(map(len, pts)))
        pts.append(p)
        colors.append(c)
    return tuple(map(np.concatenate, [pts, colors, index]))


def slab(a, b, c):
    p = np.asarray(
        [
            [a[0], a[1], a[2]],
            [b[0], a[1], a[2]],
            [b[0], b[1], a[2]],
            [a[0], b[1], a[2]],
            [a[0], a[1], b[2]],
            [b[0], a[1], b[2]],
            [b[0], b[1], b[2]],
            [a[0], b[1], b[2]],
        ]
    )
    idx = np.array(
        [
            [0, 3, 2, 1],
            [4, 5, 6, 7],
            [0, 1, 5, 4],
            [1, 2, 6, 5],
            [2, 3, 7, 6],
            [3, 0, 4, 7],
        ]
    )
    return p, np.tile(c, (8, 1)), idx[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)


def geometry():
    blue = [0.07, 0.32, 0.42]
    cream = [0.91, 0.79, 0.61]
    profile = [
        (0.001, 0),
        (0.034, 0),
        (0.041, 0.008),
        (0.044, 0.117),
        (0.044, 0.122),
        (0.044, 0.13),
        (0.044, 0.135),
        (0.044, 0.148),
        (0.042, 0.15),
        (0.039, 0.149),
        (0.038, 0.014),
        (0.001, 0.014),
    ]
    cup = []
    for k, ((r, h), (r2, h2)) in enumerate(zip(profile, profile[1:])):
        a = np.arange(32) * 2 * np.pi / 32

        def layer(x, y):
            return np.stack([x * np.cos(a), np.zeros_like(a) + y, x * np.sin(a)], 1)

        p = np.vstack([layer(r, h), layer(r2, h2)])
        ids = np.array(
            [[i, i + 32, (i + 1) % 32] for i in range(32)]
            + [[(i + 1) % 32, i + 32, (i + 1) % 32 + 32] for i in range(32)]
        )
        cup.append(
            (p, np.tile(cream if k in (3, 5) or k >= 7 else blue, (len(p), 1)), ids)
        )
    cup.append(bar([-0.101, 0.012, 0], [-0.101, 0.141, 0], 0.0156, blue))
    for h in [0.012, 0.141]:
        cup.append(bar([-0.102, h, 0], [-0.04, h, 0], 0.008, blue, 0.009))
    desk = [
        slab([-0.39, TABLE - 0.035, 0.258], [0.39, TABLE, 0.69], [0.39, 0.21, 0.115])
    ]
    for x in [-0.34, 0.34]:
        for z in [0.306, 0.64]:
            desk.append(
                slab(
                    [x - 0.019, 0, z - 0.019],
                    [x + 0.019, TABLE - 0.035, z + 0.019],
                    [0.18, 0.096, 0.05],
                )
            )
    return {"cup": merge(cup), "table": merge(desk)}


def hands(doc, arr):
    _, inv, _ = rig(doc, arr)
    out = {}
    for sign, s in [(1, "Left"), (-1, "Right")]:
        # New contact target is the upright ceramic bridge.
        curl = dict(
            Index=(37, 51, 48),
            Middle=(40, 55, 53),
            Ring=(37, 51, 49),
            Little=(27, 50, 46),
        )
        thumb = ((-6, 25, 8), (17, 22, -9), (14, 1, -7))
        closed = hand_pose(s, inv, curl, thumb)
        free = hand_pose(
            s,
            inv,
            dict(
                Index=(10, 17, 9),
                Middle=(14, 22, 12),
                Ring=(17, 26, 12),
                Little=(23, 31, 16),
            ),
            ((21, 10, 10), (18, 4, 0), (14, 2, -2)),
        )
        out[s] = dict(
            wrist=np.array([0.0366 * sign, 0, -0.066]),
            palm=np.array([[0, sign, 0], [0, 0, 1], [sign, 0, 0]], float),
            closed=closed,
            free=free,
        )
    return out
