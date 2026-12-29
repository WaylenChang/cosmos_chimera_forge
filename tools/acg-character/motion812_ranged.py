"""Re-author ranged motion on the 811 rig. Keep native event ticks and mounts."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
import motion807_heavy as h
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d
from motion809_stage import STAGE, OUT, HOME, read, write, m, base
from motion810_grips import pose
from motion810_blades import (
    Weapons,
    HANDS,
    world,
    mix,
    matrix,
    quat,
    rot,
    mv,
    tr,
    swing,
    unit,
)

CONTROL = STAGE.with_name("motion811")
DEST = HOME.with_name("motion812") / "ranged"


def load():
    global b, actions, clips, a, d, weapons
    pins = read(CONTROL / "811.json")["inputs"]
    assert pins["studio.js"].startswith("7d6ec5ee") and pins[m.MODEL].startswith(
        "1539d3a3"
    )
    for k in ("studio.js", m.MODEL):
        assert m.digest(CONTROL / k) == pins[k]
    _, d, a = m.read(CONTROL / m.MODEL)
    h.b = b = base.profile(d, a)
    actions = {
        k: v
        for k, v in read(OUT.with_name("room810f") / "menu.json")["actions"].items()
        if v["family"] == "mobile"
    }
    clips = {c["name"]: c for c in d["animations"]}
    weapons = Weapons.__new__(Weapons)
    weapons.js = (CONTROL / "studio.js").read_text("utf8")


def get(k):
    r = actions[k]
    t = weapons.kit(r["camera"])["tracks"][k]
    events = clips[k].get("extras", {}).get("events30", [])
    q = pose(d, a, clips[k])
    n = (len(q["time"]) - 1) // 4
    q["time"] = np.arange(len(q["time"])) / 120
    held = "bow" if r["camera"] == 446 else t["held"]
    r = dict(
        r,
        clip=k,
        folder="ranged",
        file=k + ".npz",
        events=events,
        event=events[-1] if events else 0,
        template=k,
        frames=n,
        source_frames=n,
        held=held,
    )
    return r, q, t


def ease(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t**3 * (10 - 15 * t + 6 * t * t)


def smooth(x, sigma):
    return gaussian_filter1d(x, sigma, axis=0, mode="nearest")


def slerp(A, B, w):
    return mix(B @ tr(A), w) @ A


def solve(q, W, side, p, M, blend):
    u, e, hnd = [side + x for x in ("UpperArm", "LowerArm", "Hand")]
    a, el, w = [W[k][1] for k in (u, e, hnd)]
    upper_length = np.linalg.norm(el - a, axis=1)
    forearm_length = np.linalg.norm(w - el, axis=1)
    axis = unit(p - a)
    pole = (el - a)[:1]
    pole = unit(pole - axis * np.sum(pole * axis, axis=1, keepdims=True))
    down = np.array([-0.62 if side == "Right" else 0.62, -1, -0.44])
    down = unit(down - axis * (axis @ down)[:, None])
    pole = unit(pole * (1 - blend[:, None]) + down * blend[:, None])
    D = np.linalg.norm(p - a, axis=1)
    assert np.all(D <= upper_length + forearm_length + 1e-6) and np.all(
        D > abs(upper_length - forearm_length)
    )
    X = (D * D + upper_length * upper_length - forearm_length * forearm_length) / (
        2 * D
    )
    j = (
        a
        + axis * X[:, None]
        + pole * np.sqrt(np.maximum(0, upper_length * upper_length - X * X))[:, None]
    )
    U = swing((el - a)[:1], j - a) @ W[u][0][:1]
    F = swing((w - el)[:1], p - j) @ W[e][0][:1]
    q[u] = quat(tr(W[side + "Shoulder"][0]) @ U)
    q[e] = quat(tr(U) @ F)
    q[hnd] = quat(tr(F) @ M)


def change(q, A, delta):
    q.update(frame=A, delta=delta, idx=np.arange(len(A)), rate=np.array(1))


def identity(q):
    return np.tile(np.eye(3), (len(q["time"]), 1, 1))


def ref(stem):
    r, q, t = get("chr_adv_" + stem + "_walk")
    W = world(q, b)
    return r, q, W


def arms(r):
    return HANDS if r["camera"] in (446, 609, 619) or r["held"] == "gun" else HANDS[:1]


def guard(r, q, reference, refined=False):
    tag = r["camera"]
    f = q["time"] * 30
    n = len(f)
    block = r["mode"] != "guard"
    event = r["event"] or r["frames"] // 2
    j = 4 * event
    w = ease(f, 0, event - 1 if block else 13) * (
        1 - ease(f, event + 6 if block else r["frames"] - 14, r["frames"])
    )
    shock = (
        (ease(f, event, event + 3) - ease(f, event + 3, event + 12)) if block else f * 0
    )
    redirect = shock if r["mode"] == "parry" else f * 0
    before = world(q, b)
    # Bring the ribcage round to receive the load, retaining the eye line.
    C = before["UpperChest"][0] @ b["UpperChest"][:3, :3].T
    aligned = slerp(C, rot("y", 8 * redirect), w) @ tr(C)
    hips = before["Hips"][0]
    q["Spine"] = quat(tr(hips) @ aligned @ before["Spine"][0])
    q["Neck"] = quat(tr(aligned @ before["UpperChest"][0]) @ before["Neck"][0])
    W = world(q, b)
    chest = 0.4 * W["Chest"][1] + 0.6 * W["Neck"][1]
    rr, qr, Wr = reference
    report = []
    for side, prefix in HANDS if tag == 612 else HANDS[:1]:
        A0, O0, mid = weapons.mounted(r, before, side, prefix, n)
        Aref, Oref, _ = weapons.mounted(rr, Wr, side, prefix, len(qr["time"]))
        sign = 1 if side == "Right" else -1
        coupled = arms(r) if tag != 612 else [(side, prefix)]
        # Axes are defined by the actual barrel, shaft, or bow limbs.
        barrel = tag in (605, 609, 612, 619) or r["held"] == "gun"
        depth = 0.33
        if barrel:
            angle = 10
            if tag == 612:
                angle = 16 * sign
                depth = 0.385 if side == "Right" else 0.225
            elif tag == 605:
                depth = 0.305
            else:
                depth = 0.302
            if tag != 612:
                angle = -23
            roll = 45 if side == "Right" else 25
            if refined and (tag in (609, 619) or r["held"] == "gun"):
                # Turn the stock around the bore so the support wrist and
                # the forearm pass in front of the chest and under the face.
                depth = 0.355
                angle, roll = (-26, 101) if r["held"] == "rocket" else (-40, 101)
            if refined and tag == 612 and "line_" not in r["stem"]:
                angle = 23 * sign
                if side == "Left":
                    roll = -29
                    depth = 0.2
                # The leading pistol crosses before the second rotates up.
                first = side == "Right"
                start = 0 if first else 3
                peak = (event if block else 13) - (3 if first else 0)
                out = (event + 6 if block else r["frames"] - 14) + (3 if first else 0)
                w = ease(f, start, peak) * (
                    1 - ease(f, out, r["frames"] - (0 if first else 3))
                )
            goal = (
                rot("z", angle + f * 0)
                @ rot("y", sign * 90 + f * 0)
                @ rot("z", roll + f * 0)
            )
        elif tag == 446:
            goal = rot("z", -10 + f * 0) @ rot("y", 45 + f * 0)
            depth = 0.398
        elif tag == 627:
            goal = rot("z", -53 + f * 0) @ rot("y", -4 + f * 0)
            depth = 0.285
        elif tag == 628:
            goal = rot("z", 76 + f * 0)
        else:
            goal = rot("z", -12 + f * 0)
        goal = rot("y", 8 * redirect) @ goal
        # Interpolate both wrists as rigid sockets from the walk to the
        # blocking frame. The trajectory ignores the old transient elbow flip.
        A = slerp(np.broadcast_to(A0[0], A0.shape), goal, w)
        g = (
            chest
            + np.c_[0.033 * redirect, -0.009 * shock, depth - 0.025 * shock]
            - goal @ mid
        )
        origin = chest + (
            (O0[0] - chest[0]) * (1 - w[:, None]) + (g - chest) * w[:, None]
        )
        if refined and r["held"] == "handle":
            origin[:, 0] -= 0.48 * w * (1 - w)
        slots = {}
        for s, _ in coupled:
            H, p = Wr[s + "Hand"]
            slots[s] = Aref[0].T @ (p[0] - Oref[0]), Aref[0].T @ H[0]
        for _ in range(12):
            for s, (p, R0) in slots.items():
                u, e, hnd = [W[s + x][1] for x in ("UpperArm", "LowerArm", "Hand")]
                limit = (
                    np.linalg.norm(e - u, axis=1)
                    + np.linalg.norm(hnd - e, axis=1)
                    - 0.003 * w
                )
                v = origin + A @ p - u
                distance = np.linalg.norm(v, axis=1)
                correction = (
                    unit(v) * (distance - np.clip(distance, 0.071 * w, limit))[:, None]
                )
                z2 = limit**2 - np.sum(v[:, :2] ** 2, axis=1)
                good = (z2 > 0.0001) & (distance > limit)
                correction[good, :2] = 0
                correction[good, 2] = v[good, 2] - np.sqrt(z2[good]) * np.sign(
                    v[good, 2]
                )
                origin -= correction
        for s, (p, R0) in slots.items():
            solve(q, W, s, origin + A @ p, A @ R0, w)
        if side == "Right":
            change(q, A @ tr(A0), origin - mv(A @ tr(A0), O0))
        V = world(q, b)
        if tag in (605, 612, 628):
            A, origin, _ = weapons.mounted(r, V, side, prefix, n)
        gap = origin + A @ mid - chest
        axis = A[:, :, 2 if barrel else 1]
        normal = (V["UpperChest"][0] @ b["UpperChest"][:3, :3].T)[:, :, 2]
        grip = max(
            np.linalg.norm(mv(tr(A), V[s + "Hand"][1] - origin) - p, axis=1).max()
            for s, (p, R0) in slots.items()
        )
        report.append(
            dict(
                side=side,
                offset_mm=(gap[j] * 1000).tolist(),
                center_mm=float(np.linalg.norm(gap[j, :2]) * 1000),
                axis_error_deg=float(np.degrees(np.arcsin(abs(axis[j] @ normal[j])))),
                grip_mm=float(grip * 1000),
            )
        )
    if tag == 627:
        q["reel"] = aligned
        q["reel_offset"] = W["LeftHand"][1] - mv(aligned, before["LeftHand"][1])
    return report


mount_original = base.mount


def mount(t, q, r):
    """The chain assembly has its own hand. Free shots use their release frame."""
    from copy import deepcopy

    active = r.get("launch812")
    keep = deepcopy(t.get("parts", {})) if "reel" in q else {}
    track = mount_original(
        t, q, dict(r, events=[active] if active else [], event=active or 0)
    )
    if keep:
        reel = mount_original(
            dict(parts=keep),
            dict(q, frame=q["reel"], delta=q["reel_offset"]),
            dict(r, events=[]),
        )
        track["parts"] = reel["parts"]
    return track


def measure(q, r):
    W = world(q, b)
    hand = "Left" if r["stem"].endswith("_l") or r["camera"] == 446 else "Right"
    pts = W[hand + "Hand"][1]
    rate = round(1.0 / (q["time"][1] - q["time"][0]))
    jerk = rate**3 * np.linalg.norm(np.diff(pts, n=3, axis=0), axis=1)
    out = dict(peak_jerk=float(jerk.max()), rms_jerk=float(np.sqrt((jerk**2).mean())))
    if r["mode"] == "run":
        j = r["event"] * 4
        foot = "Right" if hand == "Left" else "Left"
        out.update(
            attack_hand=hand,
            opposite_foot_lead_mm=float(
                (h.leg(q, foot)[0][j, 2] - h.leg(q, hand)[0][j, 2]) * 1000
            ),
        )
    return out


def attack(q, r):
    from motion810_blades import align_arm

    initial = measure(q, r)
    tag = r["camera"]
    f = q["time"] * 30
    j = 4 * r["event"]
    n = len(f)
    W0 = world(q, b)
    if r["mode"] == "run" and initial["opposite_foot_lead_mm"] < 0:
        # Phase swap the whole pelvis and legs by half of the measured 22-tick cycle.
        # Retain the complete upper-body pose relative to the world before translating.
        idx = (np.arange(n) + 44) % 88
        for k in ["hip", "Hips"] + [
            s + x for s, _ in HANDS for x in ("UpperLeg", "LowerLeg", "Foot", "Toes")
        ]:
            assert np.allclose(q[k][88:], q[k][:-88], atol=1e-6)
            q[k] = q[k][idx]
        q["Spine"] = quat(tr(matrix(q["Root"]) @ matrix(q["Hips"])) @ W0["Spine"][0])

    # Symmetric temporal smoothing keeps the release time. Fit the residual over a
    # broad interval to retain aim, without snapping back on the event frame.
    def soften(a, sigma):
        y = smooth(a, sigma)
        for i in (0, j, n - 1):
            blend = np.exp(-0.5 * ((np.arange(n) - i) / 10) ** 2)
            y += (a[i] - y[i]) * blend[:, None]
        return y

    for k in ["Spine", "Chest", "UpperChest", "Neck", "Head"]:
        q[k] = quat(matrix(soften(quat(matrix(q[k])), 2.9)))
    W = world(q, b)
    M = W["UpperChest"][0] @ tr(W0["UpperChest"][0])
    delta = W["UpperChest"][1] - mv(M, W0["UpperChest"][1])
    # A shared transform conserves the active grip on both hands. Stabilize the
    # arm pole separately, retaining the free hand's independent release.
    if tag in (609, 619, 605, 612, 446, 546, 627, 628, 633):
        for side, prefix in HANDS if tag == 612 else HANDS[:1]:
            coupled = arms(r) if tag != 612 else [(side, prefix)]
            if tag in (446, 546, 627, 628, 633):
                # Measure the steering correction on the active palm. A thrown
                # projectile cannot pull its owner along its flight path.
                A, origin = W0[("Left" if tag == 446 else "Right") + "Hand"]
                if tag == 627:
                    coupled = HANDS
            else:
                A, origin, _ = weapons.mounted(r, W0, side, prefix, n)
            B = matrix(soften(quat(M @ A), 2.35))
            P = soften(mv(M, origin) + delta, 2.35)
            D = B @ tr(M @ A)
            slots = {
                s: mv(D, W[s + "Hand"][1] - mv(M, origin) - delta) for s, _ in coupled
            }
            for _ in range(12):
                for s, _ in coupled:
                    a1, e1, p1 = [W[s + x][1] for x in ("UpperArm", "LowerArm", "Hand")]
                    v = P + slots[s] - a1
                    limit = (
                        np.linalg.norm(e1 - a1, axis=1)
                        + np.linalg.norm(p1 - e1, axis=1)
                        - 0.00001
                    )
                    P -= (
                        unit(v)
                        * np.maximum(0, np.linalg.norm(v, axis=1) - limit)[:, None]
                    )
            for s, _ in coupled:
                align_arm(q, W, s, P + slots[s], D)
            if side == "Right":
                change(q, B @ tr(A), P - mv(B @ tr(A), origin))
    else:
        change(q, M, delta)
    if tag in (446, 546, 628, 633):
        r["launch812"] = r["event"]
    # Smooth pole roll around the exact shoulder-to-palm axis. The two arm
    # links move together and the wrist compensates for the small roll.
    W = world(q, b)
    for side, _ in HANDS:
        u, e, hnd = [side + x for x in ("UpperArm", "LowerArm", "Hand")]
        a, el, p = [W[k][1] for k in (u, e, hnd)]
        axis = unit(p - a)
        v = el - a
        v = unit(v - axis * np.sum(v * axis, axis=1, keepdims=True))
        toward = soften(v, 2.8)
        pole = unit(toward - axis * np.sum(toward * axis, axis=1, keepdims=True))
        twist = swing(v, pole)
        q[u] = quat(tr(W[side + "Shoulder"][0]) @ twist @ W[u][0])
        q[hnd] = quat(tr(twist @ W[e][0]) @ W[hnd][0])
    result = measure(q, r)
    if "opposite_foot_lead_mm" in result:
        assert result["opposite_foot_lead_mm"] > 100
    return dict(control=initial, trial=result)


def nonattack(q, r, reference):
    rr, qr, Wr = reference
    W = world(q, b)
    err = []
    stride = 4 if r["camera"] == 446 else 1
    for side, prefix in HANDS if r["camera"] == 612 else HANDS[:1]:
        A, origin, _ = weapons.mounted(r, W, side, prefix, len(q["time"]))
        A0, O0, _ = weapons.mounted(rr, Wr, side, prefix, len(qr["time"]))
        for s, _ in arms(r) if r["camera"] != 612 else [(side, prefix)]:
            grip = A0[0].T @ (Wr[s + "Hand"][1][0] - O0[0])
            trial = mv(tr(A), W[s + "Hand"][1] - origin)[::stride]
            err.append(float(np.max(np.linalg.norm(trial - grip, axis=1)) * 1000))
    return err


def build():
    load()
    from functools import lru_cache

    lookup = lru_cache(None)(ref)
    DEST.mkdir(parents=True, exist_ok=True)
    cues = {
        z["template"]: z["cue"]
        for z in read(HOME.with_name("motion794") / "mobile/trial.json")
    }
    for key in list(actions):
        if key.endswith("_walk"):
            item = actions[key]
            source = "chr_atk_" + item["stem"]
            assert source in cues
            actions[source] = dict(
                item, mode="stand", adventure=False, label=item["label"].split("・")[0]
            )
    actions["chr_wpn_cannon_2h_idle"] = dict(
        actions["chr_adv_cannon_2h_line_walk"], mode="idle", label="雙手砲・待機"
    )
    rows = []
    audit = dict(guard={}, attack={}, carry={})
    for i, k in enumerate(actions):
        r, q, t = get(k)
        if k in cues:
            r["event"] = int(cues[k].split("@")[1].split()[0])
            r["cue"] = cues[k]
            if r["camera"] == 446:
                from scipy.spatial.transform import Slerp

                native = pose(d, a, clips[k])
                r["native812"] = True
                r["frames"] = r["source_frames"] = len(native["time"]) - 1
                t0 = np.arange(r["frames"] + 1)
                ti = np.arange(4 * r["frames"] + 1) * 0.25
                q = {
                    "time": ti / 30,
                    "hip": np.array([np.interp(ti, t0, v) for v in native["hip"].T]).T,
                }
                for bone, v in native.items():
                    if bone[0].isupper():
                        q[bone] = Slerp(t0, R.from_quat(v))(ti).as_quat()
        if i % 32 == 0:
            print(i, k, flush=True)
        baseline = lookup(r["stem"])
        if k.startswith("chr_def_"):
            audit["guard"][k] = guard(r, q, baseline)
        elif k.startswith("chr_atk_"):
            audit["attack"][k] = attack(q, r)
        elif r["mode"] == "idle":
            from motion810_blades import align_arm

            W = world(q, b)
            rr, qr, Wr = baseline
            Aref, Oref, _ = weapons.mounted(rr, Wr, "Right", "", len(qr["time"]))
            A, origin, _ = weapons.mounted(r, W, "Right", "", len(q["time"]))
            for side, _ in HANDS:
                H, p = Wr[side + "Hand"]
                target = Aref[0].T @ (p[0] - Oref[0])
                M = A @ Aref[0].T @ H[0]
                align_arm(q, W, side, origin + A @ target, M @ tr(W[side + "Hand"][0]))
            change(q, identity(q), np.zeros_like(origin))
            audit["carry"][k] = nonattack(q, r, baseline)
        else:
            audit["carry"][k] = nonattack(q, r, baseline)
            continue
        if r.get("native812"):
            for key, val in list(q.items()):
                if key[0].isupper() or key in ("time", "hip"):
                    q[key] = val[::4]
            audit["attack"][k] = dict(control=measure(native, r), trial=measure(q, r))
        path = DEST / r["file"]
        staging = path.with_suffix(".temp.npz")
        np.savez(staging, **q)
        staging.replace(path)
        rows.append(dict(r, source=m.digest(path)))
    assert len(rows) == 190 and len(audit["carry"]) == 163
    write(DEST / "audit.json", audit)
    print(
        "worst guard",
        max((x["center_mm"], k) for k, rec in audit["guard"].items() for x in rec),
    )
    print("worst grip", max((max(rec), k) for k, rec in audit["carry"].items()))
    print(
        "jerk regressions",
        sum(
            v["control"]["rms_jerk"] < v["trial"]["rms_jerk"]
            for v in audit["attack"].values()
        ),
    )
    write(DEST / "trial.json", rows)


def revise():
    """Retain all first attempts and change only the measured follow-up guards."""
    from functools import lru_cache

    load()
    lookup = lru_cache(None)(ref)
    rows = read(DEST / "trial.json")
    audit = read(DEST / "audit.json")
    for r in rows:
        k = r["clip"]
        assert m.digest(DEST / r["file"]) == r["source"]
        if not k.startswith("chr_def_") or r["camera"] not in (609, 612, 619, 633):
            continue
        _, q, _ = get(k)
        audit["guard"][k] = guard(r, q, lookup(r["stem"]), True)
        r["file"] = "guardB-" + k + ".npz"
        np.savez(DEST / r["file"], **q)
        r["source"] = m.digest(DEST / r["file"])
    assert max(x["center_mm"] for rec in audit["guard"].values() for x in rec) < 0.001
    assert (
        max(x["axis_error_deg"] for rec in audit["guard"].values() for x in rec) < 0.001
    )
    assert max(x["grip_mm"] for rec in audit["guard"].values() for x in rec) < 0.001
    write(DEST / "auditB.json", audit)
    write(DEST / "trialB.json", rows)
    print("Revised", sum(r["file"].startswith("guardB-") for r in rows), "guards")


if __name__ == "__main__":
    import sys

    if "--refine" in sys.argv:
        revise()
    else:
        build()
