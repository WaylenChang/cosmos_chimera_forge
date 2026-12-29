"""Inspect 428 uncovered arm contacts and actual forearm side at all native keys."""

import json
import numpy as np
from motion732_body import rig, OUT, PREFIX, STATIONS
from motion434_screen import skin_mesh
from motion445_skin import classify, deform_blocks
from motion675_skin import hits
from motion712_melee import fk, unit


def regions(names, faces, j, w, x):
    labels = np.array([classify(k) for k in names])[j[np.arange(len(j)), w.argmax(1)]]
    groups = ["Left", "Right", "Head", "Trunk", "LeftLeg", "RightLeg"]
    checks = [(s, b) for s in groups[:2] for b in groups[2:]] + [("Left", "Right")]
    blocks = {}
    for g in groups:
        t = faces[(labels[faces] == g).any(1)]
        centre = x[t].mean(1)
        order = np.arange(len(t))
        for depth in range(8):
            new = []
            for q in np.array_split(order, 2**depth):
                ax = np.ptp(centre[q], axis=0).argmax()
                new.extend(q[np.argsort(centre[q, ax])])
            order = np.array(new)
        blocks[g] = np.pad(
            t[order], ((0, (-len(t)) % 256), (0, 0)), mode="edge"
        ).reshape(256, -1, 3)
    return blocks, checks


def main():
    _, doc, arr = rig.read(rig.SOURCE)
    names, x, _, _, faces, j, w = skin_mesh(doc, arr)
    blocks, checks = regions(names, faces, j, w, x)
    reports = {}
    for kind in STATIONS:
        n = rig.TYPES[kind.split("_")[0]][0]
        data = dict(np.load(OUT / "body" / (PREFIX + kind + f"_{4 * n - 3}.npz")))
        m, d = fk(doc, arr, data)
        angles = {}
        for s, side in [(1, "Left"), (-1, "Right")]:
            a, e, u = [m[side + b][:, :3, 3] for b in ("UpperArm", "LowerArm", "Hand")]
            f = unit(u - e)
            rad = unit(a - e - f * ((a - e) * f).sum(1)[:, None])
            z = d[side + "LowerArm"][:, :3, 2]
            p = unit(z - f * (z * f).sum(1)[:, None])
            angle = np.rad2deg(
                np.arctan2(s * (np.cross(rad, p) * f).sum(1), (rad * p).sum(1))
            )
            angles[side] = [
                float(angle.min()),
                float(angle.max()),
                float(np.abs(np.diff(angle)).max()),
            ]
        hit = {}
        for i, mat in enumerate(np.stack([d[name][:, :3, :] for name in names], 1)):
            v = deform_blocks(mat, j, w, x)
            found = hits(v, blocks, checks)
            if found:
                hit[i] = found
        reports[kind] = dict(
            frames=len(data["time"]), hits=hit, roll_min_max_step=angles
        )
        print(kind, len(hit), angles, flush=True)
        (OUT / "skin.json").write_text(json.dumps(reports, indent=2, default=int))


if __name__ == "__main__":
    main()
