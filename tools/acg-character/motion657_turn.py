"""Recover signed yaw from the four Quaternius turn intents and their measured swing windows."""

import csv
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion655_crouch import clip, soles, solve_leg, measure, SIDES
from motion434_screen import fk, profile
from motion429_rig import require
from motion430_stage import continuous, MODEL
from human_deformation import read
import motion641_stage as control

OUT = control.OUT.with_name("motion657")
# Each swing begins and ends on a planted key. Phase is in the intended turn direction.
STEPS = {
    "chr_turn90_l": (
        [(0, 0), (6, 10), (13, 43), (22, 76), (31, 90)],
        [(12, 31, 90)],
        [(0, 13, 76)],
    ),
    "chr_turn90_r": (
        [(0, 0), (7, 19), (15, 48), (22, 73), (31, 90)],
        [(14, 31, 90)],
        [(0, 15, 77)],
    ),
    "chr_turn180_l": (
        [(0, 0), (9, 30), (19, 72), (27, 100), (34, 127), (42, 154), (50, 180)],
        [(0, 9, 55), (21, 33, 142), (41, 50, 180)],
        [(8, 19, 99), (34, 43, 180)],
    ),
    "chr_turn180_r": (
        [(0, 0), (11, 37), (24, 90), (34, 134), (44, 170), (50, 180)],
        [(11, 24, 111), (34, 50, 180)],
        [(0, 11, 62), (24, 34, 157)],
    ),
}
NAMES = list(STEPS)


def yaw(degrees):
    return R.from_euler("Y", np.asarray(degrees).reshape(-1, 1), degrees=True)


def step(x):
    v = x.clip(0, 1)
    return v * v * (3 - 2 * v)


def path(f, swings, src):
    phase = np.zeros(len(f))
    height = np.zeros(len(f))
    prev = 0
    for start, stop, target in swings:
        w = (f - start) / (stop - start)
        phase += (target - prev) * step(w)
        start_y, end_y = src[start], src[stop]
        i = slice(start, stop + 1)
        clear = src[i] - np.linspace(start_y, end_y, stop - start + 1)
        require(clear.max() > 0.015, "missing swing")
        height[i] = np.maximum(0, clear)
        prev = target
    return phase, height


def run():
    OUT.mkdir(exist_ok=True)
    _, d, a = read(control.STAGE / MODEL)
    b = profile(d, a)
    shoe = soles(d, a)
    report = {}
    rows = []
    for k, (timeline, left, right) in STEPS.items():
        q = clip(d, a, k)
        n = len(q["time"])
        f = np.arange(n)
        sign = 1 if k.endswith("_l") else -1
        old, delta = fk(d, a, q)
        heading = sign * PchipInterpolator(*zip(*timeline))(
            np.minimum(f, timeline[-1][0])
        )
        forward = delta["Hips"][:, :3, 2]
        srcyaw = np.rad2deg(np.unwrap(np.arctan2(forward[:, 0], forward[:, 2])))
        spin = yaw(heading - (srcyaw - srcyaw[0]))
        # All source torso, arm, wrist, digit and head local quaternions stay intact.
        points = spin.apply(q["hip"] * [1, 0, 1])
        hip = points.copy()
        hip[:, 1] = q["hip"][:, 1] - 0.021
        changed = dict(
            time=q["time"],
            Hips=continuous((spin * R.from_quat(q["Hips"])).as_quat()),
            hip=hip,
        )
        q.update(changed)
        w, _ = fk(d, a, q)
        report[k] = dict(
            source_yaw_deg=float(srcyaw[-1] - srcyaw[0]), heading=heading.tolist()
        )
        planted = []
        for side, swings, h in zip(SIDES, (left, right), (1, -1), strict=True):
            phase, lift = path(f, swings, old[side + "Foot"][:, 1, 3])
            step_deg = sign * phase
            # Keep the stance fixed while loaded. Take the conversion's active lead foot into the yaw arc.
            offset = yaw(step_deg).apply([h * 0.149, 0, h * 0.062])
            sole_height = b[side + "Foot"][1, 3] - shoe[side][:, 1].min()
            offset[:, 1] = sole_height + lift
            orient = yaw(step_deg + 10 * h - 8).as_matrix()
            pole = yaw(0.70 * step_deg + 0.30 * heading + 12 * h - 9).apply([0, 0, 1])
            data, knee, ankle = solve_leg(b, side, w["Hips"], offset, orient, pole)
            changed.update(data)
            q.update(data)
            planted.append(lift < 0.0001)
            print(
                k,
                side,
                "leg",
                np.round([knee.min(), knee.max()], 2),
                "ankle",
                np.round(ankle.min(0), 1),
                np.round(ankle.max(0), 1),
            )
            report[k][side] = dict(
                target=offset.tolist(),
                yaw=step_deg.tolist(),
                knee=knee.tolist(),
                ankle=ankle.tolist(),
                lift=lift.tolist(),
            )
        world, z = fk(d, a, q)
        floor = measure(d, a, q, b, shoe)
        reach = np.linalg.norm(
            world["LeftFoot"][:, :3, 3] - world["RightFoot"][:, :3, 3], axis=1
        )
        forward = z["Hips"][:, :3, 2]
        dstyaw = np.rad2deg(np.unwrap(np.arctan2(forward[:, 0], forward[:, 2])))
        require(np.max(np.abs(dstyaw - dstyaw[0] - heading)) < 0.001, k + " signed yaw")
        peaks = {}
        for name, t in changed.items():
            if name in ("time", "hip"):
                continue
            vec = R.from_quat(t)
            peaks[name] = np.degrees((vec[1:] * vec[:-1].inv()).magnitude()).max()
        for side in SIDES:
            require(
                np.max(np.abs(floor[side] - report[k][side]["lift"])) < 1e-5,
                "clearance",
            )
        support = np.minimum(floor["Left"], floor["Right"])
        print(
            "paired",
            k,
            "ankle min",
            reach.min().round(3),
            "flight peak",
            round(1000 * support.max(), 1),
            "step",
            max(peaks.items(), key=lambda x: x[1]),
        )
        report[k].update(
            peak_step_deg=peaks,
            min_ankle_m=reach.min(),
            flight_peak_mm=support.max() * 1000,
        )
        for i in f:
            rows.append(
                dict(
                    clip=k,
                    frame=i,
                    heading_deg=heading[i],
                    left_floor_mm=1000 * floor["Left"][i],
                    right_floor_mm=1000 * floor["Right"][i],
                    ankles_m=reach[i],
                )
            )
        np.savez(OUT / (k + ".npz"), **changed)
    (OUT / "turn.json").write_text(json.dumps(report, indent=2))
    with (OUT / "foot.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=rows[0])
        wr.writeheader()
        wr.writerows(rows)


if __name__ == "__main__":
    run()
