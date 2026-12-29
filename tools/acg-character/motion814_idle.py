"""Additional alert stance. Transfer load through both knees without a step."""

import copy
import numpy as np
from motion797_floor import fk
from motion797_travel import solve_legs, mount, matrix, rot, quat, mv, tr
from motion810_grips import tool
from motion794_stage import edit_track
from motion812_stance import ease


def watch(original, track, row, b, js):
    q = {
        k: v.copy()
        for k, v in original.items()
        if k[0].isupper() or k in ("hip", "time")
    }
    f = q["time"] / q["time"][-1]
    heavy = row["family"] == "heavy"
    side = -1 if row["stem"].endswith("_l") else 1

    # The eyes lead the upper body. Return to the original support before wrap.
    def beat(a, b, c, d):
        return ease((f - a) / (b - a)) * (1 - ease((f - c) / (d - c)))

    scan = beat(0, 0.22, 0.37, 0.68) - 0.56 * beat(0.43, 0.66, 0.76, 1)
    turn = beat(0.055, 0.32, 0.39, 0.70) - 0.44 * beat(0.54, 0.75, 0.78, 1)
    shift = beat(0.02, 0.30, 0.45, 0.82)
    offset = side * (0.026 if heavy else 0.036) * shift
    hip = q["hip"].copy()
    hip[:, 0] += offset
    hip[:, 2] += 0.018 * shift
    # Keep clearance of suspended tips while the trunk turns about gravity.
    if not heavy:
        hip[:, 1] -= (0.023 if row["family"] == "dual" else 0.014) * shift
    legs = dict(hip=hip, time=q["time"], roll=f * 0)
    for s in [1, -1]:
        legs[str(s)] = np.tile(
            [s * (0.147 if heavy else 0.132), 0.145, s * side * 0.092], (len(f), 1)
        )
        legs["foot" + str(s)] = rot("y", f * 0 + s * 12)
    solved = solve_legs(legs, b)
    for k, v in solved.items():
        assert np.max(abs(matrix(q[k][[0, -1]]) - matrix(v[[0, -1]]))) < 1e-5, (
            k,
            row["clip"],
        )
    q.update(solved)
    old = fk(original, b)
    amount = {"heavy": 5.5, "mobile": 7.5, "dual": 11, "shield": 9}[row["family"]]
    A = rot("y", side * amount * turn)
    H = old["Hips"][0]
    q["Spine"] = quat(tr(H) @ A @ old["Spine"][0])
    q["hip"] = hip
    q["Neck"] = quat(
        tr(A @ old["UpperChest"][0])
        @ rot("y", side * 18 * scan)
        @ rot("x", -2 * scan)
        @ old["Neck"][0]
    )
    delta = hip - original["hip"] + old["Spine"][1] - mv(A, old["Spine"][1])
    q.update(frame=A, delta=delta, idx=np.arange(len(f)))
    t = copy.deepcopy(track)
    if heavy:
        tool(q, t)
        q["origin"] = mv(A, q["origin"]) + delta
        q["rotation"] = A @ q["rotation"]
        t = edit_track(row, t, q, js)
    else:
        t = mount(t, q, row)
    for s in ("Left", "Right"):
        hand = s + "Hand"
        a, p = fk(original, b, s)[hand]
        r, x = fk(q, b, s)[hand]
        assert (
            np.max(abs(r - A @ a)) < 1e-6 and np.max(abs(x - mv(A, p) - delta)) < 1e-6
        )
    for k, v in q.items():
        if k[0].isupper() or k == "hip":
            assert np.max(abs(v[0] - v[-1])) < 1e-5 and np.isfinite(v).all()
    return q, t
