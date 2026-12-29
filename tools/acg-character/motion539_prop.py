"""Pocket field guide in metres. Page coordinates are +X reader right, +Y text up, +Z out."""

import numpy as np
from scipy.spatial.transform import Rotation as R
from functools import lru_cache

LEFT = R.from_euler("ZYX", [66, 4, 90], degrees=True).as_matrix() @ np.diag([1, -1, -1])
WRIST = np.array([-0.112, -0.097, -0.028])
DEPTH = 0.0072
SEG = 22


def edge(angle):
    a = np.deg2rad(angle)
    angles = a + 0.28 * np.sin(a) * (1 - (np.arange(SEG) + 0.5) * 2 / SEG)
    return np.array([np.cos(angles), np.sin(angles)]).sum(axis=1) * 0.109 / SEG + [
        0,
        DEPTH,
    ]


TEAL = [0.04, 0.26, 0.30]
GOLD = [0.88, 0.58, 0.22]
PAPER = [1, 0.94, 0.79]
INK = [0.16, 0.34, 0.35]


def build(moving):
    points = []
    colors = []
    tris = []

    def quad(a, b, c, d, color):
        n = len(points)
        points.extend([a, b, c, d])
        colors.extend([color] * 4)
        tris.extend([(n, n + 1, n + 2), (n + 2, n + 3, n)])

    def panel(x, y, w, h, z, color, d=1):
        stop = x + w * d
        # Clip each ink stroke to every fold in the moving sheet.
        if moving and abs(z) > 0.1:
            knots = np.linspace(0, 109, SEG + 1)[::d]
            inner = knots[((knots - x) * d > 0.0001) & ((stop - knots) * d > 0.0001)]
            xs = [x, *inner, stop]
        else:
            xs = [x, stop]
        for a, b in zip(xs, xs[1:]):
            quad([a, y, z], [b, y, z], [b, y + h, z], [a, y + h, z], color)

    def box(x, y, w, h, z, thick, color):
        panel(x, y, w, h, z + thick, color)
        panel(x + w, y, w, h, z, color, -1)
        a = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
        for i, j in zip(a, a[1:] + a[:1]):
            quad([*i, z], [*j, z], [*j, z + thick], [*i, z + thick], color)

    def print_page(s, z, d=1):
        x = 10 if s == 1 else -99
        for k in range(11):
            panel(
                x + (0 if d == 1 else 88),
                -68 + 8 * k,
                (85, 77, 82, 62)[k % 4],
                1.8,
                z,
                INK,
                d,
            )
        panel(x + (0 if d == 1 else 88), 66, 87, 3, z, GOLD, d)
        for k in range(5):
            panel(
                x + (0 if d == 1 else 88),
                22 + 8 * k,
                (44, 39, 45)[k % 3],
                2.4,
                z,
                TEAL,
                d,
            )
        for k, width in enumerate([3, 7, 11, 16, 31, 16, 11, 7, 3]):
            panel(
                x + 69 - width * d / 2,
                23 + k * 4,
                width,
                3.7,
                z,
                TEAL if k == 4 else GOLD,
                d,
            )

    if not moving:
        box(-119, -89, 238, 178, -9.7, 2.9, TEAL)
        for x in [-115, 1]:
            box(x, -85, 114, 170, -6.8, 13.2, PAPER)
        # Raised leather thumb tab, outside the moving page.
        box(-119, -49, 4, 43, -6.8, 13.2, TEAL)
        box(-1, -85, 2, 170, -6.8, 11, [0.64, 0.49, 0.31])
        for s in [-1, 1]:
            print_page(s, 6.6)
        for y in [-83, 81]:
            panel(115, y, 230, 1, -9.93, GOLD, -1)
        for x in [-115, 112]:
            panel(x + 3, -81, 3, 162, -9.93, GOLD, -1)
        for x in [-64, 52]:
            panel(x + 12, 0, 12, 12, -9.93, GOLD, -1)
    else:
        unit = 109 / SEG
        for i in range(SEG):
            panel(i * unit, -81, unit, 162, 0.08, PAPER)
            panel((i + 1) * unit, -81, unit, 162, -0.08, PAPER, -1)
        for d in [-1, 1]:
            print_page(1, 0.28 * d, d)
    return np.asarray(points) * 0.001, np.array(colors), np.array(tris, dtype="<i4")


@lru_cache(None)
def flat():
    return build(True)


def page_position(angle):
    u, c, f = flat()
    a = np.deg2rad(angle)
    angles = a + 0.28 * np.sin(a) * (1 - (np.arange(SEG) + 0.5) * 2 / SEG)
    x, z = np.cumsum(np.array([np.cos(angles), np.sin(angles)]) * 0.109 / SEG, axis=1)
    t = np.linspace(0, 0.109, SEG + 1)
    b = np.interp(
        u[:, 0], t, np.r_[angles[0], 0.5 * (angles[:-1] + angles[1:]), angles[-1]]
    )
    return np.column_stack(
        [
            np.interp(u[:, 0], t, np.r_[0, x]) - u[:, 2] * np.sin(b),
            u[:, 1],
            DEPTH + np.interp(u[:, 0], t, np.r_[0, z]) + u[:, 2] * np.cos(b),
        ]
    )


def geometry():
    u, c, f = flat()
    return dict(book=build(False), page=(page_position(0), c, f))
