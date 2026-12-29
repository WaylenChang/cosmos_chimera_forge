"""Audit saved FK, actual grip skin, limb crossings and both tools, then render selected samples."""

import sys
import json
from hashlib import sha256
import motion431_contact as distance
import numpy as np
from PIL import Image, ImageDraw
import motion430_skin as sk
from motion434_screen import fk, skin_mesh

from motion445_skin import test, classify, deform_blocks


from motion624_body import OUT, SRC, read, h, evidence, require
from motion624_prop import geometry
from motion431_legs import profile


def cord(p):
    # Circumscribed 8-sided tube, nominal radius 3 mm.
    edges = []
    v = []
    for j, (a, b) in enumerate(zip(p, p[1:])):
        u = (b - a) / np.linalg.norm(b - a)
        x = np.cross(u, np.eye(3)[np.argmin(abs(u))])
        x /= np.linalg.norm(x)
        y = np.cross(u, x)
        t = np.arange(8) * np.pi / 4
        off = (0.00325 * (x[:, None] * np.cos(t) + y[:, None] * np.sin(t))).T
        start = len(v)
        v.extend(a + off)
        v.extend(b + off)
        for k in range(8):
            first = start + k
            second = start + (k + 1) % 8
            edges.extend([[first, second, first + 8], [second, second + 8, first + 8]])
    return (
        np.array(v),
        np.tile([0.67, 0.46, 0.26], (len(v), 1)),
        np.array(edges, np.int32),
    )


def pose(q, d, data, i):
    names, x, n, c, f, j, w = data
    transforms = np.stack([d[k][i, :3] for k in names])
    v = deform_blocks(transforms, j, w, x)
    transforms[:, :, 3] = 0
    return v, deform_blocks(transforms, j, w, n), c, f


def render(draw, case, skin, j, mats, meshes, sheet):
    clip, i = case
    v, normal, color, faces = skin
    blocks = [(v, normal, color, faces)]
    for key in meshes:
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
        ([1, 0, 0], [0, 0.06, 1], [0, 1.06, 0.18], 2.66),
        ([0, 0, 1], [-1, 0.12, 0.01], [0, 1.06, 0.18], 2.66),
        ([-1, 0, 0], [0, 0.28, -1], [0, 1.06, 0.18], 2.66),
        ([-1, 0, 0], [0, 1, -0.01], [0, 0.9, 0.18], 2.66),
    ]
    for k in ["handle", "pouch"]:
        r = mats[k][i, :3, :3]
        ctr = mats[k][i, :3, 3]
        poses.append(
            (r @ np.array([0, 0, -1]), r @ np.array([1, 0.14, -0.08]), ctr, 0.23)
        )
        poses.append(
            (r @ np.array([0, 0, 1]), r @ np.array([-1, 0.15, -0.06]), ctr, 0.23)
        )
    for row, args in enumerate(poses):
        # Isolate the local hand and its own handle only in the final two views.
        view = idx
        if 4 <= row < 6:
            keep = np.linalg.norm(x - args[2], axis=1) < 0.155
            # Keep the long shaft even when both distant endpoints are beyond the crop.
            keep[len(v) :] = False
            left = len(v) + len(blocks[1][0])
            if row < 6:
                keep[len(v) : left] = True
            else:
                keep[left:] = True
            view = np.ascontiguousarray(idx[keep[idx].any(1)])
        pic = sk.tile(draw, x, n, (None, view, c), *args)
        if row == 0:
            ImageDraw.Draw(pic).text(
                (5, 4), clip.split("_")[-1] + f" {i / 4:g}", fill="white"
            )
        sheet.paste(pic, (j * sk.W, row * sk.H))


def run(fast=False, views=False):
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
    full = geometry()
    draw = sk.renderer()
    sk.W = sk.H = 198
    samples = {
        k: [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 21, 22, 23, 24, 26, 29]
        for k in evidence()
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
    for key, side in [(k, "Right") for k in full]:
        group = np.zeros(len(faces), dtype=np.int32)
        for code, k in enumerate(joints, 1):
            group[face_labels == side + k] = code
        groups[key] = group
    contracts = evidence()
    for clip in contracts:
        meshes = full
        c = contracts[clip]
        n = 4 * (c["frames"] - 1) + 1
        q = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        m, d = fk(doc, arr, q)
        mats = {}
        for key, pre in [("handle", ""), ("pouch", "pouch_"), ("stone", "left_")]:
            mats[key] = np.tile(np.eye(4), (n, 1, 1))
            mats[key][:, :3, :3] = q[pre + "rotation"]
            mats[key][:, :3, 3] = q[pre + "origin"]
        for key in ("cord_a", "cord_b"):
            mats[key] = np.tile(np.eye(4), (n, 1, 1))
            groups[key] = groups["handle"]
        require(
            np.max(abs((m["RightHand"] @ q["mount"]) - mats["handle"])) < 1e-5, "Grip"
        )
        sheet = Image.new("RGB", (len(samples[clip]) * sk.W, 8 * sk.H))
        hits = {}
        count = 0
        low = []
        feet = {s: [] for s in h.SIDES}
        feet_ix = {
            s: np.flatnonzero(np.isin(labels, [s + "Foot", s + "Toes"]))
            for s in h.SIDES
        }
        clearances = []
        for i in np.array(samples[clip]) * 4 if fast else np.arange(n):
            for key in ("cord_a", "cord_b"):
                meshes[key] = cord(q[key][i])
            if i // 4 in samples[clip] and i % 4 == 0:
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
            if views:
                continue
            v = np.ascontiguousarray(v, dtype=float)
            gaps = {}
            low.append(float(v[:, 1].min()))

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
                    for t in np.array_split(geoms[key], 1 if len(indices) <= 168 else 2)
                ]
                mm = 1000 * np.sqrt(np.min([r[:, 0] for r in readings], axis=0))
                gaps[key] = dict(zip(["other"] + joints, mm.tolist()))
                for r in readings:
                    for z in np.flatnonzero(r[:, 3] > 0):
                        record(key + "_" + face_labels[int(r[z, 1])], int(r[z, 3]))
            record("stone_pouch", test(geoms["stone"], geoms["pouch"]))
            for line in ["cord_a", "cord_b"]:
                record(line + "_stone", test(geoms[line], geoms["stone"]))
            clearances.append(gaps)
            for s in h.SIDES:
                feet[s].append(float(v[feet_ix[s], 1].min()))
            check = inspect(v, areas)
            for s, t in [("Left", "Right"), ("Right", "Left")]:
                for part in (s, s + "UpperArm"):
                    for k in ("Trunk", "Head", "LeftLeg", "RightLeg", t):
                        record(part + "_" + k, check(part, k))
            count += 1
            if count % 30 == 0:
                print(clip, count, list(hits), flush=True)
        sheet.save(OUT / (clip + ".jpg"), quality=95)
        print(
            clip,
            count,
            {k: (len(v), list(v.items())[:2]) for k, v in hits.items()},
            flush=True,
        )
        report[clip] = dict(
            samples=count,
            min_y=low,
            foot_min_y=feet,
            hits=hits,
            clearance_mm=clearances,
        )
    if views:
        return
    (OUT / ("preview.json" if fast else "audit.json")).write_text(
        json.dumps(report, indent=1), encoding="utf8"
    )

    require(not any(row["hits"] for row in report.values()), "Crossings detected")


if __name__ == "__main__":
    run("--fast" in sys.argv or "--views" in sys.argv, "--views" in sys.argv)
