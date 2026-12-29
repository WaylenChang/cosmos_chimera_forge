"""Amemori 814 single-handed attacks and four shieldless selector variants."""

import json
from scipy.interpolate import CubicSpline
from motion812_blades import (
    HANDS,
    Rig,
    align_arm,
    base,
    ease,
    gaussian_filter1d,
    h,
    m,
    matrix,
    metrics,
    mix,
    mount,
    mv,
    np,
    quat,
    read,
    rot,
    swing,
    tr,
    unit,
    unpack,
    world,
    write,
)
import motion813_stage as st

DEST = st.HOME.with_name("motion814") / "shield"
HEADS = ("short", "medium", "hammer", "wand")


def patch(js):
    """Require the existing selector routes for all four suffixes on camera 548."""
    picker = js.split("function variant803(key){", 1)[1].split(
        "const categories803", 1
    )[0]
    for marker in (
        "[548,560,587].includes(row.camera)",
        "['wand','hammer'].includes(head)",
        "['wand','dagger'].includes(head)",
        "['hammer','axe'].includes(head)",
        "base+'_'+v",
    ):
        assert marker in picker, marker
    return js


class Owner(Rig):
    def __init__(self):
        assert st.TAG == "813b"
        pins = read(st.META)["inputs"]
        for name, prefix in [("studio.js", "4d2c6929"), (m.MODEL, "509e232e")]:
            assert m.digest(st.STAGE / name) == pins[name] and pins[name].startswith(
                prefix
            )
        self.js = patch((st.STAGE / "studio.js").read_text("utf8"))
        self.single = json.JSONDecoder().raw_decode(self.js.split("shield794=", 1)[1])[
            0
        ]
        _, self.doc, self.a = m.read(st.STAGE / m.MODEL)
        self.clips = {c["name"]: c for c in self.doc["animations"]}
        self.b = h.b = base.profile(self.doc, self.a)
        self.menu = {
            k: v
            for k, v in base.catalog(self.js, "combat794")[2].items()
            if v["family"] == "shield"
        }
        self.old = {r["clip"]: r for r in read(st.parent.OUT / "trial.json")}
        for stem, cam in [("axe_1h", 530), ("sword_1h", 548), ("dagger_wand_1h", 605)]:
            for mode in ("idle", "block"):
                k = "chr_wpn_" + stem + "_" + mode
                self.menu[k] = dict(stem=stem, mode=mode, camera=cam, family="shield")


def rounded(
    x,
    t,
    e,
    width,
):
    # Smooth continuously signed quaternions and transport the residual
    # at each exact event over neighbouring keys with a smooth basis.
    x0 = gaussian_filter1d(x, 4 * width, axis=0, mode="nearest")
    pins = [0, 4 * e, len(t) - 1]
    B = np.exp(-0.5 * ((t[:, None] - t[pins]) / 3.5) ** 2)
    return x0 + B @ np.linalg.solve(B[pins], (x - x0)[pins])


def power(q, r):
    t = q["time"] * 30
    e = r["event"]
    for key in q:
        if key == "hip":
            q[key] = rounded(q[key], t, e, 0.88)
        elif key in (
            "Hips",
            "Spine",
            "Chest",
            "UpperChest",
            "Neck",
            "Head",
        ) or key.endswith(
            (
                "Shoulder",
                "UpperArm",
                "LowerArm",
                "Hand",
                "UpperLeg",
                "LowerLeg",
                "Foot",
                "Toes",
            )
        ):
            width = 0.69 if key.endswith(("Leg", "Foot", "Toes")) else 1.07
            value = rounded(quat(matrix(q[key])), t, e, width)
            if width > 1 and "_spin" not in r["clip"]:
                x = t - e
                time = t + 0.38 * x * np.exp(-0.5 * ((x - 1.5) / 2.04) ** 2)
                time[0], time[-1] = t[0], t[-1]
                value = CubicSpline(t, value, axis=0)(time)
            q[key] = quat(matrix(value))
    if "_spin" in r["clip"]:
        # Use the planted left ankle as pivot and carry angular momentum
        # past the hit. Redistribute the late whip over the whole turn.
        old = matrix(q["Root"]) @ matrix(q["Hips"])
        yaw = np.unwrap(np.arctan2(old[:, 0, 2], old[:, 2, 2]))
        target = rounded(yaw[:, None], t, e, 4.6)[:, 0]
        x = t - e
        target += np.deg2rad(5.4 * x * np.exp(-0.5 * ((x - 0.4) / 3.8) ** 2))
        w = ease(t, e - 10, e - 3) * (1 - ease(t, e + 15, e + 23))
        pivot = h.leg(q, "Left")[0]
        D = rot("y", np.degrees(w * (target - yaw)))
        q["hip"] = pivot + mv(D, q["hip"] - pivot)
        q["Hips"] = quat(tr(matrix(q["Root"])) @ D @ old)


