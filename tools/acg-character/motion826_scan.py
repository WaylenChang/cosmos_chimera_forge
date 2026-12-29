"""Check body spin, weapon travel and orientation in the horizontal and vertical planes."""

import os

os.environ["ROOM825"] = "825b"
import motion825_stage as base
from motion826_arc import bearing, sweep
from motion825_arc import sweeps, shape, lower
from motion822_body import world, read_pose, unit, norm, tr, mv, matrix, SIDES
from motion824_scan import check
from motion822_check import increments
import numpy as np


def inspect(s, k, q, path, plan):
    v, _ = shape(s, k)
    i = plan["event"] * 4
    t = q["time"] * 30 - plan["event"]
    rate = (len(path) - 1) // (len(t) - 1)
    p, R = path[::rate, :3], matrix(path[::rate, 3:])
    height = plan["height"]
    point = p + R[:, :, 1] * height
    c = (t >= -2) & (t <= 2)
    a = (t >= plan["start"]) & (t <= plan["land"])
    contact = point
    held = plan["held"]
    if held in ("axe", "hammer", "scythe"):
        contact = p + R @ np.array(
            [0, 1.08 if held == "scythe" else height, plan["side"] * v[:, 2].max()]
        )
    vel = np.gradient(contact, axis=0)
    rel = mv(tr(R), vel)
    error = np.degrees(np.arctan2(abs(rel[:, 0]), rel[:, 2] * plan["side"]))
    W = world(q, s.b)
    chest = W["UpperChest"][0]
    old = read_pose(s, k)
    ow = world(old, s.b)
    turn = bearing(W["Hips"][0][:, :, 2]) - bearing(ow["Hips"][0][:, :, 2])
    arm = check(q, s.b)
    motion = arm["motion"]
    grid = lower(path[:, :3], matrix(path[:, 3:]), v)
    forward = point - W["Hips"][1]
    back = forward[a, 2]
    wind = point[a, 1]
    top = wind.argmax()
    rise = wind[: top + 1]
    fall = wind[top:]
    upto = (t >= plan["start"] + 2) & (t <= -1)
    a1 = np.diff(bearing(forward[upto]))
    spine = matrix(q["Spine"])
    bone = np.stack(
        [
            q[n]
            for n in [
                "Hips",
                "Spine",
                "Neck",
                "LeftUpperLeg",
                "RightUpperLeg",
                "LeftLowerLeg",
                "RightLowerLeg",
                "LeftFoot",
                "RightFoot",
            ]
        ],
        axis=1,
    )
    lean = np.degrees(np.arccos(np.clip(chest[a, 1, 1], -1, 1)))
    slip = norm(increments(bone[::4]))
    z = norm(increments(path[::rate, 3:][:, None, :]))
    oldpath = np.asarray(s.track(k)["pose"])[::rate]
    M = matrix(oldpath[:, 3:])
    original = oldpath[:, :3] + M[:, :, 1] * height
    if held in ("axe", "hammer", "scythe"):
        original = oldpath[:, :3] + M @ np.array(
            [0, 1.08 if held == "scythe" else height, plan["side"] * v[:, 2].max()]
        )
    ori = mv(tr(M), np.gradient(original, axis=0))
    side = 1 if not plan["right"] else -1
    direction = side * (contact[i, 0] - contact[i - 4, 0]) * 30
    angle = norm(np.diff(unit(np.diff(point[upto], axis=0)), axis=0))
    a0 = (t >= plan["start"] + 1) & (t <= plan["land"])
    shaft = bearing(forward[a0])
    return dict(
        impact=error[i],
        deviation=error[c].max(),
        old=np.degrees(np.arctan2(abs(ori[i, 0]), abs(ori[i, 2]))),
        speed=direction,
        dir=rel[i, 2] * 120 * plan["side"],
        drop=grid.min() * 1000,
        land=grid[int((i + plan["land"] * 4) * rate)] * 1000,
        raiseMM=grid[int((i + (plan["land"] + 8) * 4) * rate)] * 1000,
        upLoss=np.max(np.maximum.accumulate(rise) - rise) * 1000,
        downLoss=np.max(fall - np.minimum.accumulate(fall)) * 1000,
        back=back.min(),
        travel=side * np.degrees(shaft[-1] - shaft[0]),
        twist=np.degrees(turn[i + 36] - turn[4 * s.routes[k]["tick"]]),
        facing=np.degrees(np.arccos(chest[a, 2, 2].clip(-1, 1))).max(),
        reverse=max(0, -np.degrees(side * a1).min()),
        corner=np.degrees(2 * np.arcsin(min(1, angle.max() / 2))),
        shaftStep=z.max(),
        leg=slip.max(),
        legDelta=norm(np.diff(increments(bone[::4]), axis=0)).max(),
        lean=lean.max(),
        spine=np.degrees(
            np.arccos(np.clip((np.trace(spine[a], axis1=1, axis2=2) - 1) / 2, -1, 1))
        ).max(),
        rev=sum(arm[d]["rev"] for d in SIDES),
        pole=max(arm[d]["pole"] for d in SIDES),
        **motion,
    )


def run():
    s = base.c.Study(base.STAGE)
    rows = {}
    for k in sweeps(s):
        try:
            q, path, plan, extra = sweep(s, k)
            row = inspect(s, k, q, path, plan)
        except AssertionError as e:
            print("error", k, e)
            continue
        rows[k] = row
        if plan["held"] in ("banner", "staff"):
            row["impact"] = row["deviation"] = 0
        bad = {
            n: round(float(row[n]), 1)
            for n, limit in dict(
                impact=6,
                deviation=15,
                upLoss=25,
                downLoss=20,
                shaftStep=16,
                lean=57,
                leg=42,
                legDelta=25,
                rev=0,
                spine=108,
                land=1.1,
                corner=20,
            ).items()
            if row[n] > limit
        }
        if row["drop"] < -0.1:
            bad["floor"] = round(float(row["drop"]), 2)
        if row["speed"] < 1:
            bad["speed"] = round(float(row["speed"]), 1)
        if plan["right"]:
            bad.update(
                t=round(row["twist"]),
                rev=round(row["reverse"], 1),
                back=round(row["back"], 2),
            )
        if bad:
            print(k[8:], str(bad).replace("np.float64", ""))
    print("processed", len(rows))
    for name in (
        "impact",
        "deviation",
        "drop",
        "upLoss",
        "downLoss",
        "shaftStep",
        "leg",
        "legDelta",
        "spine",
        "lean",
        "corner",
        "speed",
    ):
        r = sorted((v[name], k) for k, v in rows.items())
        print(name, *[(round(float(a), 2), k[8:]) for a, k in [r[0], r[-1]]])


if __name__ == "__main__":
    run()
