"""Reconstruct 621 trajectories and audit the right mount, aim and skin in isolation."""

import json
from motion527_check import assemble
import numpy as np

from scipy.spatial.transform import Rotation as R, Slerp
from motion621_body import h, require, read, SOURCE, OUT, CLIPS, prop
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
    n = CLIPS[mode]
    count = (n - 1) * 4 // step + 1
    data = dict(np.load(OUT / (f"{mode}_{count}.npz")))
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


@lru_cache(None)
def facial():
    return assemble()


def inspect(mode):
    report = {}
    shot = mode.endswith("shot")
    core, _, tri = prop.geometry()["tube"]
    for step in [4, 1]:
        data, w, skin, f, labels, q, xyz, rot = load(mode, step)
        mount = w["RightHand"] @ data["mount"]
        err = np.linalg.norm(mount[:, :3, 3] - xyz, axis=1)
        key_error = float(err[:: 4 * step].max() * 1000)
        require(key_error < 0.001, "Hand tracking")
        steps = max(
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
        report[str(len(data["time"]))] = dict(
            peak=steps, grip_mm=float(err.max() * 1000), key_grip_mm=key_error
        )
    if not shot:
        require(all(np.allclose(u[0], u[-1]) for u in q.values()), "Loop")
    at, af, ag, _ = facial()
    doc, order, inv, *_ = setup()
    head = w["Head"] @ inv["Head"]
    face_ids = np.unique(af[np.isin(ag, [0, 21, 22])])
    v = (at(w, 0)[face_ids] - head[0, :3, 3]) @ head[0, :3, :3]
    dataface = {
        j: np.searchsorted(face_ids, np.unique(af[ag == j])) for j in [0, 21, 22]
    }
    faces = af[np.isin(ag, [0, 21, 22])]
    ids = np.searchsorted(face_ids, faces)
    cats = ag[np.isin(ag, [0, 21, 22])].astype(str)
    hand = np.unique(
        f[
            np.isin(
                labels,
                ["RightHand"] + ["Right" + d + t for d in h.DIGITS for t in h.LINKS],
            )
        ]
    )
    arm = np.unique(f[np.isin(labels, ["RightLowerArm", "RightUpperArm"])])
    near = []
    crossings = {}
    for i in range(len(xyz)):
        if shot and 10 * 16 <= i <= 17 * 16:
            x = (v @ head[i, :3, :3].T + head[i, :3, 3] - mount[i, :3, 3]) @ mount[
                i, :3, :3
            ]
            radial = np.linalg.norm(x[:, ::2], axis=1)
            edge = np.hypot(np.maximum(0, radial - prop.RIM), x[:, 1] - prop.MOUTH)
            near.append(
                [float(edge[dataface[j]].min() * 1000) for j in [0, 21, 22]] + [i / 16]
            )
            mask = ((radial < 0.025) & (x[:, 1] > 0.06))[ids].any(1)
            if mask.any():
                cross = tool_hits(x * 1000, ids[mask], cats[mask], core, tri)
                if cross:
                    crossings[str(i / 16)] = dict(cross)
    if shot:
        hold = np.array([r for r in near if 12 <= r[-1] <= 15])
        report["rim_mm"] = np.vstack([hold.min(0), hold.max(0)]).tolist()
        report["lip_crossings"] = crossings
        print(mode, report["rim_mm"], str(crossings)[:100], flush=True)
    hits = {}
    rows = []
    for i in range(0, len(xyz), 4 if shot else 16):
        v = skin(i)
        local = (v - mount[i, :3, 3]) @ mount[i, :3, :3]
        r = np.linalg.norm(local[:, ::2], axis=1)
        mask = (
            (r < 0.04)
            & (local[:, 1] >= prop.TIP - 0.02)
            & (local[:, 1] <= prop.MOUTH + 0.025)
        )[f].any(1)
        if i % 16 == 0 or shot and 10 * 16 <= i <= 16 * 16:
            cross = tool_hits(local * 1000, f[mask], labels[mask], core, tri)
            if cross:
                hits[str(i / 16)] = dict(cross)
        rows.append(
            {
                "grip_radius": float(r[hand].min() * 1000),
                "arm_radius": float(r[arm].min() * 1000),
            }
        )
    report["skin_hits"] = hits
    report["min_mm"] = {k: min(r[k] for r in rows) for k in rows[0]}
    print(mode, str(report)[:445], flush=True)
    return report


if __name__ == "__main__":
    rows = {s: inspect(s) for s in reversed(CLIPS)}
    (OUT.parent / "validation.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )
