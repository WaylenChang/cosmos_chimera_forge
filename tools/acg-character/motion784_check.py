"""Validate skin, pole changes, wrist rotation and both rigid contacts on 428."""

import sys
import json
from hashlib import sha256
import numpy as np
import motion495_verify as v
from motion784_body import OUT, BODY, rig, EVENT
from motion732_skin import regions, hits, deform_blocks


def run(k):
    n = 117 if k == rig.FRONT else 133
    target = BODY / f"{k}_{n}.npz"
    v.OUT = BODY
    key = BODY / (k + ".npz")
    key.hardlink_to(target)
    try:
        q, data, delta, labels = v.setup(k)
    finally:
        key.unlink()
    names, x, _, _, faces, j, w = data
    blocks, checks = regions(names, faces, j, w, x)
    matrices = np.stack([delta[n][:, :3, :] for n in names], 1)
    log = dict(
        sha=sha256(target.read_bytes()).hexdigest(),
        skin={},
        weapon={},
        max_gap_mm={},
        sampled=0,
    )
    part = v.prop.geometry()
    ids = faces.reshape(-1, 3)
    kin = json.loads((OUT / f"{k}_kinematics.json").read_bytes())
    for s in ("Left", "Right"):
        print(
            k, s, {a: b for a, b in kin[s].items() if a != "finger_checks"}, flush=True
        )
    marker = EVENT[k][0] * 4
    for i in sorted(range(n), key=lambda x: abs(x - marker)):
        points = deform_blocks(matrices[i], j, w, x)
        body_hits = hits(points, blocks, checks)
        if body_hits:
            log["skin"][i] = body_hits
        z = (points - q["origin"][i]) @ q["rotation"][i]
        issues = v.overlap(z, ids, labels, part)
        if issues:
            log["weapon"][i] = issues
        for s, offset in [("Left", v.prop.LEFT), ("Right", v.prop.RIGHT)]:
            mask = np.isin(
                labels,
                [
                    s + b + c
                    for b in ("Thumb", "Index", "Middle", "Ring", "Little")
                    for c in ("Proximal", "Intermediate", "Distal")
                ],
            )
            a = z[mask & (abs(z[:, 1] - offset) < 0.05)]
            gap = abs(np.linalg.norm(a[:, [0, 2]], axis=1) - v.prop.GRIP).min() * 1000
            log["max_gap_mm"][s] = max(log["max_gap_mm"].get(s, 0), float(gap))
        log["sampled"] += 1
    print(
        k,
        log["sampled"],
        len(log["skin"]),
        len(log["weapon"]),
        list(log["weapon"].items())[:1],
        list(log["skin"].items())[:1],
        log["max_gap_mm"],
        flush=True,
    )
    (OUT / (k + "_audit.json")).write_text(json.dumps(log, indent=2, default=int))


if __name__ == "__main__":
    for k in sys.argv[1:] or [rig.FRONT, rig.SWEEP]:
        run(k)
