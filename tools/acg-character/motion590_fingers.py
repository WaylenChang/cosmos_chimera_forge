"""Verify 590 contact, guard continuity, mounts, samples and fingers."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion590_body import (
    h,
    SRC,
    read,
    OUT,
    IDLE,
    B,
    F,
    S,
    W,
    evidence,
    require,
    degrees,
)
from motion590_prop import geometry
from motion434_screen import fk
from motion430_fist import intersections, candidates, surface, deform
from motion430_axe import tool_hits


def run():
    _, doc, arr = read(SRC)
    meshes = geometry()
    keys = json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
    result = {}
    for clip, c in evidence().items():
        n = c["frames"]
        dense = 4 * (n - 1) + 1
        q = dict(np.load(OUT / "body" / (clip + f"_{dense}.npz")))
        low = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        require(
            all(
                np.array_equal(v, q[k][::4] if len(q[k]) == dense else q[k])
                for k, v in low.items()
            ),
            "30 Hz",
        )
        require(
            all(
                np.max(abs(np.linalg.norm(q[k], axis=1) - 1)) < 2e-6
                and np.allclose(q[k][0], q[k][-1], atol=1e-6)
                for k in keys
            ),
            "Quat",
        )
        m, d = fk(doc, arr, q)
        report = dict(samples=dense, keys=n)
        result[clip] = report
        jumps = {}
        for step in [1, 4]:
            out = {}
            for k in keys:
                r = R.from_quat(q[k])
                out[k] = float(
                    np.rad2deg((r[:-step].inv() * r[step:]).magnitude()).max()
                )
            jumps[120 // step] = dict(
                bone=max(out, key=out.get), degrees=max(out.values())
            )
        report["peak_local_step"] = jumps
        report["plant_mm"] = max(
            np.linalg.norm(m[s + k][:, :3, 3] - m[s + k][0, :3, 3], axis=1).max() * 1000
            for s in h.SIDES
            for k in ["Foot", "Toes"]
        )
        require(report["plant_mm"] < 0.001, "Plant")
        from scipy.spatial import cKDTree

        o, r = q["origin"], q["rotation"]
        key = "wand" if clip == W else "dagger"
        x, _, ix = meshes[key]
        mat = m["RightHand"] @ q["mount"]
        peak = max(np.max(abs(mat[:, :3, :3] - r)), np.max(abs(mat[:, :3, 3] - o)))
        require(peak < 1e-5, "Mount drift")
        report["mount_error"] = peak
        tip = o + r[:, :, 1] * x[:, 1].max()
        if c["events"]:
            j = c["events"][0]["frame"] * 4
            vel = (tip[j + 1] - tip[j - 1]) * 60
            axis = r[j, :, 2 if clip == S else 1]
            require(np.linalg.norm(tip[j] - q["impact"]) < 1e-6, "Tip")
            report.update(
                event=c["events"][0],
                tip=tip[j].tolist(),
                velocity=vel.tolist(),
                axis=axis.tolist(),
                target=(tip[j] + (axis * 3 if clip == W else 0)).tolist(),
                angle=degrees(axis, [0, 0, 1] if clip == W else vel),
            )
            if clip == F:
                require(
                    tip[36, 2] > 0.84
                    and tip[44, 2] < 0.65
                    and tip[56, 2] > 0.84
                    and len(c["events"]) == 1,
                    "Double extension",
                )
                report["followup"] = tip[56].tolist()
            require(report["angle"] < 20, "Alignment")
        else:
            require("impact" not in q, "No event")
        indices = {
            IDLE: [0, 12, 24, 30, 45, 59],
            B: [0, 3, 5, 6, 7, 8, 9, 14, 16, 18, 21, 25],
            F: [0, 3, 5, 7, 8, 9, 10, 12, 14, 16, 19],
            S: [0, 3, 6, 8, 9, 10, 11, 12, 14, 17, 20, 23],
            W: [0, 4, 7, 9, 10, 11, 12, 14, 16, 19, 23],
        }[clip]
        print(clip, jumps, report.get("tip"), report.get("angle"), flush=True)
        hands = {}
        pts = {}
        for side in h.SIDES:
            tri, names, groups, skin = surface(doc, arr, side)
            hits = {}
            for f in indices:
                i = f * 4
                v = deform(groups, {k: d[k][i] for k in groups}, len(skin))
                if clip == B and f == 9:
                    pts[side] = v
                cross = tool_hits((v - o[i] * 1000) @ r[i], tri, names, x, ix)
                own = intersections(v, tri, names, candidates(v, tri))
                if cross or own:
                    hits[f] = dict(skin=dict(own), tool=dict(cross))
            hands[side] = dict(frames=indices, hits=hits)
            print(side, hits, flush=True)
        if clip == B:
            dist = cKDTree(pts["Right"]).query(pts["Left"])[0].min()
            report["hand_vertex_gap_mm"] = dist
            print("brace point gap", dist)
            require(dist < 3, "Unbraced")
        report["hands"] = hands
    (OUT / "kinematics.json").write_text(json.dumps(result, indent=1), encoding="utf8")
    require(
        all(not e["hits"] for r in result.values() for e in r["hands"].values()),
        "Grip crossing",
    )


if __name__ == "__main__":
    run()
