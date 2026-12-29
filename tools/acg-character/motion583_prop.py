"""Original 428 fit of the project's greataxehammer. Shaft along +Y, one blade faces +Z."""

from functools import lru_cache
from hashlib import sha256
import json
import struct
from zipfile import ZipFile
import numpy as np

from motion439_grip import ZIP
from motion430_fist import hand_pose
from motion431_legs import check

ASSET = "weapons_gear_glb_35/tryon_greataxehammer_t3.glb"
PIN = "a63f54d120dbf4a725f187a822381b5fdb26e39341dac85d916b52ef5809d361"
SCALE = 0.82
GRIP = 0.01745
SHIFT = -0.105
RIGHT = 0.141
LEFT = -0.141


@lru_cache(maxsize=1)
def geometry():
    with ZipFile(ZIP) as archive:
        raw = archive.read(ASSET)
    check(sha256(raw).hexdigest() == PIN, "Source greataxehammer changed")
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
    check(len(p) == 780 and np.array_equal(idx.ravel(), np.arange(780)), "Topology")

    p *= SCALE
    radial = np.linalg.norm(p[:96, [0, 2]], axis=1)
    p[:96, 0] *= GRIP / np.maximum(radial, 0.001)
    p[:96, 2] *= GRIP / np.maximum(radial, 0.001)
    p[:, 1] += SHIFT
    return p[:, [2, 1, 0]] * [-1.0, 1.0, 1.0], c, idx


def shape(inv, side):
    return hand_pose(
        side,
        inv,
        dict(
            Index=(31, 51, 44),
            Middle=(34, 52, 47),
            Ring=(31, 50, 45),
            Little=(29, 47, 42),
        ),
        ((-6, 23, 10), (17, 21, -9), (14, 1, -8)),
    )


def palm(s):
    return np.array([0.0665 * s, LEFT * s, -0.044 * s]), np.array(
        [[-1.0, 0, 0], [0, 0, -s], [0, -s, 0]]
    )
