"""428 bind calibration, actual project sword and shield in grip-centred metres."""

import numpy as np
from scipy.spatial import ConvexHull
import motion429_hands as h
from motion433_guard import rot
from motion433_grip import geometry as gear, grip
from motion430_fist import hand_pose, surface, deform, intersections, candidates
from motion430_axe import tool_hits
from motion436_gloves import THUMB
from human_deformation import read


OUT = h.BASE / "motion543"
SRC = h.SRC / "amemori_sumiha.glb"
TIP = np.array([0.0, 0.862, 0.0])
FORWARD = np.array([0.0, 1.0, 0.0])


def geometry():
    x, _, c, f, _ = gear("Right")
    x = x @ rot(-90).T
    h.check(np.min(np.linalg.norm(x - TIP, axis=1)) < 1e-6, "Missing sword tip")
    xx, _, cc, ff, _ = gear("Left")
    return dict(sword=(x, c, f.astype(np.int32)), shield=(xx, cc, ff.astype(np.int32)))


def spec(side, inv):
    frame, center, fingers, mount = grip(side, inv)
    thumb = hand_pose(side, inv, thumb=THUMB)
    for seg in h.LINKS:
        k = side + "Thumb" + seg
        fingers[k] = thumb[k]
    return frame, center, fingers, mount


def evaluate(doc, arr, side):
    order, inv, _ = h.rig(doc, arr)
    faces, labels, groups, pts = surface(doc, arr, side)
    points, _, tri = geometry()["sword" if side == "Right" else "shield"]
    handle = points[:96] if side == "Right" else points[264:296]
    planes = np.unique(np.round(ConvexHull(handle * 1000).equations, 6), axis=0)
    mask = np.array(labels)

    def check(full=False):
        frame, wrist, fi, _ = spec(side, inv)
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
