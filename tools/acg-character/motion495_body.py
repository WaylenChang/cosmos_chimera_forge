"""Whole-body bind-space great sword design, with a simultaneous constrained arm solution."""

import json
from hashlib import sha256
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R

from motion429_hands import BASE, SRC, MODEL, rig
from motion431_legs import profile, check
from human_deformation import read, unit
from motion443_body import continuous
import motion495_prop as prop

OUT = BASE / "motion495/body"
FRONT = "chr_atk_sword_2h_front"
BLOCK = "chr_wpn_sword_2h_block"
SWEEP = "chr_atk_sword_2h_sweep"
CLIPS = (FRONT, BLOCK, SWEEP)

# All angles in degrees. Each row specifies one new acting beat.
# frame, grip xyz, yaw / pitch / side-tilt / local blade roll, torso turn,
# forward lean, pelvis y, pelvis z, pelvis x, gaze pitch, clavicle lift
READY = [-0.033, 1.126, 0.310, -4, 19, 4, 0, -8, 7, 0.820, -0.011, 0, 1, 0]
ACT = {
    FRONT: [
        [0, *READY],
        [4, -0.079, 1.267, 0.308, -12, 4, 8, 0, -18, 2, 0.825, -0.033, -0.019, -4, 10],
        [
            9,
            -0.026,
            1.580,
            0.217,
            -6,
            -32,
            0,
            0,
            -11,
            -7,
            0.838,
            -0.021,
            -0.010,
            -8,
            28,
        ],
        [11, -0.012, 1.565, 0.288, -1, -17, 0, 0, -5, 0, 0.832, -0.006, -0.006, -5, 25],
        [14, 0.002, 1.240, 0.456, 0, 58, 0, 0, 4, 18, 0.798, 0.031, 0.008, 5, 5],
        [17, 0.025, 0.944, 0.381, 6, 97, 0, 0, 13, 32, 0.755, 0.043, 0.014, 13, -4],
        [20, 0.031, 0.957, 0.373, 8, 94, 0, 0, 15, 30, 0.758, 0.033, 0.018, 12, -3],
        [25, 0.004, 1.071, 0.339, 4, 40, 5, 0, 4, 17, 0.793, 0.008, 0.009, 6, 0],
        [29, *READY],
    ],
    BLOCK: [
        [0, -0.090, 1.158, 0.318, 0, 3, 43, 90, -4, 10, 0.806, -0.004, -0.007, 0, 3],
        [7, -0.105, 1.193, 0.330, 1, 6, 46, 90, -4, 13, 0.785, 0.006, 0.008, -4, 6],
        [12, -0.126, 1.229, 0.371, 1, 5, 50, 90, 2, 16, 0.769, 0.020, 0.016, -7, 9],
        [16, -0.119, 1.205, 0.301, 1, 6, 53, 90, 3, 10, 0.758, -0.020, -0.006, -3, 6],
        [21, -0.134, 1.224, 0.352, 0, 4, 51, 90, 2, 13, 0.771, 0.005, 0.009, -4, 8],
        [26, -0.093, 1.161, 0.314, -1, 4, 44, 90, -4, 12, 0.790, 0.006, 0.002, -2, 5],
        [31, -0.090, 1.158, 0.318, 0, 3, 43, 90, -4, 10, 0.806, -0.004, -0.007, 0, 3],
    ],
    SWEEP: [
        [0, *READY],
        [
            5,
            -0.143,
            1.153,
            0.268,
            -24,
            30,
            -17,
            37,
            -29,
            10,
            0.803,
            -0.017,
            -0.031,
            -3,
            6,
        ],
        [
            10,
            -0.260,
            1.190,
            0.158,
            -53,
            53,
            -14,
            67,
            -48,
            12,
            0.784,
            -0.035,
            -0.051,
            -4,
            9,
        ],
        [
            13,
            -0.185,
            1.164,
            0.338,
            -29,
            61,
            -8,
            78,
            -27,
            16,
            0.776,
            -0.012,
            -0.029,
            -3,
            5,
        ],
        [16, 0.0, 1.144, 0.424, 0, 73, 0, 89, 2, 17, 0.769, 0.012, 0.001, 1, 3],
        [20, 0.273, 1.093, 0.308, 55, 76, 6, 93, 43, 15, 0.782, 0.022, 0.038, 3, 2],
        [23, 0.311, 1.085, 0.232, 72, 73, 5, 87, 52, 14, 0.792, 0.021, 0.043, 2, 1],
        [28, 0.134, 1.103, 0.291, 29, 44, 8, 40, 20, 10, 0.806, 0.014, 0.026, 1, 2],
        [33, *READY],
    ],
}


