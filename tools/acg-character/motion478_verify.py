"""Inspect the reconstructed joints, hand surfaces, and fitted T3 on 428."""

import json
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from motion478_body import OUT, CLIP, F, read, SRC, check, unit, prop
from motion462_verify import pose, overlap, skin_mesh, fk
from motion432_fist import tile_view
from motion430_fist import surface, deform, candidates, intersections


def setup():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    data = skin_mesh(doc, arr)
    names, x, n, c, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    q = dict(np.load(OUT / (CLIP + ".npz")))
    m, delta = fk(doc, arr, q)
    positions = dict(np.load(OUT / "targets.npz"))
    err = max(
        np.linalg.norm(m[k][:, :3, 3] - p, axis=1).max() for k, p in positions.items()
    )
    report = {
        "fk_error_mm": float(err * 1000),
        "asset": prop.ASSET,
        "source_sha256": prop.PIN,
        "scale": prop.SCALE,
        "grip_fit": "The original 36-vertex block alone has a second local fit for the hand. The remainder uses uniform scale.",
        "scope": "Fitting mesh including soles. Runtime apparel and glove clearance not evaluated. No gameplay events.",
    }
    check(err < 1e-6, "FK mismatch")
    entries = set(q) - {"time", "hip", "origin", "rotation"}
    check(len(entries) == 53 and all(k in m for k in entries), "Channels")
    report["peak_step_deg"] = {
        k: float(
            np.degrees(
                (R.from_quat(q[k][1:]) * R.from_quat(q[k][:-1]).inv()).magnitude()
            ).max()
        )
        for k in sorted(entries)
    }
    for side, s in [("Left", 1), ("Right", -1)]:
        A, E, W = [m[side + k][:, :3, 3] for k in ("UpperArm", "LowerArm", "Hand")]
        AX = unit(W - E)
        D = delta[side + "Hand"][:, :3, :3]
        bend = np.degrees(np.arccos((AX * D[:, :, 0] * s).sum(1).clip(-1, 1)))
        lateral = np.degrees(np.arcsin((AX * D[:, :, 2]).sum(1).clip(-1, 1)))
        elbow = np.degrees(np.arccos((unit(E - A) * AX).sum(1).clip(-1, 1)))
        foot = m[side + "Foot"][:, :3, 3]
        report[side] = dict(
            wrist_peak_deg=float(bend.max()),
            wrist_lateral_peak_deg=float(abs(lateral).max()),
            elbow_flexion_min_max_deg=[float(elbow.min()), float(elbow.max())],
            foot_drift_mm=float(np.linalg.norm(foot - foot[0], axis=1).max() * 1000),
            finger_checks={},
        )
        if "views" not in sys.argv:
            fs, keys, group, bases = surface(doc, arr, side)
            events = sorted(
                set([0, 12, 18, 30, 36, 43, 56, 68, 81])
                | set(range(22, 34))
                | set(range(40, 53))
            )
            for i in events:
                p = deform(group, {k: v[i] for k, v in delta.items()}, len(bases))
                hits = intersections(p, fs, keys, candidates(p, fs))
                report[side]["finger_checks"][int(i)] = dict(hits)
                if hits:
                    print(i, side, hits, flush=True)
    print(
        "max angle step", max(report["peak_step_deg"].values()), "FK", err, flush=True
    )
    if "views" not in sys.argv:
        (OUT / "kinematics.json").write_text(
            json.dumps(report, indent=2), encoding="utf8"
        )
    return q, data, delta, labels


def views(q, data, delta, labels):
    frames = [0, 16, 25, 35, 45, 59, 79]
    sheet = Image.new("RGB", (4 * 336, 196 * len(frames)), (12, 16, 24))
    dr = ImageDraw.Draw(sheet)
    for row, i in enumerate(frames):
        v, n, c, faces = pose(q, delta, data, i)
        op, oc, idx = prop.geometry()
        Q = q["rotation"][i]
        o = q["origin"][i]
        p = op @ Q.T + o
        tris = p[idx]
        norm = unit(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]))
        indices = np.concatenate([faces, idx + len(v)])
        V, N, C = (
            np.vstack([v, p]),
            np.vstack([n, np.repeat(norm, 3, axis=0)]),
            np.vstack([c, (oc.clip(0, 1) ** 0.4545) * 255]),
        )
        near = o + Q @ prop.CENTER
        far = o + Q @ [0.0, -0.055, prop.BRIDGE]
        for col, (yaw, anchor, span) in enumerate(
            [
                (6, [0, 0.86, 0.1], 3.16),
                (-85, [0, 1.15, 0.24], 1.55),
                (-43, near, 0.40),
                (83, far, 0.40),
            ]
        ):
            axis = R.from_euler("y", yaw, degrees=True).as_matrix()
            if col > 1:
                axis = Q @ axis
            mask = (
                indices
                if col < 2
                else indices[(np.abs(V - anchor).max(1) < 0.38)[indices].any(1)]
            )
            tile = tile_view(
                (V - anchor) * (0.185 / span),
                N,
                (None, mask, C),
                axis[:, 0],
                axis[:, 2],
                np.zeros(3),
            )
            sheet.paste(tile, (336 * col, 196 * row))
            dr.text(
                (336 * col + 6, 196 * row + 5),
                f"{i:02d}  " + ["FRONT", "PROFILE", "RIGHT", "LEFT"][col],
                fill="white",
            )
        sheet.save(OUT / "views.png")


def audit(q, data, delta, labels):
    g = prop.geometry()
    faces = data[4]
    core = np.isin(labels, ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"])
    masks = {
        s: np.char.startswith(labels, s)
        & ~np.char.endswith(labels, "Leg")
        & ~np.char.endswith(labels, "Foot")
        & (labels != s + "UpperArm")
        for s in ["Left", "Right"]
    }
    out = {}
    for i in F:
        v = pose(q, delta, data, i)[0]
        local = (v - q["origin"][i]) @ q["rotation"][i]
        hits = overlap(local, faces, labels, g)
        tree = cKDTree(v[core])
        d = {}
        for side, mask in masks.items():
            f = local[mask]
            if side == "Right":
                half = np.abs((g[0][36:72] - prop.CENTER) @ prop.TILT).max(0)
                a = np.abs((f - prop.CENTER) @ prop.TILT) - half
            else:
                a = (
                    np.abs(f - [0.0, 0.0, 0.231 * prop.SCALE])
                    - np.array([0.032, 0.034, 0.336]) * prop.SCALE
                )
            gap = np.maximum(a, 0)
            d[side] = dict(
                contact_distance_mm=float(np.linalg.norm(gap, axis=1).min() * 1000),
                arm_to_trunk_nearest_vertices_mm=float(
                    tree.query(v[mask])[0].min() * 1000
                ),
            )
        d["crossings"] = hits
        d["left_to_right_forearm_and_hand_vertices_mm"] = float(
            cKDTree(v[masks["Left"]]).query(v[masks["Right"]])[0].min() * 1000
        )
        out[int(i)] = d
        if hits or i % 20 == 0:
            print(
                i,
                hits,
                d["Right"]["contact_distance_mm"],
                d["Left"]["contact_distance_mm"],
                flush=True,
            )
    (OUT / "contact.json").write_text(json.dumps(out, indent=1), encoding="utf8")
    check(not any(v["crossings"] for v in out.values()), "Crossings")


if __name__ == "__main__":
    (views if "views" in sys.argv else audit)(*setup())
