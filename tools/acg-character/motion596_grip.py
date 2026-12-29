"""Digit calibration in 428 right-wrist basis, millimetres."""

import numpy as np
from scipy.spatial.transform import Rotation as R
from motion430_fist import hand_pose, deform
from motion433_check import surface
import motion429_hands as h
from human_deformation import read
from motion472_body import calibration as normalized

ITEMS = {"card": (24, 12), "bead": (28, 15), "cube": (32, 18)}
SPEC = {
    "card": (
        [149, 7, 19.4],
        [43, 26, 1.45],
        [[4, 4, 3], [5, 5, 4], [32, 44, 29], [36, 46, 33]],
        [[15, 10, 16], [17, 14, 7], [13, 7, 0]],
    ),
    "bead": (
        [72, 39.7, 0],
        [26] * 3,
        [[48, 32, 24], [27, 30, 24], [26, 30, 24], [47, 29, 22]],
        [[16, 16, 8], [14, 18, -3], [9, 10, -7]],
    ),
    "cube": (
        [67, 40, 0],
        [22] * 3,
        [[29, 32, 28], [22, 32, 28], [22, 32, 28], [28, 32, 28]],
        [[16, 16, 7], [14, 18, -3], [9, 10, -7]],
    ),
}
IDLE = [[14, 18, 11], [18, 21, 12], [20, 27, 16], [23, 28, 19]]
LOOSE = [[16, 6, 19], [18, 10, 10], [12, 6, 3]]
BASIS = np.diag([-1.0, -1.0, 1.0])


def fingers(inv, s, name, opening=0, recover=0, support=0):
    _, _, fold, thumb = SPEC[name]
    if s == "Left":
        fold = (
            np.array(IDLE) * (1 - support)
            + np.array([[8, 4, 6], [11, 7, 6], [12, 8, 6], [13, 10, 7]]) * support
        )
        thumb = LOOSE
    release = [[0, 3, 4], [4, 5, 4], [7, 7, 6], [10, 10, 9]]
    if name == "card":
        release = [[-5, 2, 3], [7, 5, 4], [24, 29, 19], [28, 31, 23]]
    shape = (
        np.asarray(fold) * (1 - opening - recover)
        + np.asarray(release) * opening
        + np.asarray(IDLE) * recover
    )
    th = (
        np.asarray(thumb) * (1 - opening - recover)
        + np.asarray([[16, 1, 22], [15, 4, 10], [11, 2, 6]]) * opening
        + np.asarray(LOOSE) * recover
    )
    result = hand_pose(s, inv, dict(zip(h.DIGITS[1:], shape)), th)
    if name == "card" and s == "Right":
        for digit, sign in [("Index", 1), ("Middle", -1)]:
            key = s + digit + "Proximal"
            t = inv[s + "Hand"][:3, :3]
            delta = R.from_matrix(
                t
                @ R.from_euler("y", sign * (opening * 5), degrees=True).as_matrix()
                @ t.T
            )
            result[key] = (delta * R.from_quat(result[key])).as_quat()
    return result


def gap(v, name):
    offset, dims = SPEC[name][:2]
    x = v - offset
    if name == "bead":
        return np.linalg.norm(x, axis=1) - dims[0]
    delta = np.abs(x) - dims
    return np.linalg.norm(np.maximum(delta, 0), axis=1) + np.minimum(delta.max(1), 0)


def local_skin():
    _, d, a = read(h.SRC / "amemori_sumiha.glb")
    B, p, parent, _ = normalized(d, a)
    inv = {k: np.linalg.inv(v) for k, v in B.items()}
    g, n, f, labels = surface(d, a)
    keys = {
        k: np.unique(f[np.char.startswith(labels, "Right" + k)])
        for k in ("Hand", *h.DIGITS)
    }

    def coords(name):
        mats = B.copy()
        for k, q in fingers(inv, "Right", name).items():
            par = parent[k]
            rel = inv[par] @ B[k]
            rel[:3, :3] = R.from_quat(q).as_matrix()
            mats[k] = mats[par] @ rel
        v = (
            deform(g, {k: mats[k] @ inv[k] for k in g}, n) - 1000 * p["RightHand"]
        ) @ BASIS
        return {k: v[ix] for k, ix in keys.items()}

    return coords


if __name__ == "__main__":
    c = local_skin()
    for name in ITEMS:
        print(name)
        for k, v in c(name).items():
            d = gap(v, name)
            print(k, round(d.min(), 2), v[d.argmin()].round(1))
