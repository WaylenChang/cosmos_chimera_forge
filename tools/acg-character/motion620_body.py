"""Original 428 hook and tether design from projected silhouettes."""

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
import motion620_prop as prop

OUT = BASE / "motion620/body"

REAP, CHAIN = CLIPS = prop.CLIPS
EVENT = {REAP: 17, CHAIN: 16}
# Scythe grip xyz, orientation, torso yaw/pitch, hips yzx, gaze and shoulders.
# Chain rows instead use opposite shoulder to wrist yaw, elevation, reach and independent forearm clocking.
LOW = [-0.104, 1.085, 0.340, -34, -51, -4, -20, 11, 0.807, 0.002, -0.015, 5, 2]
OPEN = [46, -21, 0.269, -47, -33, 0.255, 3, 7, 0.821, -0.008, 0.002, 2, 1, 57, 49]
KEY = {
    REAP: {
        0: LOW,
        4: [-0.129, 1.108, 0.322, -47, -54, -5, -27, 9, 0.816, -0.01, -0.023, 4, 4],
        9: [-0.19, 1.125, 0.301, -70, -70, -7, -40, 11, 0.803, -0.022, -0.035, 6, 6],
        12: [-0.168, 1.054, 0.326, -75, -88, -4, -36, 19, 0.776, -0.012, -0.033, 8, 4],
        14: [-0.118, 0.991, 0.379, -52, -101, -1, -22, 26, 0.757, 0.018, -0.018, 13, 2],
        17: [0.013, 0.968, 0.414, -10, -107, 1, 4, 25, 0.768, 0.018, 0.012, 14, 1],
        19: [0.087, 0.969, 0.391, 14, -105, 4, 17, 24, 0.766, 0.015, 0.034, 12, 0],
        22: [0.139, 0.974, 0.323, 44, -98, 3, 28, 22, 0.772, 0.003, 0.038, 10, 0],
        25: [0.103, 1.053, 0.324, 38, -76, 4, 20, 18, 0.792, -0.010, 0.026, 8, 2],
        29: [-0.026, 1.102, 0.367, -8, -49, -1, -7, 13, 0.804, -0.006, 0.003, 6, 3],
        33: LOW,
    },
    CHAIN: {
        0: OPEN,
        4: [54, 3, 0.306, -32, -23, 0.234, 13, 6, 0.809, -0.017, -0.012, 2, 6, 56, 48],
        8: [62, 13, 0.280, -19, -24, 0.269, 28, 5, 0.795, -0.022, -0.025, 3, 9, 61, 52],
        10: [
            61,
            23,
            0.264,
            -17,
            -18,
            0.272,
            23,
            8,
            0.791,
            -0.010,
            -0.016,
            3,
            12,
            63,
            53,
        ],
        12: [40, 26, 0.290, -25, -16, 0.267, 6, 13, 0.786, 0.008, 0.003, 4, 14, 63, 54],
        14: [
            14,
            12,
            0.331,
            -42,
            -24,
            0.255,
            -16,
            17,
            0.773,
            0.016,
            0.016,
            7,
            8,
            62,
            56,
        ],
        16: [1, -3, 0.349, -61, -30, 0.248, -28, 20, 0.768, 0.020, 0.024, 8, 4, 62, 54],
        18: [
            -1,
            -7,
            0.331,
            -64,
            -32,
            0.245,
            -30,
            18,
            0.766,
            0.013,
            0.025,
            9,
            1,
            57,
            50,
        ],
        21: [
            8,
            -15,
            0.285,
            -53,
            -30,
            0.223,
            -21,
            16,
            0.778,
            0.006,
            0.021,
            6,
            0,
            52,
            47,
        ],
        24: [
            30,
            -20,
            0.228,
            -32,
            -20,
            0.251,
            -3,
            10,
            0.796,
            -0.007,
            0.010,
            4,
            1,
            49,
            47,
        ],
        27: [44, -17, 0.261, -40, -24, 0.27, 6, 7, 0.813, -0.013, 0.005, 3, 2, 54, 49],
        31: OPEN,
    },
}


