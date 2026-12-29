"""Original two-hand ring staff choreography, using only the 428 bind and 550 evidence."""

import json
from hashlib import sha256
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as R
import torch as t
from motion429_hands import BASE, SRC, MODEL, rig
from motion431_legs import profile, check
from human_deformation import read, unit
from motion443_body import continuous
import motion562_prop as prop

OUT = BASE / "motion562/v2/body"
IDLE = "chr_wpn_staff_2h_idle"
LINE = "chr_atk_staff_2h_line"
CONE = "chr_atk_staff_2h_cone"
ARC = "chr_atk_staff_2h_arc"
CLIPS = (IDLE, LINE, CONE, ARC)
# Grip center, ring yaw/elevation, shaft left tilt, chest yaw and pitch,
# hip height, forward and left shift, gaze pitch and shoulder rise.
REST = [-0.023, 1.175, 0.293, -13, 1, 64, -10, 3, 0.835, -0.006, -0.004, 4, 1]
KEY = {
    IDLE: {
        0: REST,
        16: [-0.020, 1.185, 0.296, -12, 0, 63, -9, 2, 0.838, -0.005, -0.002, 3, 2],
        34: [-0.029, 1.168, 0.292, -14, 2, 65, -11, 4, 0.831, -0.007, -0.009, 5, 0],
        47: [-0.025, 1.171, 0.289, -13, 1, 66, -10, 3.5, 0.833, -0.006, -0.007, 4, 1],
        59: REST,
    },
    LINE: {
        0: REST,
        6: [-0.092, 1.109, 0.26, -23, 11, 47, -21, 7, 0.795, -0.043, -0.033, 0, 1],
        10: [-0.046, 1.263, 0.279, -17, 1, 55, -17, 1, 0.817, -0.012, -0.013, 0, 8],
        14: [-0.012, 1.216, 0.419, -10, -5, 78, -4, 10, 0.807, 0.059, 0.027, 2, 7],
        17: [-0.004, 1.188, 0.42, -8, -5, 83, -2, 10, 0.809, 0.062, 0.029, 4, 6],
        23: [-0.015, 1.213, 0.336, -11, -2, 68, -7, 5, 0.83, 0.016, 0.007, 4, 2],
        29: REST,
    },
    CONE: {
        0: REST,
        6: [-0.127, 1.235, 0.252, -36, 6, 52, -32, 2, 0.821, -0.021, -0.046, -1, 6],
        10: [-0.102, 1.177, 0.33, -31, -1, 68, -26, 6, 0.802, -0.012, -0.028, 2, 4],
        14: [-0.008, 1.169, 0.386, -11, -4, 80, -5, 10, 0.794, 0.038, 0.014, 4, 4],
        19: [0.11, 1.228, 0.308, 17, -6, 73, 18, 6, 0.808, 0.044, 0.058, 3, 5],
        23: [0.061, 1.248, 0.277, 6, 0, 59, 5, 2, 0.823, 0.02, 0.037, 2, 4],
        29: REST,
    },
    ARC: {
        0: REST,
        7: [-0.076, 1.075, 0.283, -22, 5, 71, -18, 9, 0.792, -0.015, -0.021, -2, 0],
        12: [-0.053, 1.298, 0.31, -18, 16, 60, -15, 1, 0.822, -0.012, -0.013, -9, 10],
        18: [-0.017, 1.646, 0.255, -14, 32, 81, -8, -9, 0.847, 0.002, 0.004, -17, 29],
        21: [-0.014, 1.584, 0.306, -12, 27, 84, -6, -4, 0.841, 0.017, 0.015, -14, 24],
        27: [-0.007, 1.274, 0.333, -11, 7, 73, -6, 4, 0.822, 0.022, 0.009, -3, 9],
        33: REST,
    },
}


def study(k):
    evidence = json.loads((BASE / "motion550/landmarks.json").read_bytes())
    game = evidence["catalog"][k]["game"]
    check(
        evidence["actor_sha256"] == MODEL
        and game["hand"] == "both"
        and not game["root_motion"],
        "Study",
    )
    n = game["frames"]
    check(
        n == max(KEY[k]) + 1 and any(p["grade"] == "B" for p in evidence["events"][k]),
        "Source coverage",
    )
    return CubicSpline(list(KEY[k]), list(KEY[k].values()), bc_type="clamped")(
        np.arange(4 * (n - 1) + 1) / 4
    )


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


