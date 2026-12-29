"""Generated seed and raised planting row in body coordinates."""

import numpy as np
from motion465_prop import Mesh
from motion429_rig import require

RADIUS = 0.0058
SOIL = 0.0982
HEIGHT = 0.021
WIDTH = 0.052
TRAVEL = 0.076
RELEASE = 37
SWEEP = (47, 53)
SEED = np.array([-0.08184, -0.04762, 0.03103])


def geometry():
    seed = Mesh()
    # A yellow seed with a pale cap.
    t = np.linspace(-np.pi / 2, np.pi / 2, 17)
    seed.rings(
        [(RADIUS * np.sin(v), RADIUS * max(0, np.cos(v) - 1e-16)) for v in t],
        [0.98, 0.59, 0.083],
        24,
    )
    for j, p in enumerate(seed.pos):
        if p[1] > 0.004:
            seed.color[j] = [1.0, 0.82, 0.37]
    bed = Mesh()
    bed.rings(
        [
            (0, 0),
            (0, 0.197),
            (0.025, 0.196),
            (0.053, 0.185),
            (0.083, 0.170),
            (SOIL, 0.155),
            (SOIL, 0),
        ],
        [0.26, 0.121, 0.045],
        48,
    )
    cover = Mesh()
    # Open bottom. The soil underneath closes the boundary throughout the gesture.
    cover.rings(
        [(HEIGHT * (1 - (r / WIDTH) ** 2), r) for r in np.linspace(WIDTH, 0, 17)],
        [0.42, 0.193, 0.067],
        48,
    )
    for obj in (cover, bed):
        for j, (x, y, z) in enumerate(obj.pos):
            shade = (
                1.0
                + 0.08 * np.sin(108 * x) * np.sin(133 * z)
                + 0.04 * np.sin(221 * (x - z))
            )
            obj.color[j] = np.array(obj.color[j]) * shade
    return {"seed": seed.mesh(), "bed": bed.mesh(), "cover": cover.mesh()}


def payload(p, m):
    origin = p["RightHand"] + m["RightHand"] @ SEED
    rotation = m["RightHand"].copy()
    f = np.arange(len(origin))
    origin[RELEASE:] = origin[RELEASE]
    rotation[RELEASE:] = rotation[RELEASE]
    duration = np.maximum(f - RELEASE, 0) / 30
    origin[:, 1] = np.maximum(SOIL + RADIUS, origin[:, 1] - 4.905 * duration**2)
    bed = origin[-1].copy()
    bed[1] = 0
    a, b = SWEEP
    t = np.clip((f - a) / (b - a), 0, 1)
    cover = np.repeat(bed[None, :], len(f), axis=0)
    cover[:, 0] -= TRAVEL * (1 - t * t * (3 - 2 * t))
    cover[:, 1] = SOIL
    require(np.allclose(origin[41:, 1], SOIL + RADIUS), "Landing")
    require(
        np.allclose(cover[b:, [0, 2]], bed[[0, 2]]) and HEIGHT > 2 * RADIUS, "Cover"
    )
    return dict(origin=origin, rotation=rotation, bed_origin=bed, cover_origin=cover)
