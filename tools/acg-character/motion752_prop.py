"""Original 428 shoulder prop silhouettes, with one calibrated hand coordinate system."""

from functools import lru_cache
import numpy as np
from motion743_props import (
    Model,
    INK,
    STEEL,
    BRASS,
    RUBBER,
    STRIPE,
    LIGHT,
    IVORY,
    grip as original,
)
from motion603_prop import seat, tilt, palm as palm, REF as REF, shape as shape


def grip(m):
    """Adapt the existing 743 decoration to the 752 right-hand finger shape."""
    start = len(m.parts)
    original(m)
    assert len(m.parts) == start + 8
    for i in (4, 5, 7):
        p, c, f = m.parts[start + i]
        v = p.copy()
        if i == 7:
            # Shorten only the near end, retaining the joint at the far end.
            v[v[:, 2] < 0.050, 2] += 0.006
        else:
            v[:, 2] -= 0.0016
        m.parts[start + i] = (v, c, f)


@lru_cache(None)
def make(style):
    m = Model()
    for s in [-1, 1]:
        start = len(m.parts)
        if s < 0:
            grip(m)
        else:
            m.barrel(0, 0, -61, 95, 16.25, RUBBER, "y", 24)
            m.barrel(0, 0, -71, -61, 19, BRASS, "y")
            m.barrel(0, 0, 64, 92, 19, INK, "y")
        for i in range(start, len(m.parts)):
            v, c, f = m.parts[i]
            m.parts[i] = (v @ tilt(s).T + seat(s), c, f)
    m.box(34, 98, 86, 112, 26, 44, STEEL, 6)
    m.box(73, 98, 86, 32, 30, 48, BRASS, 6)
    m.box(0, 118, -198, 34, 46, 87, STEEL, 7)
    m.box(0, 118, -232, 40, 53, 23, RUBBER, 8)
    m.box(0, 118, -213, 39, 49, 10, BRASS)
    m.box(0, 106, -38, 45, 63, 250, INK, 8)
    m.box(0, 119, -22, 52, 55, 246, STEEL, 7)
    m.box(0, 114, -94, 55, 40, 74, IVORY, 6)
    m.box(0, 118, -124, 58, 42, 9, STRIPE)
    m.box(0, 94, -62, 42, 55, 68, INK, 5)
    m.box(0, 148, -18, 27, 10, 160, INK)
    for j in range(5):
        m.box(0, 117, -33 + j * 14, 54, 18, 7, INK)
    m.box(0, 119, 103, 53, 52, 46, INK, 7)
    if style in ("grenade", "mortar", "burst"):
        end = {"grenade": 429, "mortar": 502, "burst": 406}[style]
        m.barrel(0, 118, 139, 282, 67 if style == "mortar" else 55, STEEL)
        for j in (149, 244, 269):
            m.barrel(
                0,
                118,
                j,
                j + 9,
                68 if style == "mortar" else 56,
                BRASS if j == 244 else INK,
            )
        m.barrel(0, 118, 103, end - 2, 43, INK)
        for j in range(294, end - 50, 26):
            m.barrel(0, 118, j, j + 12, 46, STEEL)
        m.barrel(0, 118, end - 45, end - 8, 49, STRIPE if style != "burst" else IVORY)
        m.barrel(0, 118, end - 9, end, 41, BRASS)
        m.barrel(0, 118, end - 1, end + 1, 34, RUBBER)
        m.box(0, 182, 248, 22, 14, 162, INK)
        m.box(0, 183, 324, 14, 18, 10, LIGHT)
    elif style in ("scatter", "double"):
        end = 448 if style == "scatter" else 525
        for s in [-1, 1]:
            m.barrel(20 * s, 118, 121, end, 19, STEEL)
            m.barrel(20 * s, 118, end - 34, end, 20, INK)
            m.barrel(20 * s, 118, end - 14, end, 19, BRASS)
            m.barrel(20 * s, 118, end - 1, end + 1, 13, RUBBER)
        m.box(0, 144, 281, 16, 16, 308, INK)
        m.box(0, 98, 233, 83, 47, 169, STRIPE, 9)
        for j in range(170, 307, 19):
            m.box(0, 97, j, 85, 49, 9, INK, 9)
        m.box(0, 154, 423, 9, 10, 11, LIGHT)
    else:
        end = {"rifle": 481, "lmg": 554, "smg": 321, "sniper": 667, "marksman": 585}[
            style
        ]
        m.barrel(0, 118, 115, end, 15, INK)
        m.box(0, 118, 177, 50, 55, 151, STEEL, 8)
        m.box(0, 143, 175, 21, 14, 137, INK)
        for j in range(132, 245, 19):
            m.box(0, 118, j, 54, 52, 9, INK, 7)
        m.box(0, 117, 259, 52, 56, 15, BRASS, 7)
        m.barrel(0, 118, end - 74, end, 22, STEEL)
        m.barrel(0, 118, end - 32, end, 23, INK)
        m.barrel(0, 118, end - 12, end, 22, BRASS)
        m.barrel(0, 118, end - 1, end + 1, 16, RUBBER)
        if style in ("sniper", "marksman"):
            m.box(0, 161, 14, 23, 24, 99, BRASS)
            m.barrel(0, 184, -110, 161, 23, INK)
            m.barrel(0, 184, 90, 209, 31, STEEL)
            m.barrel(0, 184, 198, 210, 32, BRASS)
            m.barrel(0, 184, 208, 211, 25, LIGHT)
        elif style == "lmg":
            m.box(0, 71, 192, 88, 116, 86, INK, 9)
            m.box(0, 67, 192, 92, 69, 84, STEEL, 8)
            m.box(0, 61, 194, 94, 11, 86, BRASS)
            for j in range(269, 428, 29):
                m.barrel(0, 118, j, j + 15, 29, STEEL)
        else:
            m.box(0, 75, 164, 38, 90, 52, RUBBER, 5)
            m.box(0, 39, 164, 40, 9, 54, STRIPE)
            m.box(0, 158, -26, 25, 28, 44, BRASS)
            m.box(0, 162, -27, 17, 14, 47, LIGHT)
    return m.mesh(), np.array([0.0, 0.118, (end + 1) * 0.001])
