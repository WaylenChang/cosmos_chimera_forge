"""Mass-balanced two-hand conversions of the project's hammer and double axe."""

from functools import lru_cache
import numpy as np
from motion610_prop import (
    model,
    shape as shape,
    GRIP as GRIP,
    geometry as stock,
    hammer,
)

LEFT = -0.183
RIGHT = 0.183
TAIL = -0.319
CAP = -0.252
R = 0.036


def palm(s):
    return np.array([0.044 * s, LEFT * s, -0.0665]), np.array(
        [[0, s, 0], [0, 0, 1], [s, 0, 0.0]]
    )


@lru_cache(None)
def geometry(k):
    p, c, f = stock(k)
    p = p.copy()
    if model(k) is hammer:
        # Retain the hammer's striking faces. Extend the constant grip section to the rear.
        p[p[:, 1] < -0.17, 1] -= 0.081
        p[p[:, 1] > 0.45, 1] += 0.085
    else:
        p[p[:, 1] < -0.17, 1] = -0.274
        p[p[:, 1] > 0.45, 1] -= 0.079
    a = np.arange(16) * np.pi / 8
    bottom = np.stack([R * np.cos(a), a * 0 + TAIL, R * np.sin(a)], axis=1)
    top = bottom.copy()
    top[:, 1] = CAP
    cap = []
    for i in range(16):
        j = (i + 1) % 16
        cap.extend(
            [
                [bottom[i], top[i], top[j]],
                [bottom[i], top[j], bottom[j]],
                [[0, TAIL, 0], bottom[i], bottom[j]],
                [[0, CAP, 0], top[j], top[i]],
            ]
        )
    xyz = np.array(cap).reshape(-1, 3)
    return (
        np.vstack([p, xyz]),
        np.vstack([c, np.tile([0.30, 0.155, 0.059], (len(xyz), 1))]),
        np.vstack([f, len(p) + np.arange(len(xyz)).reshape(-1, 3)]),
    )


def mark(k):
    p = geometry(k)[0]
    rim = p[p[:, 2] > p[:, 2].max() - 0.0001]
    return (rim.min(0) + rim.max(0)) / 2
