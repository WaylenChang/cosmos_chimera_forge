"""Test the actual 428 hand surfaces between samples on both comparison grids."""

import json
import numpy as np
from motion620_body import OUT, BASE, SRC, CLIPS, KEY, prop, read
from motion562_sync import traces
from motion434_screen import fk
from motion430_fist import surface, deform
from scipy.spatial import ConvexHull


def handgap(pts, faces, normals):
    # Infinite prism is conservative even for vertices outside the hilt.
    xy = pts[:, [0, 2]]
    # Work with a conservative circular envelope first. Check triangle
    # minimum on all projected edges, and whether the center is enclosed.
    P = xy[faces]
    Q = np.roll(P, -1, axis=1)
    v = Q - P
    edge = np.clip(-(v * P).sum(-1) / np.maximum(1e-16, (v * v).sum(-1)), 0, 1)
    gap = np.linalg.norm(P + edge[:, :, None] * v, axis=2).min(axis=1) - prop.GRIP
    d = P[:, :, 0] * Q[:, :, 1] - P[:, :, 1] * Q[:, :, 0]
    center = (d.max(1) < 0) | (d.min(1) > 0)
    r = gap.min()
    if r > 0 and not np.any(center):
        return r * 1000, 0
    # Projected polygon separation covers face and edge contacts,
    # including a triangle fully contained inside the shaft.
    flags = 0
    for tri in P[(gap < 0) | center]:
        e = tri - np.roll(tri, -1, axis=0)
        axes = np.vstack([normals[1], e[:, ::-1] * [1, -1]])
        a, b = tri @ axes.T, normals[0] @ axes.T
        if not np.any((a.max(0) <= b.min(0)) | (b.max(0) <= a.min(0))):
            flags += 1
    return r * 1000, flags


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    core = json.loads((BASE / "motion429/rig.json").read_bytes())["core"]
    output = {}
    for clip in CLIPS:
        rows = output[clip] = {}
        p = prop.geometry(clip)[0]
        xy = p[np.isclose(np.linalg.norm(p[:, [0, 2]], axis=1), prop.GRIP)][:, [0, 2]]
        hull = ConvexHull(xy)
        prism = xy[hull.vertices], hull.equations[:, :2]
        for hz in (120, 30):
            seq = dict(np.load(OUT / f"{clip}_{max(KEY[clip]) * (hz // 30) + 1}.npz"))

            data = rows[hz] = {}
            for side in ("Left", "Right"):
                source = seq
                if clip == prop.CHAIN and side == "Left":
                    step = 120 // hz
                    with np.load(OUT / f"{clip}_chain.npz") as cord:
                        source = dict(
                            seq,
                            origin=cord["origin"][::step],
                            rotation=cord["rotation"][::step],
                        )
                q = traces(source, core)
                _, d = fk(doc, arr, q)
                faces, _, groups, bases = surface(doc, arr, side)
                gaps = []
                hit = {}
                for i, t in enumerate(q["time"]):
                    x = deform(groups, {k: d[k][i] for k in groups}, len(bases)) * 0.001
                    local = (x - q["origin"][i]) @ q["rotation"][i]
                    mm, n = handgap(local, faces, prism)
                    gaps.append(mm)
                    if n:
                        hit[i] = {"seconds": float(t), "faces": n}
                data[side] = dict(
                    samples=len(gaps),
                    min_envelope_mm=min(gaps),
                    min_key_envelope_mm=min(gaps[::2]),
                    crossings=hit,
                )
                print(clip[-4:], hz, side, round(min(gaps), 4), len(hit), flush=True)
    (OUT.parent / "clearance.json").write_text(
        json.dumps(output, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    run()
