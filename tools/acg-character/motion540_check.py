"""Audit saved FK, actual grip skin, limb crossings and projectile, then render selected samples."""

import sys
import json
from hashlib import sha256
import motion431_contact as distance
import numpy as np
from PIL import Image, ImageDraw
import motion430_skin as sk
from motion434_screen import fk, skin_mesh
from motion462_verify import pose
from motion445_skin import test, classify, deform_blocks


from motion540_body import (
    THROW,
    CATCH,
    OUT,
    SRC,
    read,
    h,
    evidence,
    require,
)
from motion540_prop import geometry
from motion431_legs import profile


def render(draw, case, skin, j, mats, meshes, sheet):
    clip, i = case
    v, normal, color, faces = skin
    blocks = [(v, normal, color, faces)]
    for key in ("boomerang",):
        points, c, f = meshes[key]
        mat = mats[key][i]
        norm = np.zeros_like(points)
        a, b, d = points[f].transpose(1, 0, 2)
        np.add.at(norm, f, np.cross(b - a, d - a)[:, None, :])
        blocks.append(
            (
                points @ mat[:3, :3].T + mat[:3, 3],
                sk.unit(norm) @ mat[:3, :3].T,
                255 * c,
                f,
            )
        )
    x, n, c = [np.vstack([m[k] for m in blocks]) for k in range(3)]
    idx = np.ascontiguousarray(
        np.vstack(
            [b[3] + sum(len(u[0]) for u in blocks[:k]) for k, b in enumerate(blocks)]
        ),
        np.int32,
    )
    poses = [
        ([1, 0, 0], [0, 0.06, 1], [0, 0.84, 0.2], 1.98),
        ([0, 0, 1], [-1, 0.12, 0.01], [0, 0.84, 0.30], 1.98),
        ([-1, 0, 0], [0, 0.28, -1], [0, 0.84, 0.23], 1.98),
        ([-1, 0, 0], [0, 1, -0.01], [0, 0.9, 0.33], 1.98),
    ]
    for k, side in [("boomerang", -1), ("boomerang", 1)]:
        r = mats[k][i, :3, :3]
        poses.append(
            (
                r @ np.array([0, 0, -side]),
                r @ np.array([-side * 2.6, 0.36, -0.38]),
                mats[k][i, :3, 3],
                0.255,
            )
        )
    for row, args in enumerate(poses):
        pic = sk.tile(draw, x, n, (None, idx, c), *args)
        if row == 0:
            ImageDraw.Draw(pic).text(
                (5, 4), clip.split("_")[-1] + f" {i / 4:g}", fill="white"
            )
        sheet.paste(pic, (j * sk.W, row * sk.H))


