"""812. Use 811 native clips, mount transforms and event clocks for short weapons."""

import json
from scipy.ndimage import gaussian_filter1d
from motion810_blades import (
    HANDS,
    HOME,
    OUT,
    STAGE,
    Weapons,
    align_arm,
    base,
    m,
    mount,
    np,
    read,
    write,
    world,
    unpack,
    matrix,
    mv,
    rot,
    quat,
    tr,
    swing,
    mix,
    unit,
)
from motion810_grips import pose
from motion797_travel import solve_legs
from motion809_dual import FULL, SEGMENTS
import motion807_heavy as h

SRC = STAGE.with_name("motion811")
DEST = HOME.with_name("motion812") / "blades"
PROOF = OUT.with_name("room810f")


class Rig(Weapons):
    def __init__(self):
        pins = read(SRC / "811.json")["inputs"]
        for file, pre in [(m.MODEL, "1539d3a3"), ("studio.js", "7d6ec5ee")]:
            assert pins[file].startswith(pre) and m.digest(SRC / file) == pins[file]
        self.js = (SRC / "studio.js").read_text("utf8")
        self.dual = base.catalog(self.js, "paired794")[2]
        self.single = json.JSONDecoder().raw_decode(self.js.split("shield794=", 1)[1])[
            0
        ]
        _, self.doc, self.a = m.read(SRC / m.MODEL)
        self.clips = {c["name"]: c for c in self.doc["animations"]}
        self.b = h.b = base.profile(self.doc, self.a)
        self.menu = {
            k: v
            for k, v in read(PROOF / "menu.json")["actions"].items()
            if v["family"] in ("shield", "dual")
        }
        self.old = {r["clip"]: r for r in read(PROOF / "trial.json")}
        for stem, tag in [("sword_1h", 548), ("dagger_wand_1h", 605), ("axe_1h", 530)]:
            for mode in ["block", "idle"]:
                k = "chr_wpn_" + stem + "_" + mode
                self.menu[k] = dict(stem=stem, camera=tag, family="shield", mode=mode)

    def source(self, k):
        c = self.clips[k]
        q = pose(self.doc, self.a, c)
        n = round(q["time"][-1] * 30)
        assert np.allclose(q["time"], np.arange(4 * n + 1) / 120), k
        q["time"] = np.arange(4 * n + 1) / 120
        row = self.menu[k]
        t = self.kit(row["camera"])["tracks"][k]
        for side, p in HANDS:
            if p + "mount" in t:
                q[p + "mount"] = np.array(t[p + "mount"]).reshape(4, 4).T
                mount(q, self.b, side, p)
        events = c.get("extras", {}).get("events30", [])
        r = dict(
            row,
            clip=k,
            folder=DEST.name,
            file=k + ".npz",
            template=k,
            frames=n,
            events=events,
            held=t["held"],
            event=events[0] if events else self.old.get(k, {}).get("event", 0),
            shield=row["stem"] in ("axe_1h", "sword_shield_guard"),
        )
        if row["family"] == "dual":
            r["sides"] = self.old.get(k, {}).get("sides", [])
        return q, r


