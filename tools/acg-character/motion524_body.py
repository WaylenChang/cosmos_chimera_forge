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

from motion512_body import arms, rot, mv, tr, basis
from motion434_screen import skin_mesh

OUT = BASE / "motion524/body"
IDLE = "chr_wpn_spear_2h_idle"
DASH = "chr_atk_spear_2h_dash"
CLIPS = (DASH, IDLE)
TRAVEL = 0.820
# Grip centroid, yaw/pitch/side tilt/roll, torso turn and lean, hip Y/Z/X,
# gaze pitch and clavicle rise. The design space is local to extracted travel.
SET = [-0.104, 1.077, 0.231, 39, 72, 0, -3, -21, 5, 0.836, 0.0, 0.0, -1, 0]


def curve(n, rows):
    a = np.asarray(rows)
    return PchipInterpolator(a[:, 0], a[:, 1:])(np.arange(n))


def study(k):
    obs = json.loads((BASE / "motion503/landmarks.json").read_bytes())
    check(obs["actor_sha256"] == MODEL, "428 digest")
    game = obs["catalog"][k]["game"]
    n = game["frames"]
    phases = {
        p["phase"]: {
            r["frame"]: {a: b["xy"] for a, b in r["points"].items()}
            for r in p["observations"]
        }
        for p in obs["events"][k]
    }
    if k == IDLE:
        check(
            n == 60 and game["loop"] and not game["root_motion"] and not game["events"],
            "Stance contract",
        )
        wait = phases["wait"]
        check(
            len(wait) == 5
            and all(
                v["left_ankle"] == wait[80]["left_ankle"]
                and v["right_ankle"] == wait[80]["right_ankle"]
                and v["tool_end"][0] < v["butt"][0]
                and v["tool_end"][1] < v["butt"][1]
                for v in wait.values()
            ),
            "503 hold",
        )
        cycle = np.linspace(0, 2 * np.pi, n)
        lift = 0.5 - 0.5 * np.cos(cycle)
        sway = np.sin(cycle) * lift
        return (
            np.asarray(SET)
            + lift[:, None]
            * np.array(
                [
                    0.003,
                    0.011,
                    -0.005,
                    -1,
                    1.7,
                    0,
                    1.3,
                    1.0,
                    -1.3,
                    0.006,
                    0.0,
                    0.005,
                    0.7,
                    1.6,
                ]
            )
            + sway[:, None]
            * np.array(
                [
                    0.001,
                    0.002,
                    0.004,
                    -1.3,
                    -0.5,
                    0,
                    0.5,
                    1.8,
                    0.2,
                    0.0006,
                    0.003,
                    0.004,
                    -0.6,
                    0.5,
                ]
            )
        )
    check(
        k == DASH
        and n == 28
        and not game["loop"]
        and game["root_motion"]
        and [(v["name"], v["frame"]) for v in game["events"]] == [("ev_hit", 12)],
        "Rush contract",
    )
    rush, ground = phases["rush"], phases["ground"]
    check(
        rush[24]["tool_end"][0]
        < rush[24]["grip_area"][0]
        < rush[24]["pelvis"][0]
        < rush[24]["near_ankle"][0]
        and ground[21]["pelvis"][1] > ground[30]["pelvis"][1]
        and ground[35]["near_ankle"][0] < ground[35]["far_ankle"][0],
        "503 rush lead, load and step",
    )
    return curve(
        n,
        [
            [0, *SET],
            [
                3,
                -0.149,
                1.051,
                0.184,
                31,
                78,
                0,
                -1,
                -29,
                9,
                0.800,
                -0.027,
                -0.028,
                -2,
                -4,
            ],
            [
                5,
                -0.185,
                1.037,
                0.157,
                21,
                83,
                0,
                0,
                -36,
                13,
                0.767,
                -0.031,
                -0.046,
                -3,
                -6,
            ],
            [8, -0.175, 1.12, 0.248, 14, 83, 0, 0, -35, 18, 0.789, 0.0, -0.039, -2, 1],
            [10, -0.139, 1.177, 0.323, 10, 85, 0, 0, -28, 21, 0.830, 0.0, -0.009, 1, 2],
            [12, -0.122, 1.213, 0.372, 6, 86, 0, 0, -22, 21, 0.844, 0.0, 0.014, 3, 4],
            [14, -0.123, 1.194, 0.377, 6, 86, 0, 0, -21, 21, 0.811, 0.0, 0.033, 3, 4],
            [16, -0.138, 1.142, 0.339, 10, 85, 0, 1, -23, 19, 0.766, 0.0, 0.047, 3, 3],
            [
                19,
                -0.164,
                1.047,
                0.247,
                21,
                79,
                0,
                0,
                -30,
                13,
                0.755,
                0.008,
                0.044,
                1,
                -4,
            ],
            [
                23,
                -0.141,
                1.062,
                0.224,
                33,
                71,
                0,
                -2,
                -25,
                8,
                0.804,
                0.003,
                0.016,
                -1,
                -2,
            ],
            [27, *SET],
        ],
    )


