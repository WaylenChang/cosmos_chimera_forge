"""Focused FK, skin and tactile inspection of the exported 493 keys."""

import argparse
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion434_screen import fk, skin_mesh
from motion432_fist import tile_view
from motion506_front import OUT, SRC, read, rotate, prop, unit
from motion462_verify import pose, overlap
from motion445_skin import test, classify

CLIPS = [prop.CLIP]


def pack():
    clips = [dict(np.load(OUT / (k + ".npz"))) for k in CLIPS]
    q = {k: np.concatenate([s[k] for s in clips]) for k in clips[0]}
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    m, delta = fk(doc, arr, q)
    coords = dict(np.load(OUT / "front_world.npz"))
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
    (OUT / "front_kinematics.json").write_text(
        json.dumps(
            dict(fk_max_m=float(error), local_peak_delta_degrees=peak), indent=2
        ),
        encoding="utf8",
    )
    return q, delta, skin_mesh(doc, arr)


def objects(q, i):
    parts = {}
    for k, (p, col, tri) in prop.geometry().items():
        p = p @ q["rotation"][i].T + q["origin"][i]
        parts[k] = (p, col, tri)
    return parts


def audit(q, delta, data, samples):
    names, x, n, c, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    choice = np.array([classify(k) for k in labels])
    regions = {
        s: faces[(choice[faces] == s).any(1)]
        for s in ("Left", "Right", "Trunk", "Head", "LeftLeg", "RightLeg")
    }
    report = {}
    distances = []
    for i in samples:
        v = pose(q, delta, data, i)[0]
        parts = objects(q, i)
        face = q["origin"][i] + q["rotation"][i] @ prop.face()
        distances.append(
            [
                int(i),
                *face.tolist(),
                float(v[:, 1].min()),
                float(parts["hammer"][0][:, 1].min()),
            ]
        )
        for k, part in parts.items():
            hits = overlap(v, faces, labels, part)
            if hits:
                report.setdefault(k, {})[int(i)] = hits
        for s in ["Left", "Right"]:
            for t in (
                ["Right", "Head", "Trunk", "LeftLeg", "RightLeg"]
                if s == "Left"
                else ["Head", "Trunk", "LeftLeg", "RightLeg"]
            ):
                a = test(v[regions[s]], v[regions[t]])
                if a:
                    report.setdefault(s + "-" + t, {})[int(i)] = a
    print(
        "clearance ranges",
        np.min(distances, 0),
        np.max(distances, 0),
        "hits",
        {k: list(v.items())[:3] for k, v in report.items()},
        flush=True,
    )
    (OUT / "front_contact.json").write_text(
        json.dumps(
            dict(samples=list(map(int, samples)), crossings=report, gaps=distances),
            indent=2,
        ),
        encoding="utf8",
    )


def review(q, delta, data, samples):
    from PIL import Image, ImageDraw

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

        for k, (p, color, idx) in objects(q, i).items():
            add(p, color, idx)
        V, N, C, idx = map(np.concatenate, (verts, normals, cols, indices))
        grip = q["origin"][i] + prop.MID * q["rotation"][i, :, 1]
        for col, (yaw, center, span) in enumerate(
            [
                (0, np.array([0, 1.1, 0.1]), 4.66),
                (-90, np.array([0, 1.1, 0.22]), 4.66),
                (-75, grip, 0.59),
                (55, grip, 0.59),
            ]
        ):
            ax = rotate("y", yaw) @ rotate(
                "x", -24 if col == 3 else -8 if col == 2 else 0
            )
            mask = (
                idx if col < 2 else idx[(np.abs(V - center).max(1) < 0.23)[idx].any(1)]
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
        sheet.crop((0, 0, sheet.width, (row + 1) * 196)).save(OUT / "front.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--views", action="store_true")
    parser.add_argument("--frames", type=int, nargs="+")
    args = parser.parse_args()
    q, d, data = pack()
    if args.views:
        review(
            q,
            d,
            data,
            args.frames or [0, 4, 6, 9, 11, 13, 14, 15, 16, 17, 19, 23, 29, 33],
        )
    else:
        audit(q, d, data, args.frames or range(34))
