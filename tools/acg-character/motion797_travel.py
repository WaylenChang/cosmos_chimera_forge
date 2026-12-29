"""Equipped locomotion first, then a hand action on the same stride and support schedule."""

from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
from motion794_mobile import curve, step
from motion794_stage import m, read, write
from motion495_body import rot, tr, basis
from motion431_legs import profile
from human_deformation import unit
from motion430_stage import continuous

ROOT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion797"
SOURCE = ROOT.parent / "motion794"
OUT = ROOT / "stride2"
PLAN = read(SOURCE / "room796/trial.json")
HEAVY = ["sword_2h", "axe_hammer_2h", "axe_2h", "spear_2h", "staff_2h", "scythe"]
MODES = dict(jump=(68, 33, "跳躍"), run=(66, 32, "奔跑"), roll=(78, 46, "翻滾"))


def mv(M, x):
    return np.einsum("nij,nj->ni", M, x)


def matrix(q):
    return R.from_quat(q).as_matrix()


def quat(M):
    return continuous(R.from_matrix(M).as_quat())


def carrier(mode):
    n, e, label = MODES[mode]
    t = np.arange(4 * n + 1) / 4
    z = t * 0
    f = t - e
    feet = {}
    if mode == "jump":
        # Compression, push, ballistic arc, compression and recovery.
        u = np.clip((f + 9) / 19, 0, 1)
        fly = 9.81 * 0.5 * (19 / 30) ** 2 * u * (1 - u)
        bend = np.sin(np.pi * u) ** 2
        y = (
            curve(
                f,
                {
                    -33: 0.78,
                    -22: 0.758,
                    -14: 0.609,
                    -9: 0.806,
                    10: 0.806,
                    15: 0.58,
                    25: 0.752,
                    35: 0.78,
                },
            )
            + fly
        )
        x = 0.026 * bend
        travel = step(f, -11, 12) * 0.51
        for s in [1, -1]:
            ankle = np.c_[
                s * (0.144 + 0.043 * bend),
                0.145 + fly + (0.105 - 0.057 * s) * bend,
                0.094 * s + 0.51 * step(f, -9, 10) + 0.145 * s * bend,
            ]
            feet[s] = (ankle, rot("y", s * 12 + z) @ rot("x", (24 - 14 * s) * bend))
        lean = curve(f, {-33: 0, -14: 14, -8: 3, 0: 0, 9: 0, 15: 11, 35: 0})
        roll = z
    elif mode == "run":
        # Three full 22-frame cycles on a treadmill. 7.5 ticks of support per foot.
        phase = 2 * np.pi * (t - 1) / 22
        y = 0.746 - 0.043 * np.cos(2 * phase)
        x = 0.03 * np.cos(phase)
        travel = z
        for s in [1, -1]:
            h = (t - 1 - (0 if s == 1 else 11) + 4) % 22
            u = np.clip((h - 8) / 14, 0, 1)
            stride = 0.077
            p = 4 * stride - stride * h + 22 * stride * (3 * u * u - 2 * u**3)
            swing = np.sin(np.pi * u) ** 2
            lift = (0.18 + 0.09 * np.cos(np.pi * u)) * swing
            pitch = (35 + 31 * np.cos(np.pi * u)) * swing
            ankle = np.c_[s * (0.102 + 0.024 * swing), 0.145 + lift, p]
            feet[s] = (ankle, rot("y", s * 6 + z) @ rot("x", pitch))
        lean = 7 + 1.7 * np.cos(2 * phase)
        roll = 2.4 * np.sin(phase)
    else:
        # Lateral shoulder roll. Carry the equipment downrange through the inversion.
        spin = step(t, 9, 36)
        tuck = step(t, 3, 13) - step(t, 31, 43)
        shift = 1.78 * step(t, 10, 36)
        x = shift - 0.89
        travel = 0.145 * step(t, 10, 36)
        y = curve(
            t,
            {
                0: 0.78,
                6: 0.655,
                11: 0.425,
                15: 0.417,
                21: 0.344,
                26: 0.347,
                31: 0.408,
                35: 0.433,
                39: 0.545,
                48: 0.72,
                58: 0.685,
                78: 0.78,
            },
        )
        lean = curve(
            t,
            {
                0: 0,
                5: 10,
                11: 49,
                17: 71,
                22: 76,
                28: 69,
                34: 55,
                38: 21,
                42: 5,
                47: 0,
                78: 0,
            },
        )
        roll = -360 * spin
        for s in [1, -1]:
            k = step(t, 6 if s == 1 else 9, 17) - step(t, 28, 36 if s == -1 else 39)
            foot = np.c_[
                s * (0.15 + 0.059 * tuck),
                0.145 + k * (0.102 + 0.029 * s),
                s * 0.091 - (0.332 + 0.053 * s) * k,
            ]
            foot[:, 0] += x
            foot[:, 2] += travel
            feet[s] = (foot, rot("y", s * 14 + z) @ rot("x", k * (41 + s * 8)))
    hip = np.c_[x, y, travel]
    return dict(
        time=t / 30,
        hip=hip,
        lean=lean,
        roll=roll,
        **{str(s): a for s, (a, o) in feet.items()},
        **{"foot" + str(s): o for s, (a, o) in feet.items()},
    )


