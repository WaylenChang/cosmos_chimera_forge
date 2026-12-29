"""Reconstruct 608 trajectories and audit both mounts, aim and skin in isolation."""

import json
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R, Slerp
from motion608_body import h, require, read, SOURCE, OUT, TYPES, prop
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


def load(mode, letter, step=1):
    doc, order, inv, g, nv, f, labels = setup()
    n, k, lock = TYPES[mode]
    count = (n - 1) * 4 // step + 1
    data = dict(np.load(OUT / (f"chr_atk_ranged_{mode}_{letter}_{count}.npz")))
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

    worlds = {
        side: w[side + "Hand"] @ data[prefix + "mount"]
        for side, prefix in [("Left", "left_"), ("Right", "")]
    }
    for side, prefix in [("Left", "left_"), ("Right", "")]:
        require(
            np.max(np.abs(worlds[side][:: 4 * step, :3, 3] - data[prefix + "origin"]))
            < 5e-6,
            "Grip translation",
        )
        require(
            np.max(
                np.abs(worlds[side][:: 4 * step, :3, :3] - data[prefix + "rotation"])
            )
            < 5e-6,
            "Grip angle",
        )
    return data, w, skin, f, labels, q, worlds


def inspect(mode, letter):
    n, k, lock = TYPES[mode]
    data, w, skin, f, labels, q, worlds = load(mode, letter)
    active = "Right" if letter == "r" else "Left"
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
    core, col, tri = prop.geometry()["wand"]
    parts = {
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
    nonhands = np.setdiff1d(np.unique(f), np.r_[parts["Left"], parts["Right"]])
    hits = {}
    rows = []
    for i in range(0, (n - 1) * 16 + 1, 4):
        v = skin(i)
        row = {"key": i / 16}
        points = {}
        for s, world in worlds.items():
            r = world[i, :3, :3]
            o = world[i, :3, 3]
            points[s] = core @ r.T + o
            local = (v - o) @ r
            hand = local[parts[s]]
            row[s + "_radius_mm"] = float(
                1000 * np.linalg.norm(hand[:, ::2], axis=1).min()
            )
            reach = np.maximum(
                np.maximum(
                    core.min(0) - local[nonhands], local[nonhands] - core.max(0)
                ),
                0,
            )
            row[s + "_body_box_mm"] = float(np.linalg.norm(reach, axis=1).min() * 1000)
            if (
                i % 16 == 0
                or abs(i - k * 16) < 40
                or min(row[s + "_body_box_mm"], row[s + "_radius_mm"]) < 14
            ):
                near = (
                    (local < core.max(0) + 0.015) & (local > core.min(0) - 0.015)
                ).all(1)
                test = near[f].any(1)
                cross = tool_hits(local * 1000, f[test], labels[test], core, tri)
                if cross:
                    hits[str(i / 16) + s] = dict(cross)
        row["minimum_y"] = float(min(x[:, 1].min() for x in points.values()))
        row["pair_mm"] = float(
            cKDTree(points["Right"]).query(points["Left"])[0].min() * 1000
        )
        rows.append(row)
    tip = (worlds[active] @ np.r_[prop.MUZZLE, 1])[:, :3]

    aim = data["aim"][4 * k]
    require(np.max(np.abs(tip[::4] - data["muzzle"])) < 3e-6, "Wrong firing socket")
    require(np.allclose(aim, data["rays"][len(data["rays"]) // 2]), "Ray order")
    report = dict(
        minimum={a: min(r[a] for r in rows) for a in rows[0] if a != "key"},
        hits=hits,
        peak=high,
        feet={
            s: float(
                np.linalg.norm(
                    w[s + "Foot"][:, :3, 3] - w[s + "Foot"][0, :3, 3], axis=1
                ).max()
            )
            for s in h.SIDES
        },
    )
    print(
        mode,
        letter,
        len(hits),
        str(hits)[:90],
        report["minimum"]["pair_mm"],
        high,
        flush=True,
    )
    return report


if __name__ == "__main__":
    results = {}
    for mode in TYPES:
        for letter in "rl":
            results[mode + "_" + letter] = inspect(mode, letter)
            (OUT.parent / "validation.json").write_text(
                json.dumps(results, indent=2), encoding="utf8"
            )
