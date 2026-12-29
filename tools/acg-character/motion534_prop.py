"""Static project recipient, face probe and edible berry."""

import numpy as np
from human_deformation import read
import motion429_hands as h
import hashlib
from motion429_rig import require
from motion511_prop import globe, RADIUS, SOCKET as SOCKET
from motion433_guard import rot


SOURCE = h.BASE / "release-room/routes/media/stone.glb"
HASH = "a0db60d3f6efb0dda229f5274f520cb30b4cc6c01eafd64bccb61348cc76604f"


def geometry():
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == HASH, "Recipient changed")
    pieces = []
    for pr in doc["meshes"][0]["primitives"]:
        v = arr(pr["attributes"]["POSITION"]).astype(float)
        xyz = np.array(
            doc["materials"][pr["material"]]["pbrMetallicRoughness"]["baseColorFactor"][
                :3
            ]
        )
        c = np.tile(xyz, (len(v), 1))
        f = arr(pr["indices"]).reshape(-1, 3).astype("i4")
        pieces.append((v, c, f))
    v, c, f = zip(*pieces)
    animal = (
        np.vstack(v),
        np.vstack(c),
        np.vstack([x + sum(map(len, v[:i])) for i, x in enumerate(f)]).astype("i4"),
    )
    return dict(berry=globe(RADIUS), stone=animal)


FACE = np.array([0.0, 0.376, 0.160])
RAW_SOCKET = np.array([0.0, 0.5259, 0.1624])
PLACEMENT = np.array([-0.214, 0, 0.688])
TURN = rot(180)
MOUTH = PLACEMENT + TURN @ FACE
TARGET = MOUTH - [0, 0, RADIUS + 0.00035]


def verify_target():
    _, doc, _ = read(SOURCE)
    (socket,) = [node for node in doc["nodes"] if node.get("name") == "Socket_Mouth"]
    require(np.allclose(socket["translation"], RAW_SOCKET), "Socket drift")
    x, c, f = geometry()["stone"]
    mouth = x[(c[:, 0] < 0.12) & (x[:, 1] < 0.389) & (np.abs(x[:, 0]) < 0.034)]
    require(
        len(mouth) > 0
        and np.isclose(mouth[:, 2].max(), FACE[2])
        and np.allclose((mouth.max(0) + mouth.min(0))[:2] / 2, FACE[:2], atol=1e-4),
        "Face changed",
    )
    return TARGET
