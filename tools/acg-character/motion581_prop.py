"""WarBanner geometry. Intervals are half-open. The staff and crosspiece retain original vertices."""

import numpy as np
from functools import lru_cache
from human_deformation import read
from motion429_hands import BASE, check
from hashlib import sha256

ASSET = BASE / "release-room/routes/media/WarBanner.glb"
HASH = "107201fbfec85d9c3337d906bc7fcb5439eaf70cb72ebd4dd5af9c13ceaf8909"
GRIP = {"Left": 0.095, "Right": 0.244}
STAFF = [0, 96]
PANEL = [132, 168]
BANDS = 20
MOVING = [456, 456 + 24 * BANDS + 12]


@lru_cache(None)
def hardware():
    raw, doc, arr = read(ASSET)
    check(sha256(raw).hexdigest() == HASH, "WarBanner update")
    pr = doc["meshes"][0]["primitives"][0]
    xyz, rgb = [arr(pr["attributes"][k]).astype(float) for k in ("POSITION", "COLOR_0")]
    require = check
    require(
        np.array_equal(arr(pr["indices"]).ravel(), np.arange(492)), "Triangle order"
    )
    mask = np.ones(len(xyz), bool)
    mask[132:168] = False
    require(np.allclose(abs(xyz[~mask, 0]), 0.24), "Panel range")
    # Split the original front, rear and side triangles into transverse strips.
    cloth = xyz[~mask]
    side = np.ptp(cloth.reshape(-1, 3, 3)[:, :, 1], axis=1) > 0.1
    repeat = np.repeat(side, 3)
    ix = np.r_[np.tile(np.nonzero(repeat)[0], BANDS), np.nonzero(~repeat)[0]]
    source = cloth[ix]
    t = np.rint((0.97 - source[:, 1]) / 0.64).astype(int)
    t[: 24 * BANDS] += np.repeat(np.arange(BANDS), 24)
    t[-12:] *= BANDS
    colors = np.vstack([rgb[mask], rgb[~mask][ix]])
    return xyz[mask], source, colors, t


def posed(progress):
    base, panel, color, t = hardware()
    # A tensioned accordion. Every centreline span has the same material length.
    phase = np.arccos(np.clip(0.25 + 0.75 * progress, 0, 1))
    angles = phase * (-1.0) ** np.arange(BANDS)
    length = 0.64 / BANDS
    y = 0.97 - np.r_[0, np.cumsum(np.cos(angles)) * length]
    z = 0.020 + np.r_[0, np.cumsum(np.sin(angles)) * length]
    b = panel.copy()
    b[:, 1] = y[t]
    b[:, 2] = z[t] + np.sign(b[:, 2]) * 0.004
    return np.vstack([base, b])


def geometry():
    v = posed(0)
    return dict(
        banner=(v, hardware()[2], np.arange(len(v), dtype="<i4").reshape(-1, 3))
    )
