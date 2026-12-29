"""Verify 578 shaft, contact, guard continuity, mounts, samples and fingers."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion578_body import h, SRC, read, OUT, P, S, evidence, require, degrees
from motion578_prop import geometry, pole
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
        R0 = q["rotation"]
        o = q["origin"]
        indices = (
            [0, 3, 5, 7, 9, 12, 16, 19, 22, 24, 26, 29]
            if clip == P
            else [0, 4, 7, 9, 10, 11, 12, 13, 14, 16, 19, 21, 23, 25]
        )
        if clip == P:
            require("impact" not in q and not c["events"], "Spear event")
            shaft = R0[:, :, 1]
            height = np.rad2deg(np.arcsin(shaft[:, 1]))
            report["shaft_incline_deg"] = height.tolist()
            hold = slice(36, 81)
            require((shaft[hold, 0] > 0.96).all() and (height[hold] < 0).all(), "Brace")
            report["contact_line"] = (
                o - shaft * (o[:, 0] / shaft[:, 0])[:, None]
            ).tolist()
            print(clip, report["contact_line"][48], jumps, flush=True)
        else:
            tip = o + 0.862 * R0[:, :, 1]
            velocity = (tip[49] - tip[47]) * 60
            report.update(
                target=tip[48].tolist(),
                edge=R0[48, :, 2].tolist(),
                velocity=velocity.tolist(),
                edge_error=degrees(velocity, R0[48, :, 2]),
                event=c["events"][0],
            )
            require(np.allclose(tip[48], q["impact"]), "Aim")
            contacts = []
            for i in range(dense):
                face = q["left_rotation"][i][:, 2]
                mesh, _, idx = meshes["shield"]
                shield = mesh @ q["left_rotation"][i].T + q["left_origin"][i]
                ray = np.array([0.0, 0.0, -1.0])
                a, b, z = shield[idx[:-96]].transpose(1, 0, 2)
                bases = np.stack(
                    [b - a, z - a, np.broadcast_to(-ray, a.shape)], axis=-1
                )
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
                        & (u <= 1.6 - point[2])
                    )
                    if not sel.any():
                        return None
                    return (origin + ray * np.min(u[sel])).tolist()

                torso = {k: impact(m[k][i, :3, 3]) for k in ("Chest", "UpperChest")}
                contacts.append(
                    dict(
                        frame=i / 4,
                        angle=degrees(face, -ray),
                        contact=impact([0, 1.13, 0]),
                        **torso,
                    )
                )
            report["guard"] = contacts
            report["uncovered"] = [
                t["frame"]
                for t in contacts
                if not all(t[k] for k in ("Chest", "UpperChest", "contact"))
            ]
            print(
                clip,
                report["target"],
                report["velocity"],
                report["edge_error"],
                jumps,
                report["uncovered"],
                flush=True,
            )
        report["hands"] = {}
        for side, s, key, prefix in [
            ("Left", 1, "shield", "left_"),
            ("Right", -1, "sword", ""),
        ]:
            if clip == P:
                key = "spear"
                prefix = ""
                offset, _ = pole.palm(s)
                radial = m[side + "Hand"][:, :3, 3] - (o + 0.16 * s * R0[:, :, 1])
                err = max(
                    np.max(abs((radial * R0[:, :, 1]).sum(1))),
                    np.max(
                        abs(
                            np.linalg.norm(radial, axis=1)
                            - np.linalg.norm(offset[[0, 2]])
                        )
                    ),
                )
            else:
                mat = m[side + "Hand"] @ q[prefix + "mount"]
                err = max(
                    np.max(abs(mat[:, :3, :3] - q[prefix + "rotation"])),
                    np.max(abs(mat[:, :3, 3] - q[prefix + "origin"])),
                )
            require(err < 1e-5, "Grip")
            tri, names, groups, pts = surface(doc, arr, side)
            points, _, ix = meshes[key]
            hits = {}
            for f in indices:
                i = f * 4
                v = deform(groups, {k: d[k][i] for k in groups}, len(pts))
                v = (v - q[prefix + "origin"][i] * 1000) @ q[prefix + "rotation"][i]
                cross = tool_hits(v, tri, names, points, ix)
                own = intersections(v, tri, names, candidates(v, tri))
                if cross or own:
                    hits[f] = dict(skin=dict(own), tool=dict(cross))
            report["hands"][side] = dict(frames=indices, error=err, hits=hits)
            print(side, err, hits, flush=True)
    (OUT / "kinematics.json").write_text(json.dumps(result, indent=1), encoding="utf8")
    require(not result[S]["uncovered"], "Guard opened")
    require(
        all(not e["hits"] for r in result.values() for e in r["hands"].values()),
        "Grip crossing",
    )


if __name__ == "__main__":
    run()
