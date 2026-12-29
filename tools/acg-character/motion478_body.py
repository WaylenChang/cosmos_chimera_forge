"""Independent 428 bind-space design for the B2 fantasy bowgun posture."""

import json
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion429_hands import BASE, SRC, MODEL, rig
from motion431_legs import profile, check
from human_deformation import read, unit
from motion443_body import continuous
import motion478_prop as prop

CLIP = "chr_reload_2h"
OUT = BASE / "motion478/body"
F = np.arange(82)


def rot(axis, a):
    return R.from_euler(
        axis, np.broadcast_to(a, F.shape)[:, None], degrees=True
    ).as_matrix()


def mv(a, p):
    return (a @ np.asarray(p)[..., None])[..., 0]


def tr(a):
    return np.swapaxes(a, -1, -2)


def ramp(a, b):
    u = np.clip((F - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def basis(x, y):
    u = unit(x)
    w = unit(np.cross(u, y))
    return (
        np.stack([u, np.cross(w, u), w], 2)
        if x.ndim == 2
        else np.stack([u, np.cross(w, u), w], 1)
    )


def study():
    src = BASE / "motion473"
    obs = json.loads((src / "landmarks.json").read_bytes())
    check(obs["actor_sha256"] == MODEL, "Actor mismatch")
    t = obs["catalog"][CLIP]["trial"]
    check(
        t["keys"] == len(F) and abs(t["seconds"] - F[-1] / 30) < 1e-6,
        "Duration changed",
    )
    a, b = obs["events"][CLIP]

    def flares(p):
        return {
            i["frame"]: i["segments"]["right_shoulder to right_elbow"]["delta_px"][0]
            for i in p["observations"]
            if "right_shoulder to right_elbow" in i["segments"]
        }

    x, y = flares(a), flares(b)
    check(
        x[355] > 0 > x[359] and x[382] > 0 and y[97] > 0 > y[110] and y[129] > 0,
        "Near elbow reversal",
    )
    # Establish broadside, dip and recovery envelopes, not source pose timing.
    sweep = ramp(7, 29) * (1 - ramp(49, 76))
    load = ramp(3, 27) * (1 - ramp(42, 80))
    arc = ramp(13, 31) * (1 - ramp(40, 60))
    return sweep, load, arc


def solve(doc, arr):
    B = profile(doc, arr)
    parents = {
        k: v["parent"]
        for k, v in json.loads((BASE / "motion429/rig.json").read_bytes())[
            "bones"
        ].items()
    }
    _, inv, _ = rig(doc, arr)
    sweep, load, arc = study()
    G = {"Root": np.tile(np.eye(3), (len(F), 1, 1)), "Hips": rot("y", -8 + 10 * sweep)}
    pos = {
        "Hips": np.column_stack(
            [-0.002 - 0.019 * load, 0.837 - 0.034 * load, -0.001 - 0.018 * load]
        )
    }

    def offset(k):
        return B[k][:3, 3] - B[parents[k]][:3, 3]

    def loc(k):
        return pos[parents[k]] + mv(G[parents[k]], offset(k))

    def put(k, r):
        pos[k] = loc(k)
        G[k] = r

    norm = np.linalg.norm
    for side, s in [("Left", 1), ("Right", -1)]:
        thigh, shin, foot, toe = [
            side + k for k in ("UpperLeg", "LowerLeg", "Foot", "Toes")
        ]
        ankle = np.array([0.137 * s, B[foot][1, 3] + 0.0018, -0.098 * s])
        hip = loc(thigh)
        d = norm(ankle - hip, axis=1)
        a, b = norm(offset(shin)), norm(offset(foot))
        check(d.max() < a + b, "Unreachable foot")
        axis = unit(ankle - hip)
        pole = rot("y", 18 * s - 8 + 3 * load)[:, :, 2]
        bend = unit(pole - axis * (pole * axis).sum(1)[:, None])
        h = (d * d + a * a - b * b) / (2 * d)
        knee = hip + axis * h[:, None] + bend * np.sqrt(a * a - h * h)[:, None]
        bone = unit(offset(foot) + offset(shin))
        front = offset(shin) - bone * (bone @ offset(shin))
        put(thigh, basis(knee - hip, bend) @ basis(offset(shin), front).T)
        put(shin, basis(ankle - knee, bend) @ basis(offset(foot), front).T)
        for k in (foot, toe):
            put(k, rot("y", 17 * s - 8))
    lean = 4 + 9 * load
    turn = -5 + 12 * sweep
    for k, w in [("Spine", 0.30), ("Chest", 0.68), ("UpperChest", 1.0)]:
        put(
            k,
            rot("y", -8 * (1 - w) + w * turn)
            @ rot("x", lean * w)
            @ rot("z", (1 + 3 * load) * w),
        )
    put("Neck", rot("y", turn * 0.46) @ rot("x", 0.55 * lean + 3 * arc))
    put("Head", rot("y", -3 + 6 * sweep) @ rot("x", 2 + 10 * load + 3 * arc))
    origin = np.column_stack(
        [
            -0.045 - 0.050 * sweep,
            1.230 - 0.100 * load - 0.014 * arc,
            0.249 + 0.007 * sweep,
        ]
    )
    rotation = rot("y", 4 + 28 * sweep) @ rot("x", -11 + 19 * load) @ rot("z", -9 * arc)
    q = {}
    palms = prop.palms()
    for side, s in [("Left", 1), ("Right", -1)]:
        clav, upper, lower, hand = [
            side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
        ]
        put(
            clav,
            G["UpperChest"]
            @ rot("y", -s * (18 - 3 * load))
            @ rot("z", s * (-5 + 3 * arc)),
        )
        A = loc(upper)
        rw, palm = palms[side]
        release = ramp(22, 33) * (1 - ramp(40, 52))
        if s < 0:
            rw = rw - release[:, None] * [0.018, 0.0, 0.002]
        wrist = origin + mv(rotation, rw)
        orient = rotation @ palm
        d = norm(wrist - A, axis=1)
        a, b = norm(offset(lower)), norm(offset(hand))
        check(d.max() < a + b, f"{side} out of reach {d.max()} at {d.argmax()}")
        axis = unit(wrist - A)
        h = (d * d + a * a - b * b) / (2 * d)
        aim = mv(orient, unit(offset(hand)))
        lateral = np.column_stack(
            [
                s * (0.48 + 0.35 * arc + (0.57 * (1 - sweep) if s < 0 else 0)),
                -0.52 + 0.19 * arc,
                -0.48 - 0.2 * sweep,
            ]
        )
        pole = -aim + 0.45 * lateral
        bend = unit(pole - axis * (pole * axis).sum(1)[:, None])
        elbow = A + h[:, None] * axis + np.sqrt(a * a - h * h)[:, None] * bend
        L = unit(wrist - elbow)
        X = s * unit(elbow - A)
        Y = unit(np.cross(L, X))
        put(upper, np.stack([X, Y, np.cross(X, Y)], 2))
        swivel = unit(np.cross(aim, L))
        angle = np.arccos((aim * L).sum(1).clip(-1, 1))
        put(lower, R.from_rotvec(swivel * angle[:, None]).as_matrix() @ orient)
        put(hand, orient)
        check(np.max(norm(wrist - pos[hand], axis=1)) < 1e-6, "Unresolved wrist")
        print(
            side,
            "reach",
            d.min(),
            d.max(),
            "bend",
            np.rad2deg(angle.max()),
            angle.argmax(),
            "sideways",
            np.rad2deg(np.arcsin(np.abs((L * orient[:, :, 2]).sum(1)).max())),
        )
        q.update(prop.shape(inv, side, release * 0.55 if s < 0 else 0.18 * arc))
    for k in G:
        world = G[k] @ B[k][:3, :3]
        p = parents[k]
        if p:
            world = tr(G[p] @ B[p][:3, :3]) @ world
        q[k] = continuous(R.from_matrix(world).as_quat())
    check(len(q) == 53, "Expected 53 core channels")
    for k, v in q.items():
        check(abs(abs(v[0] @ v[-1]) - 1) < 1e-6, "Reset " + k)
    OUT.mkdir(parents=True, exist_ok=True)
    curves = {k: v.astype("<f4") for k, v in q.items()}
    np.savez(
        OUT / (CLIP + ".npz"),
        time=F / 30,
        hip=pos["Hips"],
        origin=origin,
        rotation=rotation,
        **curves,
    )
    np.savez(OUT / "targets.npz", **pos)
    return {CLIP: ((F / 30).astype("<f4"), pos["Hips"].astype("<f4"), curves)}


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
