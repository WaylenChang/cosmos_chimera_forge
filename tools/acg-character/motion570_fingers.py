"""570 event, shaft curve, support plane, FK, glove-free static and dynamic finger checks."""

import json
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion570_body import (
    B,
    H,
    C,
    G,
    evidence,
    require,
    OUT,
    SRC,
    read,
    h,
    degrees,
)
from motion570_prop import evaluate, geometry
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
    poses = {}
    free_poses = {}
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
        free_poses[clip] = dict(np.load(OUT / "shield_only" / (clip + f"_{dense}.npz")))
        poses[clip] = qa
        require(
            all(np.allclose(qa[k][0], qa[k][-1], atol=1e-6) for k in keys), "rest seam"
        )
        m, d = fk(doc, arr, qa)
        forward = 0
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
        indices = {
            B: [0, 3, 6, 9, 12, 17, 20, 23, 26, 29],
            H: [0, 2, 3, 4, 6, 8, 9, 12, 15],
            C: [0, 3, 7, 11, 16, 20, 23, 27],
            G: [0, 4, 6, 8, 11, 14, 17, 20, 24, 27, 31, 35, 39, 44],
        }[clip]
        row.update(end_delta=target.tolist())
        if clip == H:
            require(
                np.max(
                    abs(
                        qa["impact"]
                        - (
                            qa["left_origin"][8]
                            + qa["left_rotation"][8] @ [0.0, 0.0, 0.175]
                        )
                    )
                )
                < 1e-6,
                "Shield FX",
            )
            row["event"] = contract["events"][0]
        else:
            require("impact" not in qa, "Unexpected impact")
        contacts = []
        for i in range(dense):
            face = qa["left_rotation"][i][:, 2]
            mesh, c, idx = meshes["shield"]
            shield = mesh @ qa["left_rotation"][i].T + qa["left_origin"][i]
            ray = np.array([0.0, 0.0, -1.0])
            a, b, c = shield[idx[:-96]].transpose(1, 0, 2)
            bases = np.stack([b - a, c - a, np.broadcast_to(-ray, a.shape)], axis=-1)
            mask = np.abs(np.linalg.det(bases)) > 1e-10

            def impact(point):
                origin = np.array([point[0], point[1], 1.6])
                coeff = np.linalg.solve(bases[mask], (origin - a[mask])[..., None])[
                    ..., 0
                ]
                v, w, u = coeff.T
                sel = (
                    (v >= 0)
                    & (w >= 0)
                    & (u >= 0)
                    & (v + w <= 1)
                    & (u <= origin[2] - point[2])
                )
                if not sel.any():
                    return None
                return (origin + ray * np.min(u[sel])).tolist()

            torso = {k: impact(m[k][i, :3, 3]) for k in ("Chest", "UpperChest")}
            contacts.append(
                dict(
                    frame=i / 4,
                    angle=degrees(face, -ray),
                    contact=impact([0, 0.97 if clip == C else 1.13, 0]),
                    **torso,
                )
            )
        covered = np.array(
            [all(t[k] for k in ("Chest", "UpperChest", "contact")) for t in contacts]
        )
        if clip == H:
            require(covered.all(), "Hit must keep guard")
        if clip == G:
            require(
                covered[:25].all()
                and not covered[44:112].any()
                and covered[-17:].all(),
                "Break should open guard",
            )
        if clip == B:
            require(covered[32:85].all(), "Quiet hold")
        if clip == C:
            require(covered[24:85].all(), "Low hold")
        row.update(guard=contacts, protected=int(covered.sum()))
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
        free = free_poses[clip]
        for k in ["hip", "time", "left_mount", "left_origin", "left_rotation"]:
            require(np.array_equal(free[k], qa[k]), "Common prop changed")
        for k in keys:
            if k.startswith("Right") and k[5:].startswith(
                tuple(h.DIGITS) + ("Hand", "LowerArm")
            ):
                continue
            require(np.max(abs(free[k] - qa[k])) < 1e-7, "Common body changed")
        require(
            not set(free).intersection(("mount", "origin", "rotation")),
            "Unbound right hand",
        )
        mf, df = fk(doc, arr, free)
        tri, names, groups, pts = surface(doc, arr, "Right")
        hits = {}
        for f in indices:
            v = deform(groups, {k: df[k][f * 4] for k in groups}, len(pts))
            own = intersections(v, tri, names, candidates(v, tri))
            if own:
                hits[f] = dict(skin=dict(own))
        row["hand_checks"]["relaxed"] = dict(frames=indices, intersections=hits)
        details["clips"][clip] = row
        print(
            clip,
            jumps,
            row["foot_mm"],
            row["protected"],
            sum(t["contact"] is not None for t in row.get("guard", [])),
            flush=True,
        )
    for clip in (G, H):
        for k in ["hip", *keys]:
            for variant in [poses, free_poses]:
                require(
                    all(
                        np.allclose(variant[B][k][j], variant[clip][k][t], atol=1e-6)
                        for j in (48, 80)
                        for t in (0, -1)
                    ),
                    "Raised guard seam",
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
