"""Original 428 two-handed melee design from projected silhouettes."""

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
import motion610_prop as prop

OUT = BASE / "motion610/body"
FRONT = "chr_atk_melee_front"
SWEEP = "chr_atk_melee_sweep"
BURST = "chr_atk_melee_burst"
DASH = "chr_atk_dash"
GROUND = "chr_atk_axe_hammer_2h_dash"
CLIPS = (FRONT, SWEEP, BURST, DASH, GROUND)
EVENT = {FRONT: 12, SWEEP: 14, BURST: 18, DASH: 12, GROUND: 15}
RUSH = {DASH: (0.36, 1.75, 9, 17), GROUND: (0.405, 2.75, 11.25, 20.5)}
# Local mid grip, tool yaw, elevation and tilt, shoulder yaw, body lean,
# hips YZX, gaze and clavicle elevation.
READY = [-0.066, 1.151, 0.321, -4, -20, -18, -16, 8, 0.818, -0.011, -0.008, 2, 3]
KEY = {
    FRONT: {
        0: READY,
        3: [-0.076, 1.175, 0.333, -6, -11, -17, -17, 8, 0.809, -0.017, -0.013, 2, 4],
        6.5: [-0.04, 1.451, 0.329, -4, 25, -10, -14, 3, 0.827, -0.015, -0.016, -1, 20],
        8.5: [-0.017, 1.461, 0.345, -1, 15, -5, -6, 4, 0.822, -0.003, -0.008, 0, 20],
        12: [0.019, 1.09, 0.468, 3, -81, 1, 7, 21, 0.792, 0.010, 0.023, 10, 12],
        14: [0.037, 0.915, 0.423, 7, -106, 4, 12, 25, 0.792, 0.014, 0.023, 13, 1],
        17: [0.034, 0.956, 0.389, 9, -101, 6, 10, 23, 0.794, 0.013, 0.021, 12, 2],
        21: [-0.015, 1.103, 0.360, 4, -49, -8, -4, 15, 0.809, 0.001, 0.009, 6, 4],
        25: READY,
    },
    SWEEP: {
        0: READY,
        5: [-0.111, 1.139, 0.325, -28, -50, -18, -23, 8, 0.815, -0.009, -0.018, 1, 3],
        9: [-0.158, 1.092, 0.30, -49, -77, -18, -33, 13, 0.805, -0.005, -0.033, 4, 3],
        11: [-0.128, 1.073, 0.35, -39, -80, -10, -24, 14, 0.804, 0.003, -0.022, 4, 4],
        14: [0.011, 1.083, 0.409, 1, -84, 0, 3, 15, 0.800, 0.011, 0.012, 3, 6],
        17.5: [0.15, 1.138, 0.32, 44, -72, 16, 33, 11, 0.812, 0.005, 0.038, 1, 4],
        20: [0.144, 1.147, 0.323, 41, -65, 15, 31, 10, 0.816, 0.002, 0.031, 0, 4],
        24: [0.058, 1.193, 0.363, 16, -32, -2, 7, 6, 0.826, -0.002, 0.01, 2, 4],
        29: READY,
    },
    BURST: {
        0: READY,
        6: [-0.088, 1.109, 0.319, -24, -48, -22, -22, 9, 0.81, -0.005, -0.022, 2, 3],
        10: [-0.177, 1.067, 0.283, -54, -76, -27, -32, 15, 0.798, -0.005, -0.032, 5, 1],
        13: [-0.173, 1.018, 0.302, -58, -82, -21, -33, 16, 0.794, -0.004, -0.031, 5, 2],
        16: [-0.094, 1.024, 0.386, -31, -84, -11, -18, 17, 0.790, 0.006, -0.009, 6, 3],
        18: [0.020, 1.079, 0.411, 2, -85, 0, 5, 14, 0.798, 0.013, 0.016, 4, 6],
        21: [0.140, 1.152, 0.333, 39, -73, 16, 26, 9, 0.81, 0.012, 0.033, 1, 5],
        24: [0.124, 1.18, 0.328, 34, -59, 13, 25, 6, 0.824, 0.002, 0.03, 0, 4],
        28: [0.046, 1.171, 0.355, 12, -29, 0, 3, 7, 0.823, -0.002, 0.007, 1, 4],
        33: READY,
    },
    DASH: {
        0: READY,
        3: [-0.10, 1.075, 0.343, -22, -34, -31, -20, 15, 0.795, -0.021, -0.028, 3, 3],
        6: [-0.125, 1.121, 0.344, -38, -63, -22, -28, 15, 0.80, -0.003, -0.021, 3, 4],
        9: [-0.117, 1.13, 0.374, -36, -76, -18, -19, 19, 0.80, 0.009, -0.001, 5, 6],
        12: [0.015, 1.104, 0.473, 1, -81, -2, 5, 22, 0.789, 0.025, 0.029, 6, 9],
        15.25: [0.141, 1.149, 0.373, 40, -68, 18, 26, 16, 0.8, 0.017, 0.042, 4, 5],
        18: [0.124, 1.182, 0.35, 38, -59, 17, 24, 12, 0.809, 0.007, 0.028, 3, 5],
        22: [0.024, 1.185, 0.366, 8, -27, -3, 2, 9, 0.819, -0.001, 0.011, 2, 4],
        27: READY,
    },
    GROUND: {
        0: READY,
        4: [-0.079, 1.157, 0.335, -9, -2, -18, -17, 12, 0.798, -0.015, -0.026, 4, 6],
        7.5: [-0.041, 1.426, 0.336, -3, 23, -12, -14, 5, 0.812, -0.006, -0.011, 0, 19],
        9: [-0.025, 1.479, 0.329, -1, 26, -5, -12, 3, 0.810, 0.003, 0.005, 1, 22],
        11.5: [-0.007, 1.316, 0.426, 6, -24, -3, -5, 13, 0.794, 0.014, 0.015, 8, 17],
        13.5: [0.011, 0.964, 0.474, 1, -94, -1, -1, 31, 0.765, 0.015, 0.027, 19, 6],
        15: [0.010, 0.830, 0.474, 2, -121, 0, 1, 42, 0.749, 0.011, 0.032, 24, 1],
        16.5: [0.010, 0.844, 0.472, 2, -118, 0, 2, 42, 0.75, 0.009, 0.033, 24, 1],
        19: [0.016, 0.888, 0.43, 4, -111, 0, 3, 36, 0.761, -0.004, 0.025, 20, 2],
        23: [0.004, 1.01, 0.39, 8, -79, 6, 6, 23, 0.785, -0.002, 0.012, 12, 4],
        27: [-0.036, 1.141, 0.354, 1, -30, -6, -7, 11, 0.810, -0.006, -0.003, 5, 4],
        31: READY,
    },
}


