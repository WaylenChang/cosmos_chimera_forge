"""Whole-body bind-space spear design, with a simultaneous constrained arm solution."""

import json
from hashlib import sha256
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R

from motion429_hands import BASE, SRC, MODEL, rig
from motion431_legs import profile, check
from human_deformation import read, unit
from motion443_body import continuous
import motion512_prop as prop

OUT = BASE / "motion512/body"
FRONT = "chr_atk_spear_2h_front"
RANGED = "chr_atk_spear_2h_ranged"
SWEEP = "chr_atk_spear_2h_sweep"
CLIPS = (FRONT, RANGED, SWEEP)

# All angles in degrees. Each row specifies one new acting beat.
# frame, grip xyz, yaw / pitch / side-tilt / local blade roll, torso turn,
# forward lean, pelvis y, pelvis z, pelvis x, gaze pitch, clavicle lift
READY = [-0.135, 1.102, 0.222, 26, 77, 0, 0, -23, 7, 0.816, -0.003, 0, 0, 0]
ACT = {
    FRONT: [
        [0, *READY],
        [4, -0.171, 1.088, 0.158, 24, 84, 0, 0, -34, 10, 0.789, -0.046, -0.023, -2, -2],
        [8, -0.175, 1.116, 0.164, 18, 85, 0, 0, -42, 9, 0.779, -0.053, -0.037, -1, 1],
        [12, -0.138, 1.164, 0.360, 10, 87, 0, 0, -24, 18, 0.759, 0.056, 0.015, 1, 4],
        [14, -0.129, 1.153, 0.364, 10, 88, 0, 0, -24, 19, 0.765, 0.060, 0.021, 1, 4],
        [18, -0.179, 1.102, 0.220, 17, 84, 0, 0, -31, 12, 0.782, 0.009, -0.004, -2, 2],
        [22, -0.143, 1.080, 0.192, 22, 78, 0, 0, -27, 8, 0.803, -0.002, -0.013, -1, 0],
        [25, *READY],
    ],
    RANGED: [
        [0, *READY],
        [5, -0.143, 1.160, 0.213, 22, 79, 0, 1, -23, 6, 0.797, -0.025, -0.011, -4, 6],
        [9, -0.150, 1.215, 0.225, 15, 82, 0, 1, -18, 8, 0.774, -0.038, -0.026, -5, 12],
        [14, -0.148, 1.211, 0.310, 12, 82, 0, 1, -16, 12, 0.764, 0.014, 0.003, -6, 11],
        [16, -0.160, 1.240, 0.236, 12, 73, 0, 1, -22, 3, 0.773, -0.026, -0.008, -5, 16],
        [20, -0.155, 1.212, 0.190, 16, 72, 0, 1, -24, 4, 0.782, -0.031, -0.015, -5, 10],
        [24, -0.138, 1.130, 0.210, 24, 77, 0, 0, -25, 6, 0.806, -0.007, -0.004, -1, 2],
        [27, *READY],
    ],
    SWEEP: [
        [0, *READY],
        [4, -0.251, 1.170, 0.141, -17, 69, 0, 10, -44, 8, 0.807, -0.011, -0.035, -2, 5],
        [
            8,
            -0.282,
            1.149,
            0.074,
            -34,
            83,
            0,
            19,
            -54,
            10,
            0.784,
            -0.034,
            -0.048,
            -1,
            8,
        ],
        [
            10,
            -0.261,
            1.118,
            0.132,
            -14,
            88,
            0,
            20,
            -46,
            13,
            0.767,
            -0.011,
            -0.032,
            1,
            2,
        ],
        [14, -0.156, 1.079, 0.320, 10, 90, 0, 8, -11, 14, 0.751, 0.035, -0.001, 1, -4],
        [18, 0.068, 1.149, 0.346, 61, 82, 0, -9, 29, 8, 0.778, 0.014, 0.029, 0, 2],
        [20, 0.110, 1.163, 0.308, 76, 80, 0, -9, 41, 7, 0.789, 0.011, 0.037, -1, 6],
        [24, -0.039, 1.124, 0.281, 47, 75, 0, -5, 6, 8, 0.804, 0.007, 0.020, -1, 3],
        [29, *READY],
    ],
}


