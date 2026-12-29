"""652. Project support tests for the open-source vault and heavy landing."""

import json
from motion641_stage import STAGE, MODEL
from motion434_screen import fk
from scipy.spatial.transform import Rotation as R
from motion445_stage import STAGE as OLD
from motion429_hands import read
import motion429_hands as h
import numpy as np
from motion432_extra import plane, unit
from motion430_free import axis_rotation
from motion443_body import continuous
import torch as T

NAMES = ["chr_land_heavy", "chr_vault_obstacle"]


def source(doc, arr, clip):
    q = {}
    a = next(a for a in doc["animations"] if a["name"] == clip)
    for ch in a["channels"]:
        node = doc["nodes"][ch["target"]["node"]]["name"]
        s = a["samplers"][ch["sampler"]]
        if (
            ch["target"]["path"] == "rotation"
            and node in json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
        ):
            q[node] = arr(s["output"]).astype(float)
        if ch["target"]["path"] == "translation" and node == "Hips":
            q["hip"] = arr(s["output"]).astype(float)
            q["time"] = arr(s["input"]).ravel()
    return q


T.set_num_threads(1)
OUT = h.BASE / "motion652"


def data(doc, arr, inv, q):
    m, d = fk(doc, arr, q)
    a, b, e = ["Right" + k for k in ("UpperArm", "LowerArm", "Hand")]
    axis = unit(
        np.einsum("nji,nj->ni", d[b][:, :3, :3], m[e][:, :3, 3] - m[b][:, :3, 3])
    )

    def G(k):
        return R.from_matrix(d[k][:, :3, :3])

    _, roll = axis_rotation(G(a).inv() * G(b), axis)
    swing, twist = axis_rotation(G(b).inv() * G(e), axis)
    bend, off = plane(m, inv, "Right")
    palm = np.rad2deg(np.arccos(d[e][:, 1, 1].clip(-1, 1)))
    return (
        m,
        d,
        np.stack(
            [
                np.degrees(roll),
                np.degrees(swing.magnitude()),
                np.degrees(twist),
                bend,
                off,
                palm,
            ],
            axis=1,
        ),
    )


def tensor(arr):
    return T.as_tensor(np.asarray(arr), dtype=T.float64)


def rot(axis, a):
    c, s = a.cos(), a.sin()
    z = 0 * a
    return T.stack(
        (
            (1 + z, z, z, z, c, -s, z, s, c),
            (c, z, s, z, z + 1, z, -s, z, c),
            (c, -s, z, s, c, z, z, z, z + 1),
        )[axis],
        -1,
    ).reshape(-1, 3, 3)


def mul(m, a):
    return (m @ a[..., None]).squeeze(-1)


def sq(v):
    return v.square().sum()


def smooth(v, s, a):
    d = v[1:] - v[:-1]
    return sq(d / s) + sq((d[1:] - d[:-1]) / a)


def ramp(f, a, b):
    t = ((f - a) / (b - a)).clip(0, 1)
    return t * t * (3 - 2 * t)


def mix(orig, target, t):
    r = R.from_quat(orig)
    return continuous(
        (r * R.from_rotvec((r.inv() * target).as_rotvec() * t[:, None])).as_quat()
    )


def hand(q, inv, t):
    out = {}
    for i, d in enumerate(h.DIGITS):
        for j, link in enumerate(h.LINKS):
            name = "Right" + d + link
            parent = "RightHand" if not j else "Right" + d + h.LINKS[j - 1]
            if i == 0:
                v = [[-6, 9, -5], [0, 0, 2], [0, 0, 2]][j]
            else:
                v = [
                    0,
                    [8, 2, -4, -11][i - 1] if j == 0 else 0,
                    [[9, 8.5, 9, 13][i - 1], 4, 1][j],
                ]
            dest = (
                R.from_matrix(inv[parent][:3, :3])
                * R.from_euler("xyz", v, degrees=True)
                * R.from_matrix(inv[name][:3, :3]).inv()
            )
            out[name] = mix(q[name], dest, t)
    return out