def study(k):
    obs = json.loads((BASE / "motion486/landmarks.json").read_bytes())
    check(obs["actor_sha256"] == MODEL, "Actor changed")
    (sample,) = obs["events"][k]
    check(sample["grade"] in ("A", "B"), "Insufficient action evidence")
    markers = {
        m["frame"]: m["segments"].get("grip_area to tool_end", {}).get("delta_px")
        for m in sample["observations"]
    }
    if k == FRONT:
        check(
            markers[42][0] < 0 and markers[42][1] > 0 and markers[71][1] < 0,
            "Vertical study",
        )
    elif k == BLOCK:
        check(
            all(markers[i][0] < 0 < markers[i][1] for i in (22, 29, 34)),
            "Oblique brace",
        )
    elif k == SWEEP:
        check(
            any(p and p[0] > 0 for p in markers.values())
            and any(p and p[0] < 0 for p in markers.values()),
            "Transverse arc",
        )
    game = obs["catalog"][k]["game"]
    check(game["frames"] == ACT[k][-1][0] + 1 and not game["root_motion"], "Duration")
    check(
        [v["frame"] for v in game["events"]]
        == {FRONT: [14], BLOCK: [], SWEEP: [16]}[k],
        "Event",
    )
    a = np.array(ACT[k])
    return PchipInterpolator(a[:, 0], a[:, 1:])(np.arange(game["frames"]))


def tr(a):
    return a.swapaxes(-1, -2)


def mv(a, x):
    return (a @ x[..., None])[..., 0]


def rot(axis, deg):
    return R.from_euler(
        axis, deg if np.ndim(deg) == 0 else deg[:, None], degrees=True
    ).as_matrix()


def basis(a, b):
    u = unit(a)
    v = unit(np.cross(u, b))
    return np.stack([u, np.cross(v, u), v], axis=-1)


