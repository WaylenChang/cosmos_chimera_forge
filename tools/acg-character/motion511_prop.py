from motion505_prop import lathe
from motion433_guard import axis, unit
from scipy.spatial.transform import Rotation as R

import numpy as np

TARGET = np.array([-0.190, 0.552, 0.440])
BASE = TARGET * [1, 0, 1] + [0.128, 0, 0.044]
SOCKET = np.array([-0.08816312595, -0.05070332728, 0.033])
RADIUS = 0.01375
ATTACH = TARGET + unit(np.array([0.82, -0.49, 0.45])) * RADIUS


def globe(r):
    t = np.linspace(-np.pi / 2, np.pi / 2, 25)
    return lathe(
        [
            (
                r * np.sin(a),
                r * np.cos(a) if abs(a) < np.pi / 2 else 0,
                [0.83 + 0.13 * np.sin(a), 0.076 + 0.12 * np.sin(a) ** 2, 0.281],
            )
            for a in t
        ],
        32,
    )


def geometry():
    stems = []
    leaf = np.array([0.253, 0.614, 0.121])
    dark = np.array([0.128, 0.352, 0.146])
    bark = np.array([0.412, 0.448, 0.141])

    def grow(a, b, w0, w1, col, col2):
        length = np.linalg.norm(b - a)
        x, c, f = lathe(
            [(0, 0, col), (0, w0, col), (length, w1, col2), (length, 0, col2)], 8
        )
        stems.append(
            (x[:, [1, 0, 2]] @ axis(b - a, [0, 0, 1]).T + a - BASE, c, f[:, ::-1])
        )

    def sprout(a, az, dist, dy, width):
        rot = R.from_euler("y", az, degrees=True).as_matrix()
        # A folded and pointed leaf blade.
        v = np.array(
            [
                [0, 0, 0],
                [dist * 0.45, dy * 0.45, -width],
                [dist * 0.45, dy * 0.45 + 0.017, 0],
                [dist * 0.45, dy * 0.45, width],
                [dist, dy, 0],
            ]
        )
        f = np.array([[0, 2, 1], [0, 3, 2], [2, 4, 1], [2, 3, 4]])
        stems.append(
            (
                v @ rot.T + a - BASE,
                np.array([dark, dark, leaf, dark, leaf]),
                np.vstack([f, f[:, ::-1]]),
            )
        )

    a = BASE + [-0.011, 0.158, 0.013]
    b = BASE + [-0.063, 0.344, 0.017]
    c = BASE + [-0.052, 0.478, 0.014]
    d = ATTACH + unit(ATTACH - TARGET) * 0.029
    grow(BASE, a, 0.012, 0.008, bark, dark)
    grow(a, b, 0.008, 0.006, dark, dark)
    grow(b, c, 0.006, 0.004, dark, leaf)
    grow(c, d, 0.004, 0.0025, leaf, dark)
    grow(d, ATTACH, 0.0025, 0.0016, dark, bark)
    for i in range(8):
        sprout(
            BASE + [0, 0.018 + 0.012 * i, 0],
            45 * i + 16,
            0.130 + 0.018 * (i % 3),
            0.054 * (1 + i % 2),
            0.052,
        )
    for i in range(6):
        sprout(a + (b - a) * (i + 1) / 7, i * 138, 0.119, 0.046, 0.032)
    for i in [0, 1]:
        end = b + [0.115, 0.098, -0.08 + i * 0.14]
        grow(b, end, 0.005, 0.0025, dark, leaf)
        sprout(end, 23 + 313 * i, 0.084, 0.018, 0.024)
        sprout(end, 99 + 163 * i, 0.060, 0.045, 0.022)
        v, col, f = globe(0.011)
        stems.append((v + end - BASE + [0, 0.010, 0], col, f))
    v, col, f = zip(*stems)
    plant = (
        np.vstack(v),
        np.vstack(col),
        np.vstack([t + sum(map(len, v[:i])) for i, t in enumerate(f)]).astype("i4"),
    )
    plant[0][:, 1] = np.maximum(plant[0][:, 1], 0.0)
    return dict(plant=plant, berry=globe(RADIUS))