def support_geometry(f):
    return -0.350, 1.196, 0.245 - 0.065 * (f - 7)


def vault(doc, arr, q, inv):
    m, d, s = data(doc, arr, inv, q)
    f = np.arange(len(s))
    act = (f >= 6) & (f <= 9)
    contact = tensor(act.astype(float))
    influence = ramp(f, 0, 5) * (1 - ramp(f, 11, 21))
    effect = tensor(influence)
    digits = hand(q, inv, ramp(f, 0, 5) * (1 - ramp(f, 12, 20)))
    A, B, H = "RightUpperArm", "RightLowerArm", "RightHand"
    names = [A, B, H]
    shoulder, elbow, wrist = [tensor(m[k][:, :3, 3]) for k in names]
    upper, lower, palm = [tensor(d[k][:, :3, :3]) for k in names]
    u, v = (elbow - shoulder), (wrist - elbow)
    u0 = mul(upper.transpose(1, 2), u)
    v0 = mul(lower.transpose(1, 2), v)
    shaft = unit(v0.numpy())
    lower0 = upper.transpose(1, 2) @ lower
    body = tensor(d["RightShoulder"][:, :3, :3])
    roll, bend, flex = [tensor(np.deg2rad(s[:, i])) for i in [0, 3, 1]]
    original = R.from_matrix((lower.transpose(1, 2) @ palm).numpy())
    oldflex = tensor(original.as_rotvec()[:, 2])
    x = T.zeros((len(f), 7), dtype=T.float64, requires_grad=True)
    tx, ty, tz = support_geometry(f)
    target = tensor(np.stack([tx + 0 * f, ty + 0.0218 + 0 * f, tz], axis=1))
    in_range = tensor(((f >= 3) & (f <= 13)).astype(float))

    def run(last=False):
        if not last:
            opt.zero_grad()
        p = x * effect[:, None]
        U = upper @ rot(0, p[:, 0]) @ rot(1, p[:, 1]) @ rot(2, p[:, 2])
        E = shoulder + mul(U, u0)
        b = bend + p[:, 3]
        a = roll + p[:, 4] - tensor((1 - ramp(f, 0, 7)) * 0.78)
        # The bind elbow-to-wrist axis slopes slightly below -X.
        az = np.arctan2(shaft[:, 1], -shaft[:, 0])
        rel = rot(1, b) @ rot(0, -a) @ rot(2, tensor(az))
        # Reuse the original elbow calibration exactly at the blend boundaries.
        rel0 = rot(1, bend) @ rot(0, -roll) @ rot(2, tensor(az))
        L = U @ lower0 @ rel0.transpose(1, 2) @ rel
        W = E + mul(L, v0)
        b2 = oldflex + p[:, 5]
        twist = p[:, 6]
        wrist_local = rot(2, b2 * 0.5) @ rot(1, twist) @ rot(2, b2 * 0.5)
        P = L @ wrist_local
        if last:
            return U, L, P, E, W
        cost = sq(x) * 0.17 + smooth(p, 0.66, 0.28)
        cost += sq((E - elbow) / 0.088) + sq((W - wrist) / 0.080) + sq(p[:, :3] / 0.58)
        cost += sq((a.abs() - 1.37).relu() / 0.004) + sq(
            (twist.abs() - 0.32).relu() / 0.013
        )
        cost += (
            sq((b2.abs() - 1.18).relu() / 0.004)
            + sq((0.22 - b).relu() / 0.008)
            + sq((b - 2.53).relu() / 0.012)
        )
        cost += sq((W - target) * contact[:, None] / eps)
        cost += sq((P[:, :, 1] - tensor([0, 1, 0])) * contact[:, None] / (eps * 6))
        cost += sq((P[:, :, 0] - tensor([0.68, 0, -0.733])) * contact[:, None] / 0.31)
        cost += sq((P[7:10] - P[6:9]) / 0.007)
        cost += (
            smooth(E, 0.08, 0.024) + smooth(W, 0.075, 0.019) + smooth(P, 0.44, 0.137)
        )
        for y in [body.transpose(1, 2) @ U, U.transpose(1, 2) @ L, wrist_local]:
            cost += smooth(y, 0.42, 0.115) + sq(
                ((y[1:] - y[:-1]).flatten(1).norm(dim=1) - 0.385).relu() / 0.014
            )
        for item in [
            [0, -0.025, 0],
            [-0.065, -0.021, 0.03],
            [-0.065, -0.021, -0.03],
            [-0.145, -0.025, 0],
            [-0.080, -0.026, 0.074],
            [-0.075, -0.024, 0.050],
            [-0.125, -0.024, 0.04],
            [-0.125, -0.024, -0.045],
            [-0.105, -0.026, 0.042],
            [-0.062, -0.025, -0.042],
            [-0.105, -0.025, -0.038],
        ]:
            pt = W + mul(P, tensor(item))
            dx = (pt[:, 0] - tx + 0.034).abs() - 0.131
            dz = (pt[:, 2] - tensor(tz) - 0.052).abs() - 0.124
            dy = pt[:, 1] - ty
            cost += sq(
                (-T.maximum(dx, T.maximum(dz, dy))).relu() * (1 - contact) / 0.003
            )
        for alpha, radius in [
            (0.25, 0.036),
            (0.55, 0.035),
            (0.8, 0.030),
            (0.935, 0.024),
        ]:
            pt = E * (1 - alpha) + W * alpha
            dx = (pt[:, 0] - tx + 0.043).abs() - 0.116 - radius
            dz = (pt[:, 2] - tensor(tz) - 0.045).abs() - 0.103 - radius
            dy = pt[:, 1] - ty - radius
            cost += sq(
                (-T.maximum(dx, T.maximum(dz, dy))).relu() * (1 - contact) / 0.0017
            )
        cost += sq(((ty + 0.044 - W[:, 1]).relu() * (1 - contact) * in_range) / 0.004)
        cost.backward()
        return cost

    for eps in [0.010, 0.002, 0.00035]:
        opt = T.optim.LBFGS(
            [x], history_size=40, max_iter=205, line_search_fn="strong_wolfe"
        )
        opt.step(run)
    with T.no_grad():
        U, L, P, E, W = run(True)
    out = digits
    for name, parent, y, z in [
        (A, "RightShoulder", body, U),
        (B, A, U, L),
        (H, B, L, P),
    ]:
        r = R.from_matrix(
            inv[parent][:3, :3]
            @ (y.transpose(1, 2) @ z).numpy()
            @ np.linalg.inv(inv[name])[:3, :3]
        )
        q1 = r.as_quat()
        q1[f >= 21] = q[name][f >= 21]
        out[name] = continuous(q1)
    return out


def solve():
    _, doc, arr = read(STAGE / MODEL)
    _, inv, _ = h.rig(doc, arr)
    _, prev, fetch = read(OLD / MODEL)
    OUT.mkdir(exist_ok=True)
    for clip in NAMES[1:]:
        q = source(doc, arr, clip)
        orig = source(prev, fetch, clip)
        assert all(np.array_equal(q[b], orig[b]) for b in q)
        update = vault(doc, arr, q, inv)
        np.savez(
            OUT / (clip + ".npz"),
            time=q["time"],
            **{k: v.astype("<f4") for k, v in update.items()},
        )
        m, d, s = data(doc, arr, inv, q | update)
        for i, row in enumerate(s):
            print(
                i,
                np.rint(m["RightHand"][i, :3, 3] * 1000).astype(int),
                np.round(row, 1),
                np.round(-d["RightHand"][i, :3, 0], 2),
            )
        for k, v in update.items():
            a = R.from_quat(v)
            print(k, round(np.rad2deg((a[1:] * a[:-1].inv()).magnitude()).max(), 1))


if __name__ == "__main__":
    solve()
