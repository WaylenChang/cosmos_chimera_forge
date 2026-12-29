"""Focused FK, skin and tactile inspection of the exported 455 keys."""

import argparse
import json
from collections import Counter
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion434_screen import fk, skin_mesh
from motion430_fist import crossing
from motion432_fist import tile_view
from motion455_body import OUT, CLIPS, SRC, read, rotate, rod, unit


def pack():
    clips = [dict(np.load(OUT / (k + ".npz"))) for k in CLIPS]
    q = {k: np.concatenate([s[k] for s in clips]) for k in clips[0]}
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    m, delta = fk(doc, arr, q)
    coords = dict(np.load(OUT / "world.npz"))
    error = max(
        np.linalg.norm(m[k][:, :3, 3] - v, axis=1).max()
        for k, v in coords.items()
        if k in m
    )
    peak = {
        k: max(
            float(
                np.degrees(
                    (R.from_quat(s[k][1:]) * R.from_quat(s[k][:-1]).inv()).magnitude()
                ).max()
            )
            for s in clips
        )
        for k in m
        if k in q
    }
    print(
        "FK max m",
        error,
        "rot peak",
        sorted(peak.items(), key=lambda p: -p[1])[:9],
        flush=True,
    )
    print(
        "points",
        [
            (
                i,
                q["line"][i, 4].round(2).tolist(),
                q["float_origin"][i].round(2).tolist(),
            )
            for i in [0, 10, 16, 29, 110, 126, 178]
        ],
        flush=True,
    )
    (OUT / "kinematics.json").write_text(
        json.dumps(
            dict(fk_max_m=float(error), local_peak_delta_degrees=peak), indent=2
        ),
        encoding="utf8",
    )
    return q, delta, skin_mesh(doc, arr)


def pose(q, delta, data, i):
    names, x, n, c, faces, j, w = data
    transform = np.stack([delta[k][i, :3] for k in names])
    mat = np.einsum("ntij,nt->nij", transform[j], w)
    v = np.einsum("nij,nj->ni", mat[:, :, :3], x) + mat[:, :, 3]
    normal = np.einsum("nij,nj->ni", mat[:, :, :3], n)
    return v, normal, c, faces


def overlap(body, faces, labels, part):
    p, _, idx = part
    low, high = p.min(0), p.max(0)
    rows = np.arange(len(faces))
    for ax in np.argsort(high - low):
        coord = body[faces[rows], ax]
        rows = rows[(coord.min(1) <= high[ax]) & (coord.max(1) >= low[ax])]
        if not len(rows):
            return {}
    b = body[faces[rows]]
    a = p[idx]
    low, high = a.min(1), a.max(1)
    small, big = b.min(1), b.max(1)
    found = Counter()
    for k0 in range(0, len(small), 128):
        sl = slice(k0, k0 + 128)
        ii, jj = np.where(
            ((small[sl, None, :] <= high) & (big[sl, None, :] >= low)).all(2)
        )
        if not len(ii):
            continue
        ii += k0
        aa = a[jj] * 1000
        bb = b[ii] * 1000
        hit = crossing(aa, bb) | crossing(bb, aa)
        found.update(labels[faces[rows[ii[hit]], 0]].tolist())
    return dict(found)


def audit(q, delta, data, samples):
    names, x, n, c, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    report = {}
    geo = rod.geometry()
    # Split tightly at the reel, rings and shaft. Loose ranges are used
    # only to reject triangle boxes, never as a penetration score.
    p, col, idx = geo["rod"]
    parts = []
    for a, b in [(0, 420), (420, 948), (948, 1476), (1476, 2004), (2004, 2532)]:
        parts.append((p[a:b], col[a:b], np.arange(b - a).reshape(-1, 3)))
    for i in samples:
        v = pose(q, delta, data, i)[0]
        local = (v - q["origin"][i]) @ q["rotation"][i]
        for num, part in enumerate(parts):
            hits = overlap(local, faces, labels, part)
            if hits:
                report.setdefault("rod" + str(num), {})[int(i)] = hits
        local = (v - q["crank_origin"][i]) @ q["crank_rotation"][i]
        hits = overlap(local, faces, labels, geo["crank"])
        if hits:
            report.setdefault("crank", {})[int(i)] = hits
    print({k: list(v) for k, v in report.items()}, flush=True)
    (OUT / "crossings.json").write_text(
        json.dumps(dict(samples=list(map(int, samples)), crossings=report), indent=2),
        encoding="utf8",
    )


def review(q, delta, data, samples):
    from PIL import Image, ImageDraw
    from motion439_grip import bar

    sheet = Image.new("RGB", (336 * 4, 196 * len(samples)), (12, 16, 24))
    dr = ImageDraw.Draw(sheet)
    for row, i in enumerate(samples):
        v, normal, c, faces = pose(q, delta, data, i)
        verts = [v]
        normals = [normal]
        cols = [c]
        indices = [faces]

        def add(p, color, idx):
            pts = p[idx]
            N = unit(np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0]))
            indices.append(
                sum(map(len, verts)) + np.arange(len(pts) * 3).reshape(-1, 3)
            )
            verts.append(pts.reshape(-1, 3))
            normals.append(np.repeat(N, 3, axis=0))
            cols.append((color[idx].reshape(-1, 3).clip(0, 1) ** 0.4545) * 255)

        for k, (p, color, idx) in rod.geometry().items():
            if k == "fish" and not q["fish_visible"][i]:
                continue
            key = "" if k == "rod" else k + "_"
            p = p @ q[key + "rotation"][i].T + q[key + "origin"][i]
            add(p, color, idx)
        line = np.vstack([q["line"][i], q["hook"][i]])
        for a, b in zip(line, line[1:]):
            add(*bar(a, b, 0.0038, [0.81, 0.75, 0.4], sides=6))
        V, N, C, idx = map(np.concatenate, (verts, normals, cols, indices))
        for col, (yaw, center, span) in enumerate(
            [
                (0, np.array([0, 1.45, 0.5]), 5.6),
                (-90, np.array([0, 1.42, 0.91]), 5.9),
                (45, q["origin"][i], 1.05),
                (-65, q["origin"][i], 1.05),
            ]
        ):
            ax = rotate("y", yaw)
            mask = (
                idx if col < 2 else idx[(np.abs(V - center).max(1) < 0.62)[idx].any(1)]
            )
            im = tile_view(
                (V - center) * (0.185 / span),
                N,
                (None, mask, C),
                ax[:, 0],
                ax[:, 2],
                np.zeros(3),
            )
            sheet.paste(im, (336 * col, 196 * row))
            dr.text((336 * col + 8, 196 * row + 8), str(i), fill="white")
        sheet.crop((0, 0, sheet.width, (row + 1) * 196)).save(OUT / "views.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--views", action="store_true")
    parser.add_argument("--frames", type=int, nargs="+")
    args = parser.parse_args()
    if args.views:
        review(
            *pack(),
            args.frames
            or [0, 11, 16, 20, 29, 94, 99, 103, 110, 125, 142, 158, 178, 194],
        )
    else:
        audit(*pack(), args.frames or range(195))
