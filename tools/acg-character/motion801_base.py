"""Forward shoulder roll, planted brakes and ballistic kneeling landing on the 800 skeleton."""

import numpy as np
from motion797_travel import (
    ROOT as OLD,
    carrier,
    solve_legs,
    rot,
    curve,
    step,
    tr,
    matrix,
    quat,
    mv,
    m,
    read,
    write,
)
from scipy.spatial.transform import Rotation as R
from human_deformation import unit
from motion431_legs import profile

HOME = OLD.parent / "motion801"
BASE = HOME / "base"
CONTROL = HOME / "control"
SOURCE = OLD / "room800"


def lower(mode, b):
    c = carrier(mode)
    t = c["time"] * 30
    zero = t * 0
    hip = c["hip"]
    if mode == "jump":
        # The descent carries the back knee under the hip. The front boot loads first.
        load = step(t, 32, 43) - step(t, 49, 63)
        hip[:, 1] -= 0.368 * load
        hip[:, 1] += 0.168 * (step(t, 43, 48) - step(t, 48, 62))
        hip[:, 2] += 0.12 * load
        for s in [1, -1]:
            a = c[str(s)]
            a[:, 2] += (0.326 if s == 1 else -0.214) * load
            a[:, 0] += s * 0.033 * load
            if s == -1:
                a[:, 1] += 0.028 * load
                c["foot-1"] = c["foot-1"] @ rot("x", 67 * load)
        hip[:, 1] = np.where(
            t >= 43,
            curve(
                t.clip(43, 68),
                {43: 0.438, 45: 0.428, 49: 0.438, 53: 0.497, 61: 0.754, 68: 0.78},
            ),
            hip[:, 1],
        )
    else:
        e = 32 if mode == "run" else 46
        f = t - e
        # The world-space plant is independent of the lift, torso wind-up and follow-through.
        if mode == "run":
            sel = (np.arange(len(t)) + 36) % 88
            for k in ["hip", "1", "-1", "foot1", "foot-1"]:
                c[k] = c[k][sel]
            hip = c["hip"]
            offset = 0.077 * np.minimum(f, 0) + 1.05
            for a in [hip, c["1"], c["-1"]]:
                a[:, 2] += offset
            w = step(f, -8, 0)
            end = 1.05
        else:
            w = step(f, -10, 0)
            end = 1.05
            shift = 1.83 * step(t, 9, 36) - 1.06
            for a in [c["1"], c["-1"]]:
                a[:, 0] -= hip[:, 0]
                a[:, 2] += shift - hip[:, 2]
            hip[:, 0] = zero
            hip[:, 2] = shift
        z = end + curve(
            f.clip(-10, 32),
            {-10: -0.392, -5: -0.244, -1: -0.054, 0: 0, 4: 0.016, 12: 0.005, 32: 0},
        )
        y = curve(
            f.clip(-10, 32),
            {
                -10: 0.61,
                -4: 0.747,
                -1: 0.705,
                0: 0.656,
                3: 0.602,
                6: 0.609,
                12: 0.677,
                28: 0.78,
                32: 0.78,
            },
        )
        target = np.c_[0.053 * (1 - step(f, 7, 24)), y, z]
        hip += (target - hip) * w[:, None]
        recover = step(f, 10, 24)
        for s in [1, -1]:
            a = c[str(s)]
            lead = s == 1
            u = step(f, -9, -1 if lead else -3)
            lift = (
                curve(
                    f.clip(-9, 1), {-9: 0, -5: 0.112, -2: 0.122, -1: 0.08, 0: 0, 1: 0}
                )
                if lead
                else zero
            )
            dst = np.c_[
                s * (0.176 - 0.03 * recover),
                0.145 + lift + 0.085 * np.sin(np.pi * recover) ** 2,
                end + s * (0.323 - 0.227 * recover),
            ]
            a += (dst - a) * u[:, None]
            # Ankle unwinds into a flat sole before the plant.
            k = "foot" + str(s)
            v = R.from_matrix(c[k]).as_rotvec() * (1 - u[:, None])
            c[k] = R.from_rotvec(v).as_matrix() @ rot("y", s * 12 * u)
        c["roll"] *= 1 - step(t, e - 10, e - 3)
    legs = solve_legs(c, b)
    if mode == "jump":
        # Swivel the right knee about the hip-to-ankle line without changing either length or the boot.
        o = hip + b["RightUpperLeg"][:3, 3] - b["Hips"][:3, 3]
        axis = unit(c["-1"] - o)
        bend = c["knee-1"] - o

        def transverse(v):
            return unit(v - axis * (axis * v).sum(1)[:, None])

        start = transverse(bend)
        down = transverse(np.array([-0.06, -1, 0.025]))
        angle = np.arctan2((np.cross(start, down) * axis).sum(1), (start * down).sum(1))
        swivel = R.from_rotvec(axis * (angle * 0.91 * load)[:, None]).as_matrix()
        c["knee-1"] = o + mv(swivel, bend)
        H = b["Hips"][:3, :3]
        leg = H @ matrix(legs["RightUpperLeg"])
        shin = leg @ matrix(legs["RightLowerLeg"])
        legs["RightUpperLeg"] = quat(H.T @ swivel @ leg)
        legs["RightFoot"] = quat(tr(swivel @ shin) @ shin @ matrix(legs["RightFoot"]))
    return c, legs


