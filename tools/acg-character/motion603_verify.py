"""Inspect the reconstructed joints, hand surfaces, and fitted heavy crossbow on 428."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from motion603_body import OUT, CLIPS, KEY, read, SRC, check, unit, prop
from motion462_verify import pose, overlap, skin_mesh, fk
from motion432_fist import tile_view
from motion430_fist import surface, deform, intersections


from motion562_verify import contact, candidates


def broad(x, faces, labels, g):
    # Intersect body triangles with each launcher primitive box, then
    # intersect the surviving pairs using the project triangle test.
    p, c, i = g
    blocks = [(0, 36), (36, 576), (576, 876)] + [
        (a, a + 144) for a in range(876, len(p), 144)
    ]
    out = {}
    low = p.min(0)
    high = p.max(0)
    b = faces
    for a in np.argsort(high - low):
        if not len(b):
            return {}
        u, v, w = b.T
        col = x[:, a]
        small = np.minimum(col[u], np.minimum(col[v], col[w]))
        big = np.maximum(col[u], np.maximum(col[v], col[w]))
        b = b[(small <= high[a]) & (big >= low[a])]
    lo = x[b].min(1)
    hi = x[b].max(1)
    for a, d in blocks:
        part = p[a:d]
        low, high = part.min(0), part.max(0)
        subset = b[((lo <= high) & (hi >= low)).all(1)]
        if len(subset):
            for k, v in overlap(
                x, subset, labels, (part, c[a:d], np.arange(len(part)).reshape(-1, 3))
            ).items():
                out[k] = out.get(k, 0) + v
    return out


def setup(CLIP):
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    data = skin_mesh(doc, arr)
    names, x, n, c, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    q = dict(np.load(OUT / (CLIP + f"_{4 * max(KEY[CLIP]) + 1}.npz")))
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
        "grip_fit": "Project HeavyCrossbow T3, 78 percent scale with twin 17.45 mm grip radii.",
        "scope": "Fitting mesh including soles. Runtime apparel and glove clearance not evaluated. Consult audit.json and feet.json for stationary and moving foot phases.",
    }
    check(err < 1e-6, "FK mismatch")
    entries = set(q) - {"time", "hip", "origin", "rotation", "visible", "held"}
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
            foot_travel_mm=float(np.linalg.norm(foot - foot[0], axis=1).max() * 1000),
            finger_checks={},
        )
        if "views" not in sys.argv:
            fs, keys, group, bases = surface(doc, arr, side)
            events = range(len(q["time"]))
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
    frames = [int(j * 4) for j in KEY[CLIP]]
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
        near = o + Q @ prop.RIGHT
        far = o + Q @ prop.LEFT
        for col, (yaw, anchor, span) in enumerate(
            [
                (6, [0, 0.90, 0.1], 3.26),
                (-83, [0, 0.90, 0.25], 3.26),
                (-63, near, 0.38),
                (63, far, 0.38),
            ]
        ):
            axis = R.from_euler("y", yaw, degrees=True).as_matrix()
            if col > 1:
                axis = Q @ axis
            mask = (
                indices
                if col < 2
                else indices[
                    ((np.abs(V - anchor).max(1) < 0.38)[indices].any(1))
                    | (indices[:, 0] >= len(v))
                ]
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
        & np.isin(
            labels,
            [s + "LowerArm", s + "Hand"]
            + [
                s + d + j
                for d in ("Index", "Middle", "Ring", "Little", "Thumb")
                for j in ("Proximal", "Intermediate", "Distal")
            ],
        )
        for s in ["Left", "Right"]
    }
    out = {}
    body = faces[core[faces].any(1)]
    arms = {s: faces[(labels[faces] == s + "UpperArm").any(1)] for s in masks}
    digits = {
        s + d: np.char.startswith(labels, s + d)
        for s in masks
        for d in ("Index", "Middle", "Ring", "Little", "Thumb")
    }
    names, x, _, _, _, j, w = data
    batches = []
    for k, name in enumerate(names):
        ids, slot = np.nonzero(j == k)
        use = w[ids, slot] > 0
        sub = ids[use]
        if len(sub):
            check(len(set(sub)) == len(sub), "Duplicate skin influences")
            batches.append(
                (
                    name,
                    sub,
                    w[sub, slot[use], None]
                    * np.column_stack([x[sub], np.ones(len(sub))]),
                )
            )
    for i in range(len(q["time"])):
        v = np.zeros_like(x, dtype=float)
        for name, sub, weighted in batches:
            v[sub] += np.einsum("nj,ij->ni", weighted, delta[name][i, :3])
        if i % 50 == 0:
            check(
                np.abs(v - pose(q, delta, data, i)[0]).max() < 1e-6, "Skinning parity"
            )
            print(CLIP, i, "of", len(q["time"]), flush=True)
        local = (v - q["origin"][i]) @ q["rotation"][i]
        hits = broad(local, faces, labels, g)
        tree = cKDTree(v[core])
        d = {}
        for side, mask in masks.items():
            f = local[mask]
            target = prop.RIGHT if side == "Right" else prop.LEFT
            f = (f - target) @ prop.tilt(1 if side == "Left" else -1)
            ring = f[abs(f[:, 1]) < 0.05]
            gap = np.linalg.norm(ring[:, [0, 2]], axis=1, keepdims=True) - prop.GRIP
            d[side] = dict(
                contact_distance_mm=float(np.linalg.norm(gap, axis=1).min() * 1000),
                arm_to_trunk_nearest_vertices_mm=float(
                    tree.query(v[mask])[0].min() * 1000
                ),
            )
        d["pad_to_skin_mm"] = float(
            np.linalg.norm(local - prop.PAD, axis=1).min() * 1000
        )
        d["crossings"] = hits
        d["left_to_right_forearm_and_hand_vertices_mm"] = float(
            cKDTree(v[masks["Left"]]).query(v[masks["Right"]])[0].min() * 1000
        )
        d["arm_core"] = {s: contact(v, arms[s], body, data[1]) for s in arms}
        d["digits_mm"] = {
            n: round(
                float(
                    (
                        np.linalg.norm(
                            (
                                (
                                    local[ids]
                                    - prop.seat(1 if n.startswith("Left") else -1)
                                )
                                @ prop.tilt(1 if n.startswith("Left") else -1)
                            )[:, [0, 2]],
                            axis=1,
                        ).min()
                        - prop.GRIP
                    )
                    * 1000
                ),
                4,
            )
            for n, ids in digits.items()
        }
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
