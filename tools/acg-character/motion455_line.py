"""Measure free line segments against skinned body geometry and check prop joins."""

import json
import numpy as np
from motion455_verify import pack, pose
from motion455_body import OUT, CLIPS, rod
from motion429_hands import check


def intersects(v, f, a, b):
    # Intersections of the line center with the triangular fitting surface.
    delta = b - a
    mid = (a + b) * 0.5
    radius = np.linalg.norm(delta) * 0.5
    if (
        np.linalg.norm((v.max(0) + v.min(0)) * 0.5 - mid)
        > radius + np.linalg.norm(v.max(0) - v.min(0)) * 0.5
    ):
        return 0
    mask = np.all(
        (v >= np.minimum(a, b) - 0.055) & (v <= np.maximum(a, b) + 0.055), axis=1
    )
    if not mask.any():
        return 0
    tri = v[f[mask[f].any(1)]]
    p = tri[:, 0]
    u = tri[:, 1] - p
    t = tri[:, 2] - p
    normal = np.cross(delta, t)
    det = (u * normal).sum(1)
    good = abs(det) > 1e-13
    den = np.where(good, det, 1)
    h = a - p
    bary0 = (h * normal).sum(1) / den
    cross = np.cross(h, u)
    bary1 = (cross * delta).sum(1) / den
    alpha = (cross * t).sum(1) / den
    return int(
        np.sum(
            good
            & (bary0 >= 0)
            & (bary1 >= 0)
            & (bary0 + bary1 <= 1)
            & (alpha >= 0)
            & (alpha <= 1)
        )
    )


def verify():
    q, d, data = pack()
    frames = len(q["time"])
    joints = {}
    for a, b in [(29, 30), (30, 89), (89, 90), (125, 126)]:
        joints[f"{a}-{b}"] = max(
            float(abs(v[a].astype(float) - v[b]).max())
            for k, v in q.items()
            if k not in ("time", "fish_rotation", "fish_visible")
        )
    check(max(joints.values()) < 1e-7, "Visible joint discontinuity")
    check(np.max(abs(q["hook"] - q["fish_origin"])) < 1e-7, "Fish attachment")
    fish = rod.geometry()["fish"][0]
    check(np.linalg.norm(fish, axis=1).min() < 1e-7, "Mouth origin")
    report = dict(
        seams=joints,
        visible_fish_start=int(
            np.where(q["fish_visible"])[0][0] - CLIPS["chr_fish_catch"][0]
        ),
        water_y=rod.WATER,
        wait_xyz=rod.TARGET.tolist(),
        centerline_hits={},
        samples=frames,
    )
    for i in range(frames):
        v, _, _, faces = pose(q, d, data, i)
        y = np.vstack([q["line"][i], q["hook"][i]])
        # Keep segments near the waist, legs, head or arms for precise tests.
        low, high = v.min(0), v.max(0)
        for j, (a, b) in enumerate(zip(y, y[1:])):
            if (np.minimum(a, b) > high).any() or (np.maximum(a, b) < low).any():
                continue
            count = intersects(v, faces, a, b)
            if count:
                report["centerline_hits"].setdefault(i, {})[j] = count
    print(report, flush=True)
    (OUT / "line.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    verify()
