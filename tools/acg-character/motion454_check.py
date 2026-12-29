"""Undressed 428 shield-break screen including wrist, digit and unload checks."""

import hashlib
import json
import numpy as np
from PIL import Image
from scipy.spatial import ConvexHull
from motion449_check import paint, order_all
from motion433_check import surface
from motion433_grip import geometry, grip
from motion430_axe import tool_hits
import motion430_fist as hand
import motion430_skin as skin
from motion454_break import (
    h,
    read,
    require,
    solve,
    payload,
    NAME,
    COUNT,
    BREAK,
    SOURCE,
    OUT,
)


def run():
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong source")
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    time, hips, q = solve(doc, arr)[NAME]
    tracks = {(k, "rotation"): a for k, a in q.items()}
    tracks["Hips", "translation"] = hips
    world = h.pose(doc["nodes"], order, tracks, COUNT)
    d = json.loads((OUT / "kinematics.json").read_bytes())
    err = max(np.abs(world[k][:, :3, 3] - v).max() for k, v in d["body"].items())
    require(err < 1e-5, "Body FK")
    kit = payload(doc, arr)
    require(set(kit) == {"Left"}, "Shield-only clip")
    m = world["LeftHand"] @ np.array(kit["Left"]["mount"]).reshape(4, 4).T
    require(np.max(abs(m - d["props"]["Left"])) < 1e-5, "Grip FK")
    require(
        d["visible"]["Left"] == [i < BREAK for i in range(COUNT)], "Unload mismatch"
    )
    matrices = {"Left": m, "Right": world["RightHand"] @ grip("Right", inv)[-1]}
    pos, _, _, idx, handle = geometry("Left")
    prop = pos @ m[:, :3, :3].transpose(0, 2, 1) + m[:, None, :3, 3]
    groups, count, faces, labels = surface(doc, arr)
    raster = skin.renderer()
    skin.W = skin.H = 268
    samples = [0, 7, 8, 10, 13, 17, 21, 26, 32]
    sheet = Image.new("RGB", (len(samples) * skin.W, 7 * skin.H))
    blade = {}
    for i in sorted(set(samples) | set(range(BREAK))):
        v = hand.deform(
            groups, {k: a[i] @ inv[k] for k, a in world.items() if k in inv}, count
        )
        if i in samples:
            paint(
                raster,
                sheet,
                samples.index(i),
                i,
                v,
                faces,
                {"Left": (prop, idx)} if i < BREAK else {},
                matrices,
            )
        if i < BREAK:
            tri = v[faces]
            near = (
                (tri.min(1) <= prop[i].max(0) * 1000)
                & (tri.max(1) >= prop[i].min(0) * 1000)
            ).all(1)
            hits = tool_hits(v, faces[near], labels[near], prop[i], idx)
            if hits:
                blade[i] = dict(hits)
    sheet.save(OUT / (NAME + ".jpg"), quality=94)
    checks = dict(
        clip=NAME,
        keys=COUNT,
        max_fk_m=float(err),
        shield_crossings=blade,
        shield_forward_min=float(m[:BREAK, 2, 2].min()),
        side={},
    )
    print("Shield", blade, checks["shield_forward_min"], flush=True)
    for side in h.SIDES:
        faces, labels, groups, pts = hand.surface(doc, arr, side)
        planes = ConvexHull(handle * 1000).equations
        transforms = {
            k: np.linalg.inv(matrices[side]) @ x @ inv[k]
            for k, x in world.items()
            if k in inv
        }
        offsets = []
        self_hits = {}
        for i in range(COUNT):
            v = hand.deform(groups, {k: a[i] for k, a in transforms.items()}, len(pts))
            if side == "Left" and i < BREAK:
                tri = v[faces]
                sampled = np.stack(
                    [
                        *tri.transpose(1, 0, 2),
                        tri.mean(1),
                        *((tri + np.roll(tri, 1, 1)) * 0.5).transpose(1, 0, 2),
                    ]
                )
                signed = (sampled @ planes[:, :3].T + planes[:, 3]).max(2).min(0)
                offsets.append(
                    [
                        float(signed[np.array(labels) == d + "Distal"].min())
                        for d in h.DIGITS
                    ]
                )
            cross = hand.intersections(v, faces, labels, hand.candidates(v, faces))
            if cross:
                self_hits[i] = dict(cross)
        stats = {
            k: [float(v.min()), float(v.max())]
            for k, v in zip(h.DIGITS, np.array(offsets).T)
        }
        foot = world[side + "Foot"][:, :3, 3]
        plants = [foot] if side == "Left" else [foot[:9], foot[17:]]
        drift = max(np.linalg.norm(block - block[0], axis=1).max() for block in plants)
        rec = dict(
            max_planted_drift_m=float(drift),
            supported_fingertips_mm=stats,
            self_hits=self_hits,
        )
        for key in ["wrist", "knee", "twist", "elbow"]:
            vals = [r[side][key] for r in d["joints"]]
            rec[key + "_deg"] = [min(vals), max(vals)]
        print(side, rec, flush=True)
        checks["side"][side] = rec
    (OUT / "validation.json").write_text(json.dumps(checks, indent=2), encoding="utf8")
    require(
        not blade
        and all(
            not a["self_hits"] and a["max_planted_drift_m"] < 1e-5
            for a in checks["side"].values()
        ),
        "Contact",
    )


if __name__ == "__main__":
    run()
