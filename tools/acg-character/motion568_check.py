"""Reconstruct skin from saved 568 channels and audit ground placement."""

import json
import hashlib
import numpy as np
from PIL import Image, ImageDraw

from scipy.spatial.transform import Rotation as R, Slerp
import motion430_skin as sk
import motion430_fist as hand

from motion433_check import surface
from motion449_check import order_all

from motion568_body import h, require, read, SOURCE, OUT, NAME
import motion568_prop as prop


def load(count=157):
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong model")
    data = dict(np.load(OUT / (NAME + f"_{count}.npz")))
    p = dict(np.load(OUT / "world.npz"))
    time, hip, q = (
        data["time"],
        data["hip"],
        {
            k: data[k]
            for k in json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
        },
    )
    require(
        len(q) == 53
        and len(time) == count
        and np.allclose(hip, p["Hips"][:: 156 // (count - 1)]),
        "Channels",
    )
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    times = np.arange(625) * (count - 1) / 624

    def sample(v):
        return Slerp(np.arange(count), R.from_quat(v))(times).as_quat()

    params = {(k, "rotation"): sample(v) for k, v in q.items()}
    params["Hips", "translation"] = np.stack(
        [np.interp(times, np.arange(count), x) for x in hip.T], axis=1
    )
    w = h.pose(doc["nodes"], order, params, len(times))
    require(
        max(
            np.max(
                np.abs(w[k][:: 624 // (count - 1), :3, 3] - v[:: 156 // (count - 1)])
            )
            for k, v in p.items()
        )
        < 1e-5,
        "FK mismatch",
    )
    g, n, f, labels = surface(doc, arr)

    def skin_at(i):
        return hand.deform(g, {k: w[k][i] @ inv[k] for k in g}, n) / 1000

    return data, w, skin_at, f, labels, q


def views(sheet, draw, col, i, v, faces, w, data, meshes, labels):
    colors = np.tile([0.82, 0.87, 0.92], (len(v), 1))
    for s, hue in zip(h.SIDES, [[0.36, 0.81, 0.95], [1, 0.62, 0.41]]):
        colors[
            np.unique(
                faces[
                    np.isin(
                        labels,
                        [s + "Hand"] + [s + d + k for d in h.DIGITS for k in h.LINKS],
                    )
                ]
            )
        ] = hue
    pts, c, tri = meshes["trap"]
    groups = [(v, colors, faces), (pts + data["origin"][i], np.sqrt(c), tri)]
    x = np.vstack([g[0] for g in groups])
    c = np.vstack([g[1] for g in groups])
    ix = np.ascontiguousarray(
        np.vstack(
            [g[2] + sum(len(k[0]) for k in groups[:j]) for j, g in enumerate(groups)]
        ),
        dtype=np.int32,
    )
    a, b, d = x[ix].transpose(1, 0, 2)
    normals = sk.unit(
        np.column_stack(
            [
                np.bincount(ix.ravel(), weights=np.repeat(y, 3), minlength=len(x))
                for y in np.cross(b - a, d - a).T
            ]
        )
    )
    target = [0, 0.83, 0.13]
    focus = data["origin"][i]
    center = w["RightHand"][i * 4, :3, 3]
    shots = [
        ([1, 0, 0], [-0.1, 0.06, 1], target, 1.82),
        ([0, 0, 1], [-1, 0.08, 0.03], target, 1.82),
        ([-1, 0, 0], [0.1, 0.05, -1], target, 1.82),
        ([0, 0, 1], [-1, 0.25, 0.12], focus, 0.579),
        ([1, 0, 0], [0.21, 0.25, 1], focus, 0.673),
        ([1, 0, 0], [0.21, 1, 0.05], focus, 0.64),
        ([0, 0, 1], [-1, 0.06, -0.05], center, 0.312),
        ([0, 0, -1], [1, 0.12, 0.08], focus, 0.564),
    ]
    for row, (right, z, p, width) in enumerate(shots):
        tile = sk.tile(draw, x, normals, (None, ix, c * 255), right, z, p, width)
        ImageDraw.Draw(tile).text((6, 5), f"f{i / 4:g}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


SAMPLES = [0, 20, 40, 56, 64, 72, 80, 88, 92, 96, 104, 112, 124, 140, 156]


def verify(step=4):
    from motion472_check import nearest
    from motion551_audit import pairs

    data, w, skin_at, f, labels, q = load()
    meshes = prop.geometry()
    draw = sk.renderer()
    sk.W = sk.H = 210
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 8 * sk.H))
    for j, i in enumerate(SAMPLES):
        views(sheet, draw, j, i, skin_at(i * 4), f, w, data, meshes, labels)
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)
    pts, c, tri = meshes["trap"]
    legs = np.isin(labels, [s + k for s in h.SIDES for k in ["UpperLeg", "LowerLeg"]])
    arms = np.isin(
        labels, [s + k for s in h.SIDES for k in ["LowerArm", "UpperArm", "Hand"]]
    )
    chest = np.isin(labels, ["Chest", "UpperChest", "Spine", "Head"])
    rows = []
    for i in sorted(set(range(0, 157, step)) | set(range(88, 114))):
        v = skin_at(i * 4)
        row = dict(
            frame=i / 4,
            arm_leg_vertex_mm=nearest(v, np.unique(f[legs]), np.unique(f[arms])),
            leg_chest_vertex_mm=nearest(v, np.unique(f[legs]), np.unique(f[chest])),
        )
        p = pts + data["origin"][i]
        near = ((v >= p.min(0) - 0.025) & (v <= p.max(0) + 0.025)).all(1)
        k = near[f].any(1)
        hits = {}
        if k.any():
            bt = v[f[k]]
            test = (
                (p[tri].min(1) <= bt.max((0, 1))) & (p[tri].max(1) >= bt.min((0, 1)))
            ).all(1)
            group = np.vstack([v, p])
            triangles = np.vstack([f[k], tri[test] + len(v)])
            leg = np.arange(len(triangles)) < int(k.sum())
            if test.any():
                hits = pairs(
                    group * 1000,
                    triangles,
                    np.r_[labels[k], np.full(test.sum(), "trap")],
                    leg,
                    ~leg,
                )
        row["hits"] = dict(hits)
        row["forearm_core_mm"] = nearest(
            v,
            np.unique(f[np.isin(labels, ["LeftLowerArm", "RightLowerArm"])]),
            np.unique(f[chest]),
        )
        row["sole_y"] = float(v[:, 1].min())
        if i <= 88:
            a = np.radians(prop.ANGLE)
            for s, sgn in zip(h.SIDES, [1, -1]):
                for digit in h.DIGITS:
                    tip = (
                        v[np.unique(f[labels == s + digit + "Distal"])]
                        - data["origin"][i]
                        - prop.grip(sgn)
                    )
                    perp = tip @ np.array([[1, 0], [0, np.sin(a)], [0, -np.cos(a)]])
                    row[s + digit] = float(
                        np.linalg.norm(perp, axis=1).min() * 1000 - 16.4
                    )
        rows.append(row)
        if i % 12 == 0 or hits:
            print(
                i / 4,
                round(row["arm_leg_vertex_mm"], 1),
                round(row["leg_chest_vertex_mm"], 1),
                str(list(hits))[:128],
                flush=True,
            )
    (OUT.parent / "validation.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    verify()
