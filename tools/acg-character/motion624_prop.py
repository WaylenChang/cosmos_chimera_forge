"""Original paired-cord sling, retention grip and release catch."""

import numpy as np
from motion590_prop import hand_pose, spec as spec
from motion436_gloves import THUMB


def right(inv, u):
    base = dict(
        Index=(35.25, 51, 47.5),
        Middle=(36.8, 54, 50),
        Ring=(36.2, 51, 47),
        Little=(27.8, 51, 46),
    )
    base["Index"] = (1 - u) * np.array(base["Index"]) + u * np.array([14, 17, 11])
    thumb = (1 - u) * np.array(THUMB) + u * np.array(
        [[-3, 20, 6], [-1, 21, -7], [7, 12, -3]]
    )
    return hand_pose("Right", inv, base, thumb)


def geometry():
    brown = [0.23, 0.094, 0.037]
    ochre = [0.64, 0.36, 0.12]

    def lathe(rings, n=16):
        verts = []
        colors = []
        faces = []
        for j, (y, r, c) in enumerate(rings):
            for i in range(n):
                a = i * 2 * np.pi / n
                verts.append([r * np.cos(a), y, r * np.sin(a)])
                colors.append(c)
                if j:
                    k = (j - 1) * n + i
                    t = (j - 1) * n + (i + 1) % n
                    faces.extend([[k, k + n, t], [t, k + n, t + n]])
        return np.array(verts), np.array(colors), np.array(faces, np.int32)

    handle = lathe(
        [
            (-0.053, 0, brown),
            (-0.05, 0.019, brown),
            (-0.044, 0.0163, ochre),
            (0.043, 0.0163, ochre),
            (0.05, 0.012, brown),
            (0.059, 0.007, ochre),
            (0.073, 0.006, brown),
            (0.083, 0.009, ochre),
            (0.088, 0.005, ochre),
            (0.088, 0, brown),
        ]
    )
    gray = [0.27, 0.28, 0.27]
    stone = lathe(
        [
            (0.024 * np.sin(a), 0.025 * np.cos(a), gray)
            for a in np.linspace(-np.pi / 2, np.pi / 2, 11)
        ]
    )
    stone[0][:, 1] *= 0.86
    # Trough opens along the launch tangent. The central strap is radially outside the stone.
    x = []
    colors = []
    faces = []
    for j, a in enumerate(np.linspace(-np.pi / 2, np.pi / 2, 17)):
        for k in range(4):
            radius = 0.0275 + 0.003 * (k >= 2)
            x.append(
                [
                    [-0.012, 0.012, 0.012, -0.012][k],
                    radius * np.sin(a),
                    radius * np.cos(a),
                ]
            )
            colors.append(ochre if j in (0, 1, 15, 16) else brown)
            if j:
                m = (j - 1) * 4 + k
                n = (j - 1) * 4 + (k + 1) % 4
                faces.extend([[m, m + 4, n], [n, m + 4, n + 4]])
    for a, b, c, d in [(0, 1, 2, 3), (67, 66, 65, 64)]:
        faces.extend([[a, b, c], [c, d, a]])
    pouch = (np.array(x), np.array(colors), np.array(faces, np.int32))
    return dict(handle=handle, stone=stone, pouch=pouch)