def prepare():
    """Pin the served parent before any motion author reads its sibling."""
    import shutil
    import json
    from motion430_stage import ENTRY

    original = OLD.parent / "astraArt18/fitting/motion800"
    meta = json.loads((original / "800.json").read_bytes())
    m.room.verify(
        original,
        True,
        meta,
        "http://127.0.0.1:19612",
        ENTRY + "&gait=atk_sword_2h_whirlwind",
    )
    CONTROL.mkdir(parents=True, exist_ok=True)
    for key, pin in [(m.MODEL, "9814074e"), ("studio.js", "ad33d7ca")]:
        digest = meta["inputs"][key]
        assert digest.startswith(pin)
        if not (CONTROL / key).exists():
            shutil.copyfile(original / key, CONTROL / key)
        assert m.digest(CONTROL / key) == digest


def build():
    prepare()
    BASE.mkdir(exist_ok=True, parents=True)
    _, d, a = m.read(CONTROL / m.MODEL)
    b = profile(d, a)
    carriers = {mode: lower(mode, b) for mode in ["run", "jump", "roll"]}
    rows = []
    for row in read(SOURCE / "trial.json"):
        mode = row.get("mode")
        if (
            not mode
            or row["adventure"]
            or (row["family"] == "mobile" and mode != "roll")
        ):
            continue
        c, legs = carriers[mode]
        path = OLD / row["folder"] / row["file"]
        assert m.digest(path) == row["source"]
        q = dict(np.load(path))
        t = c["time"] * 30
        hip = c["hip"].copy()
        A = rot("y", t * 0)
        if mode == "roll":
            # Reorient the shoulder and long shaft across the forward line during inversion.
            # The carried item follows the same change of coordinates as its hand.
            turn = step(t, 2, 12) - step(t, 31, 42)
            A = rot("y", -90 * turn)
            new = tr(matrix(q["Root"])) @ A @ matrix(q["Root"]) @ matrix(q["Hips"])
            q["Hips"] = quat(new)
            hip[:, 1] += (q["hip"][:, 1] - carrier("roll")["hip"][:, 1]) * (
                1 - step(t, 35, 43)
            )
            keep = step(t, 32, 38)
            for k in legs:
                v = q[k]
                r = legs[k]
                r = r * np.where((v * r).sum(1) < 0, -1, 1)[:, None]
                legs_k = (1 - keep[:, None]) * v + keep[:, None] * r
                q[k] = quat(matrix(legs_k))
            row["label"] = row["label"].replace("翻滾", "前翻")
        else:
            if mode == "jump":
                for k, v in q.items():
                    if k != "time" and len(v) == len(t):
                        q[k] = v[np.maximum(0, np.arange(len(v)) - 40)]
                row.update(events=[j + 10 for j in row["events"]], event=43)
                row["label"] = row["label"].replace("跳躍攻擊", "跳躍重擊")
            else:
                row["label"] = row["label"].replace("奔跑攻擊", "衝刺攻擊")
            q.update(legs)
        offset = hip - mv(A, q["hip"])
        q["hip"] = hip
        for p, r in [
            ("origin", "rotation"),
            ("left_origin", "left_rotation"),
            ("delta", "frame"),
        ]:
            if p in q:
                q[p] = mv(A, q[p]) + offset
                q[r] = A @ q[r]
        out = BASE / row["file"]
        np.savez(out, **q)
        row.update(folder="base", source=m.digest(out))
        rows.append(row)
    assert len(rows) == 62
    write(BASE / "trial.json", rows)
    for k, (c, legs) in carriers.items():
        e = {"run": 32, "jump": 43, "roll": 46}[k]
        print(
            k,
            "hip / knee / ankle / z",
            np.round(
                np.c_[
                    c["hip"][:, 1], c["knee-1"][:, 1], c["sole1"][:, 1], c["hip"][:, 2]
                ][4 * e - 12 : 4 * e + 40 : 4],
                3,
            ),
        )
    print(len(rows))


if __name__ == "__main__":
    build()
