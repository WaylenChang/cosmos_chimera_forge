"""Reconstruct skin from saved 558 channels and audit backpack interaction."""

import json
import hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R, Slerp
import motion430_skin as sk
import motion430_fist as hand
from motion433_check import surface
from motion449_check import order_all

from motion558_body import h, require, read, SOURCE, OUT, NAME
import motion558_prop as prop

from motion558_pack import joined, capture, posed


def load(count=241):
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
        and np.allclose(hip, p["Hips"][:: 240 // (count - 1)]),
        "Channels",
    )
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    times = np.arange(961) * (count - 1) / 960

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
                np.abs(w[k][:: 960 // (count - 1), :3, 3] - v[:: 240 // (count - 1)])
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


def views(sheet, draw, col, i, v, faces, w, data, meshes, fixed, inv, labels):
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
    groups = [
        (v, colors, faces),
        (posed(fixed, w, inv, i * 4), np.sqrt(fixed[1]), fixed[2]),
    ]
    for k, (pts, c, f) in meshes.items():
        if k == "bag":
            if not data["visible"][i]:
                f = f[:-120]
            pts = pts @ data["rotation"][i].T + data["origin"][i]
        else:
            pts = pts @ data["lid_rotation"][i].T + data["lid_origin"][i]
        groups.append((pts, np.sqrt(c), f))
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
    target = [0, 0.83, 0.04]
    focus = data["origin"][i]
    center = w["RightHand"][i * 4, :3, 3]
    shots = [
        ([1, 0, 0], [-0.1, 0.06, 1], target, 1.82),
        ([0, 0, 1], [-1, 0.08, 0.03], target, 1.82),
        ([-1, 0, 0], [0.1, 0.05, -1], [0, 1.14, 0], 0.96),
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


SAMPLES = [0, 24, 40, 52, 64, 76, 88, 100, 108, 120, 132, 152, 180, 200, 240]


def preview():
    data, w, skin_at, f, labels, q = load()
    raw, doc, arr = read(SOURCE)
    order, inv, _ = h.rig(doc, arr)
    fixed = joined({k: v for k, v in capture(doc, arr).items() if k not in prop.HIDDEN})
    draw = sk.renderer()
    sk.W = sk.H = 210
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 8 * sk.H))
    meshes = prop.geometry()
    for j, i in enumerate(SAMPLES):
        views(sheet, draw, j, i, skin_at(i * 4), f, w, data, meshes, fixed, inv, labels)
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)
    print(
        "Step deg",
        max(
            (
                np.rad2deg(
                    (R.from_quat(a[:-1]).inv() * R.from_quat(a[1:])).magnitude()
                ).max(),
                k,
            )
            for k, a in q.items()
        ),
        flush=True,
    )


if __name__ == "__main__":
    preview()
