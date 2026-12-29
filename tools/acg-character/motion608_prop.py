"""Project Wand crown with a short perpendicular AGC grip. +Z = emitter."""

import numpy as np
from hashlib import sha256
from motion429_hands import BASE
from motion429_rig import require
from human_deformation import read

SOURCE = BASE / "release-room/routes/media/Wand.glb"
DIGEST = "e8ce215a48be64a382e52ad2ec055bd6da82a7c934c4436931db531ed341203c"
MUZZLE = np.array([0, 0.089, 0.348 * 0.70 + 0.070])


def geometry():
    raw, d, a = read(SOURCE)
    require(sha256(raw).hexdigest() == DIGEST, "Different wand asset")
    pr = d["meshes"][0]["primitives"][0]
    v, c = [a(pr["attributes"][k]).astype(float) for k in ("POSITION", "COLOR_0")]
    tri = a(pr["indices"]).reshape(-1, 3)
    crown = v[:, [0, 2, 1]] * [0.70, -0.70, 0.70] + [0, 0.089, 0.070]
    grip = v[:96].copy()
    original = grip[:, 1]
    for y, new in [(-0.147, -0.077), (0.231, 0.086)]:
        mask = np.abs(original - y) < 1e-4
        grip[mask, 0] *= 0.01625 / (0.014 if y < 0 else 0.018)
        grip[mask, 2] *= 0.01625 / (0.014 if y < 0 else 0.018)
        grip[mask, 1] = new
    vertices = np.vstack([grip, crown])
    return {
        "wand": (
            vertices,
            np.vstack([c[:96], c]),
            np.vstack([tri[:32], tri + 96]).astype(np.int32),
        )
    }
