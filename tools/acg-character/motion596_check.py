"""Reload exported 596 trajectories, reconstruct skinned poses and measure signed clearance."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.spatial import cKDTree
from motion596_body import h, read, SOURCE, OUT, ITEMS, SPEC
from motion433_check import surface
from motion430_fist import deform
from motion449_check import order_all


def load(name, step=1, dense=1):
    _, doc, arr = read(SOURCE)
    n, k = ITEMS[name]
    data = dict(np.load(OUT / (f"chr_throw_{name}_{n * 4 // step + 1}.npz")))
    q = {
        k: data[k]
        for k in json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
    }
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    time = np.arange(n * 4 * dense + 1) / (step * dense)
    keys = np.arange(len(data["time"]))
    params = {
        (k, "rotation"): Slerp(keys, R.from_quat(v))(time).as_quat()
        for k, v in q.items()
    }

    def interp(v):
        return np.stack([np.interp(time, keys, x) for x in v.T], axis=1)

    params["Hips", "translation"] = interp(data["hip"])
    w = h.pose(doc["nodes"], order, params, len(time))
    g, nv, f, labels = surface(doc, arr)

    def skin(i):
        return deform(g, {k: w[k][i] @ inv[k] for k in g}, nv) / 1000

    xyz = interp(data["origin"])
    rot = Slerp(keys, R.from_matrix(data["rotation"]))(time).as_matrix()
    return data, w, skin, f, labels, q, xyz, rot


def dist(v, name):
    dims = np.array(SPEC[name][1]) * 1.0
    if name == "bead":
        return np.linalg.norm(v, axis=1) - 26
    if name == "cube":
        dims = np.array([22, 22.2, 22])
    x = np.abs(v) - dims
    return np.linalg.norm(np.maximum(x, 0), axis=1) + np.minimum(x.max(1), 0)


def probe(name):
    n, k = ITEMS[name]
    data, w, skin, f, labels, q, xyz, rot = load(name)
    hands = {
        s: np.unique(
            f[
                np.isin(
                    labels,
                    [s + "Hand"] + [s + d + t for d in h.DIGITS for t in h.LINKS],
                )
            ]
        )
        for s in h.SIDES
    }
    other = np.unique(
        f[
            ~np.isin(
                labels,
                [s + "Hand" for s in h.SIDES]
                + [s + d + t for s in h.SIDES for d in h.DIGITS for t in h.LINKS],
            )
        ]
    )
    body = np.unique(
        f[np.isin(labels, ["Head", "Neck", "Spine", "Chest", "Hips", "UpperChest"])]
    )
    rows = []
    for i in range(len(xyz)):
        v = skin(i)
        local = (v - xyz[i]) @ rot[i] * 1000
        row = {
            "frame": i / 4,
            **{s: float(dist(local[hands[s]], name).min()) for s in h.SIDES},
            "body": float(dist(local[other], name).min()),
        }
        row["hand_to_hand"] = float(
            cKDTree(v[hands["Left"]]).query(v[hands["Right"]])[0].min() * 1000
        )
        if i % 4 == 0:
            row["hand_to_trunk"] = float(
                cKDTree(v[body]).query(v[hands["Right"]])[0].min() * 1000
            )
        rows.append(row)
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
    print(
        name,
        {
            key: min((round(r[key], 2), r["frame"]) for r in rows if key in r)
            for key in rows[0]
            if key != "frame"
        },
        high,
        flush=True,
    )
    print(
        "release",
        np.array([r["Right"] for r in rows[4 * k - 5 : 4 * k + 9]]).round(1),
        flush=True,
    )
    if name == "cube":
        print("left", np.array([r["Left"] for r in rows[:28]]).round(1), flush=True)
    (OUT.parent / (name + "_gap.json")).write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    for name in ITEMS:
        probe(name)