def arms(X, A, dimensions, core, k, anchor, arm_cost=None):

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
    x = t.zeros((n - 1, 10), dtype=t.float64, requires_grad=True)
    base = T(X[:, :3])
    yaw, elevation, tilt = T(np.deg2rad(X[:, 3:6])).T
    strength = 1 - t.cos(t.linspace(0, 2 * np.pi, n, dtype=t.float64))
    maxdev = 0.55 + 0.45 * t.minimum(strength * 4, t.ones_like(strength))

    # Pin the emission orientation at the authored event.
    ii = np.arange(n)
    event = {
        "chr_atk_staff_2h_line": 56,
        "chr_atk_staff_2h_cone": 56,
        "chr_atk_staff_2h_arc": 72,
    }.get(k)
    correction = 1 if event is None else T(np.clip(abs(ii - event) / 16, 0, 1) ** 2)

    def calculate():
        z = t.cat([x, x[:1]], 0)
        if anchor:
            z = t.cat([anchor[0], x[1:], anchor[0]], 0)
        u = z * maxdev[:, None]
        ctr = base + 0.036 * u[:, :3]
        M = (
            mat(yaw + 0.11 * u[:, 3] * correction, 1)
            @ mat(-elevation + 0.11 * u[:, 4] * correction, 0)
            @ mat(-tilt + 0.125 * u[:, 5], 2)
        )
        loss = (z[:, :6] ** 2).sum() + 0.085 * (z[:, 6:] ** 2).sum()
        loss = (
            loss
            + 12 * (z.diff(dim=0) ** 2).sum()
            + 38 * (z.diff(n=2, dim=0) ** 2).sum()
        )
        result = {}
        for j, s in enumerate((1, -1)):
            local, palm = prop.palm(s)
            adj = mat(np.pi / 2 * s + z[:, 6 + j] * 0.52, 1)

            H = M @ adj
            W = ctr + H @ T(local)
            hand = H @ T(palm)
            shoulder = T(A[s])
            d = t.linalg.vector_norm(W - shoulder, dim=1, keepdim=True)
            a, b = dimensions[s]
            ax = unit(W - shoulder)
            length = t.clamp(d, min=0.132, max=a + b - 0.003)
            loss = (
                loss
                + ((d - length) / 0.0013).square().sum()
                + ((d - 0.290) / 0.115).square().sum()
            )
            if arm_cost:
                # Keep a reach penalty, but close the actual triangle inside the safe extension limit.
                length = t.clamp(d, min=abs(a - b) + 0.0005, max=a + b - 0.0005)
            along = (length**2 + a * a - b * b) / (2 * length)
            initial = T([1.1 * s, -0.53, -0.08]) + ax * 0
            tangent = unit(t.linalg.cross(ax, initial))
            ref = t.linalg.cross(tangent, ax)
            ang = z[:, 8 + j : 9 + j] * 0.57 * s
            bend = t.cos(ang) * ref + t.sin(ang) * tangent
            E = shoulder + along * ax + bend * t.sqrt(a * a - along * along)
            L = unit(W - E)
            fore = mv(tr(hand), L)
            normal = unit(t.linalg.cross(L, s * (E - shoulder)))
            twist = (normal * hand[:, :, 2]).sum(1)
            loss = (
                loss
                + 4.1 * (1 - twist).square().sum()
                + 130 * t.relu(0.40 - twist).square().sum()
                + 700
                * t.relu(
                    E[:, 1] - shoulder[:, 1] + 0.07 - t.relu(ctr[:, 1] - 1.21) * 0.95
                )
                .square()
                .sum()
            )
            loss = (
                loss
                + ((1 - s * fore[:, 0]) * 19).square().sum()
                + (fore[:, 2] * 4.0).square().sum()
            )
            loss = (
                loss
                + (t.relu(fore[:, 2].abs() - 0.30) * 44).square().sum()
                + (t.relu(0.81 - s * fore[:, 0]) * 60).square().sum()
            )
            for point, radius in [
                (E, 0.092),
                ((E + shoulder) * 0.5, 0.072),
                ((E + W) * 0.5, 0.053),
            ]:
                loss = (
                    loss
                    + 27000
                    * t.relu(
                        radius
                        - t.linalg.vector_norm(
                            t.linalg.cross(point - ctr, M[:, :, 1]), dim=1
                        )
                    )
                    .square()
                    .sum()
                )
            if s == 1:
                projections = t.linalg.cross(T(core) - ctr[:, None], M[:, None, :, 1])
                loss = (
                    loss
                    + 52000
                    * t.relu(0.182 - t.linalg.vector_norm(projections, dim=2))
                    .square()
                    .sum()
                )
            chest = T(core[:, 2])
            yaw0 = T(np.deg2rad(X[:, 6]))
            transverse = s * (
                (E[:, 0] - chest[:, 0]) * t.cos(yaw0)
                - (E[:, 2] - chest[:, 2]) * t.sin(yaw0)
            )
            loss = (
                loss
                + (t.relu(0.198 - transverse) * 180).square().sum()
                + (t.relu(0.152 - s * E[:, 0]) * 45).square().sum()
            )
            for v in (hand, E * 9, bend):
                loss = (
                    loss
                    + 0.95 * v.diff(dim=0).square().sum()
                    + 2.4 * v.diff(n=2, dim=0).square().sum()
                )
            if arm_cost is not None:
                loss = loss + arm_cost(shoulder, E, W, hand, s)
            result[s] = (W, E, hand)
        return loss, ctr, M, result

    opt = t.optim.LBFGS(
        [x], max_iter=getattr(arm_cost,"iterations",185), line_search_fn="strong_wolfe", tolerance_change=1e-6
    )

    def closure():
        opt.zero_grad()
        loss = calculate()[0]
        loss.backward()
        return loss

    opt.step(closure)
    with t.no_grad():
        _, ctr, M, sol = calculate()
        if not anchor:
            anchor.append(x[:1].detach().clone())
        return (
            ctr.numpy(),
            M.numpy(),
            {s: tuple(v.numpy() for v in seq) for s, seq in sol.items()},
        )


