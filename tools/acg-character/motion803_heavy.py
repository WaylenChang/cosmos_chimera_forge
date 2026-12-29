"""Author Amemori heavy actions from the pinned 802 rig, mounts and lower tracks."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion797_stage import FITTING
from motion801_heavy import (
    ROOT,
    m,
    profile,
    write,
    group,
    hull,
    fk,
    tr,
    mv,
    matrix,
    quat,
    rot,
    looks,
    retime,
    transform,
    step,
    curve,
    LOWER,
    SIDES,
    summarize,
)
from motion797_travel import solve_legs, HEAVY
from human_deformation import unit

BASE = FITTING / "motion802"
OUT = ROOT.parent / "motion803/heavy"
NAMES = dict(zip(HEAVY, ["大劍", "重錘", "長斧", "長槍", "法杖", "鐮刀"]))
# Grip locations are in the mounted model's shaft coordinates. A head-heavy
# balance estimate leaves space below the ferrule for the guiding fingers.
BALANCE = {"hammer": 0.175, "axe": 0.151}
REAR = -0.144


def readclip(k):
    c = clips[k]
    q = {}
    for ch in c["channels"]:
        s = c["samplers"][ch["sampler"]]
        name = d["nodes"][ch["target"]["node"]]["name"]
        path = ch["target"]["path"]
        if k == "chr_walk" and (
            name not in LOWER or (path != "rotation" and name != "Hips")
        ):
            continue
        if path == "translation":
            name = "hip"
        q[name] = a(s["output"]).astype(float)
        q["time"] = a(s["input"]).ravel().astype(float)
    if k != "chr_walk":
        obj = kit[menu[k]["camera"]]["tracks"][k]
        pose = np.array(obj["pose"])
        if len(pose) == 2 * len(q["time"]) - 1:
            pose = pose[::2]
        assert len(pose) == len(q["time"])
        q.update(origin=pose[:, :3], rotation=matrix(pose[:, 3:]))
    q["time"] = np.arange(len(q["time"])) / (30 if k == "chr_walk" else 120)
    return q


def align(x, y):
    x, y = unit(x), unit(y)
    return R.from_quat(np.c_[np.cross(x, y), 1 + (x * y).sum(1)]).as_matrix()


def basis(x, y):
    z = unit(x)
    normal = unit(np.cross(x, y))
    return np.stack([normal, np.cross(z, normal), z], axis=-1)


def lengths(x):
    return np.linalg.norm(x, axis=1, keepdims=True)


def place(q, slide, change, offset, floor=None, steer=None):
    # Keep both clamps on the same rigid shaft. Transport the old elbow plane
    # along the changed reach and solve both joints without scaling the bones.
    axis = q["rotation"][:, :, 1]
    q["rotation"] = change @ q["rotation"]
    original = q["origin"]
    o = original + offset
    arms = {}
    for s in SIDES:
        pose = fk(q, b, s)
        (_, A), (_, E), (_, W) = [pose[s + j] for j in ("UpperArm", "LowerArm", "Hand")]
        local = mv(
            change, W - original + (axis * slide[:, None] if s == "Right" else 0)
        )
        arms[s] = pose, A, E, W, local
    for _ in range(40):
        for pose, A, E, W, local in arms.values():
            r = o + local - A
            cap = np.maximum(0.349, lengths(W - A))
            o -= unit(r) * np.maximum(0, lengths(r) - cap)
        if floor is not None:
            o[:, 1] = np.maximum(o[:, 1], floor)
    q["origin"] = o
    for s, (pose, A, E, W, local) in arms.items():
        new = o + local
        D = new - A
        L = lengths(D)
        u, v = lengths(E - A), lengths(W - E)
        assert np.min(u + v - L) > 0, (s, np.min(u + v - L))
        pole = mv(align(W - A, D), E - A)
        pole = unit(pole - unit(D) * (pole * unit(D)).sum(1, keepdims=True))
        if steer is not None:
            # Swivel around the reach axis without crossing the elbow plane.
            H = change @ pose[s + "Hand"][0] @ b[s + "Hand"][:3, :3].T
            aim = H[:, :, 0] * (-1 if s == "Left" else 1)
            amount = np.sum(unit(D) * np.cross(pole, aim), axis=1) * steer
            pole = mv(R.from_rotvec(unit(D) * amount[:, None]).as_matrix(), pole)
        reach = (u * u + L * L - v * v) / (2 * L)
        elbow = A + reach * unit(D) + pole * np.sqrt(u * u - reach * reach)
        C, U, F, H = [
            pose[s + j][0] for j in ("Shoulder", "UpperArm", "LowerArm", "Hand")
        ]
        turn = basis(elbow - A, new - elbow) @ tr(basis(E - A, W - E))
        fore = align(mv(turn, W - E), new - elbow) @ turn @ F
        q[s + "UpperArm"] = quat(tr(C) @ turn @ U)
        q[s + "LowerArm"] = quat(tr(turn @ U) @ fore)
        q[s + "Hand"] = quat(tr(fore) @ change @ H)
        assert np.max(lengths(fk(q, b, s)[s + "Hand"][1] - new)) < 1e-6


def lean(q):
    x = fk(q, b)["Neck"][1] - q["hip"]
    return np.degrees(np.arctan2(x[:, 2], x[:, 1]))


def carry(q, r, v):
    t = q["time"] * 30
    w = r["held"]
    mode = r.get("mode")
    run = mode == "run" or r["clip"].endswith("_dash")
    dash = run and not r["adventure"]
    target = (24 if run else 17) + 1.5 * np.sin(4 * np.pi * t / (22 if run else 36))
    gain = 1 - step(t, 14, 25) if dash else np.ones_like(t)
    if w == "spear":
        target -= 5
    # Preserve the working end heading as weight moves onto the lead foot.
    pitch = (target - lean(q)) * gain * (1.29 if w != "spear" else 1.12)
    transform(q, b, rot("x", pitch))
    looks(q, b, 0 * t, -0.88 * pitch)
    blade = w in ("sword", "blade")
    # Share the carry pitch with the arms. Fully counter-rotating a long
    # handle would pull the right elbow into the trunk.
    counter = 1 if blade or w == "spear" else 0.4 if w in BALANCE else 0.13
    change = rot("x", -pitch * counter)
    o = q["origin"]
    shoulder = (
        fk(q, b, "Left")["LeftUpperArm"][1] + fk(q, b, "Right")["RightUpperArm"][1]
    ) / 2
    grip = shoulder + mv(change, o - shoulder)
    if w != "spear":
        chest = fk(q, b)["UpperChest"][0] @ b["UpperChest"][:3, :3].T
        shift = [-0.132, 0, 0.034] if blade else [-0.04, 0, 0.01]
        grip += (chest @ np.array(shift)) * gain[:, None]
    slide = 0 * t
    if w in BALANCE:
        slide = (BALANCE[w] - REAR) * (
            1 - step(t, 20, 31) + step(t, 35, 48) if dash else np.ones_like(t)
        )
        grip -= mv(change, q["rotation"][:, :, 1]) * (0.49 * slide[:, None])
    if w in ("sword", "blade"):
        grip += np.array([0.018, 0, -0.071]) * gain[:, None]
        change = (
            change
            @ R.from_rotvec(
                q["rotation"][:, :, 1] * np.radians(-43 * gain)[:, None]
            ).as_matrix()
        )
        M = change @ q["rotation"]
        # Incline about the handle as the shoulder rises. Constrain the actual
        # lowest blade vertex rather than a fixed nominal length.
        axis = M[:, :, 1]
        down = unit(np.c_[axis[:, 2], 0 * t, -axis[:, 0]])
        lo = np.zeros_like(t)
        hi = np.full_like(t, 1.48)
        for _ in range(25):
            mid = (lo + hi) * 0.5
            R0 = R.from_rotvec(down * mid[:, None]).as_matrix()
            low = grip[:, 1] + ((R0 @ M)[:, 1] @ v.T).min(1)
            lo, hi = np.where(low > 0.001, mid, lo), np.where(low > 0.001, hi, mid)
        for _ in range(4):
            trial = dict(q)
            A = R.from_rotvec(down * (gain * lo)[:, None]).as_matrix() @ change
            place(trial, slide, A, grip - o)
            low = trial["origin"][:, 1] + (trial["rotation"][:, 1] @ v.T).min(1)
            slope = np.sqrt(
                np.maximum(0.055, 1.038**2 - (low - trial["origin"][:, 1]) ** 2)
            )
            lo += gain * np.clip((low - 0.001) / slope, -0.15, 0.15)
        change = R.from_rotvec(down * (gain * lo)[:, None]).as_matrix() @ change
    floor = 0.001 - ((change @ q["rotation"])[:, 1] @ v.T).min(1)
    if w in BALANCE and dash:
        place(
            q,
            slide * (1 - step(t, 31, 34)),
            change,
            grip
            - o
            + mv(change, q["rotation"][:, :, 1])
            * (0.49 * slide[:, None])
            * step(t, 31, 34)[:, None],
            floor,
        )
        support(q, slide * step(t, 31, 34), w, v, 0.6)
    else:
        place(
            q,
            slide,
            change,
            grip - o,
            floor,
            0.5 * gain if w in ("sword", "blade") else None,
        )


def support(q, slide, w, v, mix=0.76, front=0.232):
    pose = fk(q, b)
    U, o = pose["UpperChest"]
    axis = q["rotation"][:, :, 1]
    weight = slide / (BALANCE[w] - REAR)
    # Tip the shaft across the chest when the hands separate. At full
    # extension the existing two-hand strike pose is retained exactly.
    delta = U @ b["UpperChest"][:3, :3].T
    guide = mv(tr(delta), axis)
    guide[:, 0] -= (1.2 * mix) * weight
    guide[:, 2] *= 1 - 0.72 * mix * weight
    change = align(axis, mv(delta, unit(guide)))
    middle = q["origin"] - 0.212 * axis
    near = np.c_[0 * weight, 0.035 + 0 * weight, front + 0 * weight]
    target = o + mv(delta, near)
    center = middle + (target - middle) * (0.76 * weight[:, None])
    new_origin = center + mv(change, axis) * (0.212 - 0.50 * slide[:, None])
    floor = -((change @ q["rotation"])[:, 1] @ v.T).min(1)
    place(q, slide, change, new_origin - q["origin"], floor)


def grip(q, r, v):
    t = q["time"] * 30
    w = r["held"]
    e = r["event"]
    # A continuous spin stays extended across the loop seam. The recovery
    # starts only after the final impact, before raising the head again.
    if "whirlwind" in r["clip"]:
        f = t + {"start": 0, "loop": 54, "finish": 108}.get(r["clip"].split("_")[-1], 0)
        load = 1 - step(f, 14, 30) + step(f, 148, 160)
    elif r.get("adventure"):
        load = np.ones_like(t)
    else:
        # Wait until the planted knee starts to clear the shaft.
        recovery = {"jump": 8, "roll": 6}.get(r.get("mode"), 2)
        load = 1 - step(t, e - 13, e - 1) + step(t, e + recovery, e + recovery + 10)
    slide = (BALANCE[w] - REAR) * load
    support(
        q,
        slide,
        w,
        v,
        0.56 if r.get("mode") == "roll" or "whirlwind" in r["clip"] else 0.74,
    )


def charge(q, r):
    # Hold the loaded stance while the torso winds, then release the stored
    # travel before the original first event. Subsequent loops stay untouched.
    k = r["clip"]
    if k.endswith(("_loop", "_finish")):
        return q
    spear = r["held"] == "spear"
    t = q["time"] * 30
    stop = 14 if spear else 52
    u = curve(
        t.clip(0, stop),
        {0: 0, 5: 3, 10: 4, 12: 8, 14: 14}
        if spear
        else {0: 0, 10: 7, 20: 9, 25: 10, 34: 20, 46: 44, 52: 52},
    )
    u = np.where(t >= stop, t, u)
    out = retime(q, u, t)
    weight = step(t, 0, 8 if spear else 16) - step(
        t, 10 if spear else 23, 14 if spear else 36
    )
    transform(out, b, rot("y", -12 * weight) @ rot("x", 8 * weight))
    looks(out, b, 10 * weight, -6 * weight)
    return out


def brace(q, action):
    # Distinct held guard, impact in guard and unguarded recoil. Both feet
    # remain on the same ground targets through the weight transfer.
    n = {"guard": 48, "block": 38, "front": 45}[action]
    t = np.arange(4 * n + 1) / 4
    z = t * 0
    pulse = np.sin(2 * np.pi * t / n) ** 2
    if action == "guard":
        load = step(t, 0, 12) - step(t, 35, 48)
        shock = z
        event = 0
    elif action == "block":
        load = np.ones_like(t)
        shock = curve(
            t, {0: 0, 10: 0, 12: 0.16, 15: 1, 18: 0.96, 24: 0.44, 32: 0, 38: 0}
        )
        event = 12
    else:
        load = z
        shock = curve(
            t, {0: 0, 8: 0, 10: 0.22, 13: 1, 18: 0.82, 28: 0.35, 39: 0, 45: 0}
        )
        event = 10
    bare = action == "front"
    out = retime(q, 0.55 * pulse, t)
    hip = np.c_[
        0.022 * load - 0.04 * shock,
        0.78 - 0.07 * load - 0.065 * shock - 0.006 * pulse,
        0.03 * load - (0.103 if bare else 0.067) * shock,
    ]
    c = dict(hip=hip, roll=z, time=t / 30)
    for s in [1, -1]:
        c[str(s)] = np.c_[z + s * 0.156, z + 0.145, z + s * 0.17]
        c["foot" + str(s)] = rot("y", z + s * 12)
    lower = solve_legs(c, b)
    lower.update(hip=hip, Hips=out["Hips"], Root=out["Root"])
    pitch = 7 * load - (22 if bare else 11) * shock
    yaw = -13 * load + (25 if bare else 7) * shock
    bank = 9 * load - (12 if bare else 5) * shock
    transform(out, b, rot("z", bank) @ rot("y", yaw) @ rot("x", pitch), lower)
    looks(out, b, -0.7 * yaw, -0.45 * pitch)
    return out, event, load, shock


def build():
    global d, a, clips, kit, menu, b
    assert m.digest(BASE / m.MODEL).startswith("b5c0cbb4")
    assert m.digest(BASE / "studio.js").startswith("d02e1056")
    _, d, a = m.read(BASE / m.MODEL)
    b = profile(d, a)
    js = (BASE / "studio.js").read_text("utf8")
    clips = {k["name"]: k for k in d["animations"]}
    menu = json.JSONDecoder().raw_decode(
        js, js.index("const combat794=") + len("const combat794=")
    )[0]
    kit = {
        k: group(js, k)[2]
        for k in set(r["camera"] for r in menu.values() if r["family"] == "heavy")
    }
    OUT.mkdir(exist_ok=True, parents=True)
    rows = []
    audit = []

    def row(k):
        c = clips[k]
        g = menu[k]
        obj = kit[g["camera"]]["tracks"][k]
        ev = c.get("extras", {}).get("events30", [])
        return dict(
            g,
            clip=k,
            held=obj["held"],
            template=k,
            events=ev,
            event=ev[-1] if ev else 0,
        )

    def mesh(r):
        return hull(kit[r["camera"]]["parts"][r["held"]])

    def save(q, r):
        k = r["clip"]
        p = OUT / (k + ".npz")
        assert all(np.isfinite(x).all() for x in q.values())
        assert np.allclose(q["time"], np.arange(len(q["time"])) / 120)
        np.savez(p, **q)
        r.update(
            folder="heavy",
            source=m.digest(p),
            file=p.name,
            frames=(len(q["time"]) - 1) // 4,
        )
        rows.append(r)
        summary = summarize(
            q, b, dict(r, events=[]) if r["event"] == r["frames"] else r, mesh(r)
        )
        station = mv(
            tr(q["rotation"]), fk(q, b, "Right")["RightHand"][1] - q["origin"]
        )[:, 1]
        height = q["origin"][:, 1] + (q["rotation"][:, 1] @ mesh(r).T).min(1)
        summary.update(
            lean_range_deg=[lean(q).min(), lean(q).max()],
            front_hand_m=[station[0], station[r["event"] * 4], station[-1]],
            floor_max_m=height.max(),
        )
        audit.append(summary)
        print(
            k,
            *np.round(
                [
                    height.min(),
                    height.max(),
                    lean(q).min(),
                    lean(q).max(),
                    *summary["front_hand_m"],
                ],
                3,
            ),
            summary["largest_quarter_step"][0],
            round(summary["largest_quarter_step"][1], 1),
            flush=True,
        )

    walk = readclip("chr_walk")
    t = np.arange(145) / 4
    lower = retime(walk, t * 32 / 36, t)
    for weapon in HEAVY:
        run = "chr_adv_" + weapon + "_run"
        source = readclip(run)
        for mode in ["run", "walk"]:
            r = row(run)
            if mode == "walk":
                r.update(
                    clip="chr_adv_" + weapon + "_walk",
                    mode="walk",
                    label=NAMES[weapon] + "持武行走",
                )
                q = retime(source, t * 22 / 36, t)
                transform(q, b, rot("x", 0 * t), lower)
            else:
                q = {k: v.copy() for k, v in source.items()}
            carry(q, r, mesh(r))
            save(q, r)
        sweep = "chr_atk_" + weapon + "_sweep"
        for action, label in [
            ("guard", "防禦架勢"),
            ("block", "格擋"),
            ("front", "正面受擊"),
        ]:
            r = row(sweep)
            q, event, load, shock = brace(readclip(sweep), action)
            r.update(
                clip=("chr_hit_" if action == "front" else "chr_def_")
                + weapon
                + "_"
                + action,
                mode="hit" if action == "front" else action,
                adventure=False,
                event=event,
                events=[event] if event else [],
                label=NAMES[weapon] + label,
            )
            if r["held"] in BALANCE:
                grip(q, dict(r, adventure=True), mesh(r))
            # Bring the grip forward and up on defense. On a direct hit the
            # weapon arm drops independently of the torso's recoil.
            pivot = fk(q, b, "Left")["LeftHand"][1]
            A = rot("z", 12 * load - 6 * shock) @ rot("x", 10 * load + 14 * shock)
            push = np.c_[
                0.018 * load, 0.069 * load - 0.045 * shock, 0.027 * load - 0.022 * shock
            ]
            place(
                q,
                load * 0,
                A,
                push + mv(A, q["origin"] - pivot) - (q["origin"] - pivot),
            )
            save(q, r)
    for k, entry in menu.items():
        if entry["family"] != "heavy" or k.endswith("_run"):
            continue
        r = row(k)
        if "whirlwind" in k:
            q = charge(readclip(k), r)
            if r["held"] in BALANCE:
                grip(q, r, mesh(r))
        elif k.endswith("_dash") or k == "chr_atk_dash":
            q = readclip(k)
            carry(q, r, mesh(r))
        elif r["held"] in BALANCE:
            q = readclip(k)
            grip(q, r, mesh(r))
        else:
            continue
        save(q, r)
    assert len(rows) == len({r["clip"] for r in rows})
    write(OUT / "audit.json", audit)
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    build()
