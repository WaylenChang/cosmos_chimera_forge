"""Reconstruct 625 trajectories and audit both mounts, aim and skin in isolation."""

import json
from motion449_check import order_all
from functools import lru_cache

import numpy as np

from scipy.spatial.transform import Rotation as R, Slerp
from motion625_body import h, require, read, SOURCE, OUT, CLIPS, prop
from motion433_check import surface
from motion430_fist import deform
from motion430_fist import crossing
from collections import Counter


def tool_hits(v, faces, labels, points, indices):
    skin = v[faces]
    tool = points[indices] * 1000
    lo, hi = skin.min(1), skin.max(1)
    a, b = tool.min(1), tool.max(1)
    # Sort on axial extent first, then cull along both remaining axes.
    order = np.argsort(a[:, 2])
    chunks = np.array_split(order, 24)
    out = Counter()
    for ids in chunks:
        may = np.where(((lo <= b[ids].max(0)) & (hi >= a[ids].min(0))).all(1))[0]
        if not len(may):
            continue
        tests = (lo[may, 0, None] <= b[ids, 0]) & (hi[may, 0, None] >= a[ids, 0])
        for j in (1, 2):
            tests &= (lo[may, j, None] <= b[ids, j]) & (hi[may, j, None] >= a[ids, j])
        i, j = np.where(tests)
        if not len(i):
            continue
        s, t = skin[may[i]], tool[ids[j]]
        out.update(labels[may[i[crossing(s, t) | crossing(t, s)]]])
    return out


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


def inspect(mode):
    report = {}
    core, _, tri = prop.geometry()["gun"]
    for step in [4, 1]:
        data, w, skin, f, labels, q, xyz, rot = load(mode, step)
        err = {}
        for side, field in [("Right", "mount"), ("Left", "left_mount")]:
            m = w[side + "Hand"] @ data[field]
            e = np.linalg.norm(m[:, :3, 3] - xyz, axis=1)
            err[side] = [float(e[:: 4 * step].max() * 1000), float(e.max() * 1000)]
            require(e[:: 4 * step].max() < 0.000001, "Hand tracking")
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
        report[str(len(data["time"]))] = dict(peak=steps, grip_mm=err)
    hits = {}
    rows = []
    for i in range(0, len(xyz), 4):
        v = skin(i)
        local = (v - m[i, :3, 3]) @ m[i, :3, :3]
        mask = (
            ((local > (core.min(0) - 0.025)) & (local < (core.max(0) + 0.025))).all(1)
        )[f].any(1)
        cross = tool_hits(local * 1000, f[mask], labels[mask], core, tri)
        if cross:
            hits[str(i / 16)] = dict(cross)
        row = {}
        for side, s in zip(h.SIDES, [1, -1]):
            hand = np.unique(
                f[
                    np.isin(
                        labels,
                        [side + "Hand"]
                        + [side + d + t for d in h.DIGITS for t in h.LINKS],
                    )
                ]
            )
            p = (local[hand] - prop.seat(s)) @ prop.tilt(s)
            row[side] = float(
                np.linalg.norm(p[:, ::2], axis=1).min() * 1000 - prop.GRIP * 1000
            )
        x = local - prop.PAD
        r = np.linalg.norm(x[:, :2], axis=1)
        row["pad"] = float(np.hypot(np.maximum(0, r - 0.032), x[:, 2]).min() * 1000)
        rows.append(row)
    report["shell_mm"] = {
        k: [min(r[k] for r in rows), max(r[k] for r in rows)] for k in rows[0]
    }
    length = np.linalg.norm(np.diff(data["nodes"], axis=1), axis=2).sum(1)
    report["line_m"] = {str(i): float(length[i * 4]) for i in [0, 10, 14, 19, 24, 29]}
    report["line_angle_deg"] = np.degrees(
        np.arccos(
            (data["aim"] * (data["target"] - data["muzzle"])).sum(1)
            / np.linalg.norm(data["target"] - data["muzzle"], axis=1)
        )
    ).max()
    print(str(report)[:940], str(hits)[:500])
    report["hits"] = hits
    return report


if __name__ == "__main__":
    rows = {s: inspect(s) for s in CLIPS}
    (OUT.parent / "validation.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )
