"""810 weapon guards and wrist acceleration. All input poses come from 809C."""

import os
import json

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from functools import lru_cache
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.interpolate import PchipInterpolator
from motion809_stage import HOME, STAGE, OUT, m, read, write, group, base, np
from motion809_geo import unpack
from motion809_support import swing, unit
from motion797_travel import matrix, mv, quat, rot, tr, step
from motion797_floor import fk

CONTROL = STAGE.with_name("motion809c")
TRIAL = OUT.with_name("room809c") / "trial.json"
DEST = HOME.with_name("motion810") / "blades"
HANDS = (("Right", ""), ("Left", "left_"))


def mix(d, w):
    return R.from_rotvec(w[:, None] * R.from_matrix(d).as_rotvec()).as_matrix()


def world(q, b):
    W = fk(q, b)
    for side, _ in HANDS:
        W.update(fk(q, b, side))
    return W


def mount(q, b, side, p):
    M, h = fk(q, b, side)[side + "Hand"]
    T = q[p + "mount"]
    q[p + "rotation"] = M @ T[:3, :3]
    q[p + "origin"] = h + M @ T[:3, 3]


def grip(q, b, side, p):
    # Test the longitudinal sign directly on the proximal knuckles.
    H, _ = fk(q, b, side)[side + "Hand"]
    axis = b[side + "IndexProximal"][:3, 3] - b[side + "LittleProximal"][:3, 3]
    local = b[side + "Hand"][:3, :3].T @ (axis / np.linalg.norm(axis))
    return float(((tr(q[p + "rotation"]) @ H @ local)[:, 1]).min())


