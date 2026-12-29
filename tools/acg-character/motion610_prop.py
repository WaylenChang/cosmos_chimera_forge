"""428 dual grip. Static modular hammer and double axe project geometry."""

from functools import lru_cache
import numpy as np
import motion576_prop as hammer
import motion583_prop as axe
from motion576_prop import GRIP as GRIP, shape as shape

LEFT = -0.065
RIGHT = 0.065


def palm(s):
    return np.array([0.044 * s, LEFT * s, -0.0665]), np.array(
        [[0, s, 0], [0, 0, 1], [s, 0, 0.0]]
    )


def model(k):
    return axe if k in ("chr_atk_axe_hammer_2h_dash", "chr_atk_melee_burst") else hammer


@lru_cache(None)
def geometry(k):
    src = model(k)
    p, c, i = src.geometry()
    p = p.copy()
    if src is axe:
        # Reposition only the top of the haft and the head together.
        p[p[:, 1] > 0.45, 1] += 0.334
        p[p[:, 1] < -0.21, 1] = -0.190
    return p, c, i


def mark(k):
    p = geometry(k)[0]
    rim = p[p[:, 2] > p[:, 2].max() - 0.0001]
    return (rim.min(0) + rim.max(0)) / 2
