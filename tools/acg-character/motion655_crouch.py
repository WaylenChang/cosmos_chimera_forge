"""Retarget the three Quaternius crouch clips to the actual 428 soles. Preserve upper-body rotations."""

import json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion434_screen import fk, profile
from motion429_rig import require
from motion431_legs import frame
from motion430_stage import continuous, MODEL
from human_deformation import read
import motion641_stage as control

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion655"
NAMES = ["chr_crouch_" + x for x in ("enter", "idle", "exit")]
SIDES = ["Left", "Right"]
PARTS = ["UpperLeg", "LowerLeg", "Foot", "Toes"]


def clip(d, a, k):
    (c,) = [c for c in d["animations"] if c["name"] == k]
    q = {}
    for ch in c["channels"]:
        s = c["samplers"][ch["sampler"]]
        name = d["nodes"][ch["target"]["node"]]["name"]
        key = (
            name
            if ch["target"]["path"] == "rotation"
            else "hip"
            if name == "Hips"
            else "pos" + name
        )
        q[key] = a(s["output"])
        t = a(s["input"]).ravel()
        require(np.array_equal(t, q.setdefault("time", t)), k + " clock")
    require(len(q) == 55 and np.allclose(q["Root"][:, :3], 0), k + " layout")
    return q


def soles(d, a):
    result = {}
    for side, label in zip(SIDES, ("Lug sole.001", "Lug sole"), strict=True):
        (n,) = [n for n in d["nodes"] if n.get("name") == label]
        attrs = d["meshes"][n["mesh"]]["primitives"][0]["attributes"]
        weights = a(attrs["WEIGHTS_0"])
        j = a(attrs["JOINTS_0"])
        keys = {
            d["nodes"][d["skins"][0]["joints"][int(x)]]["name"] for x in j[weights > 0]
        }
        require(keys == {side + "Foot"}, "sole binding")
        result[side] = a(attrs["POSITION"])
    return result


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def solve_leg(bind, side, hips, goal, orient, pole):
    names = [side + p for p in PARTS]
    a, b, c, d = [bind[key][:3, 3] for key in names]
    length1, length2 = np.linalg.norm(b - a), np.linalg.norm(c - b)
    hip = (hips @ np.r_[np.linalg.inv(bind["Hips"])[:3] @ np.r_[a, 1], 1])[:, :3]
    length = np.linalg.norm(goal - hip, axis=1)
    require(
        length.max() < length1 + length2 and length.min() > abs(length1 - length2),
        f"{side} reach {length.min()}..{length.max()} max {length1 + length2}",
    )
    along = unit(goal - hip)
    bend = unit(pole - along * np.sum(along * pole, axis=1, keepdims=True))
    projection = (length1**2 - length2**2 + length**2) / (2 * length)
    knee = (
        hip
        + projection[:, None] * along
        + np.sqrt(length1**2 - projection**2)[:, None] * bend
    )
    rest = b - a - unit(c - a) * ((b - a) @ unit(c - a))
    planes = []
    for x, y, m, n in ((a, b, hip, knee), (b, c, knee, goal)):
        planes.append(
            np.stack([frame(i, j, k) for i, j, k in zip(m, n, bend, strict=True)])
            @ frame(x, y, rest).T
        )
    planes.extend((orient, orient))
    parent = R.from_matrix(hips[:, :3, :3])
    result = {}
    for key, v in zip(names, planes, strict=True):
        world = R.from_matrix(v @ bind[key][:3, :3])
        result[key] = continuous((parent.inv() * world).as_quat())
        parent = world
    angles = np.degrees(
        np.arccos(np.sum(unit(knee - hip) * unit(goal - knee), axis=1).clip(-1, 1))
    )
    ankle = R.from_matrix(planes[1].transpose(0, 2, 1) @ orient).as_euler(
        "XYZ", degrees=True
    )
    return result, angles, ankle