def solve_legs(c, b):
    n = len(c["time"])
    # Hip height is bounded once for both feet, never by an attack pose.
    hip = c["hip"]
    diffs = {}
    for s, side in [(1, "Left"), (-1, "Right")]:
        a, k, f, t = [side + j for j in ("UpperLeg", "LowerLeg", "Foot", "Toes")]
        h = b[a][:3, 3] - b["Hips"][:3, 3]
        thigh = b[k][:3, 3] - b[a][:3, 3]
        shin = b[f][:3, 3] - b[k][:3, 3]
        thigh_len, u = map(np.linalg.norm, (thigh, shin))
        ankle = c[str(s)]
        dv = ankle - hip - h
        cap = (
            ankle[:, 1]
            - h[1]
            + np.sqrt((thigh_len + u - 0.002) ** 2 - dv[:, 0] ** 2 - dv[:, 2] ** 2)
        )
        hip[:, 1] = np.minimum(hip[:, 1], cap)
        diffs[s] = (a, k, f, t, h, thigh, shin, thigh_len, u, ankle)
    q = {}
    spin = rot("z", c["roll"])
    for s, (a, k, f, t, h, thigh, shin, thigh_len, u, ankle) in diffs.items():
        dv = ankle - hip - h
        axis = unit(dv)
        dist = np.linalg.norm(dv, axis=1)
        assert np.max(dist) < thigh_len + u and np.min(dist) > abs(thigh_len - u)
        pole = rot("y", s * (10 + 26 * step(0.732 - hip[:, 1], 0, 0.3)))[:, :, 2]
        front = unit(pole - axis * (pole * axis).sum(1)[:, None])
        reach = (dist**2 + thigh_len * thigh_len - u * u) / (2 * dist)
        knee = (
            reach[:, None] * axis
            + np.sqrt(thigh_len * thigh_len - reach**2)[:, None] * front
        )
        neutral = unit(thigh + shin)
        bend = thigh - neutral * (neutral @ thigh)
        D = {
            "Hips": np.broadcast_to(np.eye(3), (n, 3, 3)),
            a: basis(knee, front) @ basis(thigh, bend).T,
            k: basis(dv - knee, front) @ basis(shin, bend).T,
            t: c["foot" + str(s)],
            f: c["foot" + str(s)],
        }
        for parent, bone in [("Hips", a), (a, k), (k, f), (f, t)]:
            q[bone] = quat(
                tr(D[parent] @ b[parent][:3, :3]) @ D[bone] @ b[bone][:3, :3]
            )
        c["knee" + str(s)] = hip + mv(spin, h + knee)
        c["sole" + str(s)] = hip + mv(spin, dv + h)
    return q


