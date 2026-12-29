"""631 scythe comparison design from projected silhouettes."""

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

OUT = BASE / "motion631/body"

REAP = prop.REAP
CLIPS = (REAP,)
EVENT = {REAP: 17}
# Scythe grip xyz, orientation, torso yaw/pitch, hips yzx, gaze and shoulders.
LOW = [-0.104, 1.085, 0.340, -34, -51, -4, -20, 11, 0.807, 0.002, -0.015, 5, 2]
KEY = {
    REAP: {
        0: LOW,
        4: [-0.129, 1.108, 0.322, -47, -54, -5, -27, 9, 0.816, -0.01, -0.023, 4, 4],
        9: [-0.19, 1.125, 0.301, -70, -70, -7, -40, 11, 0.803, -0.022, -0.035, 6, 6],
        12: [-0.168, 1.054, 0.326, -75, -88, -4, -36, 19, 0.776, -0.012, -0.033, 8, 4],
        14: [-0.118, 0.991, 0.379, -52, -101, -1, -22, 26, 0.757, 0.018, -0.018, 13, 2],
        17: [0.013, 0.968, 0.414, -16, -107, 1, 4, 25, 0.768, 0.018, 0.012, 14, 1],
        19: [0.087, 0.969, 0.391, 17, -105, 4, 21, 24, 0.766, 0.015, 0.034, 12, 0],
        22: [0.163, 1.002, 0.37, 50, -96, 3, 35, 22, 0.772, 0.003, 0.038, 10, 0],
        25: [0.129, 1.067, 0.353, 40, -78, 4, 26, 18, 0.792, -0.010, 0.026, 8, 2],
        29: [-0.026, 1.102, 0.367, -8, -49, -1, -7, 13, 0.804, -0.006, 0.003, 6, 3],
        33: LOW,
    }
}


def study(k):
    evidence = json.loads((BASE / "motion620/landmarks.json").read_bytes())
    game = evidence["catalog"][k]["game"]
    check(
        evidence["actor_sha256"] == MODEL
        and game["hand"] == "both"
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
    if k != REAP:
        raise ValueError(k)
    a = samples["inner"]
    b = samples["sweep"]
    check(
        a[111]["tool_end"]["xy"][1] > a[111]["pelvis"]["xy"][1]
        and b[126]["tool_end"]["xy"][0] < b[126]["grip_area"]["xy"][0]
        and b[138]["grip_area"]["xy"][0] > b[138]["tool_end"]["xy"][0],
        "Hook passage",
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


def arms(X, A, dimensions, core, arm_cost=None):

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
            6 * z[:, 3].square().sum()
            + 5 * z[:, 5].square().sum()
            + 6 * t.relu(-elevation - 1.2).clamp(max=0.4).dot(z[:, 4].square())
            + (z[:, :6] ** 2).sum()
            + 0.085 * (z[:, 6:] ** 2).sum()
        )
        loss = (
            loss
            + 24 * (z.diff(dim=0) ** 2).sum()
            + 180 * (z.diff(n=2, dim=0) ** 2).sum()
        )
        if hasattr(arm_cost, "edge"):
            loss = loss + arm_cost.edge(ctr, M)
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
                + (t.relu(0.177 - transverse) * 300).square().sum()
                + (t.relu(0.139 - s * E[:, 0]) * 42).square().sum()
            )
            for v in (hand, E * 9, bend):
                loss = (
                    loss
                    + 3.2 * v.diff(dim=0).square().sum()
                    + 22.4 * v.diff(n=2, dim=0).square().sum()
                )
            if arm_cost is not None:
                loss = loss + arm_cost(shoulder, E, W, hand, s)
            result[s] = (W, E, hand)
        return loss, ctr, M, result

    opt = t.optim.LBFGS(
        [x],
        max_iter=getattr(arm_cost, "iterations", 290),
        line_search_fn="strong_wolfe",
        tolerance_change=1e-6,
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


def create(doc, arr, B, inv, parents, k, arm_cost=None):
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
    o, M, sol = arms(
        X,
        A,
        dims,
        np.stack(
            [pos[u] for u in ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"]],
            axis=1,
        ),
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

    return {k: create(doc, arr, B, inv, parents, k, arm_cost) for k in CLIPS}


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
