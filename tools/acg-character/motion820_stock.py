"""Refit the eleven 819D two-handed stocks in the moving chest frame."""

import numpy as np
from scipy.spatial.transform import Rotation as R

from motion818_guards import (
    world,
    pose,
    geo,
    solve,
    mv,
    tr,
    ease,
    norm,
    mount,
    quat,
    swing,
    blend,
)


def refit(s, k):
    r = s.menu[k]
    plane, roll = -34, 159
    # The line cannon has a protruding receiver beside the support glove.
    turn = -101 if r["stem"] == "cannon_2h_line" else -113
    depth, raise_arm, reach = 0.298, 0.039, 0.024
    power, arc, sideways = 0.68, 0.035, -0.031
    # Keep the stock away from the face without driving the firing wrist
    # backward. Longer receivers need less yaw at the middle of the lift.
    yaw = {
        "cannon_2h_arc": 12,
        "ranged_line": 22,
        "marksman_2h_line": 22,
        "sniper_2h_line": 22,
    }.get(r["stem"], 17)
    # The shoulder launcher's forward grip has a different offset and the
    # larger tube needs an outward arc through the entire recovery.
    launcher = r["stem"] == "rocket_launcher_2h_line"
    if launcher:
        turn, roll, yaw, arc = -100, 166, 12, 0.100
    q = s.read(k)
    W = world(q, s.b)
    t = s.track(k)
    M, P = pose(t, W, "Right")
    mid, axis = geo(s, r, t, "Right", None)
    assert axis == 2
    C = W["UpperChest"][0] @ s.b["UpperChest"][:3, :3].T
    chest = 0.4 * W["Chest"][1] + 0.6 * W["Neck"][1]
    f = q["time"] * 30
    e = (s.clips[k].get("extras", {}).get("events30", []) or [len(f) // 8])[0]
    hold = r["mode"] == "guard"

    if hold:
        rise = np.clip(np.minimum(f, f[-1] - f) / 10, 0, 1)
        w = rise * rise * (3 - 2 * rise)
    else:
        w = ease(f, 0, e - 1) * (1 - ease(f, e + 5, f[-1]))
    shock = (ease(f, e, e + 2) - ease(f, e + 2, e + 8)) if not hold else f * 0
    # Elevate both clavicles to share the lift without changing bone lengths.
    for side in ("Right", "Left"):
        arm = W[side + "UpperArm"][1] - W[side + "Shoulder"][1]
        up = C @ np.array([0, raise_arm, reach])
        q[side + "Shoulder"] = quat(
            tr(W["UpperChest"][0])
            @ swing(arm, arm + w[:, None] * up)
            @ W[side + "Shoulder"][0]
        )
    V = world(q, s.b)
    aim = plane + (7 * shock if r["mode"] == "parry" else f * 0)
    goal = (
        C
        @ R.from_euler(
            "ZYZ", np.c_[aim, f * 0 + 90, f * 0 + roll], degrees=True
        ).as_matrix()
    )
    rot = blend(C @ (C[0].T @ M[0]), goal, w)
    pulse = 4 * w * (1 - w)
    rot = R.from_rotvec(C[:, :, 1] * np.radians(yaw * pulse)[:, None]).as_matrix() @ rot
    start = C[0].T @ (P[0] + M[0] @ mid - chest[0])
    center = (
        chest
        + (1 - w)[:, None] * (C @ start)
        + C[:, :, 2] * (w * (depth - 0.012 * shock) + arc * w * (1 - w) * 4)[:, None]
    )
    center += C[:, :, 0] * (pulse * sideways)[:, None]
    origin = center - rot @ mid
    hands = {}
    for side in ("Right", "Left"):
        H, h = W[side + "Hand"]
        B = M[0].T @ H[0]
        x = M[0].T @ (h[0] - P[0])
        if side == "Left":
            axis = B[:, 0]
            assert axis @ np.array([0, np.cos(0.2), np.sin(0.2)]) > 0.9999
            pivot = (
                R.from_euler("x", 0.2).apply([0.094, -0.0543, 0.072525])
                if launcher
                else np.array([0.074, -0.0598, 0.0549])
            )
            bend = R.from_rotvec(
                axis * np.radians(turn * w**power)[:, None]
            ).as_matrix()
            local = pivot + bend @ (x - pivot) + axis * (0.012 * w)[:, None]
            hands[side] = rot @ bend @ B, mv(rot, local)
        else:
            hands[side] = rot @ B, rot @ x
    for _ in range(12):
        for side, (_, x) in hands.items():
            d = origin + x - V[side + "UpperArm"][1]
            origin -= d * np.maximum(0, 1 - 0.367 / norm(d))[:, None]
    for side, (H, x) in hands.items():
        solve(q, V, s.b, side, origin + x, H, C, w, False, True)
    return (
        q,
        rot @ tr(M),
        origin - mv(rot @ tr(M), P),
        norm(origin + rot @ mid - center)[w > 0.9999].max() * 1000,
    )


def apply(s):
    for k, r in s.menu.items():
        if r.get("mode") not in ("guard", "block", "parry") or r["camera"] not in (
            609,
            619,
        ):
            continue
        q, A, v, err = refit(s, k)
        assert err < 0.01, (k, err)
        mount(s.track(k), A, v)
        s.put(k, q)