class Weapons:
    def __init__(self):
        self.js = (CONTROL / "studio.js").read_text("utf8")
        self.dual = base.catalog(self.js, "paired794")[2]
        self.single = json.JSONDecoder().raw_decode(self.js.split("shield794=", 1)[1])[
            0
        ]

    @lru_cache(None)
    def kit(self, tag):
        return group(self.js, tag)[2]

    def part(self, row, side):
        tag = row["camera"]
        k = row["held"]
        if tag == 613:
            key = {"short": "twin", "medium": "hammer", "dagger": "dagger"}.get(
                row.get("variant"),
                "twin" if row["clip"].startswith("chr_def_") else "sword",
            )
            return self.dual[key][side.lower()]
        if tag == 612:
            k = self.kit(tag)["tracks"][row["clip"]]["profile"]
        if tag == 585 and k == "spear":
            tag = 516
        if row["family"] == "shield" and row.get("variant"):
            key = row["variant"]
            return self.single[{"short": "dagger", "medium": "axe"}.get(key, key)]
        if row["family"] == "shield":
            tag = {"sword": 548, "axe": 530, "dagger": 605}[k]
        return self.kit(tag)["parts"][k]

    def mounted(self, r, W, side, p, count):
        tag = r["camera"]
        t = self.kit(tag)["tracks"][r["clip"]]
        if tag == 446:
            # The bow is authored on the 30 Hz grid. Its two limbs straddle
            # the grip, the centre of the longitudinal bow axis.
            time = np.arange(len(t))
            x = np.arange(count) / 4
            M = Slerp(time, R.from_quat([s["q"] for s in t]))(x).as_matrix()
            P = np.array(
                [np.interp(x, time, v) for v in np.array([s["p"] for s in t]).T]
            ).T
            return M, P, np.zeros(3)
        if p + "mount" in t:
            T = np.array(t[p + "mount"]).reshape(4, 4).T
            H, h = W[side + "Hand"]
            A, P = H @ T[:3, :3], h + H @ T[:3, 3]
        else:
            pose = np.array(t["pose"])[:: (len(t["pose"]) - 1) // (count - 1)]
            A, P = matrix(pose[:, 3:]), pose[:, :3]
        v = unpack(self.part(r, side)["position"])
        mid = (v.min(0) + v.max(0)) / 2
        if tag in (609, 612, 619) or r["held"] in ("gun", "sidearm", "revolver"):
            # Mid-length on the bore, not the bounding-box centre of the stock.
            return (
                A,
                P,
                np.array([0, v[v[:, 2] > v[:, 2].max() - 0.01, 1].mean(), mid[2]]),
            )
        return A, P, np.array([0, mid[1], 0])


def align_arm(q, W, side, goal, change, from_start=False):
    upper, lower, hand = [side + k for k in ("UpperArm", "LowerArm", "Hand")]
    # Transport the original bending plane with the reach ray. The old bow
    # release flips its left elbow, so use its initial plane through recovery.
    u, a, h = [W[k][1] for k in (upper, lower, hand)]
    prev_upper, prev_lower = W[upper][0], W[lower][0]
    ray, arm, fore = h - u, a - u, h - a
    if from_start:
        ray, arm, fore, prev_upper, prev_lower = [
            np.broadcast_to(x[0], x.shape)
            for x in (ray, arm, fore, prev_upper, prev_lower)
        ]
    new = goal - u
    orient = swing(ray, new)
    axis = unit(new)
    pole = mv(orient, arm)
    pole = unit(pole - axis * (pole * axis).sum(1, keepdims=True))
    span = np.linalg.norm(new, axis=1, keepdims=True)
    l1 = (arm * arm).sum(1, keepdims=True)
    l2 = (fore * fore).sum(1, keepdims=True)
    reach = (l1 - l2 + span**2) / (2 * span)
    assert np.min(l1 - reach**2) > -1e-7
    elbow = axis * reach + np.sqrt(np.maximum(0, l1 - reach**2)) * pole
    up = swing(mv(orient, arm), elbow) @ orient @ prev_upper
    lo = swing(mv(orient, fore), new - elbow) @ orient @ prev_lower
    q[upper] = quat(tr(W[side + "Shoulder"][0]) @ up)
    q[lower] = quat(tr(up) @ lo)
    q[hand] = quat(tr(lo) @ change @ W[hand][0])


def protect(r, q, b, weapons, sword_guard=None):
    W = world(q, b)
    t = q["time"] * 30
    e = r["event"] or r["frames"] // 2
    hold = r["mode"] == "guard"
    w = step(t, 0, 8 if hold else e - 2) * (
        1
        - step(
            t,
            r["frames"] - (17 if r["camera"] == 446 else 9) if hold else e + 4,
            r["frames"],
        )
    )
    j = 4 * e
    assert abs(w[j] - 1) < 1e-7
    impact = (step(t, e, e + 2.6) - step(t, e + 3, e + 10)) if not hold else t * 0
    deflect = (
        (step(t, e, e + 4) - step(t, e + 4, e + 12)) if r["mode"] == "parry" else 0 * t
    )
    chest = 0.4 * W["Chest"][1] + 0.6 * W["Neck"][1]
    tag = r["camera"]
    dual = tag in (612, 613)
    heavy = r["family"] == "heavy"
    coupled = heavy or tag in (446, 609, 619) or r["held"] in ("gun", "sickle")
    rec = []
    for side, p in HANDS if dual else HANDS[:1]:
        A, P, mid = weapons.mounted(r, W, side, p, len(t))
        sign = 1 if side == "Right" else -1
        old = P + A @ mid
        baseline = old[j] - chest[j]
        slide = {}
        # Keep the whole weapon together, including the bow string and stock.
        # Move a long, straight shaft through both palms without changing tilt.
        if heavy and r["held"] != "sword":
            offsets = (
                (0.094, -0.135) if r["held"] in ("hammer", "axe") else (0.068, -0.068)
            )
            for (s, _), y in zip(HANDS, offsets):
                initial = mv(tr(A), W[s + "Hand"][1] - P)[:, 1]
                slide[s] = w * (mid[1] + y - initial)
        direction = None
        depth = 0.292
        axis = 1
        if heavy and r["held"] == "sword":
            # The 1.647 m greatsword has a very short hilt. Angle it in
            # depth to centre the blade without placing either hand on it.
            direction, depth = sword_guard or ([-0.20, 0.09, 0.98], 0.907)
        elif tag == 613:
            direction = [0.78 * sign, 0.60, 0.14]
            depth = 0.430 if sign > 0 else 0.288
        elif tag == 612:
            axis = 2
            direction = [0.88 * sign, 0.40, 0.27]
            depth = 0.392 if sign > 0 else 0.280
        elif r["family"] == "shield":
            direction = (
                [0.66, 0.23, 0.72] if r["held"] == "sword" else [0.83, 0.40, 0.36]
            )
            depth = 0.611 if r["held"] == "sword" else 0.350
        elif tag == 446:
            depth = 0.387
        elif r["held"] == "sickle":
            depth = 0.356
        elif mid[2] > 0:
            depth = float(baseline[2])
        elif tag == 628:
            depth = 0.395
        if direction is not None:
            goal = np.tile(direction, (len(w), 1))
            change = mix(swing(A[:, :, axis], goal), w)
        else:
            change = rot("y", 0 * w)
        if tag == 446:
            change = rot("y", -25 * w)
        elif r["held"] == "sickle":
            change = rot("y", 30 * w) @ rot("z", 35 * w)
        M = change @ A
        centre = chest + np.c_[0.051 * deflect, -0.012 * impact, depth - 0.033 * impact]
        target_pose = swing(A[:, :, axis], goal) @ A if direction is not None else M
        origin = P + w[:, None] * (centre - target_pose @ mid - P)
        hands = HANDS if coupled else [(side, p)]
        goals = {}
        for s, _ in hands:
            goal = origin + mv(change, W[s + "Hand"][1] - P)
            if s in slide:
                goal += M[:, :, 1] * slide[s][:, None]
            goals[s] = goal
        # Both reach spheres must contain their wrist. First spend excess
        # depth, then use minimum correction while entering/leaving the pose.
        for _ in range(12):
            for s, _ in hands:
                u, a, h = [W[s + k][1] for k in ("UpperArm", "LowerArm", "Hand")]
                radius = (
                    np.linalg.norm(a - u, axis=1)
                    + np.linalg.norm(h - a, axis=1)
                    - 0.002 * w
                )
                v = goals[s] - u
                length = np.linalg.norm(v, axis=1)
                delta = unit(v) * (length - np.clip(length, 0.072 * w, radius))[:, None]
                allow = radius**2 - (v[:, :2] ** 2).sum(1)
                valid = (allow > 0.024) & (length > radius)
                delta[valid, :2] = 0
                delta[valid, 2] = v[valid, 2] - np.sqrt(allow[valid]) * np.sign(
                    v[valid, 2]
                )
                origin -= delta
                for other, _ in hands:
                    goals[other] -= delta
        for s, _ in hands:
            align_arm(q, W, s, goals[s], change, tag == 446)
            R1, P1 = fk(q, b, s)[s + "Hand"]
            assert abs(P1 - goals[s]).max() < 1e-5
            assert abs(R1 - change @ W[s + "Hand"][0]).max() < 1e-5
        if r["family"] == "mobile":
            if side == "Right":
                q.update(
                    frame=change,
                    delta=origin - mv(change, P),
                    idx=np.arange(len(w)),
                    rate=np.array(1),
                )
        elif heavy:
            q.update(rotation=M, origin=origin)
        else:
            mount(q, b, side, p)
            assert np.max(abs(q[p + "origin"] - origin)) < 1e-6
        focus = origin + M @ mid - chest
        rec.append(
            dict(
                side=side,
                old=baseline.tolist(),
                offset=focus[j].tolist(),
                error_mm=float(1000 * np.linalg.norm(focus[j, :2])),
                hold_mm=float(
                    1000 * np.linalg.norm(focus[w > 0.99999, :2], axis=1).max()
                ),
            )
        )
    return rec


def strike(r, q, b, weapons):
    t = q["time"] * 30
    k = r["clip"]
    dual = r["family"] == "dual"
    active = r["sides"] if dual else ["Right"]
    report = []
    for index, (e, side) in enumerate(zip(r["events"], active, strict=True)):
        p = "" if side == "Right" else "left_"
        W = fk(q, b, side)
        elbow, hand = [W[side + s][1] for s in ("LowerArm", "Hand")]
        fore = unit(hand - elbow)
        M = W[side + "Hand"][0]
        shaft = q[p + "rotation"][:, :, 1]
        d = t - e
        j = 4 * e
        spin = "spin" in k
        sweep = (
            spin or "sweep" in k or "dash" in k or (index > 0 and "melee_front" in k)
        )
        axle = "y" if sweep else "x"
        sign = 1 if side == "Right" or spin or not sweep else -1
        # The shoulder leads. Delay the distal axis until the last part of
        # the stroke, extend on impact and let the wrist yield through it.
        lag = PchipInterpolator(
            [-8, -6, -4, -2, -1, 0, 1, 3.5, 6, 9],
            [81, 76, 56, 28, 14, 0, -1.3, -12, -8, 0],
        )(np.clip(d, -8, 9))
        if spin:
            lag *= 0.77
        if r["held"] == "axe":
            # Leave clearance for the broad axe during the return.
            lag += step(d, 0, 3) * (1 - step(d, 4, 8)) * 15
        w = step(d, -11, -7) * (1 - step(d, 4, 9))
        # Respect the wrist's impact aim and retain the original glove slot.
        reach = rot(axle, -sign * lag) @ fore[:, :, None]
        correction = swing(fore, shaft)
        aim = mv(mix(correction, step(d, -2, 0) * (1 - step(d, 0, 2))), reach[:, :, 0])
        if "melee_front" in k and index == 0:
            aim = mv(
                rot("y", (26 if side == "Right" else -17) * (1 - step(d, -6, -2))), aim
            )
        change = mix(swing(shaft, aim), w)
        q[side + "Hand"] = quat(tr(W[side + "LowerArm"][0]) @ change @ M)
        mount(q, b, side, p)
        after = q[p + "rotation"]
        axis = after[:, :, 1]
        v = unpack(weapons.part(r, side)["position"])
        tip = q[p + "origin"] + v[:, 1].max() * axis
        speed = np.linalg.norm(np.diff(tip[::4], axis=0), axis=1) * 30
        angle = np.rad2deg(np.arccos((fore * axis).sum(1).clip(-1, 1)))
        floor = q[p + "origin"][:, 1] + (after[:, 1] @ v.T).min(1)
        report.append(
            dict(
                side=side,
                tick=e,
                lag_deg=angle[j + 4 * np.array([-7, -4, -2, -1, 0, 1, 4])]
                .round(2)
                .tolist(),
                speed=speed[e - 5 : e + 4].round(3).tolist(),
                floor_mm=float(floor.min() * 1000),
            )
        )
    return report


def generate():
    pins = read(CONTROL / "809.json")["inputs"]
    for key in ["studio.js", m.MODEL]:
        assert m.digest(CONTROL / key) == pins[key]
    b = base.profile(*m.read(CONTROL / m.MODEL)[1:])
    weapons = Weapons()
    DEST.mkdir(parents=True, exist_ok=True)
    rows, checks = [], {}
    for r in read(TRIAL):
        k = r["clip"]
        attack = (
            k.startswith("chr_atk_")
            and r["family"] in ("dual", "shield")
            and "flurry" not in k
        )
        guard = k.startswith("chr_def_") or r["folder"] == "legacy"
        if not (attack or guard):
            continue
        src = HOME / r["folder"] / r["file"]
        assert m.digest(src) == r["source"]
        q = dict(np.load(src))
        events = strike(r, q, b, weapons) if attack else protect(r, q, b, weapons)
        dirs = []
        if r["family"] != "mobile":
            for side, p in HANDS:
                if side == "Left" and r["family"] == "shield":
                    continue
                dirs.append(grip(q, b, side, p if r["family"] == "dual" else ""))
            assert min(dirs) > 0.999, (k, dirs)
        joints = {}
        for side, p in HANDS:
            for name in ("UpperArm", "LowerArm", "Hand"):
                key = side + name
                a = R.from_quat(q[key])
                delta = np.rad2deg((a[:-1].inv() * a[1:]).magnitude())
                joints[key] = (float(delta.max()), float(delta.argmax() / 4))
        largest = max(joints, key=lambda key: joints[key][0])
        out = DEST / r["file"]
        np.savez(out, **q)
        rows.append(dict(r, source=m.digest(out), folder=DEST.name))
        checks[k] = dict(
            control=r["source"],
            source=rows[-1]["source"],
            grip=dirs,
            events=events,
            peak=[largest, *joints[largest]],
        )
    assert len(rows) == 173
    for check in checks.values():
        for event in check["events"]:
            if "speed" in event:
                assert (
                    event["speed"][4] == max(event["speed"]) and event["floor_mm"] > 0
                ), event
            else:
                assert event["error_mm"] < 0.01, event
    write(DEST / "checks.json", checks)
    write(DEST / "trial.json", rows)
    print(
        len(rows),
        "takes, verified",
        len([i for c in checks.values() for i in c["grip"]]),
        "grips",
    )


if __name__ == "__main__":
    generate()
