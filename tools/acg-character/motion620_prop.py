"""Original 428 review meshes: hooked blades and retracting weight."""

from functools import lru_cache
from types import SimpleNamespace
from hashlib import sha256
import numpy as np
from motion576_prop import GRIP as GRIP, shape as shape

REAP = "chr_atk_scythe_reap"
CHAIN = "chr_atk_sickle_chain_throw"
CLIPS = (REAP, CHAIN)
LEFT = -0.067
RIGHT = 0.067
EYE = 0.143
BALL = 0.039


def palm(s, k=REAP):
    return np.array([0.044 * s, LEFT * s if k == REAP else 0.0, -0.0665]), np.array(
        [[0, s, 0], [0, 0, 1], [s, 0, 0.0]]
    )


def seat(side, k):
    return 0 if k == CHAIN else LEFT if side == "Left" else RIGHT


def merge(parts):
    p = []
    c = []
    f = []
    start = 0
    for a, b, i in parts:
        p.append(a)
        c.append(b)
        f.append(i + start)
        start += len(a)
    return np.concatenate(p), np.concatenate(c), np.concatenate(f)


STEEL = [0.34, 0.52, 0.64]
BRASS = [0.62, 0.29, 0.075]
WOOD = [0.11, 0.042, 0.028]


def solid(rows, color):
    n = len(rows[0])
    m = len(rows)
    indices = []
    for j in range(m - 1):
        for i in range(n):
            a, b = n * j + i, n * j + (i + 1) % n
            indices.extend([(a, a + n, b), (b, a + n, b + n)])
    for i in range(1, n - 1):
        j = (m - 1) * n
        indices.extend([(0, i, i + 1), (j, j + i + 1, j + i)])
    p = np.array(rows).reshape(-1, 3)
    return p, np.tile(color, (len(p), 1)), np.array(indices, dtype=np.int32)


def lathe(profile, color, n=20):
    a = np.arange(n) * 2 * np.pi / n
    return solid(
        [
            np.column_stack([r * np.cos(a), a * 0 + y, r * np.sin(a)])
            for y, r in profile
        ],
        color,
    )


def shaft(a, b, r, c):
    return lathe([(a, r), (b, r)], c)


def blade(length, scale):
    # Spine curves around the contact edge towards the hands.
    rows = []
    for z, center, r in [
        (-0.05, 0.00, 0.032),
        (0.04, 0.022, 0.045),
        (0.17, 0.015, 0.040),
        (0.27, -0.033, 0.035),
        (0.35, -0.111, 0.022),
        (0.40, -0.223, 0.003),
    ]:
        points = [
            (-0.26 * r, center + r, z),
            (0.26 * r, center + r, z),
            (0.15 * r, center - r, z),
            (-0.15 * r, center - r, z),
        ]
        rows.append(scale * np.asarray(points) + [0, length, 0])
    return solid(rows, STEEL)


@lru_cache(None)
def geometry(k):
    if k == "weight":
        a = np.linspace(-1.49, 1.49, 11)
        return lathe(list(zip(BALL * np.sin(a), BALL * np.cos(a))), BRASS, 14)
    if k == "spool":
        return merge(
            [
                shaft(-0.079, 0.098, GRIP, WOOD),
                shaft(0.078, 0.102, 0.031, STEEL),
                shaft(0.102, EYE, 0.014, BRASS),
            ]
        )
    assert k in CLIPS
    a, b, scale = (-0.19, 1.08, 1.0) if k == REAP else (-0.093, 0.252, 0.44)
    return merge(
        [
            shaft(a, b, GRIP, WOOD),
            shaft(a - 0.015, a, 0.022, BRASS),
            shaft(b - 0.053, b + 0.022, 0.022, BRASS),
            blade(b, scale),
        ]
    )


def model(k):
    return SimpleNamespace(
        PIN=sha256(geometry(k)[0].tobytes()).hexdigest(), ASSET="620 " + k, SCALE=1.0
    )


def mark():
    return np.array([0, 1.08 - 0.033 - 0.035, 0.27])
