"""Inspect the reconstructed joints, hand surfaces, and fitted great sword on 428."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from motion495_body import OUT, CLIPS, BLOCK, FRONT, read, SRC, check, unit, prop
from motion462_verify import pose, overlap, skin_mesh, fk
from motion432_fist import tile_view
from motion430_fist import surface, deform, candidates, intersections


def setup(CLIP):
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    data = skin_mesh(doc, arr)
    names, x, n, c, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    q = dict(np.load(OUT / (CLIP + ".npz")))
    m, delta = fk(doc, arr, q)
    positions = dict(np.load(OUT.parent / (CLIP + "_targets.npz")))
    err = max(
        np.linalg.norm(m[k][:, :3, 3] - p, axis=1).max() for k, p in positions.items()
    )
    report = {
        "fk_error_mm": float(err * 1000),
        "asset": prop.ASSET,
        "source_sha256": prop.PIN,
        "scale": prop.SCALE,
        "grip_fit": "Project mesh uniformly scaled with a separate grip radius adjustment.",
        "scope": "Fitting mesh including soles. Runtime apparel and glove clearance not evaluated. Event markers in 486 contract.",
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
        hinge = delta[side + "UpperArm"][:, :3, 1]
        z = delta[side + "LowerArm"][:, :3, 2]
        y = delta[side + "LowerArm"][:, :3, 1]
        axial = np.rad2deg(np.arctan2((hinge * z).sum(1), (hinge * y).sum(1)))
        report[side] = dict(
            axial_hinge_frame_range_deg=[float(axial.min()), float(axial.max())],
            wrist_peak_deg=float(bend.max()),
            wrist_lateral_peak_deg=float(abs(lateral).max()),
            elbow_flexion_min_max_deg=[float(elbow.min()), float(elbow.max())],
            foot_drift_mm=float(np.linalg.norm(foot - foot[0], axis=1).max() * 1000),
            finger_checks={},
        )
        if "views" not in sys.argv:
            fs, keys, group, bases = surface(doc, arr, side)
            events = sorted(
                set(
                    [
                        0,
                        len(q["time"]) - 1,
                        8,
                        12,
                        14,
                        16,
                        19,
                        22,
                        26,
                        int(bend.argmax()),
                        int(abs(lateral).argmax()),
                    ]
                )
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
        (OUT.parent / (CLIP + "_kinematics.json")).write_text(
            json.dumps(report, indent=2), encoding="utf8"
        )
    return q, data, delta, labels


def views(CLIP, q, data, delta, labels):
    frames = [0, 9, 14, 17] if CLIP == FRONT else [0, 9, 12, 16, 22]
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
        near = o + Q @ [0, prop.RIGHT, 0]
        far = o + Q @ [0.0, prop.SUPPORT if CLIP == BLOCK else prop.LEFT, 0.0]
        for col, (yaw, anchor, span) in enumerate(
            [
                (6, [0, 0.86, 0.1], 3.16),
                (-85, [0, 1.14, 0.44], 2.48),
                (-69, near, 0.36),
                (75 if CLIP == BLOCK else 49, far, 0.36),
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
        sheet.save(OUT.parent / (CLIP + "_views.png"))


def audit(CLIP, q, data, delta, labels):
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
    for i in range(len(q["time"])):
        v = pose(q, delta, data, i)[0]
        local = (v - q["origin"][i]) @ q["rotation"][i]
        hits = overlap(local, faces, labels, g)
        tree = cKDTree(v[core])
        d = {}
        for side, mask in masks.items():
            f = local[mask]
            if CLIP == BLOCK and side == "Left":
                verts = g[0][g[0][:, 1] > 0.26]
                distances = cKDTree(verts).query(f)[0]
                close = f[(f[:, 1] > 0.29) & (f[:, 1] < 0.52) & (abs(f[:, 2]) < 0.07)]
                check(len(close) > 0 and len(distances) > 0, "Missing support")
                # The tapered steel has longitudinal convex sections. Interpolate the
                # visible flat in the yz plane to assess actual normal clearance.

                cand = g[0][g[2]]
                tri = cand[
                    (cand[:, :, 1] > 0.19).all(1) & (cand[:, :, 1] < 0.66).all(1)
                ]
                gaps = []
                for a, b, c in tri:
                    mat = np.stack([b - a, c - a], axis=1)[1:]
                    if abs(np.linalg.det(mat)) < 1e-10:
                        continue
                    uv = (close[:, 1:] - a[1:]) @ np.linalg.inv(mat).T
                    inside = (uv >= 0).all(1) & (uv.sum(1) <= 1)
                    if inside.any():
                        gaps.append(
                            (
                                close[inside, 0]
                                - a[0]
                                - uv[inside] @ [b[0] - a[0], c[0] - a[0]]
                            ).min()
                        )
                gap = np.array([[min(gaps)]])
            else:
                target = prop.RIGHT if side == "Right" else prop.LEFT
                ring = f[abs(f[:, 1] - target) < 0.050]
                gap = np.linalg.norm(ring[:, [0, 2]], axis=1, keepdims=True) - prop.GRIP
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
        if i in (0, 10, 14, 16, 20):
            print(
                i,
                hits,
                d["Right"]["contact_distance_mm"],
                d["Left"]["contact_distance_mm"],
                flush=True,
            )
    (OUT.parent / (CLIP + "_contact.json")).write_text(
        json.dumps(out, indent=1), encoding="utf8"
    )
    print(
        CLIP,
        "frames with intersection",
        sum(bool(v["crossings"]) for v in out.values()),
    )


if __name__ == "__main__":
    for k in CLIPS:
        if len(sys.argv) > 2 and k not in sys.argv:
            continue
        (views if "views" in sys.argv else audit)(k, *setup(k))
