"""Original 428 shouldered launcher series from projected silhouettes."""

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
import motion603_prop as prop

OUT = BASE / "motion603/body"
IDLE = "chr_wpn_cannon_2h_idle"
LINE = "chr_atk_cannon_2h_line"
CONE = "chr_atk_cannon_2h_cone"
ARC = "chr_atk_cannon_2h_arc"
CLIPS = (IDLE, LINE, CONE, ARC)
# Stock offset at right shoulder, launcher yaw, lift and roll, torso yaw,
# inclination, pelvis YZX, gaze down, clavicle rise
REST = [0.008, 0.005, 0.087, 5, 6, -4, -21, 5, 0.823, -0.003, -0.004, 0, 1]
KEY = {
    IDLE: {
        0: REST,
        14: [0.007, 0.008, 0.087, 4, 7, -3, -22, 4, 0.826, -0.007, -0.009, -1, 2],
        33: [0.009, 0.002, 0.087, 6, 4, -5, -20, 6, 0.82, 0.002, 0.005, 1, 0],
        46: [0.008, 0.002, 0.087, 6, 4, -5, -20, 6, 0.82, 0.002, 0.005, 1, 0],
        59: REST,
    },
    LINE: {
        0: REST,
        6: [0.01, 0.006, 0.087, 3, 4, -2, -24, 8, 0.817, 0.006, 0.004, 0, 2],
        13: [0.009, 0.009, 0.086, 0, 1, 0, -26, 12, 0.809, 0.018, 0.016, 1, 4],
        16: [0.009, 0.009, 0.086, 0, 1, 0, -26, 12, 0.809, 0.019, 0.017, 1, 4],
        18.5: [0.007, 0.012, 0.079, -1, 9, 1, -28, 8, 0.802, 0.008, 0.003, -1, 6],
        21: [0.008, 0.013, 0.081, 0, 8, 1, -27, 8, 0.804, 0.006, -0.003, -1, 6],
        26: [0.01, 0.007, 0.088, 2, 2, -2, -23, 9, 0.814, 0.009, 0.003, 1, 2],
        33: REST,
    },
    CONE: {
        0: REST,
        6: [0.008, 0.006, 0.087, 8, 4, -6, -19, 7, 0.818, -0.005, 0.001, 1, 3],
        12: [0.009, 0.003, 0.087, 1, -2, -2, -22, 10, 0.804, 0.011, 0.009, 3, 4],
        16: [0.01, 0.004, 0.086, 0, -3, 0, -24, 14, 0.797, 0.020, 0.022, 4, 4],
        19.5: [0.008, 0.015, 0.080, 2, 16, 4, -29, 6, 0.789, 0.002, -0.006, -2, 9],
        23: [0.009, 0.016, 0.082, 4, 13, 4, -27, 6, 0.796, -0.002, -0.012, -2, 8],
        28: [0.009, 0.004, 0.088, 5, 3, -3, -22, 7, 0.817, 0.003, -0.004, 1, 2],
        33: REST,
    },
    ARC: {
        0: REST,
        6: [0.008, 0.004, 0.087, 5, 4, -4, -22, 9, 0.803, 0.003, 0.003, 1, 1],
        12: [0.012, -0.004, 0.09, 1, 18, -3, -25, 6, 0.792, 0.009, 0.012, -6, 4],
        16: [0.011, 0.001, 0.085, 0, 26, -1, -27, 5, 0.789, 0.008, 0.011, -10, 5],
        18: [0.011, 0.001, 0.085, 0, 26, -1, -27, 5, 0.789, 0.008, 0.011, -10, 5],
        21.75: [0.011, 0.002, 0.092, -2, 34, 3, -29, -1, 0.786, -0.01, -0.011, -12, 8],
        25: [0.012, 0.001, 0.089, 0, 29, 1, -28, 0, 0.793, -0.017, -0.013, -10, 7],
        30: [0.01, 0.001, 0.088, 2, 12, -3, -24, 3, 0.812, -0.009, -0.004, -4, 3],
        35: REST,
    },
}


def study(k):
    evidence = json.loads((BASE / "motion603/landmarks.json").read_bytes())
    game = evidence["catalog"][k]["game"]
    check(
        evidence["actor_sha256"] == MODEL
        and game["hand"] == "both"
        and game["category"] == ("stance" if k == IDLE else "ranged")
        and not game["root_motion"]
        and game["loop"] == (k == IDLE),
        "Category",
    )
    phase = {IDLE: "shoulder", LINE: "piercing", CONE: "spread", ARC: "lob"}
    check(
        any(
            p["phase"] == phase[k] and p["grade"] == "B" for p in evidence["events"][k]
        ),
        "Evidence",
    )
    check(
        game["events"]
        == (
            []
            if k == IDLE
            else [
                dict(
                    name="ev_spawn_fx",
                    frame=18 if k == ARC else 16,
                    time_ms=600 if k == ARC else 533,
                )
            ]
        ),
        "Events",
    )
    n = game["frames"]
    check(n == max(KEY[k]) + 1 == evidence["catalog"][k]["keys"], "Duration")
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


def arms(X, A, dimensions, core, anchor):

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
    base = T(X[:, :3] + A[-1])
    yaw, elevation, tilt = T(np.deg2rad(X[:, 3:6])).T
    strength = 1 - t.cos(t.linspace(0, 2 * np.pi, n, dtype=t.float64))
    maxdev = 0.55 + 0.45 * t.minimum(strength * 4, t.ones_like(strength))

    def calculate():
        z = t.cat([anchor[0], x[1:], anchor[0]], 0) if anchor else t.cat([x, x[:1]], 0)
        u = z * maxdev[:, None]
        M = mat(yaw, 1) @ mat(-elevation, 0) @ mat(tilt, 2)
        ctr = base - M @ T(prop.REF) + 0.022 * u[:, :3]
        loss = 10 * (z[:, :3] ** 2).sum() + 0.085 * (z[:, 6:] ** 2).sum()
        loss = (
            loss
            + 12 * (z.diff(dim=0) ** 2).sum()
            + 38 * (z.diff(n=2, dim=0) ** 2).sum()
        )
        result = {}
        for j, s in enumerate((1, -1)):
            local, palm = prop.palm(s)
            adj = mat(z[:, 6 + j] * 0.52, 1)

            H = M @ T(prop.tilt(s)) @ adj
            W = ctr + M @ T(prop.seat(s)) + H @ T(local)
            hand = H @ T(palm)
            shoulder = T(A[s])
            d = t.linalg.vector_norm(W - shoulder, dim=1, keepdim=True)
            a, b = dimensions[s]
            ax = unit(W - shoulder)
            length = t.clamp(d, min=0.145, max=a + b - 0.003)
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
                    E[:, 1] - shoulder[:, 1] + 0.112 - t.relu(W[:, 1] - 1.24) * 0.6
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
        if not anchor:
            anchor.append(x[:1].detach().clone())
        return (
            ctr.numpy(),
            M.numpy(),
            {s: tuple(v.numpy() for v in seq) for s, seq in sol.items()},
        )


def create(doc, arr, B, inv, parents, k, anchor):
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
        ankle = np.array([0.156 * s, B[foot][1, 3] + 0.0018, 0.064 * s])
        boot = eye @ rot("y", 17 * s - 5)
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


def solve(doc, arr):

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
    return {k: create(doc, arr, B, inv, parents, k, anchor) for k in CLIPS}


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
