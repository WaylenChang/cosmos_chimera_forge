"""Rigid launcher proxy. Shoulder and grips use the 603 mechanical dimensions only."""

import numpy as np
from motion603_prop import PAD, MUZZLE, GRIP, seat, palm as hand, shape as shape
from motion505_prop import lathe

from scipy.spatial.transform import Rotation as R


def tilt(s):
    return R.from_euler("x", -23 if s > 0 else -7, degrees=True).as_matrix()


def grip(s):
    offset, basis = hand(s)
    pose = tilt(s) @ R.from_euler("y", -43 if s > 0 else 32, degrees=True).as_matrix()
    return pose @ basis, seat(s) + pose @ offset


def geometry():
    dark = [0.056, 0.102, 0.158]
    jade = [0.047, 0.403, 0.41]
    gold = [0.801, 0.42, 0.084]
    v = []
    c = []
    t = []

    def tube(a, b, r, col, n=16):
        a = np.array(a)
        b = np.array(b)
        length = np.linalg.norm(b - a)
        y = (b - a) / length
        x = np.cross(y, np.eye(3)[abs(y).argmin()])
        x /= np.linalg.norm(x)
        z = np.cross(x, y)
        q, h, i = lathe(
            [(0, 0, col), (0, r, col), (length, r, col), (length, 0, col)], n
        )
        t.append(i + sum(map(len, v)))
        v.append(q @ np.stack([x, y, z]) + a)
        c.append(h)

    for s in (-1, 1):
        base = seat(s)

        def pt(y):
            return base + tilt(s)[:, 1] * y

        tube(pt(-0.068), pt(0.105), GRIP, dark, 24)
        tube(pt(-0.074), pt(-0.067), 0.019, gold)
        tube(pt(0.076), pt(0.094), 0.021, gold)
    tube([0, 0.104, 0.026], [0.084, 0.104, 0.026], 0.019, jade)
    tube(PAD, [0, 0.118, -0.086], 0.023, dark)
    tube(PAD, PAD + [0, 0, 0.021], 0.032, gold)
    tube([0, 0.118, -0.09], [0, 0.118, 0.208], 0.037, jade)
    tube([0, 0.118, 0.2], MUZZLE, 0.027, dark)
    tube([0, 0.118, 0.521], MUZZLE, 0.034, gold)
    tube([-0.055, 0.118, 0.22], [0.055, 0.118, 0.22], 0.046, dark)
    for x in (-0.053, 0.048):
        tube([x, 0.118, 0.22], [x + 0.005, 0.118, 0.22], 0.058, gold)
    return dict(gun=(np.vstack(v), np.vstack(c), np.vstack(t)))
