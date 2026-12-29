"""Re-proportion the project's modular Hammer for the 428 two-handed action."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion429_hands import BASE, rig
from motion430_fist import hand_pose
from functools import lru_cache

ROOT = BASE / "motion493"
CLIP = "chr_atk_axe_hammer_2h_front"
F = np.arange(34)
LEVEL = {"Left": 0.099, "Right": 0.222}
MID = sum(LEVEL.values()) / 2
RADIUS = 0.01745
LENGTH = 0.95
HEAD = 1.006
# The modules encode masks in vertex colors. Use a metal and leather palette.
MODULES = {
    "Industrial_haft_v3": [0.098, 0.036, 0.019],
    "Industrial_butt_v3": [0.28, 0.144, 0.038],
    "Industrial_joint_v3": [0.36, 0.185, 0.057],
    "Ancient_head_v5": [0.115, 0.16, 0.21],
}


@lru_cache(None)
def geometry():
    names = json.loads((ROOT / "fbx.json").read_text())["meshes"]
    P = []
    C = []
    with np.load(ROOT / "fbx.npz") as d:
        for name, col in MODULES.items():
            p, ix, c = (d[str(names.index(name)) + a] for a in "pic")
            p = p[:, [0, 2, 1]] * [1, 1, -1]
            if "_haft_" in name:
                p[:, 1] *= LENGTH / 0.32
                xz = p[:, [0, 2]]
                # Turn the two lower rings into a constant section. Keep the upper taper.
                p[:, [0, 2]] = (
                    xz
                    / np.linalg.norm(xz, axis=1)[:, None]
                    * np.where(p[:, 1] > 0.9, 0.0159, RADIUS)[:, None]
                )
            elif "_butt_" in name:
                p *= 1.32
            elif "_joint_" in name:
                p[:, 1] = p[:, 1] * 3.95 - 0.228
                p[:, [0, 2]] *= 1.73
            else:
                p = (p - [0, 0.35336, 0]) * 2.35 + [0, HEAD, 0]
            P.append(p[ix].reshape(-1, 3))
            color = col * (0.7 + c[:, 2, None] * 0.55)
            if "_head_" in name:
                corners = np.abs(p[ix].mean(1)[:, 2])
                color[corners > 0.155] *= [2.9, 2.4, 1.96]
                color[corners < 0.009] = [0.38, 0.185, 0.05]
            C.append(np.repeat(color, 3, 0))
    p = np.vstack(P)
    return {"hammer": (p, np.vstack(C), np.arange(len(p)).reshape(-1, 3))}


def face():
    p = geometry()["hammer"][0]
    ring = p[p[:, 2] > p[:, 2].max() - 0.0001]
    return (ring.min(0) + ring.max(0)) / 2


def hands(doc, arr):
    _, inv, _ = rig(doc, arr)
    result = {}
    for s, side in zip([1, -1], ["Left", "Right"]):
        theta = R.from_euler("y", -s * 21, degrees=True).as_matrix()
        palm = theta @ np.array([[0, s, 0], [0, 0, 1], [s, 0, 0.0]])
        wrist = theta @ np.array([s * 0.0385, LEVEL[side], -0.066])
        curl = {
            "Index": (33.55, 50, 47),
            "Middle": (37.15, 54, 50),
            "Ring": (33.55, 50, 47),
            "Little": (26.5, 50, 46),
        }
        thumb = (
            ((-7, 25, 8), (18, 22, -9), (14, 0, -7))
            if s == 1
            else ((-6, 25, 8), (17, 22, -9), (13, 3, -7))
        )
        result[side] = dict(
            palm=palm, wrist=wrist, closed=hand_pose(side, inv, curl, thumb)
        )
    return result
