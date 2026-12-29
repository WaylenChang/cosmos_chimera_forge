"""Audit saved FK, actual grip skin, limb crossings and both tools, then render selected samples."""

import sys
import json
from hashlib import sha256
import motion431_contact as distance
import numpy as np
from PIL import Image
import motion430_skin as sk
from motion434_screen import fk, skin_mesh

from motion445_skin import test, classify, deform_blocks


from motion570_body import C as LOW, SRC, read, h, require
from motion570_prop import geometry
from motion431_legs import profile


from motion770_body import OUT, sources
from motion570_check import pose, render


def evidence():
    return {LOW: sources()[0]["contract"]}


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
    meshes = geometry()
    cache = sk.ART / "motion430/skin"
    assert all(
        (cache / ("raster_" + sha256(sk.C.encode()).hexdigest()[:12] + ext)).is_file()
        for ext in (".c", ".dll")
    )
    draw = sk.renderer()
    sk.W = sk.H = 198
    samples = {LOW: [0, 3, 6, 9, 12, 16, 19, 21, 24, 27]}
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
    for key, side in [("sword", "Right"), ("shield", "Left")]:
        group = np.zeros(len(faces), dtype=np.int32)
        for code, k in enumerate(joints, 1):
            group[face_labels == side + k] = code
        groups[key] = group
    contracts = evidence()
    for clip in [LOW]:
        c = contracts[clip]
        n = 4 * (c["frames"] - 1) + 1
        q = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        m, d = fk(doc, arr, q)
        mats = {
            key: m[s + "Hand"] @ q[prefix + "mount"]
            for key, s, prefix in [("sword", "Right", ""), ("shield", "Left", "left_")]
        }
        for key, prefix in [("sword", ""), ("shield", "left_")]:
            require(
                np.max(abs(mats[key][:, :3, :3] - q[prefix + "rotation"])) < 1e-5
                and np.max(abs(mats[key][:, :3, 3] - q[prefix + "origin"])) < 1e-5,
                "Mount",
            )
        sheet = Image.new("RGB", (len(samples[clip]) * sk.W, 6 * sk.H))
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
            clearances.append(gaps)
            for s in h.SIDES:
                feet[s].append(float(v[feet_ix[s], 1].min()))
            check = inspect(v, areas)
            record("pair_tools", test(geoms["sword"], geoms["shield"]))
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
