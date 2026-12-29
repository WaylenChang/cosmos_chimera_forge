"""Static 428 project HeavyCrossbow with twin forward-supported fantasy grips."""

from functools import lru_cache
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion478_prop import (
    ASSET as ASSET,
    PIN as PIN,
    SCALE as SCALE,
    geometry as project,
)
from motion576_prop import GRIP as GRIP, shape as shape

RIGHT = np.array([0.0, 0.0, -0.076])
LEFT = np.array([0.074, 0.0, 0.067])
REF = np.array([0.0, 0.118, -0.195])
PAD = REF - [0, 0, 0.049]
MUZZLE = np.array([0.0, 0.118, 0.555])


def seat(s):
    return LEFT if s > 0 else RIGHT


def tilt(s):
    return R.from_euler("x", 0.20 if s > 0 else 0.24).as_matrix()


def palm(s):
    return np.array([0.044 * s, 0.0, -0.0665]), np.array(
        [[0, s, 0], [0, 0, 1], [s, 0, 0.0]]
    )


@lru_cache(None)
def geometry():
    points, col, idx = project()
    mask = np.r_[0:36, 72 : len(points)]
    parts = [points[mask] + [0, 0.118, -0.059]]
    colors = [col[mask]]
    purple = col[0]
    gold = col[612]
    ivory = col[75]
    glow = np.array([0.12, 0.87, 1.0])

    def tube(a, b, r, c, n=12):
        a = np.array(a)
        b = np.array(b)
        axis = b - a
        axis /= np.linalg.norm(axis)
        z = np.eye(3)[np.abs(axis).argmin()]
        u = np.cross(z, axis)
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        angle = np.arange(n) * (2 * np.pi / n)
        circ = (np.cos(angle[:, None]) * u + np.sin(angle[:, None]) * v) * r
        xyz = []
        for i in range(n):
            m, p = circ[i - 1], circ[i]
            xyz.extend(
                [
                    a + m,
                    a + p,
                    b + p,
                    b + p,
                    b + m,
                    a + m,
                    a,
                    a + p,
                    a + m,
                    b,
                    b + m,
                    b + p,
                ]
            )
        parts.append(np.array(xyz))
        colors.append(np.tile(c, (len(xyz), 1)))

    for s in (1, -1):
        base = seat(s)
        d = tilt(s)[:, 1]
        tube(base - d * 0.068, base + d * 0.108, GRIP, purple)
        tube(base - d * 0.074, base - d * 0.066, 0.019, gold)
        tube(base + d * 0.073, base + d * 0.096, 0.021, gold)
    tube([0.0, 0.104, 0.087], [0.084, 0.104, 0.087], 0.019, ivory)
    tube(PAD, [0.0, 0.118, -0.125], 0.022, purple)
    tube(PAD + [0.0, 0.0, 0.012], [0.0, 0.118, -0.207], 0.024, gold)
    tube([0.0, 0.118, 0.34], MUZZLE - [0.0, 0.0, 0.003], 0.039, purple)
    for z in (0.38, 0.47, 0.536):
        tube([0.0, 0.118, z - 0.012], [0.0, 0.118, z + 0.012], 0.044, gold)
    tube([0.0, 0.118, 0.55], MUZZLE, 0.029, glow)
    p = np.vstack(parts)
    return p, np.vstack(colors), np.arange(len(p)).reshape(-1, 3)