def run(fast=False):
    _, doc, arr = read(SRC)
    bind = profile(doc, arr)
    data = skin_mesh(doc, arr)
    names, x, _, _, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    classes = np.array([classify(k) for k in labels])
    areas = {
        k: faces[(classes[faces] == k).any(1)]
        for k in ("Trunk", "Head", "LeftLeg", "RightLeg", "Left", "Right")
    }
    for s in h.SIDES:
        upper = s + "UpperArm"
        zone = ((x[:, 0] - bind[upper][0, 3]) * (1 if s == "Left" else -1) > 0.063) & (
            labels == upper
        )
        areas[upper] = faces[zone[faces].all(1)]
    face_labels = labels[faces[:, 0]]
    meshes = geometry()
    draw = sk.renderer()
    sk.W = sk.H = 198
    samples = {
        THROW: [0, 4, 6, 8, 9, 10, 11, 13, 17, 23],
        CATCH: [0, 3, 4, 5, 6, 7, 8, 10, 13, 17],
    }
    report = {}
    if not (
        distance.CACHE
        / ("distance_" + sha256(distance.C.encode()).hexdigest()[:12] + ".dll")
    ).is_file():
        distance.CACHE = OUT
    measure = distance.binary()
    facets = np.ascontiguousarray(faces, dtype=np.int32)

    def inspect(v, regions):
        boxes = {}
        for region, indices in regions.items():
            p, q, r = v[indices].transpose(1, 0, 2)
            bot = np.minimum(p, np.minimum(q, r))
            top = np.maximum(p, np.maximum(q, r))
            boxes[region] = (bot, top, bot.min(0), top.max(0))

        def contact(part, k):
            a, b, lo, hi = boxes[part]
            c, d, mx, my = boxes[k]
            if (lo > my).any() or (hi < mx).any():
                return 0
            g = ((a <= my) & (b >= mx)).all(1)
            if not g.any():
                return 0
            f = ((c <= b[g].max(0)) & (d >= a[g].min(0))).all(1)
            if not f.any():
                return 0
            return test(v[regions[part][g]], v[regions[k][f]])

        return contact

    joints = ["Hand"] + [k + "Distal" for k in h.DIGITS]
    groups = {}
    for key, side in [("boomerang", "Right")]:
        group = np.zeros(len(faces), dtype=np.int32)
        for code, k in enumerate(joints, 1):
            group[face_labels == side + k] = code
        groups[key] = group
    contracts = evidence()
    for clip in [THROW, CATCH]:
        c = contracts[clip]
        n = 4 * (c["frames"] - 1) + 1
        q = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        m, d = fk(doc, arr, q)
        fixed = m["RightHand"] @ q["mount"]
        held = q["held"]
        require(
            np.max(np.abs(fixed[held, :3, 3] - q["origin"][held])) < 1e-5
            and np.max(np.abs(fixed[held, :3, :3] - q["rotation"][held])) < 1e-5,
            "Mount",
        )
        mat = fixed.copy()
        mat[:, :3, :3] = q["rotation"]
        mat[:, :3, 3] = q["origin"]
        mats = {"boomerang": mat}
        sheet = Image.new("RGB", (len(samples[clip]) * sk.W, 6 * sk.H))
        hits = {}
        count = 0
        clearances = []
        for i in np.array(samples[clip]) * 4 if fast else np.arange(n):
            if (
                (fast or "--metrics" not in sys.argv)
                and i // 4 in samples[clip]
                and i % 4 == 0
            ):
                skin = pose(q, d, data, i)
                v = skin[0]
                render(
                    draw,
                    (clip, i),
                    skin,
                    samples[clip].index(i // 4),
                    mats,
                    meshes,
                    sheet,
                )
            else:
                transforms = np.stack([d[k][i, :3] for k in names])
                v = deform_blocks(transforms, j, w, x)
            v = np.ascontiguousarray(v, dtype=float)
            gaps = {}

            def record(k, value):
                if value:
                    hits.setdefault(k, {})[float(i) / 4] = value

            geoms = {}
            for key, (pts, _, indices) in meshes.items():
                mat = mats[key][i]
                p = pts @ mat[:3, :3].T + mat[:3, 3]
                geoms[key] = p[indices]
                readings = [
                    measure(v, facets, groups[key], t, len(joints) + 1)
                    for t in np.array_split(geoms[key], (len(indices) + 167) // 168)
                ]
                mm = 1000 * np.sqrt(np.min([r[:, 0] for r in readings], axis=0))
                gaps[key] = dict(zip(["other"] + joints, mm.tolist()))
                for r in readings:
                    for z in np.flatnonzero(r[:, 3] > 0):
                        record(key + "_" + face_labels[int(r[z, 1])], int(r[z, 3]))
            clearances.append(gaps)
            check = inspect(v, areas)

            for s, t in [("Left", "Right"), ("Right", "Left")]:
                for part in (s, s + "UpperArm"):
                    for k in ("Trunk", "Head", "LeftLeg", "RightLeg", t):
                        record(part + "_" + k, check(part, k))
            count += 1
            if count % 30 == 0:
                print(clip, count, list(hits), flush=True)
        if "--metrics" not in sys.argv:
            sheet.save(OUT / (clip + ".jpg"), quality=95)
        print(
            clip,
            count,
            {k: (len(v), list(v.items())[:2]) for k, v in hits.items()},
            flush=True,
        )
        report[clip] = dict(samples=count, hits=hits, clearance_mm=clearances)
    (OUT / ("preview.json" if fast else "audit.json")).write_text(
        json.dumps(report, indent=1), encoding="utf8"
    )
    require(
        not any(d["hits"] for d in report.values()),
        "Skin or equipment crossing detected",
    )


if __name__ == "__main__":
    run("--fast" in sys.argv)