def equip(mode, b, p, c, legs, src, attack):
    n, e, _ = MODES[mode]
    t = c["time"] * 30
    if not attack:
        idx = np.zeros(len(t), int)
    elif mode == "roll":
        # Enter the cut during the last quarter turn, preserving the release and impact cadence.
        knots = [0, 26, 41, 46, 78]
        old = p["event"]
        start = max(0, old - 5)
        idx = np.rint(np.interp(t, knots, [0, 0, start, old, old + 32]) * 4).astype(int)
    else:
        idx = np.arange(len(t)) + 4 * (p["event"] - e)
    idx = idx.clip(0, p["frames"] * 4)
    q = {k: v[idx] for k, v in src.items() if k[0].isupper()}
    q.update(legs)
    q["time"] = c["time"]
    hip = c["hip"].copy()
    spin = rot("z", c["roll"])
    tilt = rot("x", c["lean"])
    if mode == "run" and attack and p["family"] == "heavy":
        # Lift descending tips over the next support step without altering the stride.
        tilt = rot("x", c["lean"] - 13 * (step(t, 20, 30) - step(t, 38, 50)))
    # Replace the pelvis, re-express the exact source spine and both hands in its frame.
    parent = matrix(q["Root"])
    pelvis = parent @ matrix(q["Hips"])
    rest = b["Hips"][:3, :3]
    local = rest.T @ (b["Spine"][:3, 3] - b["Hips"][:3, 3])
    frame = spin @ tilt
    q["Spine"] = quat(rest.T @ tilt @ pelvis @ matrix(q["Spine"]))
    q["Hips"] = quat(tr(parent) @ spin @ rest)
    delta = (
        hip
        + mv(spin @ rest, np.tile(local, (len(idx), 1)))
        - mv(frame, src["hip"][idx] + mv(pelvis, np.tile(local, (len(idx), 1))))
    )
    q.update(hip=hip, frame=frame, delta=delta, idx=idx)
    for prefix in ["", "left_"]:
        if prefix + "origin" in src:
            q[prefix + "origin"] = mv(frame, src[prefix + "origin"][idx]) + delta
            q[prefix + "rotation"] = frame @ src[prefix + "rotation"][idx]
        if prefix + "mount" in src:
            q[prefix + "mount"] = src[prefix + "mount"]
    return q