def arms(X, A, dimensions, support, arm_cost=None, *, steps=1, contact=None, path_cost=None):
    import torch as t

    def T(a):
        return t.as_tensor(a, dtype=t.float64)

    def unit(v):
        return v / t.linalg.vector_norm(v, dim=-1, keepdim=True)

    def rot(x):
        # Right-handed elementary rotations, one per frame
        s, c = t.sin(x), t.cos(x)
        o = s * 0
        return t.stack([o + 1, o, o, o, c, -s, o, s, c], 1).reshape(-1, 3, 3)

    def mat(x, i):
        return t.roll(rot(x), shifts=(i, i), dims=(1, 2))

    n = len(X)
    knots=(n-1)//steps
    x = t.zeros((knots, 11), dtype=t.float64, requires_grad=True)
    if steps>1:
        from scipy.interpolate import CubicSpline
        weights=T(CubicSpline(np.arange(knots+1),np.eye(knots+1),axis=0,bc_type="natural")(np.arange(n)/steps))
    base = T(X[:, :3])
    yaw, pitch, tilt, roll = T(np.deg2rad(X[:, 3:7])).T
    strength = 1 - t.cos(t.linspace(0, 2 * np.pi, n, dtype=t.float64))
    maxdev = 0.55 + 0.45 * t.minimum(strength * 4, t.ones_like(strength))

    def calculate():
        z = t.cat([x, x[:1]], 0)
        sparse=z
        if steps>1:
            z=weights@z
        u = z * maxdev[:, None]
        ctr = base + 0.036 * u[:, :3]
        M = (
            mat(yaw + 0.112 * u[:, 3], 1)
            @ mat(pitch + 0.11 * u[:, 4], 0)
            @ mat(-tilt + 0.094 * u[:, 5], 2)
            @ mat(roll + 0.118 * u[:, 6], 1)
        )
        loss = (z[:, :7] ** 2).sum() + 0.12 * (z[:, 7:] ** 2).sum()
        loss = (
            loss + steps*(3 * (sparse.diff(dim=0) ** 2).sum() + 5 * (sparse.diff(n=2, dim=0) ** 2).sum())
        )
        if contact is not None:
            index,local,target=contact
            marker=ctr[index]+M[index]@T(local)
            loss=loss+steps*((marker-T(target))/0.00125).square().sum()
        result = {}
        for j, s in enumerate((1, -1)):
            local, palm = prop.palm(s, support)
            adj = mat(-roll + z[:, 7 + j] * 0.48, 1)
            if support and s == 1:
                adj = mat(roll * 0, 1)
            H = M @ adj
            W = ctr + H @ T(local)
            hand = H @ T(palm)
            shoulder = T(A[s])
            d = t.linalg.vector_norm(W - shoulder, dim=1, keepdim=True)
            a, b = dimensions[s]
            ax = unit(W - shoulder)
            length = t.clamp(d, min=0.135, max=a + b - 0.003)
            loss = (
                loss
                + ((d - length) / (0.00028 if contact is not None else 0.0013)).square().sum()
                + ((d - 0.290) / 0.115).square().sum()
            )
            if arm_cost:
                # Keep a reach penalty, but close the actual triangle inside the safe extension limit.
                length = t.clamp(d, min=abs(a - b) + 0.0005, max=a + b - 0.0005)
            along = (length**2 + a * a - b * b) / (2 * length)
            initial = T([0.84 * s, -0.95, -0.60]) + ax * 0
            tangent = unit(t.linalg.cross(ax, initial))
            ref = t.linalg.cross(tangent, ax)
            ang = z[:, 9 + j : 10 + j] * 0.57 * s
            bend = t.cos(ang) * ref + t.sin(ang) * tangent
            E = shoulder + along * ax + bend * t.sqrt(a * a - along * along)
            L = unit(W - E)
            fore = mv(tr(hand), L)
            normal = unit(t.linalg.cross(L, s * (E - shoulder)))
            twist = (normal * hand[:, :, 2]).sum(1)
            if support or n == 29*steps+1:
                loss = (
                    loss
                    + 2.0 * (1 - twist).square().sum()
                    + 125 * t.relu(0.30 - twist).square().sum()
                )
            if support and s == 1:
                loss = (
                    loss
                    + 95
                    * (t.relu(0.155 - E[:, 0]) ** 2 + t.relu(E[:, 1] - 1.15) ** 2).sum()
                )
            loss = (
                loss
                + ((1 - s * fore[:, 0]) * 19).square().sum()
                + (fore[:, 2] * 4.0).square().sum()
            )
            loss = (
                loss
                + (t.relu(fore[:, 2].abs() - 0.36) * 24).square().sum()
                + (t.relu(0.81 - s * fore[:, 0]) * 60).square().sum()
            )
            if n == 33*steps+1:
                pommel = ctr - 0.150 * M[:, :, 1]
                loss = (
                    loss
                    + 8000
                    * t.relu(
                        0.173
                        - t.linalg.vector_norm(
                            pommel[:, [0, 2]] - T(X[:, [11, 10]]) - T([0.0, 0.061]),
                            dim=1,
                        )
                    )
                    .square()
                    .sum()
                )
            loss = loss + (t.relu(0.108 - s * E[:, 0]) * 42).square().sum()
            for v in (hand, E * 9, bend):
                loss = (
                    loss
                    + 0.95 * steps * v[::steps].diff(dim=0).square().sum()
                    + 2.4 * steps * v[::steps].diff(n=2, dim=0).square().sum()
                )
            if arm_cost is not None:
                loss = loss + arm_cost(shoulder, E, W, hand, s)
            result[s] = (W, E, hand)
        if path_cost is not None:
            loss = loss + path_cost(ctr, M)
        return loss, ctr, M, result

    opt = t.optim.LBFGS(
        [x], max_iter=520 if contact is not None else 280 if arm_cost else 185, line_search_fn="strong_wolfe", tolerance_change=1e-6
    )

    def closure():
        opt.zero_grad()
        loss = calculate()[0]
        loss.backward()
        return loss

    opt.step(closure)
    with t.no_grad():
        _, ctr, M, sol = calculate()
        return (
            ctr.numpy(),
            M.numpy(),
            {s: tuple(v.numpy() for v in seq) for s, seq in sol.items()},
        )