def pin(q, b, side, goal, orientation=None):
    # Retain the source pole and both link lengths. A foot pivot can
    # change orientation independently of the fixed ankle station.
    a, k, f = [side + suffix for suffix in ("UpperLeg", "LowerLeg", "Foot")]
    H = matrix(q["Root"]) @ matrix(q["Hips"])
    A = H @ matrix(q[a])
    B = A @ matrix(q[k])
    F = B @ matrix(q[f])

    def link(s, v):
        return b[s][:3, :3].T @ (b[v][:3, 3] - b[s][:3, 3])

    delta = goal - q["hip"] - H @ link("Hips", a)
    x, y = A @ link(a, k), B @ link(k, f)
    u, v, d = [np.linalg.norm(vec, axis=1, keepdims=True) for vec in (x, y, delta)]
    assert (d < u + v).all(), (side, np.max(d - u - v), np.argmax(d - u - v) / 4)
    axis = delta / d
    pole = unit(x - axis * (x * axis).sum(1, keepdims=True))
    along = (u * u + d * d - v * v) / (2 * d)
    knee = axis * along + pole * np.sqrt(u * u - along * along)
    U = swing(x, knee) @ A
    V = swing(y, delta - knee) @ B
    q[a] = quat(tr(H) @ U)
    q[k] = quat(tr(U) @ V)
    q[f] = quat(tr(V) @ (F if orientation is None else orientation))


def support(q, r, b, src):
    t = q["time"] * 30
    e = r["event"]
    k = r["clip"]
    if "_front" in k or "_sweep" in k:
        # A single range-making lunge. The rear leg loads early and
        # drives the strike. The lead leg pushes back into the recovery.
        h0 = q["hip"]
        w = ease(t, 0, e - 10) - ease(t, e - 10, e)
        u = ease(t, e - 11, e + 2) - ease(t, e + 3, e + 17)
        post = ease(t, e + 1, e + 7) - ease(t, e + 7, e + 15)
        hip = np.tile(h0[0], (len(t), 1))
        hip += w[:, None] * [-0.051, -0.040, -0.044] + u[:, None] * [
            0.049,
            -0.232,
            0.344,
        ]
        hip += post[:, None] * [0.009, 0.005, 0.022]
        q["hip"] = hip + np.exp(-0.5 * ((t - e) / 3.5) ** 2)[:, None] * (
            h0[4 * e] - hip[4 * e]
        )
        # The small lower-trunk turn that created two accidental rear
        # taps stays in the hips. Re-solve the knees to remove both taps.
        advance = ease(t, e - 12, e - 1) - ease(t, e + 6, e + 18)
        for side, p in HANDS:
            P, A = h.leg(src, side)
            d = advance if side == "Left" else 0 * t
            goal = P[0] + d[:, None] * (P[4 * e] - P[0])
            goal[:, 1] += 4 * 0.080 * d * (1 - d)
            M = mix(np.broadcast_to(A[4 * e] @ A[0].T, A.shape), d) @ A[0]
            pin(q, b, side, goal, M)

    if "_dash" in k:
        # A stable last right support, then a left plant for the right cut.
        # Start the closing stride only once momentum has transferred.
        for side, start, end, target in [
            ("Right", 24, 39, [-0.14, 0.145, 0.727]),
            ("Left", 31, 66, [0.151, 0.145, 1.347]),
        ]:
            P, A = h.leg(q, side)
            w = ease(t, start - 3, start)
            if side == "Right":
                w *= 1 - ease(t, end, end + 4)
            goal = P + w[:, None] * (target - P)
            pin(q, b, side, goal)


