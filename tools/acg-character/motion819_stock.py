"""Slide and turn the support hand on the actual angled foregrip of 818C."""

import numpy as np
from scipy.spatial.transform import Rotation as R
from motion818_guards import world, pose, geo, solve, mv, tr, ease, norm, mount


def refit(s, k, degrees, roll, plane, depth, slide=0.012):
    r = s.menu[k]
    q = s.read(k)
    W = world(q, s.b)
    table = s.track(k)
    M, P = pose(table, W, "Right")
    mid, axis = geo(s, r, table, "Right", None)
    assert axis == 2
    C = W["UpperChest"][0] @ s.b["UpperChest"][:3, :3].T
    f = q["time"] * 30
    e = (s.clips[k].get("extras", {}).get("events30", []) or [len(f) // 8])[0]
    hold = r["mode"] == "guard"
    w = ease(f, 0, 10 if hold else e - 1) * (
        1 - ease(f, f[-1] - 10 if hold else e + 5, f[-1])
    )
    turn = R.from_rotvec(C[:, :, 2] * np.radians(plane * w)[:, None]).as_matrix()
    rot = turn @ M @ R.from_euler("z", np.radians(roll * w[:, None])).as_matrix()
    # Use extra depth only while catching the stock and releasing it.
    # The mortar butt needs a longer outward arc past the head during recovery.
    broad, late = (0.100, 0.24) if r["stem"] == "cannon_2h_arc" else (0.038, 0.65)
    clearance = (broad * 4 * w + late * w**6) * (1 - w)
    center = P + M @ mid + C[:, :, 2] * (depth * w + clearance)[:, None]
    origin = center - rot @ mid
    hands = {}
    for side in ("Right", "Left"):
        H, h = W[side + "Hand"]
        B = M[0].T @ H[0]
        x = M[0].T @ (h[0] - P[0])
        if side == "Left":
            # The reference cylinder runs from (.074,-.0598,.0549) to
            # (.074,.0627,.0797). Slide 12 mm within the handle and
            # roll the palm around it, never through the receiver.
            axis = B[:, 0]
            pivot = np.array([0.074, -0.0598, 0.0549])
            assert abs(axis @ np.array([0, 0.98006658, 0.19866933]) - 1) < 0.0001
            bend = R.from_rotvec(axis * np.radians(degrees * w)[:, None]).as_matrix()
            local = pivot + bend @ (x - pivot) + axis * (slide * w)[:, None]
            hands[side] = rot @ bend @ B, mv(rot, local)
        else:
            hands[side] = rot @ B, rot @ x
    for _ in range(12):
        for side, (_, x) in hands.items():
            d = origin + x - W[side + "UpperArm"][1]
            origin -= d * np.maximum(0, 1 - 0.370 / norm(d))[:, None]
    for side, (H, x) in hands.items():
        solve(q, W, s.b, side, origin + x, H, C, w, False, True)
    return (
        q,
        rot @ tr(M),
        origin - mv(rot @ tr(M), P),
        norm(origin + rot @ mid - center)[w > 0.9999].max() * 1000,
    )


def apply(s):
    for k, r in s.menu.items():
        if (
            r.get("mode") not in ("guard", "block", "parry")
            or r["camera"] not in (609, 619)
            or r["stem"] in ("smg_2h_line", "rocket_launcher_2h_line")
        ):
            continue
        roll = {
            "cannon_2h_arc": 14,
            "cannon_2h_cone": 9,
            "cannon_2h_line": 8,
            "ranged_arc": 10,
            "burst_target": 9,
            "ranged_cone": 8,
        }.get(r["stem"], 5)
        q, A, v, err = refit(s, k, -38, roll, 0, 0.012)
        assert err < 0.01, (k, err)
        mount(s.track(k), A, v)
        s.put(k, q)
