"""Reconstruct 614 trajectories and audit both mounts, aim and skin in isolation."""

import json
import numpy as np

from scipy.spatial.transform import Rotation as R, Slerp
from motion614_body import h, require, read, SOURCE, OUT, CLIPS, prop
from motion433_check import surface
from motion430_fist import deform
from motion430_axe import tool_hits
from motion449_check import order_all
from functools import lru_cache


@lru_cache(None)
def setup():
    _, doc, arr = read(SOURCE)
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    g, nv, f, labels = surface(doc, arr)
    return doc, order, inv, g, nv, f, labels


def load(mode, step=1):
    doc, order, inv, g, nv, f, labels = setup()
    n, k = CLIPS[mode]
    count = (n - 1) * 4 // step + 1
    data = dict(np.load(OUT / (f"chr_atk_{mode}_{count}.npz")))
    q = {
        k: data[k]
        for k in json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
    }
    time = np.arange((n - 1) * 16 + 1) / (step * 4)
    keys = np.arange(count)
    params = {
        (k, "rotation"): Slerp(keys, R.from_quat(v))(time).as_quat()
        for k, v in q.items()
    }
    params["Hips", "translation"] = np.stack(
        [np.interp(time, keys, a) for a in data["hip"].T], axis=1
    )
    w = h.pose(doc["nodes"], order, params, len(time))

    def skin(i):
        return deform(g, {k: w[k][i] @ inv[k] for k in g}, nv) / 1000

    def interp(v):
        return np.stack([np.interp(time, keys, a) for a in v.T], axis=1)

    xyz = interp(data["origin"])
    rot = Slerp(keys, R.from_matrix(data["rotation"]))(time).as_matrix()
    return data, w, skin, f, labels, q, xyz, rot


def inspect(mode):
    report = {}
    n, k = CLIPS[mode]
    for step in [4, 1]:
        data, w, skin, f, labels, q, xyz, rot = load(mode, step)
        high = max(
            (
                float(
                    np.rad2deg(
                        (R.from_quat(u[:-1]).inv() * R.from_quat(u[1:])).magnitude()
                    ).max()
                ),
                bone,
            )
            for bone, u in q.items()
        )
        record = {"peak_step": high}
        for s in h.SIDES:
            wanted = xyz + rot[:, :, 1] * prop.GRIP[s]
            hand = w[s + "Hand"]
            t = np.linalg.inv(hand[0]) @ np.r_[wanted[0], 1]
            drift = np.linalg.norm((hand @ t)[:, :3] - wanted, axis=1) * 1000
            record[s] = float(drift.max())
        report[str(len(data["time"]))] = record
    core, c, tri = prop.geometry()["staff"]
    head = np.unique(f[np.isin(labels, ["Neck", "Head"])])
    body = np.unique(f[np.isin(labels, ["Spine", "Chest", "UpperChest", "Hips"])])
    legs = np.unique(
        f[
            np.isin(
                labels,
                [
                    s + d
                    for s in h.SIDES
                    for d in ("Foot", "Toes", "LowerLeg", "UpperLeg")
                ],
            )
        ]
    )
    fingers = {
        s: np.unique(
            f[
                np.isin(
                    labels,
                    [s + "Hand"] + [s + d + k for d in h.DIGITS for k in h.LINKS],
                )
            ]
        )
        for s in h.SIDES
    }
    hits = {}
    rows = []
    for i in range(0, len(xyz), 4):
        v = (skin(i) - xyz[i]) @ rot[i]
        radius = np.linalg.norm(v[:, ::2], axis=1)
        pole = np.hypot(
            np.maximum(0, radius - 0.018),
            np.maximum(np.maximum(-0.6125 - v[:, 1], v[:, 1] - 0.9625), 0),
        )
        q = core[96:]
        box = np.linalg.norm(
            np.maximum(0, np.maximum(q.min(0) - v, v - q.max(0))), axis=1
        )
        gap = np.minimum(box, pole)
        row = {
            part: float(1000 * gap[ix].min())
            for part, ix in [("head", head), ("legs", legs), ("trunk", body)]
        }
        row["ground"] = float((core @ rot[i].T + xyz[i])[:, 1].min() * 1000)
        for s in h.SIDES:
            row[s + "_radius"] = float(radius[fingers[s]].min() * 1000)
        if i % 16 == 0 or min(row.values()) < 15:
            test = (gap[f] < 0.045).any(1)
            cross = tool_hits(v * 1000, f[test], labels[test], core, tri)
            if cross:
                hits[str(i / 16)] = dict(cross)
        rows.append(row)
    report.update(
        minimum={
            a: min((round(r[a], 3), i / 4) for i, r in enumerate(rows)) for a in rows[0]
        },
        hits=hits,
    )
    print(mode, report["minimum"], str(hits)[:90], flush=True)
    require(not hits and min(row["legs"] for row in rows) > 0, "Body crossing")
    return report


if __name__ == "__main__":
    results = {}
    for mode in CLIPS:
        results[mode] = inspect(mode)
        (OUT.parent / "validation.json").write_text(
            json.dumps(results, indent=2), encoding="utf8"
        )
