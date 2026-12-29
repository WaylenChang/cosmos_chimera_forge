"""Decorative AGC shoulder projector with an illuminated light cap. Metres, local +Z."""

from functools import lru_cache
import numpy as np
from motion743_props import Model, INK, STEEL, IVORY, BRASS, RUBBER, STRIPE, LIGHT
from motion603_prop import palm as palm, tilt as tilt, shape as shape, GRIP

K = "chr_atk_rocket_launcher_2h_line"
REF = np.array([0.0, 0.155, -0.190])
PAD = np.array([0.0, 0.099, -0.186])
MUZZLE = np.array([0.0, 0.155, 0.416])


def seat(s):
    return np.array([0.094, 0.0, 0.074]) if s > 0 else np.array([0.0, 0.0, -0.066])


@lru_cache(None)
def geometry(k=K):
    if k != K:
        raise KeyError(k)
    m = Model()
    # Twin coloured handles share the 428 calibrated finger contact shape.
    for s in (1, -1):
        first = len(m.parts)
        m.barrel(0, 0, -69, 110, 1000 * GRIP, RUBBER, "y", 24)
        m.barrel(0, 0, -72, -65, 20, BRASS, "y")
        m.barrel(0, 0, 69, 102, 21, STEEL, "y")
        m.barrel(0, 0, 85, 90, 22, LIGHT, "y")
        for i in range(first, len(m.parts)):
            v, c, f = m.parts[i]
            m.parts[i] = (v @ tilt(s).T + seat(s), c, f)
    m.box(43, 102, 94, 140, 28, 43, STEEL, 6)
    m.box(78, 107, 93, 56, 15, 48, IVORY)
    m.box(0, 105, -43, 44, 31, 52, INK, 5)
    m.box(0, 111, -186, 55, 24, 114, RUBBER, 7)
    m.box(0, 124, -183, 60, 25, 122, STEEL, 8)
    m.barrel(0, 155, -350, 389, 47, STEEL, n=12)
    for z0, z1, r, c in [
        (-364, -337, 54, INK),
        (-366, -362, 42, BRASS),
        (-332, -278, 53, STRIPE),
        (-276, -268, 54, IVORY),
        (-238, -229, 52, INK),
        (-109, -97, 52, BRASS),
        (-15, 10, 52, INK),
        (12, 104, 51, IVORY),
        (77, 89, 52, STRIPE),
        (113, 225, 50, STEEL),
        (227, 249, 54, INK),
        (249, 259, 55, BRASS),
        (261, 330, 54, IVORY),
        (328, 350, 57, STRIPE),
        (353, 397, 63, INK),
        (393, 404, 64, BRASS),
        (404, 409, 45, RUBBER),
        (409, 414, 33, LIGHT),
        (414, 416, 22, IVORY),
    ]:
        m.barrel(0, 155, z0, z1, r, c, n=12)
    for side in (-1, 1):
        m.box(side * 48, 157, 158, 12, 32, 120, INK, 4)
        m.box(side * 55, 157, 152, 4, 8, 86, LIGHT)
        m.box(side * 54, 157, 200, 6, 24, 8, BRASS)
        m.box(side * 53, 155, -302, 7, 22, 35, IVORY)
    m.box(0, 208, 108, 28, 16, 155, INK, 5)
    m.box(0, 217, 159, 20, 6, 15, LIGHT)
    return m.mesh()
