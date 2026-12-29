"""Recompute a shaft-locked arm chain on the fitted 428 body. 707 skeleton only."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.ndimage import gaussian_filter1d
from human_deformation import read
from motion429_hands import rig, pose
from motion666_roll import order_all
import motion512_body as attacks
import motion524_body as dash
import motion578_body as guard
import motion512_prop as prop

P = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = P / "motion711"
K = [*attacks.CLIPS, dash.DASH, guard.P]


def norm(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / np.maximum(norm(x)[..., None], 1e-12)


def mv(m, x):
    return np.einsum("...ij,...j->...i", m, x)


def dot(a, b):
    return (a * b).sum(axis=-1)


def angle(a, b):
    return np.rad2deg(np.arccos(dot(a, b).clip(-1, 1)))


def setup():
    global d, a, order, inv, B
    _, d, a = read(P / "astraArt18/fitting/motion707/amemori_sumiha.glb")
    order, inv, _ = rig(d, a)
    order_all(d, order)
    B = {k: np.linalg.inv(m) for k, m in inv.items()}
    raw, orig, o = read(attacks.SRC / "amemori_sumiha.glb")
    _, bi, _ = rig(orig, o)
    assert all(np.allclose(inv[k], bi[k]) for k in bi)
    guard.evidence()


def sample(k):
    clip = next(x for x in d["animations"] if x["name"] == k)
    s = clip["samplers"]
    end = max(float(a(v["input"]).max()) for v in s)
    t = np.linspace(0, end, round(end * 120) + 1)
    q = {}
    for c in clip["channels"]:
        tar = c["target"]
        v = s[c["sampler"]]
        times = a(v["input"]).astype(float).ravel()
        y = a(v["output"])
        key = d["nodes"][tar["node"]]["name"], tar["path"]
        if tar["path"] == "rotation":
            q[key] = Slerp(times, R.from_quat(y))(t.clip(*times[[0, -1]])).as_quat()
        else:
            q[key] = np.stack([np.interp(t, times, w) for w in y.T], axis=1)
    if k == guard.P:
        file = P / "motion578/body" / (k + "_prop.npz")
    elif k == dash.DASH:
        dash.study(k)
        file = P / "motion529" / (k + ".npz")
    else:
        attacks.study(k)
        file = P / "motion516/source" / (k + "_prop.npz")
    with np.load(file) as g:
        u = g["time"]
        assert abs(u[-1] - end) < 1e-6
        origin = np.stack([np.interp(t, u, w) for w in g["origin"].T], axis=1)
        M = Slerp(u, R.from_matrix(g["rotation"]))(t.clip(*u[[0, -1]])).as_matrix()
    return q, t, origin, M


def solve_arm(k, side, w, origin, M):
    s = 1 if side == "Left" else -1
    sh, up, lo, ha = [side + v for v in ("Shoulder", "UpperArm", "LowerArm", "Hand")]

    def D(b):
        return w[b][:, :3, :3] @ inv[b][:3, :3]

    def pt(b):
        return w[b][:, :3, 3]

    def off(b, parent):
        return B[b][:3, 3] - B[parent][:3, 3]

    A = pt(up)
    L1, L2 = norm(off(lo, up)), norm(off(ha, lo))
    station = s * (0.16 if k == guard.P else (0.145 if s > 0 else 0.201))
    orig_elbow = pt(lo)
    T = origin + M[:, :, 1] * station
    palmoff, hand = prop.palm(s)
    palmoff[1] = 0
    radial = unit(off(ha, lo))

    def evaluate(i, heading, roll, bend):
        y = M[i, :, 1] * heading
        direction = unit(T[i] - A[i])
        z = unit(np.cross(-s * direction, y))
        x = np.cross(y, z)
        X = np.cos(roll)[..., None] * x - np.sin(roll)[..., None] * z
        Z = np.cross(X, y)
        Y = np.broadcast_to(y, Z.shape)
        H = np.stack([X, Y, Z], axis=-1)
        W = T[i] + H @ palmoff
        H = H @ hand
        axis = unit(W - A[i])
        reach = norm(W - A[i])
        along = (reach**2 + L1 * L1 - L2 * L2) / (2 * reach)
        ref = orig_elbow[i] - A[i]
        pole = unit(ref - dot(ref, axis)[..., None] * axis)
        swivel = np.cos(bend)[..., None] * pole + np.sin(bend)[..., None] * np.cross(
            axis, pole
        )
        E = (
            A[i]
            + along[..., None] * axis
            + np.sqrt(np.maximum(0, L1 * L1 - along**2))[..., None] * swivel
        )
        u = unit(E - A[i])
        f = unit(W - E)
        X = u * s
        Y = unit(np.cross(f, X))
        U = np.stack([X, Y, np.cross(X, Y)], axis=-1)
        aim = H @ radial
        v = np.cross(aim, f)
        # Minimal swing maps hand axis to the forearm without introducing wrist twist.
        b = H[..., 2]
        thumb = (
            b
            + np.cross(v, b)
            + np.cross(v, np.cross(v, b)) / (1 + dot(aim, f))[..., None]
        )
        plane = (
            np.degrees(
                np.arctan2(
                    dot(np.cross(-u, thumb), f),
                    dot(-u, thumb) + dot(u, f) * dot(thumb, f),
                )
            )
            * s
        )
        wrist = angle(aim, f)
        abduction = np.abs(np.degrees(np.arcsin(dot(b, f).clip(-1, 1))))
        outside = s * E[..., 0]
        distance = norm(np.cross(E - T[i], y))

        def rel(v):
            return np.maximum(v, 0)

        cost = (
            (plane / 67) ** 2
            + (wrist / 24) ** 2
            + (abduction / 16) ** 2
            + (norm(E - orig_elbow[i]) / 0.125) ** 2
        )
        cost += (
            (rel(abs(plane) - 83) / 1.6) ** 2
            + (rel(wrist - 40) / 2) ** 2
            + (rel(abduction - 22) / 2.8) ** 2
        )
        cost += (
            (rel(0.14 - outside) / 0.012) ** 2
            + (rel(0.085 - distance) / 0.009) ** 2
            + (rel(reach - L1 - L2 + 0.015) / 0.002) ** 2
        )
        cost += (
            (rel(E[..., 1] - A[i][..., 1] + 0.07) / 0.04) ** 2
            + (rel(wrist - 29) / 5) ** 2
            + (rel(0.19 - reach) / 0.01) ** 2
        )
        return cost, plane, wrist, abduction, U, f, H, E, W

    grid = np.arange(0, len(origin), 4)[:, None]
    rr, ee = np.meshgrid(
        np.radians(np.arange(-85, 86, 5)), np.radians(np.arange(-120, 121, 5))
    )
    r, b = rr.ravel(), ee.ravel()
    tests = []
    for heading in (1,) if s < 0 or k == guard.P else (-1,):
        v = evaluate(grid, heading, r, b)
        pick = v[0].argmin(axis=1)
        mini = v[0].min(axis=1)
        tests.append((np.mean(mini) + np.max(mini), heading, r[pick], b[pick]))
    cost, heading, r, b = min(tests, key=lambda t: t[0])
    ii = np.arange(len(origin))

    def interp(u):
        return gaussian_filter1d(np.interp(ii, grid[:, 0], u), 3, mode="nearest")

    r, b = interp(r), interp(b)
    for width in [4, 1.5, 0.5]:
        dr, db = np.meshgrid(*([np.radians(np.arange(-3, 4) * width)] * 2))
        rr = r[:, None] + dr.ravel()
        bb = b[:, None] + db.ravel()
        pick = evaluate(ii[:, None], heading, rr, bb)[0].argmin(axis=1)
        r, b = [gaussian_filter1d(v[ii, pick], 2.2, mode="nearest") for v in (rr, bb)]
    c, plane, wrist, lat, U, f, H, E, W = evaluate(ii, heading, r, b)
    aim = H @ radial
    F = (
        R.from_quat(np.column_stack([np.cross(aim, f), 1 + dot(aim, f)])).as_matrix()
        @ H
    )
    patch = {}
    previous = w[sh][:, :3, :3]
    for key, delta in ((up, U), (lo, F), (ha, H)):
        G = delta @ B[key][:3, :3]
        local = R.from_matrix(previous.swapaxes(1, 2) @ G)
        quat = local.as_quat()
        quat[1:] *= np.cumprod(np.where(dot(quat[1:], quat[:-1]) < 0, -1, 1))[:, None]
        patch[key] = quat
        previous = G
    print(
        k[-7:],
        side,
        "heading",
        heading,
        "cost/plane/bend/lat/swivel/roll",
        *[
            np.round([v.min(), v.max()], 1)
            for v in [c, plane, wrist, lat, np.degrees(b), np.degrees(r)]
        ],
        flush=True,
    )
    return patch


def main():
    setup()
    (OUT / "body").mkdir(parents=True, exist_ok=True)
    for k in K:
        q, t, origin, M = sample(k)
        w = pose(d["nodes"], order, q, len(t))
        out = {"time": t}
        for side in ("Left", "Right"):
            out.update(solve_arm(k, side, w, origin, M))
        np.savez(OUT / "body" / (k + ".npz"), **out)


if __name__ == "__main__":
    main()
