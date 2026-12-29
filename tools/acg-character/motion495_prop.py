"""Original 428 fit of the project's great sword. Shaft along +Y, leading edge +Z."""

from functools import lru_cache
from hashlib import sha256
import json
import struct
from zipfile import ZipFile
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion439_grip import ZIP
from motion430_fist import hand_pose
from motion431_legs import check

ASSET = "weapons_gear_glb_35/tryon_greatsword_t3.glb"
PIN = "f3ceb993123ea6f50fe84a44994ff766eb71300ecc100e0c022c48b216578fd0"
SCALE = 0.75
GRIP = 0.0161
SHIFT = 0.116
RIGHT = 0.052
LEFT = -0.052
SUPPORT = 0.413


@lru_cache(maxsize=1)
def geometry():
    with ZipFile(ZIP) as archive:
        raw = archive.read(ASSET)
    check(sha256(raw).hexdigest() == PIN, "Source great sword changed")
    n = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + n])
    prim = doc["meshes"][0]["primitives"][0]

    def data(k):
        a = doc["accessors"][k]
        v = doc["bufferViews"][a["bufferView"]]
        start = 28 + n + v.get("byteOffset", 0) + a.get("byteOffset", 0)
        size = {"VEC3": 3, "SCALAR": 1}[a["type"]]
        typ = {5125: "<u4", 5126: "<f4"}[a["componentType"]]
        return np.frombuffer(raw, typ, a["count"] * size, start).reshape(-1, 3)

    p, c = [data(prim["attributes"][k]).astype(float) for k in ["POSITION", "COLOR_0"]]
    idx = data(prim["indices"]).astype(int)
    check(len(p) == 690 and np.array_equal(idx.ravel(), np.arange(690)), "Topology")
    shaft = (np.abs(p[:, 1] + 0.155) < 0.15501) & (
        np.abs(np.linalg.norm(p[:, [0, 2]], axis=1) - 0.019) < 1e-5
    )
    p *= SCALE
    p[shaft, 0] *= GRIP / (0.019 * SCALE)
    p[shaft, 2] *= GRIP / (0.019 * SCALE)
    p[:, 1] += SHIFT
    return p @ R.from_euler("y", -90, degrees=True).as_matrix().T, c, idx


def shape(inv, side, bracing):
    if bracing and side == "Left":
        return hand_pose(
            side,
            inv,
            dict(Index=(0, 1, 2), Middle=(0, 1, 1), Ring=(0, 1, 2), Little=(1, 2, 2)),
            ((18, 6, 15), (18, 8, 4), (16, 5, 0)),
        )
    return hand_pose(
        side,
        inv,
        dict(
            Index=(32, 52, 46),
            Middle=(35, 54, 49),
            Ring=(33, 52, 48),
            Little=(29, 48, 44),
        ),
        ((-5, 24, 8), (17, 21, -10), (14, 1, -8)),
    )


def palm(s, support):
    if support and s == 1:
        p = R.from_euler("x", -30, degrees=True).as_matrix() @ np.array(
            [[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, -1.0]]
        )
        return np.array([0.03535, SUPPORT, 0.0]) - p @ [0.071, 0.0, 0.0], p
    return np.array([0.042 * s, LEFT if s > 0 else RIGHT, -0.066]), np.array(
        [[0.0, s, 0.0], [0.0, 0.0, 1.0], [s, 0.0, 0.0]]
    )