def variant(src, r, rig):
    q = {k: v.copy() for k, v in src.items()}
    t = q["time"] * 30
    e = r["event"] or r["frames"] // 2
    hold = r["mode"] == "guard"
    w = ease(t, 0, 9 if hold else e - 1) * (
        1 - ease(t, r["frames"] - 10 if hold else e + 3, r["frames"])
    )
    W = world(q, rig.b)
    plane = W["UpperChest"][0] @ rig.b["UpperChest"][:3, :3].T
    old = W["Hips"][0]
    for bone, amp in (("Spine", 0.46), ("Chest", 0.77), ("UpperChest", 1), ("Neck", 0)):
        new = mix(tr(plane), w * amp) @ W[bone][0]
        q[bone] = quat(tr(old) @ new)
        old = new
    W = world(q, rig.b)
    plane = W["UpperChest"][0] @ rig.b["UpperChest"][:3, :3].T
    mount(q, rig.b, "Right", "")
    A, P = q["rotation"], q["origin"]
    y = unpack(rig.part(r, "Right")["position"])[:, 1]
    mid = (y.max() + y.min()) * 0.5
    recoil = 0 * t if hold else ease(t, e, e + 3) - ease(t, e + 3, e + 10)
    theta = np.deg2rad(22 if mid < 0.26 else 13)
    aim = plane @ [np.cos(theta), np.sin(theta), 0]
    turn = swing(A[:, :, 1], aim)
    wrist = W["RightHand"][1]
    chest = 0.4 * W["Chest"][1] + 0.6 * W["Neck"][1]
    point = chest + np.c_[0 * t, 0 * t, 0.266 - 0.018 * recoil]
    goal = point - aim * mid + mv(turn, wrist - P)
    goal = wrist + w[:, None] * (goal - wrist)
    align_arm(q, W, "Right", goal, mix(turn, w))
    # Ease the wrist through the rise and release. The guard plateau
    # retains the exact solved station and axis, including recoil.
    u = 1 - ease(t, 4 if hold else e - 6, 9 if hold else e - 1)
    u += ease(
        t, r["frames"] - 10 if hold else e + 3, r["frames"] - 5 if hold else e + 8
    )
    for key in ("RightUpperArm", "RightLowerArm", "RightHand"):
        old = quat(matrix(q[key]))
        q[key] = quat(matrix(old + u[:, None] * (rounded(old, t, e, 1.20) - old)))
    if hold:
        # Keep the unoccupied hand beside the ribs until the head of
        # the weapon has cleared its return arc.
        a = ease(t, 48, r["frames"])
        stay = ease(t, 31, 38)
        for key in ("LeftShoulder", "LeftUpperArm", "LeftLowerArm", "LeftHand"):
            srcA = matrix(q[key])
            target = (
                mix(np.broadcast_to(srcA[-1] @ srcA[4 * 36].T, srcA.shape), a)
                @ srcA[4 * 36]
            )
            q[key] = quat(mix(target @ tr(srcA), stay) @ srcA)
    for s, p in HANDS:
        if p + "mount" in q:
            mount(q, rig.b, s, p)
    return q


def guard_check(q, r, rig):
    e = r["event"] or r["frames"] // 2
    keys = (
        np.arange(9 * 4, (r["frames"] - 10) * 4 + 1)
        if r["mode"] == "guard"
        else np.arange((e - 1) * 4, (e + 3) * 4 + 1)
    )
    W = world(q, rig.b)
    plane = W["UpperChest"][0] @ rig.b["UpperChest"][:3, :3].T
    y = unpack(rig.part(r, "Right")["position"])[:, 1]
    chest = 0.4 * W["Chest"][1] + 0.6 * W["Neck"][1]
    axis = q["rotation"][:, :, 1]
    delta = q["origin"] + axis * (y.min() + y.max()) * 0.5 - chest
    local = mv(tr(plane), delta)
    return dict(
        tick=e,
        keys=len(keys),
        max_xy_mm=float(np.linalg.norm(delta[keys, :2], axis=1).max() * 1000),
        min_depth_mm=float(delta[keys, 2].min() * 1000),
        max_local_xy_mm=float(np.linalg.norm(local[keys, :2], axis=1).max() * 1000),
        max_normal_dot=float(np.abs((axis * plane[:, :, 2]).sum(1)[keys]).max()),
    )


def save(q, r, src):
    assert all(np.isfinite(value).all() for value in q.values())
    assert np.array_equal(q["time"], src["time"])
    for side, p in HANDS:
        if p + "mount" in q:
            assert np.array_equal(q[p + "mount"], src[p + "mount"])
    path = DEST / r["file"]
    np.savez(path, **q)
    return dict(r, folder=DEST.name, source=m.digest(path))


