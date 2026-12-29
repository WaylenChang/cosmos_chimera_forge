"""553 event, shaft curve, support plane, FK, glove-free static and dynamic finger checks."""

import json
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion553_body import (
    DASH,
    evidence,
    require,
    OUT,
    TIP,
    SRC,
    read,
    h,
    unit,
    degrees,
)
from motion553_prop import FORWARD, evaluate, geometry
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
            all(np.allclose(qa[k][0], qa[k][-1], atol=1e-6) for k in keys), "rest seam"
        )
        m, d = fk(doc, arr, qa)
        forward = 0.40 if clip == DASH else 0
        target = np.array([0.0, 0.0, forward])
        reference = dict(np.load(OUT / "body" / (clip + "_support.npz")))
        require(
            np.array_equal(qa["time"], reference["time"])
            and np.max(abs(reference["hip_delta"] - (qa["hip"] - qa["hip"][0]))) < 1e-6,
            "Hip audit",
        )
        require(
            np.allclose(target, reference["hip_delta"][-1], atol=1e-6), "Root endpoint"
        )
        require(np.all(reference["Left_plant"] | reference["Right_plant"]), "Airborne")
        drift = 0.0
        measured = {}
        for s in h.SIDES:
            ref = reference[s + "_ankle"]
            foot = m[s + "Foot"][:, :3, 3]
            planted = reference[s + "_plant"]
            require(np.max(abs(ref - foot)) < 1e-6, "Placement")
            for suffix in ("Foot", "Toes"):
                key = s + suffix
                tr = m[key][:, :3, 3]
                measured[key] = tr
                delta = tr[1:] - tr[:-1]
                drift = max(
                    drift,
                    np.linalg.norm(delta[planted[1:] & planted[:-1]], axis=1).max(),
                )
                require(np.max(abs(tr[-1] - tr[0] - target)) < 1e-6, "Endpoint")
        np.savez(
            OUT / "body" / (clip + "_support_fk.npz"),
            time=qa["time"],
            hip=qa["hip"],
            **measured,
        )
        require(drift < 1e-6, "Foot slid")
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
        indices = [0, 3, 6, 8, 9, 10, 11, 12, 13, 14, 16, 19, 22, n - 1]
        row.update(end_delta=target.tolist())
        event = contract["events"][0]["frame"] * 4
        if event:
            row.update(
                support_double_at_hit=bool(
                    reference["Left_plant"][event] and reference["Right_plant"][event]
                )
            )
        if event:
            contacts = []
            for i in range(dense):
                face = qa["left_rotation"][i][:, 2]
                mesh, c, idx = meshes["shield"]
                shield = mesh @ qa["left_rotation"][i].T + qa["left_origin"][i]
                ray = np.array([0.0, 0.0, -1.0])
                a, b, c = shield[idx[:-96]].transpose(1, 0, 2)
                bases = np.stack(
                    [b - a, c - a, np.broadcast_to(-ray, a.shape)], axis=-1
                )
                mask = np.abs(np.linalg.det(bases)) > 1e-10

                def impact(point):
                    origin = np.array([point[0], point[1], 1.6])
                    coeff = np.linalg.solve(bases[mask], (origin - a[mask])[..., None])[
                        ..., 0
                    ]
                    v, w, u = coeff.T
                    sel = (v >= 0) & (w >= 0) & (u >= 0) & (v + w <= 1)
                    require(sel.any(), "Uncovered ray")
                    return (origin + ray * np.min(u[sel])).tolist()

                torso = {k: impact(m[k][i, :3, 3]) for k in ("Chest", "UpperChest")}
                contacts.append(
                    dict(
                        frame=i / 4,
                        angle=degrees(face, -ray),
                        contact=impact([0, 1.13]),
                        **torso,
                    )
                )
            row.update(guard=contacts)
        for s, key, prefix in [("Left", "shield", "left_"), ("Right", "sword", "")]:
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
        if event:
            blade = qa["rotation"] @ TIP + qa["origin"]
            velocity = (blade[event + 1] - blade[event - 1]) * 60
            direction = qa["rotation"][event] @ FORWARD
            c = meshes["sword"][0]
            require(np.min(np.linalg.norm(c - TIP, axis=1)) < 1e-6, "Tip")
            require(np.max(abs(qa["impact"] - blade[event])) < 1e-6, "Event midpoint")
            row.update(
                event=event // 4,
                target_m=blade[event].tolist(),
                velocity_unit=unit(velocity).tolist(),
                normal=direction.tolist(),
                mps=float(np.linalg.norm(velocity)),
                delta_deg=degrees(velocity, direction),
            )
            require(
                row["delta_deg"] < 9 and velocity[2] > 0 and velocity[1] > 0,
                "Working edge wrong",
            )
        details["clips"][clip] = row
        print(
            clip,
            jumps,
            row.get("delta_deg"),
            sum(t["contact"] is not None for t in row.get("guard", [])),
            flush=True,
        )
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