def create(doc, arr, B, inv, parents, k, anchor, arm_cost=None):
    X = study(k)
    turn, lean, y, z, x, gaze, rise = X[:, 6:].T
    hipturn = 0.39 * turn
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
        ankle = np.array(
            [
                (0.148 if s > 0 else -0.133),
                B[foot][1, 3] + 0.0018,
                (0.098 if s > 0 else -0.047),
            ]
        )
        hip = loc(thigh)
        axis = unit(ankle - hip)
        d = norm(ankle - hip, axis=1)
        a, b = norm(off(shin)), norm(off(foot))
        check(d.max() < a + b, f"Foot reach {k} {side} {d.max()}")
        pole = rot("y", 18.5 * s - 6.5 + 0.165 * turn)[:, :, 2]
        bend = unit(pole - axis * (axis * pole).sum(1)[:, None])
        h = (d * d + a * a - b * b) / (2 * d)
        knee = hip + h[:, None] * axis + np.sqrt(a * a - h * h)[:, None] * bend
        ref = unit(off(foot) + off(shin))
        front = off(shin) - ref * (ref @ off(shin))
        put(thigh, basis(knee - hip, bend) @ basis(off(shin), front).T)
        put(shin, basis(ankle - knee, bend) @ basis(off(foot), front).T)
        for b in (foot, toe):
            put(b, eye @ rot("y", 18.5 * s - 6.5))
    for b, w in [("Spine", 0.31), ("Chest", 0.69), ("UpperChest", 1)]:
        put(
            b,
            rot("y", hipturn * (1 - w) + turn * w)
            @ rot("x", lean * w)
            @ rot("z", -x * 63 * w),
        )
    put("Neck", rot("y", turn * 0.56) @ rot("x", 0.45 * lean + 0.5 * gaze))
    put("Head", rot("y", 0.2 * turn) @ rot("x", gaze))
    A = {}
    dims = {}
    for side, s in sides:
        put(
            side + "Shoulder",
            G["UpperChest"]
            @ rot("y", -s * (18 + 0.34 * rise))
            @ rot("z", s * (rise - 2)),
        )
        A[s] = loc(side + "UpperArm")
        dims[s] = (norm(off(side + "LowerArm")), norm(off(side + "Hand")))
    o, M, sol = arms(
        X,
        A,
        dims,
        np.stack(
            [pos[u] for u in ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"]],
            axis=1,
        ),
        k,
        anchor,
        arm_cost,
    )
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
        for b, p in prop.shape(inv, side).items():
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
    OUT.mkdir(parents=True, exist_ok=True)
    curves = {b: v.astype("<f4") for b, v in q.items()}
    time = (np.arange(N) / 120).astype("<f4")
    data = dict(
        time=time,
        hip=pos["Hips"].astype("<f4"),
        origin=o,
        rotation=M,
        visible=np.ones(N, dtype=bool),
        held=np.ones(N, dtype=bool),
        **curves,
    )
    for step in (1, 4):
        count = (N - 1) // step + 1
        np.savez(OUT / f"{k}_{count}.npz", **{n: v[::step] for n, v in data.items()})
    np.savez(OUT.parent / (k + "_targets.npz"), **pos)
    return time.astype("<f4"), pos["Hips"].astype("<f4"), curves


def solve(doc, arr, arm_cost=None):

    t.set_num_threads(1)
    B = profile(doc, arr)
    parents = {
        k: v["parent"]
        for k, v in json.loads((BASE / "motion429/rig.json").read_bytes())[
            "bones"
        ].items()
    }
    _, inv, _ = rig(doc, arr)
    anchor = []
    return {k: create(doc, arr, B, inv, parents, k, anchor, arm_cost) for k in CLIPS}


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
