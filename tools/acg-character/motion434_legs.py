"""Original 434 digging stance. Frame numbers refer to the garden video, at 59.94 Hz.

The 2-D shot informs timing and support changes. Occluded parts, world depth and
yaw are designed, never filled into the observations. The shared 431 helpers
only read neutral skeleton data and construct matrices. No action is read.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation
from human_deformation import read, unit
from motion431_legs import (
    SOURCE,
    SIDES,
    PARTS,
    profile,
    rotate,
    frame,
    transform,
    check,
)

# Source frame, pelvis world XYZ in metres, yaw about Y toward actor's left (+X).
PELVIS = np.array(
    [
        [380, 0, 0.805, 0, 0],
        [400, 0.016, 0.781, 0.006, 0],
        [417, 0.069, 0.795, 0.025, -3],
        [429, 0.091, 0.797, 0.028, -6],
        [435, 0.078, 0.778, 0.044, -6],
        [448, 0.032, 0.744, 0.066, -5],
        [458, 0.025, 0.750, 0.060, -3],
        [468, 0.062, 0.754, 0.008, -2],
        [475, 0.025, 0.723, -0.038, 0],
        [492, 0, 0.660, -0.103, 0],
        [515, 0, 0.640, -0.130, 0],
        [540, 0, 0.650, -0.124, 0],
        [560, 0, 0.716, -0.070, 1],
        [580, 0, 0.790, -0.015, 3],
        [600, 0.030, 0.810, 0, 6],
        [620, 0.045, 0.790, 0.030, 10],
        [660, 0.040, 0.750, 0.035, 17],
        [690, 0.040, 0.750, 0.030, 20],
        [720, 0.018, 0.790, 0, 20],
    ]
)
# Actual boot tread bottom in bind space. The right inner forefoot rests on the
# blade shoulder while the instep clears the socket and shaft.
SOLE_Y = -0.0018
PRESS_POINT = np.array([-0.060, SOLE_Y, 0.085])
CONTACT = (435, 458)


def pelvis(frames):
    return PchipInterpolator(PELVIS[:, 0], PELVIS[:, 1:], axis=0, extrapolate=False)(
        frames
    )


def ramp(t, start, end):
    k = np.clip((t - start) / (end - start), 0.0, 1.0)
    return k * k * (3.0 - 2.0 * k)


def footholds(frames, step, ankle):
    # Interpolate the *weight* of the attachment. During flight, use only
    # contact samples to avoid following the free shovel away from the body.
    t = frames
    plant = np.array([-0.174, ankle[1] - SOLE_Y, 0.0])
    rest = rotate("y", -15)
    fore = PRESS_POINT - ankle
    floor = plant + rest @ fore
    on = (t >= CONTACT[0]) & (t <= CONTACT[1])
    check(np.isfinite(step[on]).all(), "Invalid shovel contact")
    weight = ramp(t, 409, 435) * (1.0 - ramp(t, 458, 474))
    # A sparse call without a contact frame can use its own finite target in
    # flight. A call with contact frames ignores any off-contact NaNs.
    if on.any():
        target = np.column_stack([np.interp(t, t[on], p) for p in step[on].T])
    else:
        target = np.where((weight > 0)[:, None], step, floor)
        check(np.isfinite(target).all(), "Need the press point to plan flight")
    clearance = 4 * weight * (1 - weight)
    sole = floor + weight[:, None] * (target - floor)
    sole[:, 1] += 0.096 * clearance
    # During extension lift the toes. Retract with a slight toe-down attitude.
    pitch = np.where(t <= 435, -6.0, 5.0) * clearance
    rotation = rotate("y", (-15 + 5 * weight)[:, None]) @ rotate("x", pitch[:, None])
    return sole - rotation @ fore, rotation


def solve(doc, arr, frames, step):
    """Return nine (N,4,4) posed world matrices. Step is world XYZ in metres."""
    frames = np.asarray(frames, float)
    step = np.asarray(step, float)
    check(
        frames.ndim == 1
        and frames.size > 0
        and (np.diff(frames) > 0).all()
        and ((380 <= frames) & (frames <= 720)).all(),
        "Expected increasing source frames 380..720",
    )
    check(
        step.shape == (len(frames), 3), "Expected one XYZ press point per source frame"
    )
    bind = profile(doc, arr)
    joints = {k: m[:3, 3] for k, m in bind.items()}
    right, rotation = footholds(frames, step, joints["RightFoot"])
    result = {k: [] for k in ["Hips"] + [s + p for s in SIDES for p in PARTS]}
    for i, (x, y, z, yaw) in enumerate(pelvis(frames)):
        root = np.array([x, y, z])
        turn = rotate("y", yaw)
        result["Hips"].append(transform(bind["Hips"], root, turn))
        for s in SIDES:
            names = [s + p for p in PARTS]
            a, b, c, d = [joints[n] for n in names]
            hip = root + turn @ (a - joints["Hips"])
            if s == "Left":
                foot = np.array([0.166, c[1] - SOLE_Y, 0.050])
                orient = rotate("y", 16)
                spread = 18.0 + 0.36 * yaw
            else:
                foot = right[i]
                orient = rotation[i]
                spread = -20.0 + 0.57 * yaw
            toe = foot + orient @ (d - c)
            thigh = np.linalg.norm(b - a)
            shin = np.linalg.norm(c - b)
            length = np.linalg.norm(foot - hip)
            check(
                abs(thigh - shin) < length < thigh + shin,
                f"{s} target unreachable at {frames[i]}",
            )
            along = unit(foot - hip)
            pole = rotate("y", spread)[:, 2]
            bend = unit(pole - along * (pole @ along))
            projection = (thigh**2 - shin**2 + length**2) / (2 * length)
            knee = hip + projection * along + np.sqrt(thigh**2 - projection**2) * bend
            rest = b - a - unit(c - a) * ((b - a) @ unit(c - a))
            upper = frame(hip, knee, bend) @ frame(a, b, rest).T
            lower = frame(knee, foot, bend) @ frame(b, c, rest).T
            for n, p, r in zip(
                names, (hip, knee, foot, toe), (upper, lower, orient, orient)
            ):
                result[n].append(transform(bind[n], p, r))
    return {k: np.stack(v) for k, v in result.items()}


def verify(doc, arr, frames, step):
    pose = solve(doc, arr, frames, step)
    bind = profile(doc, arr)
    on = (frames >= 435) & (frames <= 458)
    for s in SIDES:
        p = "Hips"
        peak = 0.0
        for n in [s + k for k in PARTS]:
            local = np.linalg.inv(pose[p]) @ pose[n]
            rest = np.linalg.inv(bind[p]) @ bind[n]
            check(
                np.max(abs(local[:, :3, 3] - rest[:3, 3])) < 1e-7,
                "Changed local offset " + n,
            )
            check(
                np.max(abs(np.linalg.det(pose[n][:, :3, :3]) - 1)) < 1e-5,
                "Reflected " + n,
            )
            r = Rotation.from_matrix(local[:, :3, :3])
            peak = max(peak, np.degrees((r[1:] * r[:-1].inv()).magnitude()).max())
            p = n
        a, b, c = [pose[s + k][:, :3, 3] for k in PARTS[:3]]
        flex = np.degrees(
            np.arccos(np.sum(unit(b - a) * unit(c - b), axis=1).clip(-1, 1))
        )
        check((b[:, 2] > 0).all(), "Backwards knee " + s)
        print(
            s,
            "knee flexion degrees",
            flex.min(),
            flex.max(),
            "peak local deg/frame",
            peak,
        )
        m = pose[s + "Foot"] @ np.linalg.inv(bind[s + "Foot"])
        # Both actual 430 lug sole meshes are weighted 100% to the Foot bone.
        node = next(
            n
            for n in doc["nodes"]
            if n.get("name") == ("Lug sole" if s == "Right" else "Lug sole.001")
        )
        attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
        points = arr(attrs["POSITION"])
        y = m[:, 1, :3] @ points.T + m[:, 1, 3, None]
        floor = (
            (frames <= 409) | (frames >= 474)
            if s == "Right"
            else np.ones(len(frames), bool)
        )
        check(
            y.min() > -1e-6 and abs(y[floor].min(1)).max() < 1e-6, "Floor mismatch " + s
        )
        if s == "Right":
            gap = np.linalg.norm(
                (m[on] @ np.r_[PRESS_POINT, 1.0])[:, :3] - step[on], axis=1
            )
            check(gap.max() < 1e-7, "Lost contact")
            print("Press error m", gap.max(), "samples", int(on.sum()))
    return pose


if __name__ == "__main__":
    _, doc, arr = read(SOURCE)
    t = np.arange(380.0, 721.0)
    step = np.tile([-0.13, 0.18, 0.31], (len(t), 1))
    step[(t < 435) | (t > 458)] = np.nan
    p = verify(doc, arr, t, step)
    tt = np.arange(380.0, 720.5, 0.5)
    step2 = np.tile([-0.13, 0.18, 0.31], (len(tt), 1))
    step2[:, 1] -= 0.105 * ramp(tt, 435, 458)
    verify(doc, arr, tt, step2)
