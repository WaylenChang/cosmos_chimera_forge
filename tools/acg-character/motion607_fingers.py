"""Verify 607 contact, blade continuity, mounts, samples and fingers."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion607_body import (
    h,
    SRC,
    read,
    OUT,
    support,
    evidence,
    require,
    degrees,
)
from motion607_prop import geometry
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
        report["foot_error_mm"] = max(
            float(
                np.linalg.norm(
                    m[s + "Foot"][:, :3, 3]
                    - np.array(
                        [
                            support(clip, j / 4, 1 if s == "Left" else -1)[0]
                            for j in range(dense)
                        ]
                    ),
                    axis=1,
                ).max()
                * 1000
            )
            for s in h.SIDES
        )
        require(report["foot_error_mm"] < 0.001, "Plant")
        travel = q["hip"][-1] - q["hip"][0]
        require(
            np.max(abs(travel - [0, 0, 0.435 if c["root_motion"] else 0])) < 1e-6,
            "Double travel",
        )
        report["hip_delta"] = travel.tolist()
        key = c["hand"]
        pre = "left_" if key == "left" else ""
        o, r = q[pre + "origin"], q[pre + "rotation"]
        x, _, ix = meshes[key]
        mat = m[key.title() + "Hand"] @ q[pre + "mount"]
        peak = max(np.max(abs(mat[:, :3, :3] - r)), np.max(abs(mat[:, :3, 3] - o)))
        require(peak < 1e-5, "Mount drift")
        report["mount_error"] = peak
        tip = o + r[:, :, 1] * x[:, 1].max()
        if c["events"]:
            j = c["events"][0]["frame"] * 4
            vel = (tip[j + 1] - tip[j - 1]) * 60
            axis = r[j, :, 1 if "dash" in clip else 2]
            require(np.linalg.norm(tip[j] - q["impact"]) < 1e-6, "Tip")
            report.update(
                event=c["events"][0],
                tip=tip[j].tolist(),
                velocity=vel.tolist(),
                axis=axis.tolist(),
                target=tip[j].tolist(),
                angle=degrees(axis, vel),
            )
            require(
                tip[j, 2] > 0.75
                and abs(tip[j, 0]) < 0.06
                and (
                    vel[2] > 1
                    if "dash" in clip
                    else vel[0] * (1 if key == "right" else -1) > 4
                ),
                "Direction",
            )
            require(report["angle"] < 20, "Alignment")
        else:
            require("impact" not in q, "No event")
        indices = [0, 3, 5, 7, 8, 9, 10, 11, 12, 14, 16, 19, n - 1]
        print(clip, jumps, report.get("tip"), report.get("angle"), flush=True)
        hands = {}

        for side in h.SIDES:
            tri, names, groups, skin = surface(doc, arr, side)
            hits = {}
            for f in indices:
                i = f * 4
                v = deform(groups, {k: d[k][i] for k in groups}, len(skin))
                pre = "left_" if side == "Left" else ""
                o, r = q[pre + "origin"], q[pre + "rotation"]
                cross = tool_hits((v - o[i] * 1000) @ r[i], tri, names, x, ix)
                own = intersections(v, tri, names, candidates(v, tri))
                if cross or own:
                    hits[f] = dict(skin=dict(own), tool=dict(cross))
            hands[side] = dict(frames=indices, hits=hits)
            print(side, hits, flush=True)
        report["hands"] = hands
    (OUT / "kinematics.json").write_text(json.dumps(result, indent=1), encoding="utf8")
    require(
        all(not e["hits"] for r in result.values() for e in r["hands"].values()),
        "Grip crossing",
    )


if __name__ == "__main__":
    run()
