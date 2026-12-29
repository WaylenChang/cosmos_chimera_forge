"""Bind-only standing exchange, in metres. Positive Z faces the other player."""

import json
import hashlib
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator as P
from human_deformation import read, unit
from motion429_hands import BASE, SRC, MODEL, rig
from motion430_fist import hand_pose
from motion431_legs import profile, check
from motion443_body import continuous

OUT = BASE / "motion467/body"
CLIPS = tuple("chr_coop_pass_drink_" + s for s in "ab")
F = np.arange(230)
GAP = 0.79
T = np.array([0.0, 0.0, GAP])
TURN = np.diag([-1.0, 1.0, -1.0])
UNDER = np.array([[0.0, 0.0, -1.0], [0.0, -1.0, 0.0], [-1.0, 0.0, 0.0]])
VERT = np.array([[0.0, -1.0, 0.0], [0.0, 0.0, 1.0], [-1.0, 0.0, 0.0]])


def rot(axis, v):
    return R.from_euler(
        axis, np.asarray(v)[..., None] if np.ndim(v) else v, degrees=True
    ).as_matrix()


def mv(a, b):
    return (a @ np.asarray(b)[..., None])[..., 0]


def tr(x):
    return np.swapaxes(x, -1, -2)


def ramp(a, b):
    u = np.clip((F - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def blend(x, y, t):
    u = R.from_matrix(x)
    delta = (u.inv() * R.from_matrix(y)).as_rotvec()
    return (u * R.from_rotvec(t[:, None] * delta)).as_matrix()


def plan():
    d = json.loads((BASE / "motion456/landmarks.json").read_bytes())
    check(d["actor_sha256"] == MODEL, "Wrong actor")
    for clip in CLIPS:
        check(d["catalog"][clip]["keys"] == len(F), "Clip mismatch")
    side = d["paired_container"]["side"]

    def xy(i):
        return np.array(side[str(i)])

    for k in CLIPS:
        for j, view in enumerate(["side", "upper_right_rgb"]):
            check(
                all(
                    d["paired_container"][view][str(o["frame"])]
                    == o["points"]["object_center"]["xy"]
                    for o in d["events"][k][j]["observations"]
                ),
                "Shared cup",
            )
    check(
        xy(8)[1] > xy(76)[1] and xy(143)[0] > xy(128)[0], "Lift and transfer direction"
    )
    # Only the rise envelope uses side observations. The edited hold supplies no duration.
    y = np.array([xy(i)[1] for i in [8, 52, 76]])
    rise = P([0, 20, 40, 75, 229], [0, 0, (y[0] - y[1]) / (y[0] - y[2]), 1, 1])(F)
    forward = ramp(25, 82)
    take = ramp(143, 201)
    origin = np.column_stack(
        [
            -0.095 * (1 - forward) + 0.018 * take,
            1.046 + 0.057 * rise - 0.038 * take,
            0.300 + 0.092 * forward + 0.115 * take,
        ]
    )
    return origin


def fingers(inv, side, role):
    rest = hand_pose(
        side,
        inv,
        dict(
            Index=(10, 19, 8),
            Middle=(15, 21, 11),
            Ring=(17, 25, 13),
            Little=(20, 29, 14),
        ),
        ((22, 8, 10), (17, 6, 1), (13, 1, -2)),
    )
    if side == "Left":
        target = hand_pose(
            side,
            inv,
            dict(
                Index=(14, 22, 10),
                Middle=(18, 26, 13),
                Ring=(19, 28, 14),
                Little=(24, 33, 17),
            ),
            ((19, 12, 12), (18, 6, 1), (12, 0, -1)),
        )
    elif role == 0:
        target = hand_pose(
            side,
            inv,
            dict(
                Index=(3, 9, 10),
                Middle=(2, 8, 10),
                Ring=(3, 10, 11),
                Little=(7, 13, 12),
            ),
            ((17, 14, 15), (16, 15, 4), (14, 6, -2)),
        )
    else:
        target = hand_pose(
            side,
            inv,
            dict(
                Index=(36, 52, 48),
                Middle=(39, 56, 54),
                Ring=(37, 52, 49),
                Little=(28, 49, 47),
            ),
            ((-6, 25, 8), (17, 21, -10), (14, 2, -7)),
        )
    out = {}
    for k, v in rest.items():
        if side == "Left":
            p = ramp(30 + role * 25, 85 + role * 20) * (1 - ramp(141, 202))
        elif not role:
            p = 1 - ramp(121, 140)
        elif "Thumb" in k:
            p = ramp(56, 77)
        else:
            p = ramp(97, 111)
        out[k] = continuous(
            R.from_matrix(
                blend(R.from_quat(v).as_matrix(), R.from_quat(target[k]).as_matrix(), p)
            ).as_quat()
        )
    return out


def frame(x, y):
    a = unit(x)
    c = unit(np.cross(a, y))
    return np.stack([a, np.cross(c, a), c], -1)


def solve_actor(B, parents, inv, C, role):
    active = (
        ramp(42, 101) * (1 - ramp(148, 212))
        if role
        else ramp(20, 81) * (1 - ramp(123, 183))
    )
    offer = 1 - ramp(132, 188) if not role else ramp(51, 91)
    poses = {}
    G = {"Root": np.tile(np.eye(3), (len(F), 1, 1))}
    height = 0.844 - 0.012 * active + 0.0015 * np.sin(F * 0.062)
    poses["Hips"] = np.stack([-0.015 * active, height, 0.008 + 0.015 * active], 1)
    G["Hips"] = rot("y", (1 + role) + 3 * active)

    def offset(k):
        return B[k][:3, 3] - B[parents[k]][:3, 3]

    def loc(k):
        return poses[parents[k]] + mv(G[parents[k]], offset(k))

    def put(k, r):
        poses[k] = loc(k)
        G[k] = r

    for s, sign in [("Right", -1), ("Left", 1)]:
        a, b, c, d = [s + v for v in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        hip = loc(a)
        ankle = np.array(
            [
                sign * (0.108 + 0.009 * role),
                B[c][1, 3] + 0.0018,
                -sign * (0.054 + 0.007 * role),
            ]
        )
        axis = unit(ankle - hip)
        norm = np.linalg.norm
        dist = norm(ankle - hip, axis=1)
        la, lb = norm(offset(b)), norm(offset(c))
        check(dist.max() < la + lb, "Foot reach")
        pole = rot("y", sign * 16)[:, 2]
        p = (la * la - lb * lb + dist**2) / (2 * dist)
        bend = unit(pole - axis * (axis @ pole)[:, None])
        knee = hip + p[:, None] * axis + np.sqrt(la * la - p**2)[:, None] * bend
        rest = offset(b)
        direction = unit(offset(b) + offset(c))
        ref = rest - direction * (direction @ rest)
        for k, length, u in [(a, knee - hip, offset(b)), (b, ankle - knee, offset(c))]:
            put(k, frame(length, bend) @ frame(u, ref).T)
        for k in [c, d]:
            put(k, rot("y", sign * 14 + F * 0))
    lean = 2.4 + 5 * active
    yaw = (2.5 + 7 * active) * offer
    for k, w in [("Spine", 0.31), ("Chest", 0.73), ("UpperChest", 1.0)]:
        put(k, rot("y", yaw * w) @ rot("x", lean * w) @ rot("z", 1.8 * active * w))
    look = (
        ramp(0, 39) * (1 - ramp(131, 179))
        if not role
        else ramp(13, 54) * (1 - ramp(177, 227))
    )
    put("Neck", rot("y", yaw * 0.47) @ rot("x", lean * 0.6 + 8 * look))
    put(
        "Head",
        rot("y", (-7 + 6 * active) * look)
        @ rot("x", 2 + 19 * look + 3 * ramp(139, 157) * (1 - ramp(157, 183))),
    )
    origin = (C - T) @ TURN if role else C.copy()
    rotation = np.tile(np.eye(3) if role else TURN, (len(F), 1, 1))
    for s, sign in [("Right", -1), ("Left", 1)]:
        clav, a, b, c = [s + v for v in ("Shoulder", "UpperArm", "LowerArm", "Hand")]
        put(
            clav,
            G["UpperChest"]
            @ rot("y", -sign * (6 + (9 * active if sign < 0 else -2 * active)))
            @ rot("z", -sign * 4 + F * 0),
        )
        if sign < 0:
            if role:
                bridge = origin + np.array([-0.1376, 0.076, -0.066])
                goal = bridge - (1 - ramp(79, 97))[:, None] * np.array(
                    [0.058, 0.0, 0.006]
                )
                palm = VERT
            else:
                palm = rot("y", 24) @ UNDER
                guide = np.array([0.0046, -0.01859, 0.0341]) + palm @ np.array(
                    [0.067, 0, 0]
                )
                # Withdraw from the base before drawing the wrist back.
                goal = (
                    origin
                    + guide
                    - ramp(123, 136)[:, None] * np.array([0.002, 0.034, 0.010])
                )
                goal -= ramp(134, 201)[:, None] * np.array([0.0, 0.0, 0.115])
                goal[:, 1] += 0.038 * ramp(143, 201)
            rest = poses["Hips"] + np.array([-0.229, 0.144, 0.142])
            wrist = rest + (goal - rest) * offer[:, None]
            orient = blend(rot("x", 48) @ VERT, palm, offer)
        else:
            wrist = poses["Hips"] + np.column_stack(
                [0.21 + 0.014 * active, 0.125 + 0.025 * active, 0.084 - 0.018 * active]
            )
            orient = (
                rot("x", 63 + active * 8)
                @ np.diag([-1.0, 1.0, 1.0])
                @ VERT
                @ np.diag([-1.0, 1.0, 1.0])
            )
        A = loc(a)
        axis = unit(wrist - A)
        d = norm(wrist - A, axis=1)
        length, r = norm(offset(b)), norm(offset(c))
        print(role, s, "reach", d.max(), d.argmax(), length + r)
        check(d.max() < length + r, "Arm reach")
        h = (length * length - r * r + d**2) / (2 * d)
        target = mv(orient, unit(offset(c)))
        pole = np.array([sign * 0.62, -0.52, -0.73])
        perp = unit(
            -target
            + axis * (axis * target).sum(1)[:, None]
            + 0.25 * (pole - axis * (axis @ pole)[:, None])
        )
        E = A + axis * h[:, None] + perp * np.sqrt(length * length - h * h)[:, None]
        U = unit(E - A)
        L = unit(wrist - E)
        X = sign * U
        Y = unit(np.cross(L, X))
        put(a, np.stack([X, Y, np.cross(X, Y)], 2))
        cross = np.cross(target, L)
        angle = np.arccos(np.clip((target * L).sum(1), -1, 1))
        adjust = R.from_rotvec(unit(cross) * angle[:, None]).as_matrix()
        put(b, adjust @ orient)
        put(c, orient)
        print(
            "bend",
            np.degrees(angle.max()),
            angle.argmax(),
            "dist",
            norm(poses[c] - wrist, axis=1).max(),
        )
    q = {}
    for k in G:
        W = G[k] @ B[k][:3, :3]
        p = parents[k]
        if p:
            W = tr(G[p] @ B[p][:3, :3]) @ W
        q[k] = continuous(R.from_matrix(W).as_quat())
    for s in ("Left", "Right"):
        q.update(fingers(inv, s, role))
    check(len(q) == 53, "Joint count")
    return poses, q, origin, rotation


def solve(doc, arr):
    B = profile(doc, arr)
    _, inv, _ = rig(doc, arr)
    parents = {
        k: v["parent"]
        for k, v in json.loads((BASE / "motion429/rig.json").read_bytes())[
            "bones"
        ].items()
    }
    OUT.mkdir(parents=True, exist_ok=True)
    C = plan()
    out = {}
    for role, name in enumerate(CLIPS):
        pos, q, origin, rotation = solve_actor(B, parents, inv, C, role)
        t = F / 30
        q = {k: v.astype("<f4") for k, v in q.items()}
        out[name] = (t.astype("<f4"), pos["Hips"].astype("<f4"), q)
        np.savez(
            OUT / (name + ".npz"),
            time=t,
            hip=pos["Hips"],
            origin=origin,
            rotation=rotation,
            **q,
        )
        np.savez(OUT / ("world_" + name[-1] + ".npz"), **pos)
    return out


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(hashlib.sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