def pose(data, q, free=None):
    a = np.asarray(data, float)
    ids = q["idx"]

    # Weapon samples are indexed on their own source clock.
    rate = q["rate"]
    if rate == 2:
        sel = np.minimum(np.arange(2 * len(ids) - 1) // 2, len(ids) - 1)
        M = m.sample(q["time"], quat(q["frame"]), len(sel), True)
        M = matrix(M)
        b = m.sample(q["time"], q["delta"], len(sel))
        x = np.rint(
            np.interp(np.arange(len(sel)) * 0.5, np.arange(len(ids)), ids) * 2
        ).astype(int)
    else:
        M, b, x = q["frame"], q["delta"], ids
    if free is not None:
        M = M.copy()
        b = b.copy()
        M[rate * free :] = M[rate * free]
        b[rate * free :] = b[rate * free]
    v = a[x].copy()
    v[:, :3] = mv(M, v[:, :3]) + b
    v[:, 3:] = quat(M @ matrix(v[:, 3:]))
    return v.tolist()


def mount(data, q, row):
    tag = row["camera"]
    ids = q["idx"]
    e = 4 * row["event"] if row["events"] else len(ids) - 1
    if tag == 446:
        z = []
        for i, j in enumerate(ids[::4]):
            x = 4 * i
            a = data[int(j) // 4].copy()
            M = q["frame"][x]
            p = q["delta"][x]
            origin = M @ a["p"] + p
            new = M @ R.from_quat(a["q"]).as_matrix()
            if x > e:
                A = q["frame"][e] @ M.T
                a["ap"] = (
                    new.T @ (A @ (new @ a["ap"] + origin - p) + q["delta"][e] - origin)
                ).tolist()
                a["aq"] = (
                    R.from_matrix(new.T @ A @ new @ R.from_quat(a["aq"]).as_matrix())
                    .as_quat()
                    .tolist()
                )
            a.update(p=origin.tolist(), q=R.from_matrix(new).as_quat().tolist())
            z.append(a)
        return z
    if "pose" in data:
        q["rate"] = (len(data["pose"]) - 1) // (row["source_frames"] * 4)
        assert q["rate"] in (1, 2)
        data["pose"] = pose(data["pose"], q, e if tag == 546 else None)
    for k, o in data.get("parts", {}).items():
        if "pose" in o:
            o["pose"] = pose(
                o["pose"], q, e if k in ["dart", "stone", "target"] else None
            )
        if "show" in o:
            o["show"] = np.asarray(o["show"])[ids].tolist()
        if "nodes" in o:
            a = np.asarray(o["nodes"])[ids]
            x = np.einsum("nij,nkj->nki", q["frame"], a) + q["delta"][:, None, :]
            if k == "cord":
                y = a @ q["frame"][e].T + q["delta"][e]
                x[e:] += (y[e:] - x[e:]) * np.linspace(0, 1, a.shape[1])[None, :, None]
            o["nodes"] = x.tolist()
    return data


def build():
    OUT.mkdir(exist_ok=True)
    _, d, a = m.read(ROOT / "baseline" / m.MODEL)
    b = profile(d, a)
    legs = {}
    for mode in MODES:
        c = carrier(mode)
        legs[mode] = c, solve_legs(c, b)
        np.savez(OUT / (mode + ".npz"), **c, **legs[mode][1])
    pairs = {p["clip"]: p for p in PLAN}
    from motion797_floor import tuck, inspect

    result = []
    audit = []
    support = {}
    for attack in [False, True]:
        for row in PLAN:
            if not row["clip"].endswith("_jump"):
                continue
            stem = row["clip"][8:-5]
            name = row["label"].replace("跳躍・", "").split("跳")[0].rstrip("・ ·")
            for mode, (n, event, label) in MODES.items():
                key = "chr_atk_" + stem + ("_dash" if mode == "run" else "_" + mode)
                if not attack:
                    key = "chr_adv_" + stem + "_" + mode
                p = row
                if mode == "run" and attack:
                    if stem == "dual":
                        key = "chr_atk_dash_r"
                    if stem == "axe_hammer_2h":
                        key = "chr_atk_dash"
                    p = pairs[key]
                variants = [(key, p)]
                if attack and mode == "run" and stem == "dual":
                    variants.append(("chr_atk_dash_l", pairs["chr_atk_dash_l"]))
                if attack and mode == "run" and stem == "axe_2h":
                    variants.append(("chr_atk_axe_hammer_2h_dash", p))
                for key, p in variants:
                    src = dict(np.load(SOURCE / p["folder"] / p["file"]))
                    c, lower = legs[mode]
                    q = equip(mode, b, p, c, lower, src, attack)
                    if mode == "roll":
                        tuck(q, p, b)
                    lo, head, res = inspect(q, dict(p, template=p["clip"]), b)
                    if mode == "roll":
                        # Use an identical travel correction on the empty and striking branches.
                        if not attack:
                            raw = np.maximum.reduce(
                                [0.014 - lo, 0.043 - head, np.zeros_like(head)]
                            )
                            pad = gaussian_filter1d(maximum_filter1d(raw, 17), 4)
                            support[stem] = np.maximum(raw, pad)
                            if p.get("shield") or p["held"] == "sniper":
                                support[stem] += 0.076 * (
                                    step(c["time"] * 30, 24, 29)
                                    - step(c["time"] * 30, 34, 39)
                                )
                        lift = support[stem]
                        q["hip"][:, 1] += lift
                        q["delta"][:, 1] += lift
                        for j in ["origin", "left_origin"]:
                            if j in q:
                                q[j][:, 1] += lift
                        res.update(
                            corrected=float(min(lo + lift)),
                            head_floor=float(min(head + lift)),
                            raise_m=float(max(lift)),
                        )
                    res["key"] = key
                    audit.append(res)
                    events = (
                        [j + event - p["event"] for j in p["events"]] if attack else []
                    )
                    assert np.isfinite(q["hip"]).all()
                    f = OUT / (key + ".npz")
                    np.savez(f, **q)
                    title = name + "・" + label + ("攻擊" if attack else "")
                    if key in ["chr_atk_dash_l", "chr_atk_dash_r"]:
                        title += "（" + ("左" if key.endswith("_l") else "右") + "起）"
                    if key == "chr_atk_axe_hammer_2h_dash":
                        title += "（相容）"
                    result.append(
                        dict(
                            clip=key,
                            family=p["family"],
                            held=p["held"],
                            camera=p["camera"],
                            template=p["clip"],
                            label=title,
                            mode=mode,
                            adventure=not attack,
                            frames=n,
                            source_frames=p["frames"],
                            events=events,
                            event=event if attack else 0,
                            shield=p.get("shield", False),
                            source=m.digest(f),
                        )
                    )
        print("Attack" if attack else "Locomotion", len(result), flush=True)
    write(OUT / "trial.json", result)
    write(OUT / "audit.json", audit)
    print(
        "Low",
        [
            (s["key"], round(s.get("corrected", s["min"]), 3))
            for s in audit
            if s.get("corrected", s["min"]) < -0.0002
        ][:50],
    )
    assert len(set(x["clip"] for x in result)) == 230


if __name__ == "__main__":
    build()
