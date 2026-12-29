"""Measured 428 hand alignment on the project modular hammer."""

from hashlib import sha256
from functools import lru_cache
import numpy as np
from motion493_prop import geometry as modular, RADIUS
from motion430_fist import hand_pose

GRIP = RADIUS
ASSET = "Project modular hammer"
SCALE = 1.0
PIN = sha256(modular()["hammer"][0].tobytes()).hexdigest()
PIVOT = 0.198
LEFT = -0.097
RIGHT = 0.097


@lru_cache(None)
def geometry():
    p, c, i = modular()["hammer"]
    return p - [0.0, PIVOT, 0.0], c, i


def shape(inv, side):
    return hand_pose(
        side,
        inv,
        dict(
            Index=(31, 51, 44),
            Middle=(34, 52, 47),
            Ring=(31, 50, 45),
            Little=(29, 47, 42),
        ),
        ((-6, 23, 10), (17, 21, -9), (14, 1, -8)),
    )


def palm(s):
    return np.array([0.0665 * s, LEFT * s, -0.044 * s]), np.array(
        [[-1.0, 0, 0], [0, 0, -s], [0, -s, 0]]
    )
