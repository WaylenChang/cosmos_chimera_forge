"""The original fitted-room staff and its focus position, in metres."""

from hashlib import sha256
from motion429_hands import BASE
from motion429_rig import require
from human_deformation import read
import numpy as np

SOURCE = BASE / "release-room/routes/media/MagicStaff.glb"
HASH = "c09702ffdff96dacff453eec9cae0e3b38acd6ce587e151e6aab4a5f69b9d39d"
GRIP = {"Left": 0.085, "Right": 0.255}
FOCUS = np.array([0, 1.051, 0])


def geometry():
    raw, d, a = read(SOURCE)
    require(sha256(raw).hexdigest() == HASH, "Unexpected staff")
    pr = d["meshes"][0]["primitives"][0]
    v, c = [a(pr["attributes"][k]).astype(float) for k in ("POSITION", "COLOR_0")]
    return {"staff": (v, c, a(pr["indices"]).reshape(-1, 3).astype(np.int32))}
