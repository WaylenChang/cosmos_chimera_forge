"""Author the 809 one-handed attacks and unshielded guard from the fitted 808B tracks."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from motion808_shield import (
    ART,
    read,
    write,
    digest,
    rig,
    fk as fk,
    old,
    np,
    pulse,
)
from motion797_travel import solve_legs, matrix, quat, rot, tr
from scipy.spatial.transform import Rotation as R
from motion809_size import resize
from motion807_shield_check import group, legacy, json
from motion797_floor import fk as chain
from human_deformation import unit

SRC = ART / "astraArt18/fitting/motion808b"
OUT = ART / "motion809/shield"


def load():
    pins = read(SRC / "808.json")["inputs"]
    for f, p in [("studio.js", "9aee373e"), ("amemori_sumiha.glb", "c6dcc77e")]:
        assert pins[f].startswith(p) and digest(SRC / f) == pins[f]
    d, a = rig.read(SRC / "amemori_sumiha.glb")[1:]
    return d, a, rig.profile(d, a)


def sources():
    rows = {}
    for version, root in (("807b", "807"), ("808b", "808")):
        for r in read(ART / ("motion797/room" + version + "/trial.json")):
            if r["family"] == "shield":
                p = ART / ("motion" + root) / r["folder"] / r["file"]
                assert digest(p) == r["source"]
                rows[r["clip"]] = (r, p)
    return rows


step = old.phase


def geometry():
    js = (SRC / "studio.js").read_text("utf8")
    stock = {
        k: legacy.triangle(group(js, i)[2]["parts"][k])
        for k, i in (("shield", 530), ("axe", 530), ("sword", 548), ("dagger", 605))
    }
    alt = {
        k: legacy.triangle(v)
        for k, v in json.JSONDecoder()
        .raw_decode(js.split("shield794=", 1)[1])[0]
        .items()
    }
    return stock, alt


def mesh(g, r):
    stock, alt = g
    variant = r.get("variant")
    name = {"medium": "axe", "short": "dagger"}.get(variant, variant or r["held"])
    return resize(r["camera"], name, (alt if variant else stock)[name]), resize(
        530, "shield", stock["shield"]
    )


def floor(q, r, v, s):
    def low(verts, prefix):
        return (
            q[prefix + "rotation"][:, 1] @ np.unique(verts.reshape(-1, 3), axis=0).T
        ).min(1) + q[prefix + "origin"][:, 1]

    return low(v, ""), low(s, "left_") if r["shield"] else q["time"] * 0 + 1


def screen():
    g = geometry()
    for k, (r, p) in sources().items():
        q = dict(np.load(p))
        v, s = mesh(g, r)
        a, b = floor(q, r, v, s)
        if min(a.min(), b.min()) < 0.05:
            print(
                k,
                np.round([a.min(), b.min()], 4),
                a.argmin() / 4,
                b.argmin() / 4,
                flush=True,
            )
    for name, v in g[0].items():
        print(name, np.round(v.min((0, 1)), 3), np.round(v.max((0, 1)), 3))


def rotation_to(a, b):
    return R.from_quat(np.c_[np.cross(a, b), 1 + np.sum(a * b, axis=1)]).as_matrix()


def pulsebox(t, a, b, c, d):
    return step(t, a, b) - step(t, c, d)


def support(q, b, r, t):
    # Use one planted terminal geometry after either the standing or running entry.
    # Drive the trailing hip through the stride instead of swapping feet on the spot.
    dash = r.get("mode") == "run"
    mobile = r.get("mode")
    if mobile in ("roll", "jump"):
        return
    e = r["event"]
    z = t * 0
    old_pose = matrix(q["Root"]) @ matrix(q["Hips"]) @ matrix(q["Spine"])
    neutral = b["Hips"][:3, :3]
    if dash:
        lead = step(t, -10, -0.75)
        rear = lead * 0 + 1
        za = 0.727
        rear_z = za + z
        lead_z = za + 0.683 - (1 - lead) * 1.26
        base = za + 0.33
        weight = pulsebox(t, -9, -3, 5, 14)
        load = step(t, -8, 0) - step(t, 4, 12)
        hip_z = base + (0.105 * load) - 0.472 * (1 - step(t, -10, 0))
    else:
        lead = step(t, -11, -1) - step(t, 7, 18)
        rear = step(t, -e, -e + 6) - step(t, 14, 22)
        rear_z = -0.091 - 0.009 * rear
        lead_z = 0.091 + 0.492 * lead
        weight = pulsebox(t, -e, -e + 5, 14, r["frames"] - e)
        load = step(t, -11, 0) - step(t, 4, 18)
        hip_z = 0.335 * load - 0.04 * pulse(t, -e, -10, -2)
    h = np.c_[0.021 * load, 0.758 - 0.205 * load, hip_z]
    c = dict(hip=h, time=q["time"], roll=z)
    for side, y, front, w in ((1, 0.111, lead_z, lead), (-1, 0.024, rear_z, rear)):
        c[str(side)] = np.c_[
            side * (0.152 + 0.024 * w), 0.145 + 4 * y * w * (1 - w), front
        ]
        c["foot" + str(side)] = rot("y", side * (12 + 6 * w))
    legs = solve_legs(c, b)
    legs.update(
        hip=h,
        Hips=quat(tr(matrix(q["Root"])) @ neutral),
        Spine=quat(neutral.T @ old_pose),
    )
    old.blend(q, legs, weight)


def momentum(t, length, heavy, short):
    # Effective rotational inertia about the shoulder increases as the forearm unfolds.
    # Integrate a positive torque ramp into angular momentum, then omega = L / I.
    u = np.clip((t + 7) / 7, 0, 1)
    reach = 0.32 + 0.052 * u + length * (0.68 + 0.32 * u)
    inertia = 0.024 + (0.61 if heavy else 0.37 if short else 0.46) * reach**2
    angular_momentum = (
        0.09 + (0.19 if heavy else 0.28) * u + u ** (2.85 if short else 2.42)
    )
    omega = angular_momentum / inertia
    active = (t >= -7) & (t <= 0)
    area = np.cumsum(
        np.where(active[1:] & active[:-1], (omega[1:] + omega[:-1]) * 0.5, 0)
    )
    return np.r_[0, area] / area[-1]


def set_arm(q, b, yaw, elev, bend, byaw, belev, roll, w):
    # Elbow lies below and outside the shoulder-to-hand ray. Even at extension,
    # retain a small positive flexion so the hinge never flips through straight.
    n = chain(q, b, "Right")
    upper = (rot("y", yaw - bend * 0.36) @ rot("x", -elev + bend * 0.93))[:, :, 2]
    fore = (rot("y", yaw + bend * 0.36) @ rot("x", -elev - bend * 0.93))[:, :, 2]
    axis = -upper
    plane = unit(np.cross(fore, axis))
    up = np.stack([axis, plane, np.cross(axis, plane)], axis=2)
    tool = rot("y", byaw) @ rot("x", -belev) @ rot("z", roll) @ rot("x", 90)
    hand = tool @ q["mount"][:3, :3].T
    local = b["RightHand"][:3, :3].T @ (
        b["RightHand"][:3, 3] - b["RightLowerArm"][:3, 3]
    )
    lo = rotation_to(hand @ unit(local), fore) @ hand @ b["RightHand"][:3, :3].T
    parent = n["RightShoulder"][0]
    goal = {}
    for name, world in [
        ("RightUpperArm", up @ b["RightUpperArm"][:3, :3]),
        ("RightLowerArm", lo @ b["RightLowerArm"][:3, :3]),
        ("RightHand", hand),
    ]:
        goal[name] = quat(tr(parent) @ world)
        parent = world
    old.blend(q, goal, w)


def strike(q, b, r, t, head):
    name = r.get("baseClip", r["clip"])
    sweep = name.endswith(("_sweep", "_dash"))
    jump = name.endswith("_jump")
    short = r.get("variant") in ("short", "wand") or r["held"] == "dagger"
    axe = r["held"] == "axe" or r.get("variant") in ("medium", "hammer")
    length = head[:, :, 1].max()
    support(q, b, r, t)
    s = chain(q, b, "Right")["RightUpperArm"][1]
    e = 4 * r["event"]
    # Aim the shaft at the centre of the target, accounting for the palm offset.
    roll = 78 if sweep else 1
    offset = rot("z", roll) @ rot("x", 90) @ q["mount"][:3, :3].T @ q["mount"][:3, 3]
    aim = np.degrees(np.arctan2(-s[e, 0] - offset[0], 0.372 + length))
    u = momentum(t, length, axe, short)
    load = 1 - u
    give = step(t, 0, 1.15)
    carry = step(t, 1.15, 7.5)
    recover = step(t, 7.5, 13)
    bend = (
        1.5 + (11 if sweep else 20) * load + (0.8 if axe else 6) * carry + 15 * recover
    )
    if sweep:
        yaw = aim - 78 * load + 1.7 * give + (38 if axe else 28) * carry
        elev = -2 - 13 * load - 15 * carry
        byaw = aim - 103 * load + 2.1 * give + 43 * carry
        belev = -2 - 9 * load - 9 * carry
        twist = roll - 20 * load - 14 * carry
    else:
        yaw = aim - 23 * load - (7 if axe else 12) * carry
        elev = 55 * load - 1.4 * give - (18 if jump else 23) * carry
        byaw = aim - 18 * load + 3 * carry
        belev = (
            102 * load
            - 1.8 * give
            - (16 if jump and axe else 19 if axe else 22 if jump else 29) * carry
        )
        twist = roll + 9 * load + 5 * carry
    w = pulsebox(t, -11 if r.get("mode") != "roll" else -9.5, -5.5, 5.5, 13)
    set_arm(q, b, yaw, elev, bend, byaw, belev, twist, w)
    if sweep and r["shield"]:
        na = chain(q, b, "Left")
        clear = rot("y", 32 * pulsebox(t, 0, 4, 9, 14))
        q["LeftUpperArm"] = quat(
            tr(na["LeftShoulder"][0]) @ clear @ na["LeftUpperArm"][0]
        )


def guard(q, b, r, t):
    f = q["time"] * 30
    w = pulsebox(f, 0, 8, r["frames"] - 10, r["frames"])
    start = step(t, -5, 0)
    strike = step(t, 0, 3) - step(t, 4, 12) if r["event"] else f * 0
    redirect = start - step(t, 0, 6) if r["mode"] == "parry" else f * 0
    # Present the lower third of the blade diagonally across the breastbone.
    yaw = 0 * f - 8 + 8 * redirect
    set_arm(
        q,
        b,
        yaw,
        -18 - 5 * strike,
        35 + 8 * strike,
        62 + 3 * redirect - 5 * strike,
        22 + 8 * strike - 5 * redirect,
        7 + 7 * redirect,
        w,
    )
    if r["mode"] == "parry":
        # Pull the free hand clear as the torso deflects the blow.
        na = chain(q, b, "Left")
        clear = rot("y", 28 * pulsebox(t, -6, -1, 6, 12))
        q["LeftUpperArm"] = quat(
            tr(na["LeftShoulder"][0]) @ clear @ na["LeftUpperArm"][0]
        )


def repair_roll(q, b, r):
    if not r["shield"]:
        return
    t = q["time"] * 30
    n = chain(q, b, "Left")
    parent = n["LeftShoulder"][0]
    reach = n["LeftHand"][1] - n["LeftUpperArm"][1]
    axis = unit(np.cross(reach, [0, 1, 0]))
    d = R.from_rotvec(
        axis * np.radians(13 * pulse(t, 8, 15.5, 23))[:, None]
    ).as_matrix()
    q["LeftUpperArm"] = quat(tr(parent) @ d @ n["LeftUpperArm"][0])
    q["LeftHand"] = quat(tr(n["LeftLowerArm"][0]) @ tr(d) @ n["LeftHand"][0])


def make(r, path, b, v):
    q = dict(np.load(path))
    t = np.arange(len(q["time"])) / 4 - r["event"]
    if r["clip"].startswith("chr_def_"):
        guard(q, b, r, t)
    else:
        strike(q, b, r, t, v)
        if r.get("mode") == "roll":
            repair_roll(q, b, r)
    for side, prefix in (("Right", ""), ("Left", "left_")):
        mat, pt = chain(q, b, side)[side + "Hand"]
        q[prefix + "rotation"] = mat @ q[prefix + "mount"][:3, :3]
        q[prefix + "origin"] = pt + mat @ q[prefix + "mount"][:3, 3]
    return q


def metrics(q, b, r, v, s):
    e = r["event"] or 20
    n = chain(q, b, "Right")
    arm, elbow, hand = [n["Right" + k][1] for k in ("UpperArm", "LowerArm", "Hand")]
    a = unit(elbow - arm)
    fore = unit(hand - elbow)
    tool = q["rotation"][:, :, 1]
    tip = q["origin"] + tool * v[:, :, 1].max()
    floor1, floor2 = floor(q, r, v, s)

    def angle(x, y):
        return np.rad2deg(np.arccos((x * y).sum(1).clip(-1, 1)))[e * 4]

    velocity = np.diff(tip[::4], axis=0) * 30
    speed = np.linalg.norm(velocity, axis=1)
    jumps = {
        k: np.degrees((R.from_quat(m[:-1]).inv() * R.from_quat(m[1:])).magnitude())
        for k, m in q.items()
        if k[0].isupper()
    }
    peak = max(jumps, key=lambda k: jumps[k].max())
    return dict(
        aim=tip[4 * e].tolist(),
        elbow=angle(a, fore),
        line=angle(fore, tool),
        incoming=velocity[e - 1].tolist(),
        speed=speed[e - 8 : e + 7].tolist(),
        peakSpeed=float(speed.max()),
        speedTick=int(speed.argmax() + 1),
        step=float(jumps[peak].max()),
        bone=peak,
        stepTick=jumps[peak].argmax() / 4,
        floor=[float(floor1.min()), float(floor2.min())],
        floorTick=[floor1.argmin() / 4, floor2.argmin() / 4],
    )


def relevant(r):
    k = r["clip"]
    return (k.startswith("chr_atk_") and "_spin" not in k) or (
        k.startswith("chr_def_") and not r["shield"]
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d, a, b = load()
    g = geometry()
    rows = []
    checks = {}
    for k, (r, path) in sources().items():
        if not relevant(r):
            continue
        v, s = mesh(g, r)
        q = make(r, path, b, v)
        m = metrics(q, b, r, v, s)
        p = OUT / r["file"]
        np.savez(p, **q)
        rows.append(dict(r, source=digest(p), folder="shield"))
        checks[k] = dict(m, source=rows[-1]["source"], control=r["source"])
        print(
            k[4:],
            np.round(m["aim"], 2),
            round(m["elbow"], 1),
            round(m["line"], 1),
            np.round(m["speed"][5:10], 1),
            m["speedTick"],
            m["bone"],
            round(float(m["step"]), 2),
            m["stepTick"],
            np.round(m["floor"], 3),
            m["floorTick"],
            flush=True,
        )
    write(OUT / "checks.json", checks)
    write(OUT / "trial.json", rows)


def controls_before_rolls():
    control = sources()
    for stem in ("sword_shield_guard", "axe_1h"):
        k = "chr_adv_" + stem + "_roll"
        p = OUT / "before-extra-rolls" / (k + ".npz")
        row = next(r for r in read(OUT / "trial.json") if r["clip"] == k)
        control[k] = dict(row, file=p.name, source=digest(p)), p
    return control


if __name__ == "__main__":
    from motion809_shield_carry import carry

    main()
    carry()
