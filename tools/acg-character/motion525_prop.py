"""Project gear in metres, +Y toward axe head or shield top, +Z toward edge or face."""

import numpy as np
from hashlib import sha256
from scipy.spatial import ConvexHull
import motion429_hands as h
from motion433_guard import rot
from motion433_grip import geometry as shield
from motion430_fist import hand_pose, surface, deform, intersections, candidates
from motion430_axe import tool_hits
from motion436_gloves import THUMB
from human_deformation import read

PATH = h.BASE / "release-room/routes/media/Axe.glb"
HASH = "72588d27a23acf3b4a7bbee23e5e7883ce5f53377917b1bfec0562278d9e2f46"
HEIGHT = 0.040
# Lower curved edge cut station, midway between the two bevel vertices.
EDGE = np.array([0.0, 0.40867248 - HEIGHT, 0.16072565])
NORMAL = EDGE - np.array([0, 0.510 - HEIGHT, 0])
NORMAL /= np.linalg.norm(NORMAL)
OUT = h.BASE / "motion525"
SRC = h.SRC / "amemori_sumiha.glb"
CENTRE = {
    "Right": np.array([-0.0422, 0, -0.066]),
    "Left": np.array([0.0384, 0, -0.066]),
}
AXE_TURN = -12


def geometry():
    raw, d, a = read(PATH)
    h.check(sha256(raw).hexdigest() == HASH, "Axe changed")
    p = d["meshes"][0]["primitives"][0]
    x = a(p["attributes"]["POSITION"]).astype(float) @ rot(-90).T
    x[:, 1] -= HEIGHT
    h.check(
        np.count_nonzero(np.linalg.norm(x - EDGE, axis=1) < 0.0021) >= 2,
        "Bevel changed",
    )
    c = a(p["attributes"]["COLOR_0"])[:, :3].astype(float)
    f = a(p["indices"]).reshape(-1, 3).astype(np.int32)
    xx, _, cc, ff, _ = shield("Left")
    return dict(axe=(x, c, f), shield=(xx, cc, ff.astype(np.int32)))


def spec(side, inv, angles=None, thumb=None):
    if angles is None:
        angles = [34.4, 36.8, 34.8, 26.5] if side == "Left" else [28, 30.3, 28.3, 24.7]
    if thumb is None:
        thumb = THUMB
    curl = {
        k: (a, b, c)
        for k, a, b, c in zip(
            ("Index", "Middle", "Ring", "Little"),
            angles,
            [51, 54, 51, 51],
            [47.5, 50, 47, 46],
        )
    }
    s = 1 if side == "Left" else -1
    turn = rot(0 if s == 1 else AXE_TURN)
    frame = turn @ np.array([[0, s, 0], [0, 0, 1], [s, 0, 0]], float)
    center = turn @ CENTRE[side]
    finger = hand_pose(side, inv, curl, thumb)
    hand = np.eye(4)
    hand[:3, :3] = frame @ np.linalg.inv(inv[side + "Hand"])[:3, :3]
    hand[:3, 3] = center
    return frame, center, finger, np.linalg.inv(hand)


def evaluate(doc, arr, side):
    order, inv, _ = h.rig(doc, arr)
    faces, labels, groups, pts = surface(doc, arr, side)
    points, _, tri = geometry()["axe" if side == "Right" else "shield"]
    handle = points[:96] if side == "Right" else points[264:296]
    planes = np.unique(np.round(ConvexHull(handle * 1000).equations, 6), axis=0)
    mask = np.array(labels)

    def check(angles=None, thumb=None, full=False):
        frame, wrist, fi, _ = spec(side, inv, angles, thumb)
        world = h.pose(
            doc["nodes"], order, {(k, "rotation"): v[None, :] for k, v in fi.items()}, 1
        )
        skin = deform(groups, {k: m[0] @ inv[k] for k, m in world.items()}, len(pts))
        v = (
            skin - np.linalg.inv(inv[side + "Hand"])[:3, 3] * 1000
        ) @ frame.T + wrist * 1000
        a = v[faces]
        samples = np.stack(
            [
                *a.transpose(1, 0, 2),
                a.mean(1),
                *((a + np.roll(a, 1, 1)) * 0.5).transpose(1, 0, 2),
            ]
        )
        gap = (samples @ planes[:, :3].T + planes[:, 3]).max(2).min(0)
        keys = ["Hand"] + [d + t for d in h.DIGITS for t in h.LINKS]
        result = {k: round(float(gap[mask == k].min()), 3) for k in keys}
        if full:
            print(
                dict(tool_hits(v, faces, labels, points, tri)),
                dict(intersections(v, faces, labels, candidates(v, faces))),
            )
        return result

    return check


if __name__ == "__main__":
    raw, doc, arr = read(SRC)
    for side in h.SIDES:
        check = evaluate(doc, arr, side)
        print(side, check(full=True))
