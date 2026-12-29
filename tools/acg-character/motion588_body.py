"""Original 428 great sword ready and advancing chop from projected silhouettes."""

import json
from hashlib import sha256
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as R
import torch as t
from motion429_hands import BASE, SRC, MODEL, rig
from motion434_screen import skin_mesh
from motion431_legs import profile, check
from human_deformation import read, unit
from motion443_body import continuous
import motion588_prop as prop

OUT = BASE / "motion588/body"
IDLE = "chr_wpn_sword_2h_idle"
DASH = "chr_atk_sword_2h_dash"
CLIPS = (IDLE, DASH)
# Torso-relative travel removed. Midgrip xyz, edge yaw, sword rise and
# lateral inclination, chest turn / inclination, hip yzx, gaze, clavicle rise.
REST = [-0.050, 1.198, 0.31, 4, 6, -16, -10, 4, 0.823, -0.008, -0.005, 2, 4]
KEY = {
    IDLE: {
        0: REST,
        12: [-0.058, 1.212, 0.305, 3, 7, -18, -11, 3, 0.827, -0.011, -0.011, 1, 5],
        24: [-0.055, 1.204, 0.310, 4, 7, -17, -10, 3.4, 0.824, -0.009, -0.009, 1, 4.5],
        40: [-0.039, 1.191, 0.317, 6, 3, -12, -8, 5, 0.819, -0.004, 0.005, 3, 3],
        50: [-0.042, 1.193, 0.316, 6, 4, -13, -9, 4.7, 0.820, -0.004, 0.002, 3, 3.5],
        59: REST,
    },
    DASH: {
        0: REST,
        4: [-0.064, 1.194, 0.302, 4, 5, -20, -15, 8, 0.802, -0.023, -0.024, 3, 7],
        7: [-0.041, 1.403, 0.311, 2, 14, -13, -14, 4, 0.814, -0.011, -0.014, 0, 19],
        9.25: [-0.022, 1.485, 0.321, 0, 17, -6, -9, 0, 0.806, 0.002, -0.002, -2, 23],
        11.5: [-0.005, 1.417, 0.356, 1, -9, -2, -3, 6, 0.802, 0.008, 0.013, 1, 22],
        14: [0.012, 1.125, 0.456, 3, -78, 0, 6, 19, 0.790, 0.016, 0.029, 6, 12],
        16.5: [0.025, 0.950, 0.377, 2, -109, 3, 13, 24, 0.780, 0.015, 0.036, 12, 3],
        19: [0.021, 0.964, 0.363, 1, -107, 3, 12, 21, 0.783, 0.004, 0.030, 10, 3],
        23: [-0.009, 1.089, 0.369, -6, -58, -11, 3, 13, 0.799, -0.004, 0.010, 6, 5],
        26: [-0.041, 1.171, 0.322, 5, -9, -13, -8, 6, 0.82, -0.008, -0.003, 3, 4],
        29: REST,
    },
}


def study(k):
    evidence = json.loads((BASE / "motion588/landmarks.json").read_bytes())
    game = evidence["catalog"][k]["game"]
    check(
        evidence["actor_sha256"] == MODEL
        and game["hand"] == "both"
        and game["category"] == ("stance" if k == IDLE else "dash")
        and game["root_motion"] == (k == DASH)
        and game["loop"] == (k == IDLE),
        "Action",
    )
    branches = {p["phase"]: p for p in evidence["events"][k]}
    for label in ["shoulder_set"] if k == IDLE else ["advance_cut", "weight_shift"]:
        check(branches[label]["grade"] == "B", "Source")
    check(
        game["events"]
        == ([{"name": "ev_hit", "frame": 14, "time_ms": 467}] if k == DASH else []),
        "Event",
    )
    n = game["frames"]
    check(n == max(KEY[k]) + 1 == evidence["catalog"][k]["keys"], "Duration")
    return CubicSpline(list(KEY[k]), list(KEY[k].values()), bc_type="clamped")(
        np.arange(4 * (n - 1) + 1) / 4
    )