def travel(k, n):
    if k == IDLE:
        return np.zeros(n)
    return curve(
        n,
        [
            [0, 0],
            [5, 0],
            [7, 0.061],
            [9, 0.200],
            [12, 0.423],
            [15, 0.635],
            [18, 0.756],
            [22, 0.811],
            [27, TRAVEL],
        ],
    )[:, 0]


def boot(doc, arr, B, k, side, s, n):
    # A rigid boot pivots around the foremost sole support during push-off.
    # Contact is imposed on the actual 428 sole, including its thickness.
    pitch = np.zeros(n)
    clearance = np.zeros(n)
    travel_z = np.zeros(n)
    if k == DASH:
        if s > 0:
            feet = curve(
                n,
                [
                    [0, 0, 0, 0],
                    [4, 0, 0, 0],
                    [6, 0.035, 0.035, 5],
                    [9, 0.237, 0.104, 11],
                    [11, 0.481, 0.135, 5],
                    [13, 0.703, 0.087, -4],
                    [15, TRAVEL, 0, 0],
                    [27, TRAVEL, 0, 0],
                ],
            )
        else:
            feet = curve(
                n,
                [
                    [0, 0, 0, 0],
                    [2, 0, 0, 0],
                    [5, 0, 0, 8],
                    [7, 0, 0, 17],
                    [9, 0, 0, 30],
                    [11, 0.038, 0.046, 38],
                    [13, 0.149, 0.065, 43],
                    [15, 0.298, 0.077, 45],
                    [18, 0.575, 0.068, 40],
                    [20, 0.733, 0.027, 30],
                    [22, TRAVEL, 0, 17],
                    [25, TRAVEL, 0, 4],
                    [27, TRAVEL, 0, 0],
                ],
            )
        travel_z, clearance, pitch = feet.T
    yaw = 9 if s == 1 else -22
    if s < 0 and k == DASH:
        yaw = curve(n, [[0, -22], [9, -22], [14, -6], [17, -7], [22, -22], [27, -22]])[
            :, 0
        ]
    RY = rot("y", yaw)
    R = rot("x", pitch)
    foot = B[side + "Foot"][:3, 3]
    x = skin_mesh(doc, arr)[1]
    sole = x[(x[:, 1] < 0.065) & (x[:, 0] * s > 0)] - foot
    h = -np.min((R @ sole.T)[:, 1], axis=1)
    pivot = sole[np.argmax(sole[:, 2])]
    step = np.zeros((n, 3))
    step[:, 2] = (pivot - R @ pivot)[:, 2]
    ankle = mv(RY, step) + np.stack(
        [np.full(n, s * 0.146), h + clearance, s * 0.105 + travel_z], 1
    )
    return ankle, RY @ R


def create(doc, arr, B, inv, parents, k):
    X = study(k)
    turn, lean, y, z, x, gaze, rise = X[:, 7:].T
    path = travel(k, len(X))
    z += path
    X[:, 2] += path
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
        ankle, Rfoot = boot(doc, arr, B, k, side, s, N)
        hip = loc(thigh)
        axis = unit(ankle - hip)
        d = norm(ankle - hip, axis=1)
        a, b = norm(off(shin)), norm(off(foot))
        check(d.max() < a + b, f"Foot reach {k} {side} {d.max()} at {d.argmax()}")
        axis_yaw = 16 * s - 4 + 0.16 * turn
        if s < 0 and k == DASH:
            axis_yaw += curve(
                N, [[0, 0], [5, 0], [10, 6], [14, 17], [17, 17], [22, 4], [27, 0]]
            )[:, 0]
        pole = rot("y", axis_yaw)[:, :, 2]
        bend = unit(pole - axis * (axis * pole).sum(1)[:, None])
        h = (d * d + a * a - b * b) / (2 * d)
        knee = hip + h[:, None] * axis + np.sqrt(a * a - h * h)[:, None] * bend
        ref = unit(off(foot) + off(shin))
        front = off(shin) - ref * (ref @ off(shin))
        put(thigh, basis(knee - hip, bend) @ basis(off(shin), front).T)
        put(shin, basis(ankle - knee, bend) @ basis(off(foot), front).T)
        for b in (foot, toe):
            put(b, Rfoot)
    for b, w in [("Spine", 0.31), ("Chest", 0.69), ("UpperChest", 1)]:
        put(
            b,
            rot("y", hipturn * (1 - w) + turn * w)
            @ rot("x", lean * w)
            @ rot("z", -x * 63 * w),
        )
    put("Neck", rot("y", turn * 0.56) @ rot("x", 0.45 * lean + 0.5 * gaze))
    focus = np.sin(np.linspace(0, np.pi, N)) ** 2
    sight = 3.0 if k == DASH else -2.5
    put(
        "Head",
        rot("y", turn * 0.14 * (1.0 - focus) + sight * focus)
        @ rot("x", gaze + (9 if k == DASH else 0) * focus),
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
    np.savez(
        OUT.parent / (k + "_root.npz"),
        time=np.arange(N) / 30,
        displacement=np.stack([path * 0, path * 0, path], 1),
    )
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