def study(k):
    obs = json.loads((BASE / "motion503/landmarks.json").read_bytes())
    check(obs["actor_sha256"] == MODEL, "428 changed")
    phases = {
        p["phase"]: {r["frame"]: r for r in p["observations"]} for p in obs["events"][k]
    }
    if k == RANGED:
        release = phases["project"][16]["points"]
        check(
            release["projectile"]["xy"][0] < release["tool_end"]["xy"][0],
            "Separated energy",
        )
    if k == FRONT:
        check(
            phases["point"][50]["segments"]["grip_area to tool_end"]["screen_deg"]
            == 170
            and phases["thrust"][116]["points"]["target"]["xy"][1]
            < phases["thrust"][116]["points"]["head"]["xy"][1],
            "Front study",
        )
    if k == SWEEP:
        check(
            phases["sweep"][1]["segments"]["grip_area to tool_end"]["delta_px"][0]
            > 0
            > phases["sweep"][8]["segments"]["grip_area to tool_end"]["delta_px"][0],
            "Sweep reversal",
        )
    game = obs["catalog"][k]["game"]
    check(game["frames"] == ACT[k][-1][0] + 1 and not game["root_motion"], "Duration")
    check(
        [(v["name"], v["frame"]) for v in game["events"]]
        == [("ev_spawn_fx" if k == RANGED else "ev_hit", 12 if k == FRONT else 14)],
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


def arms(X, A, dimensions, core):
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
    x = t.zeros((n - 1, 11), dtype=t.float64, requires_grad=True)
    base = T(X[:, :3])
    yaw, pitch, tilt, roll = T(np.deg2rad(X[:, 3:7])).T
    strength = 1 - t.cos(t.linspace(0, 2 * np.pi, n, dtype=t.float64))
    maxdev = 0.55 + 0.45 * t.minimum(strength * 4, t.ones_like(strength))

    def calculate():
        z = t.cat([x, x[:1]], 0)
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
            loss + 3 * (z.diff(dim=0) ** 2).sum() + 5 * (z.diff(n=2, dim=0) ** 2).sum()
        )
        if n == 30:
            loss = (
                loss
                + 64 * (M[:, :, 1][:, 0] - t.sin(yaw)).square().sum()
                + 9 * u[:, 4].square().sum()
            )
        else:
            loss = (
                loss
                + 8 * u[:, 4].square().sum()
                + 12 * (M[:, :, 1][:, 0] - t.sin(yaw)).square().sum()
            )
        result = {}
        for j, s in enumerate((1, -1)):
            local, palm = prop.palm(s)
            adj = mat(-roll + z[:, 7 + j] * 0.48, 1)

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
                + ((d - length) / 0.0013).square().sum()
                + ((d - 0.290) / 0.115).square().sum()
            )
            along = (length**2 + a * a - b * b) / (2 * length)
            initial = T([1.1 * s, -0.53, -0.08]) + ax * 0
            tangent = unit(t.linalg.cross(ax, initial))
            ref = t.linalg.cross(tangent, ax)
            ang = z[:, 9 + j : 10 + j] * 0.57 * s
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
                + 1900 * t.relu(E[:, 1] - shoulder[:, 1] + 0.071).square().sum()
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
                    * t.relu(0.171 - t.linalg.vector_norm(projections, dim=2))
                    .square()
                    .sum()
                )
            loss = loss + (t.relu(0.145 - s * E[:, 0]) * 58).square().sum()
            for v in (hand, E * 9, bend):
                loss = (
                    loss
                    + 0.95 * v.diff(dim=0).square().sum()
                    + 2.4 * v.diff(n=2, dim=0).square().sum()
                )
            result[s] = (W, E, hand)
        return loss, ctr, M, result

    opt = t.optim.LBFGS(
        [x], max_iter=185, line_search_fn="strong_wolfe", tolerance_change=1e-6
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


def create(doc, arr, B, inv, parents, k):
    X = study(k)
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
        ankle = np.array([0.157 * s, B[foot][1, 3] + 0.0018, 0.127 * s])
        hip = loc(thigh)
        axis = unit(ankle - hip)
        d = norm(ankle - hip, axis=1)
        a, b = norm(off(shin)), norm(off(foot))
        check(d.max() < a + b, f"Foot reach {k} {side} {d.max()}")
        pole = rot("y", 19 * s - 7 + 0.24 * turn)[:, :, 2]
        bend = unit(pole - axis * (axis * pole).sum(1)[:, None])
        h = (d * d + a * a - b * b) / (2 * d)
        knee = hip + h[:, None] * axis + np.sqrt(a * a - h * h)[:, None] * bend
        ref = unit(off(foot) + off(shin))
        front = off(shin) - ref * (ref @ off(shin))
        put(thigh, basis(knee - hip, bend) @ basis(off(shin), front).T)
        put(shin, basis(ankle - knee, bend) @ basis(off(foot), front).T)
        for b in (foot, toe):
            put(b, eye @ rot("y", 18 * s - 7))
    for b, w in [("Spine", 0.31), ("Chest", 0.69), ("UpperChest", 1)]:
        put(
            b,
            rot("y", hipturn * (1 - w) + turn * w)
            @ rot("x", lean * w)
            @ rot("z", -x * 63 * w),
        )
    put("Neck", rot("y", turn * 0.56) @ rot("x", 0.45 * lean + 0.5 * gaze))
    focus = np.sin(np.linspace(0, np.pi, N)) ** 2
    sight = {FRONT: 4.0, SWEEP: 10.0, RANGED: 10.0}[k]
    put(
        "Head",
        rot("y", turn * 0.14 * (1.0 - focus) + sight * focus)
        @ rot("x", gaze + ({FRONT: 8, RANGED: 0, SWEEP: 9}[k]) * focus),
    )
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
    o, M, sol = arms(
        X,
        A,
        dims,
        np.stack(
            [pos[u] for u in ["Hips", "Spine", "Chest", "UpperChest", "Neck"]], axis=1
        ),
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
    time = np.arange(N) / 30
    np.savez(
        OUT / (k + ".npz"), time=time, hip=pos["Hips"], origin=o, rotation=M, **curves
    )
    np.savez(OUT.parent / (k + "_targets.npz"), **pos)
    return time.astype("<f4"), pos["Hips"].astype("<f4"), curves


def solve(doc, arr):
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
    return {k: create(doc, arr, B, inv, parents, k) for k in CLIPS}


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
