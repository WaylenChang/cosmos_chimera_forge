"""T3 HeavyCrossbow from project storage, fitted in the Amemori bind frame."""

import json
from hashlib import sha256
import struct
from functools import lru_cache
from zipfile import ZipFile
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion439_grip import ZIP
from motion430_fist import hand_pose
from motion431_legs import check

ASSET = "weapons_gear_glb_35/tryon_heavycrossbow_t3.glb"
PIN = "79764e139ddcfc073a4c58cafd372d6a3555e3ea12cef68ee32a23ed4d3bf72f"
SCALE = 0.78
TILT = R.from_euler("x", 0.30).as_matrix()
CENTER = np.array([0.0, -0.098, -0.027])
BRIDGE = 0.137


@lru_cache(maxsize=1)
def geometry():
    with ZipFile(ZIP) as archive:
        raw = archive.read(ASSET)
    check(sha256(raw).hexdigest() == PIN, "HeavyCrossbow source changed")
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

    pos, col = [
        data(prim["attributes"][k]).astype(float) for k in ["POSITION", "COLOR_0"]
    ]
    index = data(prim["indices"]).astype(int)
    check(
        len(pos) == 912 and np.array_equal(index.ravel(), np.arange(912)),
        "Expected original static T3 topology",
    )
    pos *= SCALE
    # Preserve the colored project mesh. Fit only the separate block corresponding
    # to the single handgrip. Its upper end stays embedded under the stock.
    block = pos[36:72]
    local = (block - block.mean(0)) @ TILT
    block[:] = (
        local / np.max(np.abs(local), axis=0) * [0.0131, 0.083, 0.01455] @ TILT.T
        + CENTER
    )
    return pos, col, index


def shape(inv, side, openness):
    if side == "Right":
        closed = hand_pose(
            side,
            inv,
            dict(
                Index=(31, 50, 46),
                Middle=(34, 54, 48),
                Ring=(31, 51, 47),
                Little=(27, 47, 44),
            ),
            ((-5, 24, 8), (17, 21, -10), (14, 1, -8)),
        )
        loose = hand_pose(
            side,
            inv,
            dict(
                Index=(12, 17, 9),
                Middle=(15, 20, 10),
                Ring=(16, 23, 11),
                Little=(20, 28, 12),
            ),
            ((-5, 25, 9), (17, 21, -10), (14, 2, -7)),
        )
    else:
        closed = hand_pose(
            side,
            inv,
            dict(
                Index=(2, 8, 10), Middle=(2, 7, 10), Ring=(3, 9, 10), Little=(6, 12, 11)
            ),
            ((18, 13, 12), (17, 11, 1), (15, 4, -2)),
        )
        loose = hand_pose(
            side,
            inv,
            dict(
                Index=(3, 9, 10),
                Middle=(3, 9, 11),
                Ring=(4, 11, 12),
                Little=(7, 13, 11),
            ),
            ((18, 14, 12), (17, 13, 1), (15, 5, -2)),
        )
    out = {}
    for k, v in closed.items():
        start = R.from_quat(v)
        delta = (start.inv() * R.from_quat(loose[k])).as_rotvec()
        out[k] = (start * R.from_rotvec(openness[:, None] * delta)).as_quat()
    return out


def palms():
    # Deltas rotating the 428 T-pose axes into the object frame.
    right = R.from_euler("x", 0.27).as_matrix() @ np.array(
        [[0.0, -1.0, 0.0], [0.0, 0.0, 1.0], [-1.0, 0.0, 0.0]]
    )
    left = R.from_euler("y", -35, degrees=True).as_matrix() @ np.array(
        [[0.0, 0.0, 1.0], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0]]
    )
    rw = CENTER + TILT @ [-0.0419, 0.0, -0.066]
    lw = np.array([0.012, -0.034 * SCALE - 0.0185, BRIDGE]) - left @ [0.058, 0.0, 0.0]
    return {"Right": (rw, right), "Left": (lw, left)}