def study(k):
    evidence = json.loads((BASE / "motion620/landmarks.json").read_bytes())
    game = evidence["catalog"][k]["game"]
    check(
        evidence["actor_sha256"] == MODEL
        and game["hand"] == ("both" if k == REAP else "right")
        and not game["root_motion"]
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
    samples = {
        p["phase"]: {r["frame"]: r["points"] for r in p["observations"]}
        for p in evidence["events"][k]
    }
    if k == REAP:
        a = samples["inner"]
        b = samples["sweep"]
        check(
            a[111]["tool_end"]["xy"][1] > a[111]["pelvis"]["xy"][1]
            and b[126]["tool_end"]["xy"][0] < b[126]["grip_area"]["xy"][0]
            and b[138]["grip_area"]["xy"][0] > b[138]["tool_end"]["xy"][0],
            "Hook passage",
        )
    else:
        a = samples["chain"]
        check(
            a[12]["projectile"]["xy"][1]
            > a[28]["projectile"]["xy"][1]
            < a[36]["projectile"]["xy"][1]
            and a[124]["right_wrist"]["xy"][0] > a[124]["left_wrist"]["xy"][0],
            "Orbit",
        )
    n = game["frames"]
    check(n == max(KEY[k]) + 1 == evidence["catalog"][k]["keys"], "Duration")
    return CubicSpline(list(KEY[k]), list(KEY[k].values()), bc_type="clamped")(
        np.arange(4 * (n - 1) + 1) / 4
    )


def ramp(f, a, b):
    x = np.clip((f - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def stride(k, f, s):
    return f * 0, f * 0


def support(k, f, s, B, x, side):
    advance, lift = stride(k, f, s)
    sole = x[(x[:, 1] < 0.06) & (s * x[:, 0] > 0)] - B[side + "Foot"][:3, 3]
    toe = sole[sole[:, 2].argmax()]
    pitch = 0 * f
    if s < 0:
        pitch = 8 * (ramp(f, 4, EVENT[k] - 2) - ramp(f, EVENT[k] + 3, max(KEY[k]) - 3))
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


def arms(X, A, dimensions, core):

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
        z = t.cat([x, x[:1]], 0)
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
            + 24 * (z.diff(dim=0) ** 2).sum()
            + 180 * (z.diff(n=2, dim=0) ** 2).sum()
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
            loss = (
                loss
                + (t.relu(fore[:, 2].abs() - 0.29) * 94).square().sum()
                + 70 * bend.diff(n=2, dim=0).square().sum()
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
                    - t.clamp((rel * M[:, None, :, 1]).sum(2), -0.205, 1.09)[:, :, None]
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
                    + 3.2 * v.diff(dim=0).square().sum()
                    + 22.4 * v.diff(n=2, dim=0).square().sum()
                )
            result[s] = (W, E, hand)
        return loss, ctr, M, result

    opt = t.optim.LBFGS(
        [x], max_iter=290, line_search_fn="strong_wolfe", tolerance_change=1e-6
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


def caster(X, A, dims, f):
    both = {}
    held = {}
    for s, i, j in [(1, 0, 13), (-1, 3, 14)]:
        yaw, lift, d = X[:, i : i + 3].T
        aim = (rot("y", yaw) @ rot("x", -lift))[:, :, 2]
        a, b = dims[s]
        d = d[:, None]
        check(d.max() < a + b - 0.005, "Extension")
        W = A[s] + d * aim
        pole = np.array([0.78 * s, -1.0, -0.18])
        pole = unit(pole - aim * (aim @ pole)[:, None])
        r = (a * a - b * b + d * d) / (2 * d)
        E = A[s] + aim * r + pole * np.sqrt(a * a - r * r)
        L = unit(W - E)
        hinge = unit(np.cross(L, s * (E - A[s])))
        twist = np.radians(X[:, j : j + 1])
        x = L * s
        z = np.sin(twist) * hinge + np.cos(twist) * np.cross(x, hinge)
        palm = np.stack([x, np.cross(z, x), z], 2)
        both[s] = W, E, palm
        offset, Q = prop.palm(s, CHAIN)
        M = palm @ Q.T
        held[s] = W - M @ offset, M
    a, M = held[1]
    eye = a + prop.EYE * M[:, :, 1]
    # Retractable fantasy cord. Phase and payout are original 428 design.
    from scipy.interpolate import PchipInterpolator

    phase = np.radians(
        PchipInterpolator(
            [0, 2, 6, 10, 12, 14, 16, 18, 21, 24, 28, 31],
            [-162, -140, 30, 269, 360, 430, 456, 461, 471, 505, 551, 558],
        )(f)
    )
    reach = PchipInterpolator(
        [0, 2, 6, 10, 12, 14, 16, 18, 21, 24, 27, 31],
        [
            0.17,
            0.195,
            0.289,
            0.293,
            0.366,
            0.853,
            1.207,
            1.130,
            0.782,
            0.377,
            0.221,
            0.17,
        ],
    )(f)
    u = np.linspace(0, 1, 25)
    gate = ramp(f, 12, 16) - ramp(f, 20, 26)
    t = phase[:, None] - (1 - u) * (0.39 - 0.36 * gate[:, None])
    side = (0.45 - 0.565 * gate)[:, None]
    vector = unit(np.stack([side + 0 * t, np.cos(t), np.sin(t)], 2))
    links = eye[:, None] + vector * (u[None, :, None] * reach[:, None, None])
    links[:, :, 1] -= np.outer(
        0.027 + 0.065 * ramp(f, 18, 21) * (1 - ramp(f, 21, 28)) - 0.023 * gate,
        4 * u * (1 - u),
    )
    # Feed outward past the left knuckles during orbit and gathering.
    links[:, :, 0] += 0.10 * np.sin(u * np.pi * 0.72)[None, :] * (1 - gate)[:, None]
    return (*held[-1], both), dict(origin=a, rotation=M, nodes=links)


def create(doc, arr, B, inv, parents, k):
    X = study(k)
    turn, lean, y, z, x, gaze, rise = X[:, 6:13].T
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
    if k == CHAIN:
        (o, M, sol), cord = caster(X, A, dims, f)
    else:
        o, M, sol = arms(
            X,
            A,
            dims,
            np.stack(
                [
                    pos[u]
                    for u in ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"]
                ],
                axis=1,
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
    time = (np.arange(N) / 120).astype("<f4")
    if k == REAP:
        M = M @ rot("y", 90)
    else:
        for name, p in cord.items():
            check(np.allclose(p[0], p[-1], atol=1e-5), "Cord reset " + name)
        np.savez(OUT / (k + "_chain.npz"), time=time, **cord)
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

    return {k: create(doc, arr, B, inv, parents, k) for k in CLIPS}


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