def ramp(f, a, b):
    x = np.clip((f - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def travel(k, f):
    return 0.334 * ramp(f, 3, 20) if k == DASH else np.zeros_like(f)


def stride(k, f, s):
    phase = ramp(f, 3.25, 11) if s > 0 else ramp(f, 11, 20)
    if k == IDLE:
        phase *= 0
    return 0.334 * phase, 0.055 * np.sin(np.pi * phase)


def support(k, f, s, B, x, side):
    advance, lift = stride(k, f, s)
    sole = x[(x[:, 1] < 0.06) & (s * x[:, 0] > 0)] - B[side + "Foot"][:3, 3]
    toe = sole[sole[:, 2].argmax()]
    pitch = 0 * f
    if s < 0 and k == DASH:
        pitch = 30 * (ramp(f, 4, 11.75) - ramp(f, 13, 21.25))
    Rx = rot("x", pitch)
    Y = rot("y", 16 * s - 4 + 0 * f)
    dz = toe[2] - (Rx @ toe)[:, 2]
    h = -(Rx @ sole.T)[:, 1].min(1)
    ankle = np.stack(
        [0.143 * s + Y[:, 0, 2] * dz, h + lift, 0.056 * s + advance + Y[:, 2, 2] * dz],
        1,
    )
    return ankle, Y @ Rx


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


def arms(X, A, dimensions, core, anchor, arm_cost=None):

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

    def calculate():
        z = t.cat([anchor[0], x[1:], anchor[0]], 0) if anchor else t.cat([x, x[:1]], 0)
        u = z * maxdev[:, None]
        ctr = base + 0.036 * u[:, :3]
        M = (
            mat(yaw + 0.11 * u[:, 3], 1)
            @ mat(-elevation + 0.11 * u[:, 4], 0)
            @ mat(-tilt + 0.09 * u[:, 5], 2)
        )
        loss = (
            5 * z[:, 5].square().sum()
            + 6 * t.relu(-elevation - 1.2).clamp(max=0.4).dot(z[:, 4].square())
            + (z[:, :6] ** 2).sum()
            + 0.085 * (z[:, 6:] ** 2).sum()
        )
        loss = (
            loss
            + 12 * (z.diff(dim=0) ** 2).sum()
            + 38 * (z.diff(n=2, dim=0) ** 2).sum()
        )
        result = {}
        for j, s in enumerate((1, -1)):
            local, palm = prop.palm(s)
            adj = mat(z[:, 6 + j] * 0.52, 1)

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
                + 3200
                * t.relu(
                    E[:, 1]
                    - shoulder[:, 1]
                    + 0.112
                    - t.relu(ctr[:, 1] - 1.215) * 0.90
                    - t.relu(1.10 - ctr[:, 1]) * 0.3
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
                + (t.relu(fore[:, 2].abs() - 0.28) * 53).square().sum()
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
                rel = T(core) - ctr[:, None]
                projections = (
                    rel
                    - t.clamp((rel * M[:, None, :, 1]).sum(2), -0.15, 1.04)[:, :, None]
                    * M[:, None, :, 1]
                )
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
                + (t.relu(0.188 - transverse) * 180).square().sum()
                + (t.relu(0.169 - s * E[:, 0]) * 45).square().sum()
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
        [x], max_iter=280 if arm_cost else 185, line_search_fn="strong_wolfe", tolerance_change=1e-6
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
        f = np.arange(N) / 4
        ankle, boot = support(k, f, s, B, skin_mesh(doc, arr)[1], side)
        ankle[:, 2] -= travel(k, f)
        hip = loc(thigh)
        axis = unit(ankle - hip)
        d = norm(ankle - hip, axis=1)
        a, b = norm(off(shin)), norm(off(foot))
        check(d.max() < a + b, f"Foot reach {k} {side} {d.max()}")
        pole = rot("y", 16 * s - 4 + 0.165 * turn)[:, :, 2]
        bend = unit(pole - axis * (axis * pole).sum(1)[:, None])
        h = (d * d + a * a - b * b) / (2 * d)
        knee = hip + h[:, None] * axis + np.sqrt(a * a - h * h)[:, None] * bend
        ref = unit(off(foot) + off(shin))
        front = off(shin) - ref * (ref @ off(shin))
        put(thigh, basis(knee - hip, bend) @ basis(off(shin), front).T)
        put(shin, basis(ankle - knee, bend) @ basis(off(foot), front).T)
        for b in (foot, toe):
            put(b, boot)
    for b, w in [("Spine", 0.31), ("Chest", 0.69), ("UpperChest", 1)]:
        put(
            b,
            rot("y", hipturn * (1 - w) + turn * w)
            @ rot("x", lean * w)
            @ rot("z", -x * 63 * w),
        )
    put("Neck", rot("y", turn * 0.56) @ rot("x", 0.45 * lean + 0.5 * gaze))
    put("Head", rot("y", 0.11 * turn) @ rot("x", gaze))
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
    displacement = travel(k, f)[:, None] * np.array([0, 0, 1])
    if k == DASH:
        np.savez(OUT / f"{k}_root.npz", time=time, displacement=displacement)
    o += displacement
    for v in pos.values():
        v += displacement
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
