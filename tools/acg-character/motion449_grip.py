"""Inspect static five-digit grips under wrist skinning at both action extremes."""

import hashlib
import json

import numpy as np
from scipy.spatial import ConvexHull

import motion430_fist as hand
from motion433_grip import geometry
from motion449_sword import SOURCE, OUT, FRONT, solve, payload, h, read, require


def inspect():
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong body")
    order, inv, _ = h.rig(doc, arr)
    kit = payload(doc, arr)
    studies = solve(doc, arr)
    results = {}
    for side in h.SIDES:
        faces, labels, groups, pts = hand.surface(doc, arr, side)
        handle = geometry(side)[-1]
        planes = ConvexHull(handle * 1000).equations
        mount = np.array(kit[side]["mount"]).reshape(4, 4).T
        results[side] = {}
        for clip, (t, hips, q) in studies.items():
            tracks = {(k, "rotation"): v for k, v in q.items()}
            tracks["Hips", "translation"] = hips
            world = h.pose(doc["nodes"], order, tracks, len(t))
            tool = np.linalg.inv(world[side + "Hand"] @ mount)
            transforms = {k: tool @ x @ inv[k] for k, x in world.items() if k in inv}
            offsets = []
            self_hits = {}
            for i in range(len(t)):
                skin = hand.deform(
                    groups, {k: m[i] for k, m in transforms.items()}, len(pts)
                )
                tri = skin[faces]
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
                if i in ([0, 6, 10, 12, 17] if clip == FRONT else [0, 6, 12, 16, 19]):
                    cross = hand.intersections(
                        skin, faces, labels, hand.candidates(skin, faces)
                    )
                    if cross:
                        self_hits[i] = dict(cross)
            stats = {
                k: [float(v.min()), float(v.max())]
                for k, v in zip(h.DIGITS, np.array(offsets).T)
            }
            results[side][clip] = dict(
                proximity_mm=stats, hand_self_crossings=self_hits
            )
            print(side, clip, np.array(offsets).min(0).round(2), self_hits, flush=True)
    (OUT / "grip.json").write_text(
        json.dumps(results, indent=2, allow_nan=False), encoding="utf8"
    )
    require(
        not any(
            record["hand_self_crossings"]
            for side in results.values()
            for record in side.values()
        ),
        "Self crossings",
    )


if __name__ == "__main__":
    inspect()
