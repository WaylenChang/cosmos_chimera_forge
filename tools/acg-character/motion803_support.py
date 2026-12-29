"""803 ranged carries, bracing, recoil, and free-hand locomotion on the 802 rig."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from motion797_travel import (
    ROOT,
    m,
    read,
    write,
    equip,
    solve_legs,
    rot,
    matrix,
    tr,
    quat,
    mv,
    step,
    curve,
    basis,
    unit,
    profile,
)
from motion797_floor import fk
from motion803_dual_gait import gait

HOME = ROOT.parent / "motion803"
OUT = HOME / "support"
OLD = ROOT / "room802/poses"
ACTIONS = {
    "walk": ("adv", "走路"),
    "run": ("adv", "奔跑"),
    "guard": ("def", "警戒架勢"),
    "block": ("def", "格擋受力"),
    "front": ("hit", "正面受擊"),
    "jump": ("atk", "跳躍砸拳"),
}


def support(mode):
    t = np.arange(4 * (60 if mode == "guard" else 48) + 1) / 4
    z = t * 0
    defend = mode != "front"
    prep = step(t, 0, 9) - step(t, t[-1] - 13, t[-1]) if defend else z
    kick = step(t, 13, 16) - step(t, 17, 35) if mode != "guard" else z
    bounce = step(t, 17, 24) - step(t, 24, 42) if mode != "guard" else z
    breath = np.sin(np.pi * t / t[-1]) ** 2
    hip = np.c_[
        0.016 * prep - 0.04 * kick,
        0.766 - 0.046 * prep - 0.047 * kick - 0.011 * bounce - 0.005 * breath,
        0.034 * prep - (0.055 if defend else 0.106) * kick - 0.02 * bounce,
    ]
    c = dict(
        time=t / 30,
        hip=hip,
        lean=8 + 10 * prep - (10 if defend else 30) * kick + 16 * bounce,
        roll=z,
        yaw=-16 * prep + (9 if defend else 32) * kick - 6 * bounce,
        phase=z,
        guard=prep,
        recoil=kick,
    )
    for s in (1, -1):
        c[str(s)] = np.c_[s * 0.164 + z, 0.145 + z, s * 0.168 + z]
        c["foot" + str(s)] = rot("y", s * 13 + z)
    return c


def carry(c, legs, src, b):
    # All weapon points follow the same transform as both hands. Measure torso pitch
    # in actor space, since some original firing poses have substantial backward lean.
    v = (
        fk(src, b)["Neck"][1][0]
        - src["hip"][0]
        - (b["Spine"][:3, 3] - b["Hips"][:3, 3])
    )
    lean = c["lean"] - np.degrees(np.arctan2(v[2], v[1]))
    q = equip("run", b, dict(frames=66), dict(c, lean=lean), legs, src, False)
    pivot = fk(q, b)["Spine"][1]
    A = rot("y", c.get("yaw", 5 * np.sin(c["phase"])))
    h = fk(q, b)["Hips"][0]
    q["Spine"] = quat(tr(h) @ A @ h @ matrix(q["Spine"]))
    q["frame"] = A @ q["frame"]
    q["delta"] = pivot + mv(A, q["delta"] - pivot)
    return q


def fist(q, b, side, goal, pole):
    # Resolve shoulder and forearm on one anatomical elbow plane. The fist
    # follows the forearm with the palm inward throughout the strike.
    a, k, w = [side + x for x in ("UpperArm", "LowerArm", "Hand")]
    up = b[k][:3, 3] - b[a][:3, 3]
    low = b[w][:3, 3] - b[k][:3, 3]
    u, v = map(np.linalg.norm, (up, low))
    d = np.linalg.norm(goal, axis=1).clip(0.11, u + v - 0.001)
    axis = unit(goal)
    bend = unit(pole - axis * np.sum(pole * axis, axis=1)[:, None])
    along = (d * d + u * u - v * v) / (2 * d)
    elbow = along[:, None] * axis + np.sqrt(u * u - along * along)[:, None] * bend
    fore = d[:, None] * axis - elbow
    parent = fk(q, b, side)[side + "Shoulder"][0]
    for bone, src, target in ((a, up, elbow), (k, low, fore), (w, low, fore)):
        M = basis(target, -bend) @ basis(src, [0, 0, 1]).T @ b[bone][:3, :3]
        q[bone] = quat(tr(parent) @ M)
        parent = M


def free(mode, c, b, src):
    jump = mode == "jump"
    if jump:
        t = src["time"] * 30
        zero = 0 * t
        q = {
            k: v.copy()
            for k, v in src.items()
            if k[0].isupper() or k in ("time", "hip")
        }
        drive = step(t, 30, 43) - step(t, 46, 63)
        load = step(t, 4, 23) - step(t, 29, 42)
        pitch = curve(
            t,
            {
                0: 12,
                9: 31,
                21: -5,
                30: -12,
                37: 27,
                41: 86,
                43: 100.8,
                44: 99.5,
                45: 98.85,
                46: 98.9,
                47: 98.8,
                52: 80,
                63: 16,
                68: 12,
            },
        )
        yaw = -18 * load + 13 * drive
    else:
        t = c["time"] * 30
        zero = 0 * t
        q = {k: np.tile(v[0], (len(t), 1)) for k, v in src.items() if k[0].isupper()}
        q.update(solve_legs(c, b), time=c["time"], hip=c["hip"])
        drive = load = zero
        pitch = c["lean"]
        yaw = c.get("yaw", 12 * np.sin(c["phase"]))
    for name in (
        "Hips",
        "Spine",
        "Chest",
        "UpperChest",
        "Neck",
        "Head",
        "LeftShoulder",
        "RightShoulder",
    ):
        parent = {
            "Hips": "Root",
            "Chest": "Spine",
            "Spine": "Hips",
            "UpperChest": "Chest",
            "Head": "Neck",
        }.get(name, "UpperChest")
        target = b[name][:3, :3]
        A = (
            rot("x", pitch) @ rot("y", yaw)
            if name == "Spine"
            else rot("x", -pitch * 0.58)
            if name == "Neck"
            else rot("x", zero)
        )
        original = matrix(q["Root"]) if name == "Hips" else b[parent][:3, :3]
        q[name] = quat(tr(original) @ A @ target)
    if jump:
        q["Hips"] = src["Hips"]
        q["Spine"] = quat(
            tr(matrix(q["Root"]) @ matrix(q["Hips"]))
            @ rot("x", pitch)
            @ rot("y", yaw)
            @ b["Spine"][:3, :3]
        )
    for s, side in ((1, "Left"), (-1, "Right")):
        if jump:
            if s == -1:
                goal = np.c_[
                    -0.042 + zero,
                    -0.087 + 0.381 * load - 0.28 * drive,
                    0.244 - 0.3 * load - 0.24 * drive,
                ]
            else:
                goal = np.c_[
                    0.06 + drive * 0.255,
                    -0.061 + load * 0.06 + 0.171 * drive,
                    0.256 + 0.04 * load - 0.372 * drive,
                ]
        elif "guard" in c:
            guard, recoil = c["guard"], c["recoil"]
            goal = np.c_[
                s * (-0.017 + 0.031 * guard + 0.132 * recoil * (mode == "front")),
                -0.109 + 0.215 * guard - 0.076 * recoil,
                0.235 + 0.067 * guard - 0.023 * recoil,
            ]
        else:
            swing = s * np.sin(c["phase"])
            run = mode == "run"
            goal = np.c_[
                s * (0.047 - 0.067 * swing),
                -0.254 + 0.13 * swing if run else -0.319 + 0.036 * swing,
                0.057 + (0.286 if run else 0.189) * swing,
            ]
        pole = np.c_[s * (0.41 + zero), -1 + zero, -0.65 + zero]
        if jump and s == 1:
            pole[:, 0] += 0.75 * drive
            pole[:, 1] += 1.45 * drive
        fist(q, b, side, goal, pole)
    return q


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    stage = ROOT.parent / "astraArt18/fitting/motion802"
    b = profile(*m.read(stage / m.MODEL)[1:])
    rows = []
    src = dict(np.load(OLD / "chr_atk_dual_jump.npz"))
    carriers = {
        mode: (gait(mode) if mode in ("walk", "run") else support(mode))
        for mode in ACTIONS
        if mode != "jump"
    }
    legs = {mode: solve_legs(c, b) for mode, c in carriers.items()}

    def save(stem, name, mode, q, **data):
        group, verb = ACTIONS[mode]
        key = f"chr_{group}_{stem}_{mode}"
        p = OUT / (key + ".npz")
        event = {"block": 13, "front": 13, "jump": 43}.get(mode, 0)
        np.savez(p, **q)
        v = fk(q, b)["Neck"][1] - q["hip"]
        tilt = np.degrees(np.arctan2(v[:, 2], v[:, 1]))
        if mode in ("walk", "run"):
            assert min(tilt) > 0, (key, min(tilt))
        rows.append(
            dict(
                clip=key,
                label=name + "・" + verb,
                folder="support",
                file=p.name,
                family=data.pop("family"),
                mode=mode,
                adventure=group == "adv",
                event=event,
                events=[event] if event else [],
                frames=(len(q["time"]) - 1) // 4,
                source=m.digest(p),
                lean=[float(min(tilt)), float(max(tilt))],
                **data,
            )
        )

    for mode in ACTIONS:
        q = free(
            mode,
            gait(mode, True) if mode in ("walk", "run") else carriers.get(mode),
            b,
            src,
        )
        save(
            "unarmed",
            "徒手",
            mode,
            q,
            family="unarmed",
            camera=0,
            held=None,
            template="chr_atk_dual_jump",
        )
        if mode == "jump":
            hand = fk(q, b, "Right")["RightHand"]
            print(
                "Fist contact",
                hand[1][172],
                "knuckle",
                (
                    hand[1]
                    + mv(
                        hand[0] @ b["RightHand"][:3, :3].T,
                        np.tile([-0.068, 0, 0], (len(q["time"]), 1)),
                    )
                )[172],
            )
    for r in read(ROOT / "stride2/trial.json"):
        if r["family"] != "mobile" or not r["adventure"] or r["mode"] != "run":
            continue
        key = r["clip"]
        path = ROOT / "stride2" / (key + ".npz")
        assert m.digest(path) == r["source"]
        src = dict(np.load(path))
        for mode, c in carriers.items():
            q = carry(c, legs[mode], src, b)
            save(
                key[8:-4],
                r["label"].split("・")[0],
                mode,
                q,
                family="mobile",
                camera=r["camera"],
                held=r["held"],
                source_frames=r["frames"],
                template=key,
            )
    assert len(rows) == 141
    write(OUT / "trial.json", rows)
    print("support", len(rows))


if __name__ == "__main__":
    build()
