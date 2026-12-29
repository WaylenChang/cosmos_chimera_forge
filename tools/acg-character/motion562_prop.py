"""Original 428 fit of the project's magicstaff. Shaft along +Y, focus ring faces +Z."""

from functools import lru_cache
from hashlib import sha256
import json
import struct
from zipfile import ZipFile
import numpy as np

from motion439_grip import ZIP
from motion430_fist import hand_pose
from motion431_legs import check

ASSET = "weapons_gear_glb_35/tryon_magicstaff_t3.glb"
PIN = "1323723d2a0203f19dee9071154e121bc996a7e00be7482a947007bdbeda580d"
SCALE = 0.833
GRIP = 0.01585
SHIFT = 0.025
RIGHT = -0.137
LEFT = 0.137


@lru_cache(maxsize=1)
def geometry():
    with ZipFile(ZIP) as archive:
        raw = archive.read(ASSET)
    check(sha256(raw).hexdigest() == PIN, "Source magicstaff changed")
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
    check(len(p) == 1104 and np.array_equal(idx.ravel(), np.arange(1104)), "Topology")

    p *= SCALE
    radial = np.linalg.norm(p[:96, [0, 2]], axis=1)
    p[:96, 0] *= GRIP / np.maximum(radial, 0.001)
    p[:96, 2] *= GRIP / np.maximum(radial, 0.001)
    p[:, 1] += SHIFT
    return p, c, idx


FOCUS = np.array([0, 1.0275 * SCALE + SHIFT, 0.052 * SCALE])


def shape(inv, side):
    return hand_pose(
        side,
        inv,
        dict(
            Index=(32.5, 52, 46),
            Middle=(35.5, 54, 49),
            Ring=(33.5, 52, 48),
            Little=(29.5, 48, 44),
        ),
        ((-4, 24, 8), (17, 21, -10), (14, 1, -8)),
    )


def palm(s):
    # Opposed thumb axes along the staff. Both palms cradle it from below.
    return np.array([0.066 * s, LEFT * s, 0.042 * s]), np.array(
        [[-1.0, 0, 0], [0, 0, s], [0, s, 0]]
    )
