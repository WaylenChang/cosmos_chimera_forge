"""Use the unmodified project pickaxe and a newly generated ore ledge."""

import hashlib
import numpy as np
from human_deformation import read
import motion429_hands as h
from motion429_rig import require

PICK = h.BASE / "release-room/routes/media/Pickaxe.glb"
SHA = "4907e89f2e9b97ff0a24c7eebcd43ae001592012e34144cd90540c20ee1ee297"
TARGET = np.array([-0.045, 0.6982241588203977, 1.0573035304515397])


def geometry():
    raw, doc, a = read(PICK)
    require(hashlib.sha256(raw).hexdigest() == SHA, "Pickaxe changed")
    pr = doc["meshes"][0]["primitives"][0]
    x = a(pr["attributes"]["POSITION"]).astype(float)
    c = a(pr["attributes"]["COLOR_0"])[:, :3].astype(float)
    faces = a(pr["indices"]).reshape(-1, 3).astype(np.int32)
    n = 11
    points = []
    colors = []
    indices = []
    levels = [
        (-TARGET[1], 0.310),
        (-0.413, 0.29),
        (-0.213, 0.261),
        (-0.123, 0.221),
        (-0.068, 0.120),
        (-0.025, 0.093),
        (0, 0.068),
        (0, 0),
    ]
    for j, (y, r) in enumerate(levels):
        for i in range(n):
            angle = i * 2 * np.pi / n + 0.09 * np.sin(3 * j + i)
            size = r * (1 + 0.12 * np.sin(4 * i + 2 * j))
            dy = 0.019 * np.cos(7 * i + j) if j in [1, 2, 3] else 0
            points.append([size * np.cos(angle), y + dy, 0.75 * size * np.sin(angle)])
            color = (
                [0.045, 0.53, 0.51]
                if j >= 5
                else ([0.12, 0.28, 0.304] if j == 4 else [0.23, 0.24, 0.285])
            )
            colors.append(np.array(color) * (0.83 + 0.18 * np.cos(i * 2 + j)))
            if j:
                a0 = (j - 1) * n + i
                b = (j - 1) * n + (i + 1) % n
                indices.append([a0, a0 + n, b])
                if r > 0:
                    indices.append([a0 + n, b + n, b])
    return dict(
        pickaxe=(x, c, faces),
        ore=(np.array(points), np.array(colors), np.array(indices, dtype=np.int32)),
    )
