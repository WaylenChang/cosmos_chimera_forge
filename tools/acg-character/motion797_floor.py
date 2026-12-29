"""Measure mounted geometry in the rig frame and redirect the carry before raising a roll."""

import numpy as np
import base64
from scipy.spatial import ConvexHull
from functools import lru_cache
from motion794_mobile import group
from motion797_travel import (
    ROOT,
    SOURCE,
    read,
    m,
    mv,
    matrix,
    quat,
    rot,
    tr,
    step,
)


@lru_cache(None)
def kit(k):
    return group(text(), k)[2]


@lru_cache(None)
def text():
    return (ROOT / "baseline/studio.js").read_text("utf8")


def hull(obj):
    v = (
        np.frombuffer(
            base64.b64decode(
                obj["position"] if "position" in obj else obj["positions"][0]
            ),
            "<f4",
        )
        .reshape(-1, 3)
        .astype(float)
    )
    return v[ConvexHull(v, qhull_options="QJ").vertices]


def fk(q, b, side=""):
    rot = matrix(q["Root"])
    pt = q["hip"]
    chain = ["Hips", "Spine", "Chest", "UpperChest"] + (
        [side + x for x in ["Shoulder", "UpperArm", "LowerArm", "Hand"]]
        if side
        else ["Neck", "Head"]
    )
    out = {}
    for i, k in enumerate(chain):
        if i:
            parent = b[chain[i - 1]]
            pt = pt + mv(
                rot,
                np.broadcast_to(
                    parent[:3, :3].T @ (b[k][:3, 3] - parent[:3, 3]), pt.shape
                ),
            )
        rot = rot @ matrix(q[k])
        out[k] = (rot, pt)
    return out


def points(row, q, b):
    tag = row["camera"]
    data = kit(tag)["tracks"][row["template"]]
    if tag == 446:
        ids = q["idx"] // 4
        mat = matrix(np.array([t["q"] for t in data])[ids])
        origin = np.array([t["p"] for t in data])[ids]
        yield (
            q["frame"] @ mat,
            mv(q["frame"], origin) + q["delta"],
            np.vstack([hull(kit(446)["geometry"][key]) for key in ("limbs", "grip")]),
        )
        return
    for left in [False, True]:
        key = ("left_" if left else "") + "mount"
        name = ("left" if tag in (613, 612) else "shield") if left else row["held"]
        if left and key not in data:
            continue
        if key in data:
            side = "Left" if left else "Right"
            M, p = fk(q, b, side)[side + "Hand"]
            offset = np.array(data[key]).reshape(4, 4).T
            origin = p + M @ offset[:3, 3]
            mat = M @ offset[:3, :3]
        else:
            if "origin" in q:
                mat, origin = q["rotation"], q["origin"]
            else:
                t = np.asarray(data["pose"])[q["idx"]]
                origin = mv(q["frame"], t[:, :3]) + q["delta"]
                mat = q["frame"] @ matrix(t[:, 3:])
        if tag == 613:
            v = np.vstack(
                [hull(o[name]) for o in read(SOURCE / "dual/parts.json").values()]
            )
        elif tag == 612:
            v = hull(kit(612)["parts"][data["profile"]])
        elif name == "shield":
            v = hull(kit(530)["parts"]["shield"])
        elif tag in (548, 560, 587):
            v = np.vstack(
                [hull(kit(548)["parts"]["sword"])]
                + [hull(o) for o in read(SOURCE / "shield/parts.json").values()]
            )
        else:
            v = hull(kit(530 if tag == 542 else tag)["parts"][name])
        yield mat, origin, v


def limits(q, row, b):
    loads = list(points(row, q, b))
    return np.minimum.reduce([(M[:, 1] @ v.T).min(1) + p[:, 1] for M, p, v in loads])


def tuck(q, row, b):
    t = q["time"] * 30
    spin = rot("z", -360 * step(t, 9, 36))
    base = fk(q, b)
    # Share trunk flexion among the pelvis, spine and chest. Compensate the legs in world space.
    parent = matrix(q["Root"])
    hip = base["Hips"][0]
    chest, centre = base["UpperChest"]
    w = step(t, 3, 13) - step(t, 31, 43)
    if row["held"] == "bow":
        w = w * 0.95
    yaw = {
        "heavy": 19,
        "dual": -12 + 27 * step(t, 17, 27),
        "mobile": -6 + 16 * step(t, 17, 27),
        "shield": -8 + 26 * step(t, 17, 27),
    }[row["family"]]

    # Pre-align the shaft with the roll axis. Twist the opposite way before the exit.
    def axis(deg):
        return spin @ rot("y", deg * w) @ tr(spin)

    A = axis(yaw)
    new = {"Hips": spin @ rot("x", 23 * w) @ tr(spin) @ hip}
    for k, ang in [("Spine", 33), ("Chest", 15), ("UpperChest", 0)]:
        new[k] = (
            axis(yaw * (1 - ang / 48))
            @ spin
            @ rot("x", -ang * w)
            @ tr(spin)
            @ base[k][0]
        )
    for side in ["Left", "Right"]:
        k = side + "UpperLeg"
        q[k] = quat(tr(new["Hips"]) @ hip @ matrix(q[k]))
    q["Hips"] = quat(tr(parent) @ new["Hips"])
    for a, k in [("Hips", "Spine"), ("Spine", "Chest"), ("Chest", "UpperChest")]:
        q[k] = quat(tr(new[a]) @ new[k])
    if row["held"] in ("sidearm", "revolver", "tube"):
        # Move the free hand around the leading knee. Its shoulder is independent
        # of the other hand's sights, muzzle and release.
        arm = fk(q, b, "Left")
        joint = arm["LeftShoulder"][0]
        swing = step(t, 4, 12) - step(t, 37, 44)
        ahead = spin @ rot("x", -47 * swing) @ tr(spin)
        q["LeftUpperArm"] = quat(tr(joint) @ ahead @ joint @ matrix(q["LeftUpperArm"]))
    shift = fk(q, b)["UpperChest"][1] - mv(A, centre)
    q["frame"] = A @ q["frame"]
    q["delta"] = mv(A, q["delta"]) + shift
    for prefix in ("", "left_"):
        if prefix + "rotation" in q:
            q[prefix + "origin"] = mv(A, q[prefix + "origin"]) + shift
            q[prefix + "rotation"] = A @ q[prefix + "rotation"]


def inspect(q, row, b):
    low = limits(q, row, b)
    head = fk(q, b)["Head"][1][:, 1] - 0.17
    win = slice(24, 166)
    return (
        low,
        head,
        dict(
            key=row["clip"],
            min=float(min(low)),
            frame=float(low.argmin() / 4),
            head=float(min(head)),
            roll=float(min(low[win])),
        ),
    )


if __name__ == "__main__":
    from motion431_legs import profile

    _, d, a = m.read(ROOT / "baseline" / m.MODEL)
    b = profile(d, a)
    out = ROOT / "travel"
    for r in read(out / "trial.json"):
        if r["mode"] != "roll" or r["adventure"]:
            continue
        q = dict(np.load(out / (r["clip"] + ".npz")))
        tuck(q, r, b)
        _, _, res = inspect(q, r, b)
        print(r["held"], round(res["min"], 3), res["frame"], round(res["head"], 3))
