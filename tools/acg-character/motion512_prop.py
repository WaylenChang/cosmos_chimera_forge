"""Original 428 fit of the project's spear. Shaft along +Y, point on +Y."""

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

ASSET = "weapons_gear_glb_35/tryon_spear_t3.glb"
PIN = "12901779b8ceba0162abd0f86cf94509ec4e4639812e57ad1accc1ac49adc653"
SCALE = 0.81
GRIP = 0.0161
SHIFT = 0.069
RIGHT = -0.145
LEFT = 0.145


@lru_cache(maxsize=1)
def geometry():
    with ZipFile(ZIP) as archive:
        raw = archive.read(ASSET)
    check(sha256(raw).hexdigest() == PIN, "Source spear changed")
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
    check(len(p) == 522 and np.array_equal(idx.ravel(), np.arange(522)), "Topology")
    p *= SCALE
    radial = np.linalg.norm(p[:96, [0, 2]], axis=1)
    p[:96, 0] *= GRIP / np.maximum(radial, 0.001)
    p[:96, 2] *= GRIP / np.maximum(radial, 0.001)
    p[:, 1] += SHIFT
    return p @ R.from_euler("y", -90, degrees=True).as_matrix().T, c, idx


def shape(inv, side):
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


def palm(s):
    # The guide hand cradles the front while the rear thumb also leads.
    return np.array([0.066 * s, LEFT if s > 0 else RIGHT, 0.042]), np.array(
        [[-1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]]
    )
