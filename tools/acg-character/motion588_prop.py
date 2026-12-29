"""428 static calibration for a parallel two-handed sword hilt."""

from functools import lru_cache
import numpy as np
from motion495_prop import (
    ASSET as ASSET,
    PIN as PIN,
    SCALE as SCALE,
    geometry as project,
)
from motion576_prop import shape as shape, GRIP as GRIP

LEFT = -0.052
RIGHT = 0.052


@lru_cache(None)
def geometry():
    src, c, i = project()
    p = src.copy()
    radial = np.linalg.norm(p[:, [0, 2]], axis=1)
    wall = (np.isclose(p[:, 1], -0.1165) | np.isclose(p[:, 1], 0.116)) & (
        radial > 0.010
    )
    assert wall.sum() == 80
    p[wall, 0] *= GRIP / radial[wall]
    p[wall, 2] *= GRIP / radial[wall]
    return p, c, i


def palm(s):
    return np.array([0.044 * s, LEFT * s, -0.0665]), np.array(
        [[0, s, 0], [0, 0, 1], [s, 0, 0.0]]
    )


def edge():
    p = geometry()[0]
    return p[np.argmax(p[:, 2] - 100 * abs(p[:, 1] - 0.75439))]
