"""Check 428 bilateral fingers against both handles and screen limb crossings."""

import json
import numpy as np
from scipy.spatial import ConvexHull
from motion691_body import calibrate, CLIP, OUT, h
from motion433_grip import geometry
from motion430_fist import surface, deform, intersections, candidates
from motion445_skin import deform_blocks


def run(limbs=False):
    d, a, order, inv, b, parent, hands = calibrate()
    p = dict(np.load(OUT / "body" / f"{CLIP}_109.npz"))
    q = {(k, "rotation"): v for k, v in p.items() if k in inv}
    q["Hips", "translation"] = p["hip"]
    m = h.pose(d["nodes"], order, q, len(p["time"]))
    if limbs:
        import motion675_skin as scan

        scan.setup()
        names, x, j, w, chunks, checks = scan.surface
        mats = np.stack([m[k] @ inv[k] for k in names], axis=1)[:, :, :3, :]
        results = {}
        for i, matrix in enumerate(mats):
            hits = scan.hits(deform_blocks(matrix, j, w, x), chunks, checks)
            if hits:
                results[i] = hits
        print("limb", results, flush=True)
        (OUT / "limbs.json").write_text(
            json.dumps(dict(keys=len(mats), pairs=checks, hits=results), indent=2)
        )
        return
    data = {}
    for side, prefix in [("Right", ""), ("Left", "left_")]:
        faces, labels, groups, pts = surface(d, a, side)
        handle = geometry(side)[-1]
        planes = ConvexHull(handle * 1000).equations
        tool = np.linalg.inv(m[side + "Hand"] @ p[prefix + "mount"])
        transforms = {k: tool @ x @ inv[k] for k, x in m.items() if k in inv}
        offsets = []
        self_hits = {}
        labels = np.array(labels)
        sel = np.char.endswith(labels, "Distal")
        for i in range(len(p["time"])):
            xyz = deform(groups, {k: z[i] for k, z in transforms.items()}, len(pts))
            tri = xyz[faces[sel]]
            probe = np.stack(
                [
                    *tri.transpose(1, 0, 2),
                    tri.mean(1),
                    *((tri + np.roll(tri, 1, 1)) * 0.5).transpose(1, 0, 2),
                ]
            )
            distances = (probe @ planes[:, :3].T + planes[:, 3]).max(2).min(0)
            offsets.append(
                [
                    float(distances[labels[sel] == digit + "Distal"].min())
                    for digit in h.DIGITS
                ]
            )
            if i in [0, 28, 36, 44, 48, 52, 60, 68, 80, 92, 108]:
                crosses = intersections(xyz, faces, labels, candidates(xyz, faces))
                if crosses:
                    self_hits[i] = dict(crosses)
        stats = {
            k: [float(v.min()), float(v.max())]
            for k, v in zip(h.DIGITS, np.array(offsets).T)
        }
        data[side] = dict(near_hull_mm=stats, hand_self_crossings=self_hits)
        print(side, stats, self_hits, flush=True)
    (OUT / "grip.json").write_text(json.dumps(data, indent=2))


if __name__ == "__main__":
    import sys

    run("--limbs" in sys.argv)