def measure(d, a, q, b, shoe):
    w, z = fk(d, a, q)
    data = {}
    for side in SIDES:
        mat = z[side + "Foot"]
        low = mat[:, 1, :3] @ shoe[side].T + mat[:, 1, 3, None]
        data[side] = low.min(axis=1)
    return data


def run():
    OUT.mkdir(exist_ok=True)
    _, d, a = read(control.STAGE / MODEL)
    b = profile(d, a)
    shoe = soles(d, a)
    records = {}
    poses = {}
    for k in NAMES:
        q = clip(d, a, k)
        before = measure(d, a, q, b, shoe)
        hip = q["hip"].astype(float)
        # The source conversion recentres horizontal travel at every entry.
        # Place all three clips in the same stance before solving the chain.
        if k.endswith("enter"):
            hip -= hip[-1] * [1, 0, 1]
        depth = ((0.855 - hip[:, 1]) / 0.402).clip(0, 1)
        hip[:, 2] -= 0.0449 + depth * 0.091
        hip[:, 1] -= 0.021 * (1 - depth) ** 2
        changed = dict(hip=hip, time=q["time"])
        q.update(changed)
        w, _ = fk(d, a, q)
        records[k] = {}
        for side in SIDES:
            left = side == "Left"
            footprint = [0.179, 0, 0.138] if left else [-0.163, 0, -0.117]
            yaw = 12 if left else -19
            basis = R.from_euler("Y", yaw, degrees=True)
            pitch = depth * (0 if left else 31)
            orient = (
                basis * R.from_euler("X", pitch[:, None], degrees=True)
            ).as_matrix()
            points = shoe[side] - b[side + "Foot"][:3, 3]
            edge = points[np.argmin(points[:, 1] - 0.01 * points[:, 2])]
            pos = np.array(footprint) + basis.apply(edge) - orient @ edge
            pos[:, 1] = -(orient[:, 1, :] @ points.T).min(axis=1)
            pole = R.from_euler(
                "Y",
                ((14 + depth * 2) if left else (-17 - depth * 4))[:, None],
                degrees=True,
            ).apply([0, 0, 1])
            data, knee, angle = solve_leg(b, side, w["Hips"], pos, orient, pole)
            changed.update(data)
            q.update(data)
            print(
                k,
                side,
                "knee",
                knee.min().round(1),
                knee.max().round(1),
                "ankle",
                angle.min(0).round(1),
                angle.max(0).round(1),
            )
            records[k][side] = dict(
                original_floor_mm=(before[side] * 1000).tolist(),
                knee_deg=knee.tolist(),
                ankle_xyz_deg=angle.tolist(),
                target=pos.tolist(),
                edge=(pos + orient @ edge).tolist(),
            )
        after = measure(d, a, q, b, shoe)
        world, _ = fk(d, a, q)
        for s in SIDES:
            rec = records[k][s]
            rec["floor_mm"] = (after[s] * 1000).tolist()
            print("residual", abs(after[s]).max(), np.ptp(rec["edge"], axis=0))
            require(abs(after[s]).max() < 1e-5, "floor")
            require(
                np.max(abs(world[s + "Foot"][:, :3, 3] - rec["target"])) < 1e-5,
                "ankle position",
            )
        poses[k] = q
        np.savez(OUT / (k + ".npz"), **changed)
    for x, y in ((0, 1), (1, 1), (1, 2), (2, 0)):
        p, r = poses[NAMES[x]], poses[NAMES[y]]
        print(
            x,
            y,
            "hip",
            np.linalg.norm(p["hip"][-1] - r["hip"][0]),
            "deg",
            max(
                (
                    np.degrees(
                        (R.from_quat(p[t][-1]) * R.from_quat(r[t][0]).inv()).magnitude()
                    ),
                    t,
                )
                for t in p
                if t not in ("hip", "time")
            ),
        )
    (OUT / "floor.json").write_text(json.dumps(records, indent=2))


if __name__ == "__main__":
    run()
