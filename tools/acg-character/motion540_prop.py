"""Right-handed crescent. Project curved blade and gold inlay joined to a fitted open handle."""

from hashlib import sha256
from functools import lru_cache
import numpy as np
from human_deformation import read
import motion429_hands as h
from motion431_legs import check
from motion430_fist import hand_pose
from motion433_guard import rot
from motion512_prop import GRIP

PATH = h.BASE / "release-room/routes/media/Boomerang.glb"
HASH = "f7c95c5e11bd7717b7bea6614fb654a8a2a90f976c552318fd9cc106d1abf190"
OUT = h.BASE / "motion540"
SRC = h.SRC / "amemori_sumiha.glb"
CENTER = np.array([0, 0, 0.101])


@lru_cache(maxsize=1)
def geometry():
    raw, d, a = read(PATH)
    check(sha256(raw).hexdigest() == HASH, "Project boomerang changed")
    p = d["meshes"][0]["primitives"][0]
    x, c = [a(p["attributes"][k])[:, :3].astype(float) for k in ("POSITION", "COLOR_0")]
    idx = a(p["indices"]).reshape(-1, 3)
    check(len(x) == 576 and np.array_equal(idx.ravel(), np.arange(576)), "Topology")
    # Original hub and fins float separately from the crescent. Seat the hub
    # on the blade and use the fins as spokes on either side of a palm slot.
    x[:432] *= 0.84
    x[432:504] *= 0.64
    x[432:504, 0] += 0.182
    x[504:] = x[504:] @ rot(0, 0, 90).T
    x[504:, 0] = 0.176 - x[504:, 0]
    x[504:, 1] *= 1.25
    x[504:, 2] *= -1
    x = x @ rot(-90).T
    pts = [x]
    colors = [c]
    tri = [idx.astype(np.int32)]

    def beam(start, end, radius, colour):
        start, end = np.array(start), np.array(end)
        axis = end - start
        axis /= np.linalg.norm(axis)
        e = np.array([1.0, 0, 0])
        z = np.cross(e, axis)
        angle = np.arange(16) * np.pi / 8
        ring = radius * (np.cos(angle[:, None]) * e + np.sin(angle[:, None]) * z)
        row = np.concatenate([start + ring, end + ring, [start, end]])
        faces = []
        for i in range(16):
            j = (i + 1) % 16
            faces.extend(
                [[i, i + 16, j], [j, i + 16, j + 16], [32, i, j], [33, j + 16, i + 16]]
            )
        tri.append(np.array(faces, np.int32) + sum(len(a) for a in pts))
        pts.append(row)
        colors.append(np.tile(colour, (len(row), 1)))

    beam([0, -0.061, 0], [0, 0.061, 0], GRIP, [0.15, 0.067, 0.038])
    for s in [-1, 1]:
        beam([0, 0.054 * s, 0], [0, 0.076 * s, 0.066], 0.0105, [0.79, 0.46, 0.133])
        beam([0, 0.076 * s, 0.060], [0, 0.115 * s, 0.146], 0.012, [0.61, 0.28, 0.055])
        beam([0, 0.050 * s, 0], [0, 0.060 * s, 0], 0.017, [0.92, 0.63, 0.16])
    return {"boomerang": (np.vstack(pts), np.vstack(colors), np.vstack(tri))}


def spec(side, inv):
    s = 1 if side == "Left" else -1
    frame = np.array([[0, s, 0], [0, 0, 1], [s, 0, 0]], float)
    center = np.array([s * 0.042, 0, -0.066])
    hand = np.eye(4)
    hand[:3, :3] = frame @ np.linalg.inv(inv[side + "Hand"])[:3, :3]
    hand[:3, 3] = center
    return frame, center, np.linalg.inv(hand)


def pose(side, inv, release):
    curl = np.array([[32, 52, 46], [35, 54, 49], [33, 52, 48], [29, 48, 44]], float)
    thumb = np.array([[-5, 24, 8], [17, 21, -10], [14, 1, -8]], float)
    opened = np.array([[-5, 7, 5], [-3, 9, 6], [2, 11, 7], [6, 16, 11]])
    rays = np.array([[-6, 21, 16], [6, 20, 12], [8, 9, 9]])
    if side == "Left":
        opened = np.array([[13, 16, 10], [17, 20, 14], [20, 21, 15], [21, 26, 13]])
        rays = np.array([[13, 15, 21], [16, 12, 14], [15, 9, 7]])
    f = curl + (opened - curl) * release
    r = thumb + (rays - thumb) * release
    return hand_pose(side, inv, dict(zip(("Index", "Middle", "Ring", "Little"), f)), r)


if __name__ == "__main__":
    from motion430_fist import surface, deform, candidates, intersections
    from motion430_axe import tool_hits

    raw, d, a = read(SRC)
    order, inv, _ = h.rig(d, a)
    fs, names, g, p = surface(d, a, "Right")
    M, T, _ = spec("Right", inv)
    X, _, F = geometry()["boomerang"]
    for t in np.arange(0, 1.01, 0.1):
        fi = pose("Right", inv, t)
        world = h.pose(
            d["nodes"], order, {(k, "rotation"): v[None, :] for k, v in fi.items()}, 1
        )
        V = deform(g, {k: m[0] @ inv[k] for k, m in world.items()}, len(p))
        v = (V - np.linalg.inv(inv["RightHand"])[:3, 3] * 1000) @ M.T + T * 1000
        print(
            round(t, 1),
            dict(tool_hits(v, fs, names, X, F)),
            dict(intersections(v, fs, names, candidates(v, fs))),
        )