def study(k):
    evidence = json.loads((BASE / "motion610/landmarks.json").read_bytes())
    game = evidence["catalog"][k]["game"]
    check(
        evidence["actor_sha256"] == MODEL
        and game["hand"] == "both"
        and game["root_motion"] == (k in RUSH)
        and not game["loop"],
        "Category",
    )
    check(any(p["grade"] in ("A", "B") for p in evidence["events"][k]), "Observation")
    check(
        any(
            ev["name"] == "ev_hit" and ev["frame"] == EVENT[k] for ev in game["events"]
        ),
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
    if k not in RUSH:
        return f * 0
    length, a, _, b = RUSH[k]
    return length * ramp(f, a, b)


def stride(k, f, s):
    if k not in RUSH:
        return f * 0, f * 0
    length, a, m, b = RUSH[k]
    phase = ramp(f, a + 0.25, m) if s > 0 else ramp(f, m, b)
    return length * phase, 0.064 * np.sin(np.pi * phase)


def support(k, f, s, B, x, side):
    advance, lift = stride(k, f, s)
    sole = x[(x[:, 1] < 0.06) & (s * x[:, 0] > 0)] - B[side + "Foot"][:3, 3]
    toe = sole[sole[:, 2].argmax()]
    pitch = 0 * f
    if s < 0:
        if k in RUSH:
            _, a, m, b = RUSH[k]
            pitch = (35 if k == GROUND else 31) * (
                ramp(f, a + 0.7, m + 1) - ramp(f, m + 2, b + 1.5)
            )
        else:
            pitch = 6 * (
                ramp(f, 4, EVENT[k] - 2) - ramp(f, EVENT[k] + 3, max(KEY[k]) - 3)
            )
    Rx = rot("x", pitch)
    Y = rot("y", 18 * s - 4 + 0 * f)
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


def arms(X, A, dimensions, core, anchor, k, arm_cost=None):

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
        if k == GROUND:
            j = 4 * EVENT[k]
            center_x = ctr[:, 0] + M[:, 0, 1] * 1.22 + M[:, 0, 2] * 0.15
            loss = loss + ((center_x[j - 4 : j + 6]) * 13).square().sum()
            p = T(prop.geometry(k)[0])
            lowest = (M[:, 1] @ p.T).min(1).values + ctr[:, 1]
            loss = (
                loss
                + (t.relu(0.002 - lowest) * 1300).square().sum()
                + ((lowest[j] - 0.0025) * 2400).square()
                + ((z[j, 4]) * 6).square()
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
            if k == GROUND:
                loss = (
                    loss
                    + (t.relu(fore[:, 2].abs() - 0.29) * 94).square().sum()
                    + 14 * bend.diff(n=2, dim=0).square().sum()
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
                    * t.relu(0.179 - t.linalg.vector_norm(projections, dim=2))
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
                + (t.relu(0.163 - transverse) * 165).square().sum()
                + (t.relu(0.139 - s * E[:, 0]) * 42).square().sum()
            )
            for v in (hand, E * 9, bend):
                loss = (
                    loss
                    + 0.95 * v.diff(dim=0).square().sum()
                    + 2.4 * v.diff(n=2, dim=0).square().sum()
                )
            if arm_cost is not None:
                loss = loss + arm_cost(shoulder, E, W, hand, s, ground=(k == GROUND))
            result[s] = (W, E, hand)
        return loss, ctr, M, result

    opt = t.optim.LBFGS(
        [x], max_iter=(460 if arm_cost and k == GROUND else 230 if arm_cost else 185), line_search_fn="strong_wolfe", tolerance_change=1e-6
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
        pole = rot("y", 18 * s - 4 + 0.165 * turn)[:, :, 2]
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
        k,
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
    if k in RUSH:
        np.savez(OUT / f"{k}_root.npz", time=time, displacement=displacement)
    o += displacement
    for v in pos.values():
        v += displacement
    if k in (SWEEP, DASH, BURST):
        # Present the leading edge toward actor left throughout these sweeps.
        M = M @ rot("y", 90)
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
