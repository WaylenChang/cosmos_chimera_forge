"""Open camp pot and independently tossed round produce, in model space."""

import hashlib
import numpy as np
from scipy.spatial.transform import Rotation as R
from human_deformation import read
import motion429_hands as h
from motion429_rig import require

RELEASE = np.array([0.0, 1.172, 0.422])
POT = np.array([0, 0.354, 1.134])
SPLASH = POT + [0, 0.235, 0]
RADIUS = 0.050
HIT = SPLASH + [0, RADIUS, 0]


def flight(grid, rows):
    t = np.clip((grid - 15) / 30, 0, 0.5)
    origin = RELEASE + (HIT - RELEASE) * (t[:, None] * 2)
    origin[:, 1] += 4.905 * t * (0.5 - t)
    origin[grid <= 15, 1:] = rows[grid <= 15, 5:7]
    landing = np.clip((grid - 30) / 1.5, 0, 1)
    fraction = ((RELEASE[1] - HIT[1]) * 2 + 2.4525) * 0.05 / 0.119
    origin[:, 1] -= (
        0.119
        * landing
        * (fraction + (3 - 2 * fraction) * landing + (fraction - 2) * landing**2)
    )
    origin[:, 2] += 0.016 * landing * (2 - landing)
    rotation = R.from_rotvec(
        np.clip((grid - 15) / 30, 0, 0.55)[:, None] * [4, 1.4, -0.4]
    ).as_matrix()
    return origin, rotation, grid < 31.5


SCALE = 1.85


def lathe(profile, steps):
    points = []
    colors = []
    tris = []
    for i, (y, r, col) in enumerate(profile):
        for j in range(steps):
            t = 2 * np.pi * j / steps
            points.append([r * np.cos(t), y, r * np.sin(t)])
            colors.append(col)
            if i:
                x = (i - 1) * steps + j
                z = (i - 1) * steps + (j + 1) % steps
                if profile[i - 1][1]:
                    tris.append([x, x + steps, z])
                if r:
                    tris.append([x + steps, z + steps, z])
    return np.array(points), np.array(colors), np.array(tris, dtype="i4")


def geometry():
    raw, doc, arr = read(h.BASE / "release-room/routes/media/CookingPot.glb")
    require(
        hashlib.sha256(raw).hexdigest()
        == "5f946ff2dacbf7d9f01874136b7f6bc832afba34c11e6f1781daa74269eeef07",
        "Pot changed",
    )
    pr = doc["meshes"][0]["primitives"][0]
    v = arr(pr["attributes"]["POSITION"])
    c = arr(pr["attributes"]["COLOR_0"])[:, :3]
    tri = arr(pr["indices"]).reshape(-1, 3)
    # Separate removable lid, whose bottom sits 1 mm above the rim.
    use = v[tri, 1].max(1) < 0.1622
    require(np.all(v[tri[~use], 1] > 0.1622), "Mixed lid")
    ids, f = np.unique(tri[use], return_inverse=True)
    v = v[ids].astype(float) * SCALE
    c = c[ids]
    f = f.reshape(-1, 3)
    iron = [0.199, 0.219, 0.25]
    brass = [0.89, 0.493, 0.133]
    clay = [0.48, 0.205, 0.115]
    coal = [0.233, 0.084, 0.065]
    glow = [1, 0.223, 0.04]
    lining = [0.149, 0.13, 0.115]
    parts = [
        (v, c, f),
        lathe(
            [
                (-0.354, 0, coal),
                (-0.354, 0.275, coal),
                (-0.328, 0.284, clay),
                (-0.302, 0.283, iron),
                (-0.293, 0.28, brass),
                (-0.278, 0.27, clay),
                (-0.176, 0.228, clay),
                (-0.155, 0.245, iron),
                (-0.131, 0.249, iron),
                (-0.126, 0.21, glow),
                (-0.072, 0.184, glow),
                (-0.054, 0.221, iron),
                (-0.029, 0.222, iron),
                (-0.021, 0.209, brass),
                (0, 0.208, iron),
                (0, 0, lining),
            ],
            24,
        ),
        lathe(
            [
                (0.235, 0.250, [0.89, 0.361, 0.066]),
                (0.235, 0.205, [1, 0.538, 0.131]),
                (0.235, 0, [0.94, 0.394, 0.073]),
            ],
            40,
        ),
    ]
    vs, cs, fs = zip(*parts)
    pot = (
        np.vstack(vs),
        np.vstack(cs),
        np.vstack([f + sum(map(len, vs[:i])) for i, f in enumerate(fs)]).astype("i4"),
    )
    # Rounded orchard vegetable with a small star-shaped calyx. Keep the green
    # marking on the flesh so its envelope remains spherical.
    t = np.linspace(-np.pi / 2, np.pi / 2, 31)
    food = lathe(
        [
            (
                RADIUS * np.sin(a),
                RADIUS * np.cos(a) if abs(a) < np.pi / 2 else 0,
                [
                    0.708 + 0.28 * (np.cos(a) ** 2),
                    0.075 + 0.166 * (a * 2 / np.pi + 1) / 2,
                    0.042,
                ],
            )
            for a in t
        ],
        60,
    )
    vertices, rgb, _ = food
    r = np.linalg.norm(vertices[:, ::2], axis=1)
    green = (vertices[:, 1] > 0.035) & (
        r < 0.013 + 0.011 * np.cos(5 * np.arctan2(vertices[:, 2], vertices[:, 0]))
    )
    rgb[green] = [0.326, 0.642, 0.117]
    return dict(pot=pot, food=food)