def ease(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x**3 * (10 - 15 * x + 6 * x * x)


def blend(q, k, M, w):
    A = matrix(q[k])
    q[k] = quat(mix(M @ tr(A), w) @ A)


def guard(q, r, rig):
    # The full sword is longer than the shoulder and arm combined. Present
    # the right shoulder by turning the chest. Preserve the world sternum
    # projection and solve the actual sword midpoint in the shoulder plane.
    t = q["time"] * 30
    e = r["event"] or r["frames"] // 2
    hold = r["mode"] == "guard"
    w = ease(t, 0, 9 if hold else e - 1) * (
        1 - ease(t, r["frames"] - 10 if hold else e + 3, r["frames"])
    )
    b = rig.b
    W = world(q, b)
    sword = r["held"] == "sword"
    dual = r["family"] == "dual"
    if sword or dual:
        A = W["UpperChest"][0] @ b["UpperChest"][:3, :3].T
        turn = mix(
            rot("y", (-29 if sword else 0) + 0 * t) @ rot("x", 8 + 0 * t) @ tr(A), w
        )
        for key, parent in [
            ("Spine", "Hips"),
            ("Chest", "Spine"),
            ("UpperChest", "Chest"),
            ("Neck", "UpperChest"),
        ]:
            old = W[key][0]
            new = (
                mix(
                    turn,
                    0 * t + dict(Spine=0.46, Chest=0.77, UpperChest=1, Neck=0)[key],
                )
                @ old
            )
            q[key] = quat(tr(W[parent][0]) @ new)
            W[key] = new, W[key][1]
        W = world(q, b)
        mount(q, b, "Right", "")
        if dual:
            mount(q, b, "Left", "left_")
    chest = 0.4 * W["Chest"][1] + 0.6 * W["Neck"][1]
    plane = W["UpperChest"][0] @ b["UpperChest"][:3, :3].T
    if not dual:
        # The empty hand covers the floating ribs below the weapon path.
        # Carry its bend and knuckles as one unit with the chest.
        shelter = ease(t, 0, min(e - 2, 7)) * (
            1 - ease(t, max(e + 5, r["frames"] - 14), r["frames"])
        )
        u, a, hnd = [W["Left" + j][1] for j in ("UpperArm", "LowerArm", "Hand")]
        up = swing(a - u, plane @ [0.09, -0.154, 0.042]) @ W["LeftUpperArm"][0]
        down = swing(hnd - a, plane @ [-0.017, -0.096, 0.16]) @ W["LeftLowerArm"][0]
        blend(q, "LeftUpperArm", tr(W["LeftShoulder"][0]) @ up, shelter)
        blend(q, "LeftLowerArm", tr(up) @ down, shelter)
    report = []
    recoil = 0 * t if hold else ease(t, e, e + 3) - ease(t, e + 3, e + 10)
    for s, p in HANDS if dual else HANDS[:1]:
        sign = 1 if s == "Right" else -1
        A = q[p + "rotation"]
        P = q[p + "origin"]
        v = unpack(rig.part(r, s)["position"])[:, 1]
        mid = (v.min() + v.max()) / 2
        depth = 0.25 if sword else (0.365 if sign == 1 else 0.284) if dual else 0.303
        angle = np.deg2rad(4 if sword else 36)
        aim = plane @ [sign * np.cos(angle), np.sin(angle), 0]
        total = swing(A[:, :, 1], aim)
        C = mix(total, w)
        center = chest + np.c_[0 * t, 0 * t, depth - 0.022 * recoil]
        wrist = W[s + "Hand"][1]
        goal = center - aim * mid + mv(total, wrist - P)
        goal = wrist + w[:, None] * (goal - wrist)
        U = W[s + "UpperArm"][1]
        v = goal - U
        reach = np.linalg.norm(v, axis=1)
        limit = np.maximum(0.367, np.linalg.norm(wrist - U, axis=1))
        goal = U + unit(v) * np.minimum(reach, limit)[:, None]
        align_arm(q, W, s, goal, C)
        if dual and s == "Left" and r["mode"] == "parry":
            # Swing the elbow outward on its reach circle. No change
            # to wrist orientation, position or blade trajectory.
            V = world(q, b)
            joint, up, lo, palm = [
                V[s + j][0] for j in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            ]
            axis = unit(goal - U)
            arm = V[s + "LowerArm"][1] - U
            pole = plane @ [1, -0.95, 0.06]
            A = h.basis(axis, pole) @ tr(h.basis(axis, arm))
            B = mix(A, ease(t, 2, 8) * (1 - ease(t, 20, 30)))
            q[s + "UpperArm"] = quat(tr(joint) @ B @ up)
            q[s + "LowerArm"] = quat(tr(up) @ lo)
            q[s + "Hand"] = quat(tr(B @ lo) @ palm)
        mount(q, b, s, p)
        axis = q[p + "rotation"][:, :, 1]
        D = q[p + "origin"] + mid * axis - chest
        mask = w > 0.999999
        report.append(
            dict(
                side=s,
                tick=e,
                offset_mm=(D[4 * e] * 1000).round(4).tolist(),
                max_xy_mm=float(1e3 * np.max(np.linalg.norm(D[mask, :2], axis=1))),
                max_normal_dot=float(
                    np.max(np.abs((axis * plane[:, :, 2]).sum(1)[mask]))
                ),
                reach=float(reach[mask].max()),
            )
        )
    return report


def legs(q, r, rig):
    k = r["clip"]
    t = q["time"] * 30
    dash = "dash" in k
    dual = r["family"] == "dual"
    jump = "_jump" in k
    roll = "_roll" in k
    e, end = r["events"][0], r["events"][-1]
    b = rig.b
    start = 1 if r.get("sides", ["Right"])[0] == "Right" else -1
    sign = start if dash else -start if dual and not (roll or jump) else 1
    if dash and dual:
        # Take the entire opposite gait cycle, including pelvic roll.
        other = (
            k.replace("dash_r", "dash_l")
            if start == 1
            else k.replace("dash_l", "dash_r")
        )
        alt, _ = rig.source(other)
        before = matrix(q["Hips"]) @ matrix(q["Spine"])
        for key in (
            "hip",
            "Hips",
            *[
                s + j
                for s, p in HANDS
                for j in ("UpperLeg", "LowerLeg", "Foot", "Toes")
            ],
        ):
            q[key] = alt[key]
        q["Spine"] = quat(tr(matrix(q["Hips"])) @ before)
    src = {s: h.leg(q, s)[0] for s, p in HANDS}
    hip = q["hip"].copy()
    c = dict(time=q["time"].copy(), hip=hip, roll=t * 0)
    final = r["frames"]
    if dash:
        # Transfer from the last running support to the opposite foot.
        # Two-hit dashes carry the rear foot through for the return cut.
        w = ease(t, 23, 30)
        progress = ease(t, 33, 44) if dual else ease(t, 39, 53)
        press = ease(t, 23, 34) - ease(t, 35, 52)
        cut = ease(t, 38, 46) - ease(t, 46, 60) if dual else t * 0
        hip[:, 0] = sign * (0.064 * press - 0.042 * cut)
        hip[:, 1] = 0.780 - 0.185 * press - 0.107 * cut
        hip[:, 2] = (
            1.07
            - 0.49 * (1 - ease(t, 22, 34))
            + 0.034 * press
            + (0.326 * ease(t, 32, 48) if dual else 0.181 * ease(t, 33, 54))
        )
        for s, j in (("Left", 1), ("Right", -1)):
            if j == sign:
                advance = ease(t, 18, 31)
                a = np.c_[
                    j * (0.109 + 0.042 * advance),
                    0.145 + 0.174 * 4 * advance * (1 - advance),
                    -0.120 + (1.302 + 0.120 if dual else 1.347 + 0.120) * advance,
                ]
            else:
                a = np.c_[
                    j * (0.118 + 0.028 * progress),
                    0.145 + 0.108 * 4 * progress * (1 - progress),
                    0.727 + ((1.525 if dual else 1.155) - 0.727) * progress,
                ]
            c[str(j)] = a
            c["foot" + str(j)] = rot("y", 12 * j + 0 * t)
    elif jump or roll:
        # Keep the plant on the landing, then lift only the foot which
        # returns to stance. Preserve the authored airborne trajectory.
        w = ease(t, e, e + 5)
        recover = ease(t, e + 8, e + 21)
        for s, j in (("Left", 1), ("Right", -1)):
            a = src[s][4 * e].copy()
            a[1] = 0.145
            c[str(j)] = np.tile(a, (len(t), 1))
            if j == 1:
                c[str(j)][:, 2] -= 0.31 * recover
                c[str(j)][:, 1] += 0.069 * 4 * recover * (1 - recover)
            c["foot" + str(j)] = rot("y", 12 * j + 0 * t)
        hip[:, 2] = (c["1"][:, 2] + c["-1"][:, 2]) * 0.5
        hip[:, 0] = 0.055 * (1 - recover) - 0.049 * 4 * recover * (1 - recover)
    else:
        # Anchor the rear sole throughout anticipation, extension and recoil.
        # Each front foot placement creates range for the actual cut.
        w = ease(t, 0, 5) * (1 - ease(t, final - 5, final))
        take = ease(t, e - 12, e - 1)
        ret = ease(t, end + 6, min(end + 18, final - 2))
        push = take - ret
        side_load = ease(t, e - 9, e + 2) - ease(t, end + 4, end + 15)
        shift = -0.044 * (ease(t, 0, e - 9) - ease(t, e - 9, e))
        for i, hit in enumerate(r["events"][1:]):
            if hit != e:
                shift += (
                    (-1) ** (i + 1)
                    * 0.044
                    * (ease(t, hit - 8, hit) - ease(t, hit, hit + 8))
                )
        hip[:, 0] = sign * (shift + 0.046 * side_load)
        for s, j in (("Left", 1), ("Right", -1)):
            a = src[s][0]
            point = np.tile(a, (len(t), 1))
            if j == sign:
                point += push[:, None] * (src[s][4 * e] - a)
                point[:, 1] = 0.145 + 0.086 * 4 * push * (1 - push)
            c[str(j)] = point
            c["foot" + str(j)] = rot(
                "y", j * (12 + 4 * push) if j == sign else j * 12 + 0 * t
            )
    idx = w > 0
    # Values outside the working interval are never blended.
    for key, x in c.items():
        x[~idx] = x[np.flatnonzero(idx)[0]]
    from scipy.ndimage import minimum_filter1d

    solve_legs(c, b)
    hip[:, 1] = gaussian_filter1d(minimum_filter1d(hip[:, 1], 3), 2.8)
    solved = solve_legs(c, b)
    q["hip"] += w[:, None] * (hip - q["hip"])
    root = matrix(q["Root"])
    prev = matrix(q["Hips"])
    blend(q, "Hips", tr(root) @ b["Hips"][:3, :3], w)
    q["Spine"] = quat(tr(matrix(q["Hips"])) @ prev @ matrix(q["Spine"]))
    for name, value in solved.items():
        blend(q, name, matrix(value), w)


def smooth(q, r, rig):
    from scipy.interpolate import CubicSpline

    # Smooth signed local rotations, restoring contact and endpoints
    # with a broad kernel so acceleration does not snap at the event.
    k = r["clip"]
    t = q["time"] * 30
    w = ease(t, 0, 4) * (1 - ease(t, t[-1] - 4, t[-1]))
    spin = "spin" in k
    # Round isolated changes at toe-off, roll exit and landing without
    # disturbing the steady stance, planted lunge or airborne apex.
    if any(token in k for token in ("dash", "jump", "roll", "flurry", "spin")):
        root = q["hip"]
        fix = gaussian_filter1d(root, 2.8, axis=0, mode="nearest") - root
        q["hip"] = root + w[:, None] * fix
    if "flurry" in k:
        # Analytic periodic angular velocity. Maintain one complete turn,
        # matching orientation and angular derivatives across the loop.
        f = t - 21
        phase = np.pi * f / 4
        angle = 22.5 * f - 5.5 * np.sin(phase) - 1.6 * (1 - np.cos(2 * phase))
        axle = rot("x", angle) @ rot("z", -90 + 0 * t) @ rig.b["Hips"][:3, :3]
        blend(q, "Hips", axle, ease(t, 17, 21) - ease(t, 37, 41))
        w *= 1 - ease(t, 16, 20) + ease(t, 38, 42)
    for key in q:
        if (
            not (
                spin
                and key
                in (
                    "Hips",
                    "LeftUpperLeg",
                    "LeftLowerLeg",
                    "LeftFoot",
                    "RightUpperLeg",
                    "RightLowerLeg",
                    "RightFoot",
                )
            )
            and key not in ("Spine", "Chest", "UpperChest", "Neck", "Head")
            and not key.endswith(("Shoulder", "UpperArm", "LowerArm", "Hand"))
        ):
            continue
        a = quat(matrix(q[key]))
        v = matrix(gaussian_filter1d(a, 4.5, axis=0, mode="nearest"))
        A = matrix(a)
        for e in set(r["events"]):
            j = e * 4
            v = (
                mix(
                    np.broadcast_to(A[j] @ v[j].T, v.shape),
                    np.exp(-0.5 * ((t - e) / 3.8) ** 2),
                )
                @ v
            )
        if key == "Hips" and "charged_spin" in k:
            # Continue hauling the loaded shoulder through the old
            # three-frame hold while the supporting foot pivots.
            x = t - r["event"]
            v = rot("y", 3.8 * x * np.exp(-0.5 * ((x - 1.6) / 3.0) ** 2)) @ v
        if r["events"]:
            # The contact remains in place. Flex time on both sides to
            # restore rising approach speed after smoothing.
            time = t.copy()
            for e in set(r["events"]):
                x = t - e
                if "flurry" not in k or e == 45:
                    scale = (
                        0.31
                        if "dual_spin" in k
                        else 0.20
                        if spin
                        else 0.52
                        if "flurry" in k
                        else 0.41
                    )
                    time += scale * x * np.exp(-0.5 * (x / 1.5) ** 2)
            v = matrix(CubicSpline(t, quat(v), axis=0)(time))
        blend(q, key, v, w)


def metrics(q, r, rig):
    out = []
    for side, p in HANDS if r["family"] == "dual" else HANDS[:1]:
        v = unpack(rig.part(r, side)["position"])
        a = q[p + "rotation"]
        tip = q[p + "origin"] + a[:, :, 1] * v[:, 1].max()
        vels = np.diff(tip, axis=0) * 120
        acc = np.diff(vels, axis=0) * 120
        jerk = np.diff(acc, axis=0) * 120
        speed = np.linalg.norm(np.diff(tip[::4], axis=0), axis=1) * 30
        out.append(
            dict(
                side=side,
                jerk=float(np.linalg.norm(jerk, axis=1).max()),
                floor_mm=float(
                    1000 * (q[p + "origin"][:, 1] + (a[:, 1] @ v.T).min(1)).min()
                ),
                events=[
                    dict(tick=e, velocity=speed[e - 4 : e + 4].round(3).tolist())
                    for i, e in enumerate(r["events"])
                    if not r.get("sides") or r["sides"][i] == side
                ],
            )
        )
    return out


def build():
    rig = Rig()
    DEST.mkdir(parents=True, exist_ok=True)
    rows = []
    reports = {}
    for k in sorted(rig.menu, key=lambda name: name.removesuffix("_short") in SEGMENTS):
        q, r = rig.source(k)
        report = reports[k] = {}
        if not k.startswith("chr_atk_"):
            walk, _ = rig.source("chr_adv_" + r["stem"] + "_walk")
            for side, p in HANDS:
                if p + "mount" in q:
                    err = abs(q[p + "mount"] - walk[p + "mount"]).max()
                    report[p + "socket_error"] = float(err)
                    assert err < 1e-5, (k, side, err)
            if r["mode"] not in ("guard", "block", "parry") or r["shield"]:
                continue
            if k == "chr_wpn_sword_1h_block":
                r["event"] = 9
            report["guard"] = guard(q, r, rig)
            assert all(
                s["max_xy_mm"] < 0.001 and s["max_normal_dot"] < 1e-6
                for s in report["guard"]
            ), k
        else:
            report["old"] = metrics(q, r, rig)
            if k.startswith(FULL + "_") and k not in (FULL + "_short",):
                src = FULL + ("_short" if k.endswith("_short") else "")
                lo, hi = SEGMENTS[k.removesuffix("_short")]
                with np.load(DEST / (src + ".npz")) as full:
                    for name in q:
                        if name != "time" and not name.endswith("mount"):
                            q[name] = full[name][lo * 4 : hi * 4 + 1]
            else:
                if all(label not in k for label in ("spin", "flurry", "ranged")):
                    legs(q, r, rig)
                smooth(q, r, rig)
            if "dash" in k:
                lead = []
                for e, s in zip(r["events"], r.get("sides", ["Right"]), strict=True):
                    other = "Right" if s == "Left" else "Left"
                    lead.append(float((h.leg(q, other)[0] - h.leg(q, s)[0])[4 * e, 2]))
                assert min(lead) > 0.15
                report["opposite_lead_m"] = lead
        for s, p in HANDS:
            if p + "mount" in q:
                mount(q, rig.b, s, p)
        report["new"] = metrics(q, r, rig)
        file = DEST / r["file"]
        np.savez(file, **q)
        rows.append(dict(r, source=m.digest(file)))
    write(DEST / "report.json", reports)
    write(DEST / "trial.json", rows)
    print(len(rows), "revised", len(reports), "examined")


if __name__ == "__main__":
    build()