def create(doc, arr, B, inv, parents, k, arm_cost=None, *, controls=None, steps=1, output=None, contact=None):
    output=OUT if output is None else output
    X = study(k) if controls is None else controls
    check(steps>=1 and (len(X)-1)%steps==0, "sample grid")
    turn, lean, y, z, x, gaze, rise = X[:, 7:].T
    hipturn = 0.50 * turn
    N = len(X)
    eye = np.tile(np.eye(3), (N, 1, 1))
    pos = {"Hips": np.stack([x, y, z], axis=1)}
    G = {"Root": eye, "Hips": rot("y", hipturn)}

    def off(b):
        return B[b][:3, 3] - B[parents[b]][:3, 3]

    def loc(b):
        return pos[parents[b]] + mv(G[parents[b]], off(b))

    def put(b, r):
        pos[b] = loc(b)
        G[b] = r

    norm = np.linalg.norm
    sides = [("Left", 1), ("Right", -1)]
    for side, s in sides:
        thigh, shin, foot, toe = [
            side + i for i in ("UpperLeg", "LowerLeg", "Foot", "Toes")
        ]
        ankle = np.array([0.152 * s, B[foot][1, 3] + 0.0017, 0.109 * s])
        hip = loc(thigh)
        axis = unit(ankle - hip)
        d = norm(ankle - hip, axis=1)
        a, b = norm(off(shin)), norm(off(foot))
        check(d.max() < a + b, f"Foot reach {k} {side} {d.max()}")
        pole = rot("y", 19 * s + 3 + 0.23 * turn)[:, :, 2]
        bend = unit(pole - axis * (axis * pole).sum(1)[:, None])
        h = (d * d + a * a - b * b) / (2 * d)
        knee = hip + h[:, None] * axis + np.sqrt(a * a - h * h)[:, None] * bend
        ref = unit(off(foot) + off(shin))
        front = off(shin) - ref * (ref @ off(shin))
        put(thigh, basis(knee - hip, bend) @ basis(off(shin), front).T)
        put(shin, basis(ankle - knee, bend) @ basis(off(foot), front).T)
        for b in (foot, toe):
            put(b, eye @ rot("y", 18 * s + 3))
    for b, w in [("Spine", 0.31), ("Chest", 0.69), ("UpperChest", 1)]:
        put(
            b,
            rot("y", hipturn * (1 - w) + turn * w)
            @ rot("x", lean * w)
            @ rot("z", -x * 63 * w),
        )
    put("Neck", rot("y", turn * 0.56) @ rot("x", 0.45 * lean + 0.5 * gaze))
    put("Head", rot("y", turn * 0.14) @ rot("x", gaze))
    A = {}
    dims = {}
    for side, s in sides:
        put(
            side + "Shoulder",
            G["UpperChest"]
            @ rot("y", -s * (21 + 0.27 * rise))
            @ rot("z", s * (rise - 2)),
        )
        A[s] = loc(side + "UpperArm")
        dims[s] = (norm(off(side + "LowerArm")), norm(off(side + "Hand")))
    o, M, sol = arms(X, A, dims, k == BLOCK, arm_cost, steps=steps, contact=contact)
    q = {}
    for side, s in sides:
        upper, lower, hand = [side + i for i in ("UpperArm", "LowerArm", "Hand")]
        W, E, H = sol[s]
        L = unit(W - E)
        U = s * unit(E - A[s])
        Y = unit(np.cross(L, U))
        put(upper, np.stack([U, Y, np.cross(U, Y)], axis=2))
        aim = mv(H, unit(off(hand)))
        angle = np.arccos((aim * L).sum(1).clip(-1, 1))
        put(
            lower,
            R.from_rotvec(unit(np.cross(aim, L)) * angle[:, None]).as_matrix() @ H,
        )
        put(hand, H)
        err = norm(W - pos[hand], axis=1)
        print(
            k,
            side,
            "reach error mm",
            round(err.max() * 1000, 2),
            err.argmax(),
            "bend",
            round(np.rad2deg(angle.max()), 1),
            angle.argmax(),
            "lateral",
            round(np.rad2deg(np.arcsin(abs((L * H[:, :, 2]).sum(1)).max())), 1),
        )
        for b, p in prop.shape(inv, side, k == BLOCK).items():
            q[b] = np.tile(p, (N, 1))
    for b in G:
        world = G[b] @ B[b][:3, :3]
        p = parents[b]
        if p:
            world = tr(G[p] @ B[p][:3, :3]) @ world
        q[b] = continuous(R.from_matrix(world).as_quat())
    check(len(q) == 53, "53 joints required")
    for b, v in q.items():
        check(abs(abs(v[0] @ v[-1]) - 1) < 1e-6, "Reset " + b)
    output.mkdir(parents=True, exist_ok=True)
    curves = {b: v.astype("<f4") for b, v in q.items()}
    time = np.arange(N) / (30*steps)
    np.savez(
        output / (k + ".npz"), time=time, hip=pos["Hips"], origin=o, rotation=M, **curves
    )
    np.savez(output.parent / (k + "_targets.npz"), **pos)
    return time.astype("<f4"), pos["Hips"].astype("<f4"), curves


def solve(doc, arr, arm_cost=None):
    import torch as t

    t.set_num_threads(1)
    B = profile(doc, arr)
    parents = {
        k: v["parent"]
        for k, v in json.loads((BASE / "motion429/rig.json").read_bytes())[
            "bones"
        ].items()
    }
    _, inv, _ = rig(doc, arr)
    return {k: create(doc, arr, B, inv, parents, k, arm_cost) for k in CLIPS}


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
