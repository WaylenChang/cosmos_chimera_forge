"""Original stylised AGC paired firearms. +Z forward, +Y top, dimensions in actor metres."""

import numpy as np
from functools import lru_cache
import base64
from types import SimpleNamespace
from motion430_stage import require

INK = 0x192535
STEEL = 0x425574
RIM = 0x94B2CC
IVORY = 0xE8DAC1
BRASS = 0xD79444
RUBBER = 0x16202A
STRIPE = 0xBA4129
LIGHT = 0x54E8EF
NAMES = {"line": "sidearm", "cone": "twin_scatter", "arc": "drum_launcher"}


class Model:
    def __init__(self):
        self.parts = []

    def add(self, v, f, c):
        v = np.asarray(v) * 0.001
        rgb = (np.array([(c >> 16) & 255, (c >> 8) & 255, c & 255]) / 255.0) ** 2.2
        self.parts.append(
            (v, np.broadcast_to(rgb, v.shape), np.asarray(f, dtype=np.int32))
        )

    def section(self, xy, z0, z1, c, axis="z"):
        n = len(xy)
        v = np.array([[x, y, z] for z in (z0, z1) for x, y in xy])
        if axis == "x":
            v = v[:, [2, 0, 1]]
        if axis == "y":
            v = v[:, [1, 2, 0]]
        f = []
        for i in range(n):
            j = (i + 1) % n
            f.extend([[i, j, j + n], [i, j + n, i + n]])
        for i in range(1, n - 1):
            f.extend([[0, i + 1, i], [n, n + i, n + i + 1]])
        self.add(v, f, c)

    def box(self, x, y, z, w, h, d, c, bevel=1.8):
        a, b = w / 2, h / 2
        t = min(a * 0.65, b * 0.65, bevel)
        self.section(
            [
                (x + u, y + v)
                for u, v in [
                    (-a + t, -b),
                    (a - t, -b),
                    (a, -b + t),
                    (a, b - t),
                    (a - t, b),
                    (-a + t, b),
                    (-a, b - t),
                    (-a, -b + t),
                ]
            ],
            z - d / 2,
            z + d / 2,
            c,
        )

    def barrel(self, x, y, z0, z1, r, c, axis="z", n=16):
        self.section(
            [
                (x + r * np.cos(a), y + r * np.sin(a))
                for a in np.arange(n) * np.pi * 2 / n
            ],
            z0,
            z1,
            c,
            axis,
        )

    def mesh(self):
        v, c, f = [], [], []
        i = 0
        for pts, col, tri in self.parts:
            v.append(pts)
            c.append(col)
            f.append(tri + i)
            i += len(pts)
        require(i < 65536, "room index")
        return tuple(np.ascontiguousarray(np.vstack(a)) for a in (v, c, f))


def grip(m):
    m.barrel(0, 0, -69, 65, 16.25, RUBBER, "y", 24)
    m.box(0, -65, 0, 38, 13, 42, INK)
    m.box(0, -62, 0, 39, 4, 43, BRASS)
    m.box(0, 55, 0, 34, 12, 35, STEEL)
    m.box(0, 41, 37, 6, 24, 5, BRASS)
    m.box(0, 26, 37.9, 6, 8, 4, BRASS)
    m.box(0, 36, 80, 8, 50, 8, INK)
    m.box(0, 11, 62, 7, 5, 42, INK)


@lru_cache(None)
def weapon(mode):
    m = Model()
    grip(m)
    m.box(0, 73, 27, 38, 31, 154, INK, 6)
    m.box(0, 87, 34, 44, 39, 166, STEEL, 7)
    m.box(0, 91, 20, 46, 23, 73, IVORY)
    m.box(0, 82, -27, 46, 20, 15, STRIPE)
    m.box(0, 111, -30, 32, 10, 12, INK)
    m.box(0, 113, -35, 15, 7, 5, LIGHT)
    for s in [-1, 1]:
        m.barrel(88, 6, 23 * s - 1.2, 23 * s + 1.2, 6, BRASS, "x", 8)
        m.box(s * 23.7, 86, 34, 2, 6, 23, INK)
        m.box(s * 24.9, 86, 37, 1, 4, 12, LIGHT)
    if mode == "line":
        m.box(0, 86, 135, 41, 39, 91, STEEL, 6)
        m.box(0, 66, 128, 30, 17, 74, INK)
        m.box(0, 64, 166, 28, 12, 10, BRASS)
        for z in (105, 116, 127, 138):
            m.box(0, 90, z, 43, 15, 6, INK)
        m.box(0, 88, 170, 43, 36, 15, BRASS, 5)
        m.barrel(0, 88, 175, 208, 13, INK)
        m.barrel(0, 88, 192, 206, 15, RIM)
        m.barrel(0, 88, 207, 209, 8, RUBBER)
        m.box(0, 109, 155, 10, 10, 8, STRIPE)
        muzzle = [0, 88, 209]
    elif mode == "cone":
        m.box(0, 80, 105, 72, 60, 54, INK, 9)
        m.box(0, 80, 103, 75, 56, 10, BRASS, 8)
        for s in (-1, 1):
            m.barrel(s * 19, 85, 125, 259, 18, STEEL)
            m.barrel(s * 19, 85, 226, 260, 19, INK)
            m.barrel(s * 19, 85, 249, 261, 18, BRASS)
            m.barrel(s * 19, 85, 260, 262, 13, RUBBER)
        m.box(0, 64, 163, 60, 23, 68, STRIPE, 6)
        for z in range(140, 190, 12):
            m.box(0, 65, z, 63, 15, 5, INK)
        m.box(0, 106, 183, 11, 8, 137, INK)
        m.box(0, 113, 238, 6, 7, 11, LIGHT)
        muzzle = [0, 85, 262]
    elif mode == "arc":
        m.barrel(0, 85, 63, 190, 42, INK)
        m.barrel(0, 85, 84, 176, 46, STRIPE, n=12)
        for a in np.arange(6) * np.pi / 3:
            m.barrel(32 * np.cos(a), 85 + 32 * np.sin(a), 89, 170, 16, STEEL)
        m.barrel(0, 85, 77, 88, 48, BRASS)
        m.barrel(0, 85, 171, 183, 48, BRASS)
        m.barrel(0, 85, 183, 280, 32, INK)
        for z in (196, 213, 230):
            m.barrel(0, 85, z, z + 8, 34, STEEL)
        m.barrel(0, 85, 257, 286, 37, IVORY)
        m.barrel(0, 85, 279, 290, 39, BRASS)
        m.barrel(0, 85, 289, 291, 29, INK)
        m.barrel(0, 85, 290, 292, 24, 0x080F18)
        m.box(0, 132, 124, 21, 9, 124, INK)
        m.box(0, 138, 171, 10, 6, 24, LIGHT)
        muzzle = [0, 85, 292]
    else:
        raise ValueError(mode)
    geo = m.mesh()
    return SimpleNamespace(
        MUZZLE=np.asarray(muzzle) * 0.001, geometry=lambda: {"gun": geo}
    )


def encode(geo):
    def enc(x, t):
        return base64.b64encode(x.astype(t).tobytes()).decode("ascii")

    return dict(
        position=enc(geo[0], "<f4"), color=enc(geo[1], "<f4"), index=enc(geo[2], "<u2")
    )