def build():
    rig = Owner()
    DEST.mkdir(parents=True, exist_ok=True)
    revised, added, report = [], [], {}
    for k in rig.menu:
        src, r = rig.source(k)
        info = report[k] = {}
        if not k.startswith("chr_atk_"):
            walk, _ = rig.source("chr_adv_" + r["stem"] + "_walk")
            for side, p in HANDS:
                if p + "mount" in src:
                    err = float(abs(src[p + "mount"] - walk[p + "mount"]).max())
                    assert err < 1e-5, (k, side, err)
                    info[p + "socket_error"] = err
            if r["shield"] or r["mode"] not in ("guard", "block", "parry"):
                continue
            info["original"] = guard_check(src, r, rig)
            assert (
                info["original"]["max_xy_mm"] < 0.001
                and info["original"]["max_normal_dot"] < 1e-6
            ), (k, info)
            if not k.startswith("chr_def_sword_1h_"):
                continue
            for suffix in HEADS:
                name = k + "_" + suffix
                row = dict(
                    r,
                    baseClip=k,
                    template=k,
                    variant=suffix,
                    clip=name,
                    file=name + ".npz",
                )
                assert name not in rig.clips
                q = variant(src, row, rig)
                after = guard_check(q, row, rig)
                report[name] = dict(old=guard_check(src, row, rig), new=after)
                assert max(after["max_xy_mm"], after["max_local_xy_mm"]) < 0.001
                assert after["min_depth_mm"] > 200 and after["max_normal_dot"] < 1e-6
                added.append(save(q, row, src))
            continue
        q = {key: x.copy() for key, x in src.items()}
        power(q, r)
        support(q, r, rig.b, src)
        for s, p in HANDS:
            if p + "mount" in q:
                mount(q, rig.b, s, p)
        old = info["old"] = metrics(src, r, rig)[0]
        new = info["new"] = metrics(q, r, rig)[0]
        j = 4 * r["event"]
        assert len(r["events"]) == 1 and r["events"][0] == r["event"]
        assert (
            max(abs(q[a][j] - src[a][j]).max() for a in ("origin", "rotation", "hip"))
            < 1e-6
        )
        assert new["floor_mm"] > 0 and new["jerk"] < old["jerk"]
        assert min(np.diff(new["events"][0]["velocity"][:4])) > 0, k
        if "_dash" in k:
            gap = (h.leg(q, "Left")[0] - h.leg(q, "Right")[0])[j, 2]
            info["opposite_lead_mm"] = float(gap * 1000)
            assert gap > 0.15
        if "_front" in k or "_sweep" in k:
            for stage, data in [("old", src), ("new", q)]:
                P = h.leg(data, "Right")[0]
                info[stage]["rear_excursion_mm"] = float(
                    1000 * np.linalg.norm(P - P[0], axis=1).max()
                )
            assert new["rear_excursion_mm"] < 0.001
        revised.append(save(q, r, src))
    assert (len(revised), len(added)) == (42, 12)
    write(DEST / "report.json", report)
    write(DEST / "added.json", added)
    write(DEST / "trial.json", revised)
    print(
        len(revised), "attacks", len(added), "guard variants", len(report), "examined"
    )


def base_guard():
    rig = Owner()
    DEST.mkdir(parents=True, exist_ok=True)
    report, rows = {}, []
    for k, meta in rig.menu.items():
        if meta.get("stem") not in ("sword_1h", "dagger_wand_1h") or meta.get(
            "mode"
        ) not in ("guard", "block", "parry"):
            continue
        src, r = rig.source(k)
        info = report[k] = dict(old=guard_check(src, r, rig))
        if k == "chr_wpn_sword_1h_block":
            # apply548 keeps the legacy shield visible for this non-combat clip.
            info["retained"] = "Legacy shield visible in apply548"
            continue
        if "sword_1h" in k:
            info["retained"] = (
                "Centered sword candidate crosses the forearm during entry and exit"
            )
            continue
        q = variant(src, r, rig)
        after = info["new"] = guard_check(q, r, rig)
        assert max(after["max_xy_mm"], after["max_local_xy_mm"]) < 0.001
        assert after["min_depth_mm"] > 120 and after["max_normal_dot"] < 1e-6
        rows.append(save(q, r, src))
    write(DEST / "base-report.json", report)
    write(DEST / "base.json", rows)
    print(len(rows), "additional guards")


if __name__ == "__main__":
    import sys

    if "--base" in sys.argv:
        base_guard()
    else:
        build()
