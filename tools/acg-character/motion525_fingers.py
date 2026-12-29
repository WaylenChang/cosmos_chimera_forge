"""525 event, shaft curve, support plane, FK, glove-free static and dynamic finger checks."""

import json
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion525_body import (
    IDLE,
    BLOCK,
    SWEEP,
    evidence,
    require,
    OUT,
    EDGE,
    SRC,
    read,
    h,
    unit,
    degrees,
)
from motion525_prop import NORMAL, evaluate, geometry
from motion434_screen import fk
from motion430_fist import intersections, candidates, surface, deform
from motion430_axe import tool_hits


def run():
    raw, doc, arr = read(SRC)
    require(sha256(raw).hexdigest() == h.MODEL, "Control changed")
    rig = json.loads((h.BASE / "motion429/rig.json").read_bytes())
    meshes = geometry()
    details = dict(
        source=h.MODEL,
        basis="actor left +X, up +Y, target +Z",
        grip_plane_mm={},
        clips={},
    )
    for s in h.SIDES:
        details["grip_plane_mm"][s] = evaluate(doc, arr, s)(full=True)
    previous = None
    for clip, contract in evidence().items():
        n = contract["frames"]
        dense = (n - 1) * 4 + 1
        qa = dict(np.load(OUT / "body" / (clip + f"_{dense}.npz")))
        low = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        keys = rig["core"]
        require(
            all(
                np.array_equal(v, qa[k][::4] if len(qa[k]) == dense else qa[k])
                for k, v in low.items()
            ),
            "30Hz subset changed",
        )
        require(
            max(abs(np.linalg.norm(qa[k], axis=-1) - 1).max() for k in keys) < 2e-6,
            "Quaternion norm",
        )
        start = {k: qa[k][0] for k in ["hip", *keys]}
        if previous:
            require(
                all(np.allclose(v, previous[k], atol=1e-6) for k, v in start.items()),
                "clip seam",
            )
        previous = start
        require(
            all(np.allclose(qa[k][0], qa[k][-1], atol=1e-6) for k in start), "rest seam"
        )
        m, d = fk(doc, arr, qa)
        drift = max(
            np.linalg.norm(m[s + k][:, :3, 3] - m[s + k][0, :3, 3], axis=1).max()
            for s in h.SIDES
            for k in ["Foot", "Toes"]
        )
        jumps = {}
        for step in [1, 4]:
            out = {}
            for k in keys:
                a = R.from_quat(qa[k])
                out[k] = float(
                    np.rad2deg((a[:-step].inv() * a[step:]).magnitude()).max()
                )
            jumps[120 // step] = dict(
                bone=max(out, key=out.get), degrees=max(out.values())
            )
        row = dict(
            dense=dense,
            keys=n,
            foot_mm=float(1000 * drift),
            peak_local_step=jumps,
            hand_checks={},
        )
        indices = {
            SWEEP: [0, 9, 12, 14, 15, 17, 19, 23, 26],
            BLOCK: [0, 3, 10, 14, 19, 23],
            IDLE: [0, 16, 30, 44],
        }[clip]
        for s, key, prefix in [("Left", "shield", "left_"), ("Right", "axe", "")]:
            tri, names, groups, pts = surface(doc, arr, s)
            points, _, ix = meshes[key]
            transform = m[s + "Hand"] @ qa[prefix + "mount"]
            error = max(
                np.abs(transform[:, :3, 3] - qa[prefix + "origin"]).max(),
                np.abs(transform[:, :3, :3] - qa[prefix + "rotation"]).max(),
            )
            require(error < 1e-5, "Mount")
            hits = {}
            for f in indices:
                i = f * 4
                v = deform(groups, {k: d[k][i] for k in groups}, len(pts))
                v = (v - transform[i, :3, 3] * 1000) @ transform[i, :3, :3]
                cross = tool_hits(v, tri, names, points, ix)
                own = intersections(v, tri, names, candidates(v, tri))
                if cross or own:
                    hits[f] = dict(skin=dict(own), tool=dict(cross))
            row["hand_checks"][s] = dict(
                mount_peak_error=float(error), frames=indices, intersections=hits
            )
        if clip == SWEEP:
            blade = qa["rotation"] @ EDGE + qa["origin"]
            velocity = (blade[57] - blade[55]) * 60
            direction = qa["rotation"][56] @ NORMAL
            c = meshes["axe"][0]
            bevel = np.unique(c[np.linalg.norm(c - EDGE, axis=1) < 0.0021], axis=0)
            require(
                len(bevel) == 2 and np.max(abs(bevel.mean(0) - EDGE)) < 1e-6,
                "Edge midpoint",
            )
            require(np.max(abs(qa["impact"] - blade[56])) < 1e-6, "Event midpoint")
            row.update(
                event=14,
                target_m=blade[56].tolist(),
                velocity_unit=unit(velocity).tolist(),
                normal=direction.tolist(),
                mps=float(np.linalg.norm(velocity)),
                delta_deg=degrees(velocity, direction),
            )
            require(
                row["delta_deg"] < 9 and velocity[0] > 0 and velocity[1] < 0,
                "Working edge wrong",
            )
        if clip == BLOCK:
            # Trace a straight ray from +Z toward the upper chest onto the actual front plate.
            a = qa["left_rotation"][40:77]
            center = qa["left_origin"][40:77]
            ray = m["UpperChest"][40:77, :3, 3]
            forward = a[:, :, 2]
            hit = ray.copy()
            hit[:, 2] += (0.129 + np.sum((center - ray) * forward, axis=1)) / forward[
                :, 2
            ]
            local = np.einsum("nij,ni->nj", a, hit - center)
            margin = np.array([0.24, 0.34]) - abs(local[:, :2])
            require(
                margin.min() > 0
                and forward[:, 2].min() > 0.97
                and np.all(hit[:, 2] > ray[:, 2]),
                "Shield coverage",
            )
            row.update(
                guard_window=[10, 19],
                min_cosine=float(forward[:, 2].min()),
                min_rim_margin_m=margin.min(0).tolist(),
            )
        details["clips"][clip] = row
        print(clip, row, flush=True)
    (OUT / "kinematics.json").write_text(json.dumps(details, indent=2), encoding="utf8")
    require(
        not any(
            v["intersections"]
            for k in details["clips"].values()
            for v in k["hand_checks"].values()
        ),
        "Finger crossings",
    )


if __name__ == "__main__":
    run()
