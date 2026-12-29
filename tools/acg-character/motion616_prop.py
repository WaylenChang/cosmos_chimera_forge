"""Compact 428 project blade with a fitted open leather sleeve, dimensions in metres."""

from functools import lru_cache
import numpy as np
from motion590_prop import geometry as source, spec as spec, hand_pose
from motion436_gloves import THUMB

TIP = 0.248
SLOT = 0.121
DRAW_DISTANCE = 0.151


@lru_cache(None)
def geometry():
    x, c, f = source()["dagger"]
    x = x.copy()
    # Keep the existing fitted handle and pommel. Shorten blade and guard wings for a belt knife.
    x[168:540, 1] = 0.09 + (x[168:540, 1] - 0.09) * (TIP - 0.09) / (
        x[:, 1].max() - 0.09
    )
    x[168:540, 0] *= 0.75
    x[168:540, 2] *= 0.63
    x[612:, 2] *= 0.48
    x[612:, 1] = 0.082 + (x[612:, 1] - 0.082) * 0.55
    out = dict(dagger=(x, c, f))
    v = []
    paint = []
    faces = []

    def box(a, b, color):
        off = len(v)
        basis = np.array(
            [
                [0, 0, 0],
                [1, 0, 0],
                [1, 1, 0],
                [0, 1, 0],
                [0, 0, 1],
                [1, 0, 1],
                [1, 1, 1],
                [0, 1, 1],
            ]
        )
        v.extend(a + np.subtract(b, a) * basis)
        paint.extend([color] * 8)
        for i, j, k, lst in [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 4, 7, 3),
            (2, 6, 5, 1),
            (0, 1, 5, 4),
            (3, 7, 6, 2),
        ]:
            faces.extend([[off + i, off + j, off + k], [off + k, off + lst, off + i]])

    leather = [0.107, 0.047, 0.028]
    brass = [0.67, 0.39, 0.10]
    for a, b, color in [
        (SLOT, 0.133, brass),
        (0.133, 0.241, leather),
        (0.241, 0.254, brass),
    ]:
        for sign in [-1, 1]:
            center = sign * 0.014
            box([center - 0.002, a, -0.026], [center + 0.002, b, 0.026], color)
            center = sign * 0.024
            box([-0.012, a, center - 0.002], [0.012, b, center + 0.002], color)
    box([-0.016, 0.254, -0.026], [0.016, 0.26, 0.026], leather)
    # Back plate reaches the outside of the left hip, clear of the moving slot.
    box([-0.006, 0.186, -0.042], [0.016, 0.234, -0.026], leather)
    box([0.003, 0.181, -0.049], [0.023, 0.24, -0.042], leather)
    box([0.003, 0.222, -0.042], [0.023, 0.23, -0.038], brass)
    out["sheath"] = (np.array(v), np.array(paint), np.array(faces, np.int32))
    return out


def right(inv, u):
    # u=0 closed. First open the web, then move the palm away.
    source = dict(
        Index=(35.25, 51, 47.5),
        Middle=(36.8, 54, 50),
        Ring=(36.2, 51, 47),
        Little=(27.8, 51, 46),
    )
    curl = {
        k: (1 - u) * np.array(t) + u * np.array([15, 14, 8]) for k, t in source.items()
    }
    thumb = (1 - u) * np.array(THUMB) + u * np.array(
        [[-3, 20, 6], [-1, 21, -7], [7, 12, -3]]
    )
    return hand_pose("Right", inv, curl, thumb)
