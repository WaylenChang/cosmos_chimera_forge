"""Inspect the reconstructed joints, hand surfaces, and fitted implement on 428."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from motion620_body import OUT, CLIPS, KEY, read, SRC, check, unit, prop
from motion462_verify import pose, overlap, skin_mesh, fk
from motion432_fist import tile_view
from motion430_fist import surface, deform, intersections


from motion562_verify import contact, candidates


def surface_distance(test, tri, lim):
    if not len(tri):
        return np.full(len(test), lim)
    a, b, c = tri.transpose(1, 0, 2)
    x = test[:, None, :] - a
    u, v = b - a, c - a
    n = np.cross(u, v)
    denom = (n * n).sum(-1)
    check(denom.min() > 1e-19, "Invalid body triangle")
    du = (np.cross(x, v) * n).sum(-1) / denom
    dv = (np.cross(u, x) * n).sum(-1) / denom
    projected = np.where(
        (du >= 0) & (dv >= 0) & (du + dv <= 1),
        np.abs((x * n).sum(-1)) / np.sqrt(denom),
        np.inf,
    )
    distance = projected.min(1)
    for base, end in [(a, b), (b, c), (c, a)]:
        axis = end - base
        r = test[:, None, :] - base
        w = np.clip((r * axis).sum(-1) / np.maximum(1e-16, (axis * axis).sum(-1)), 0, 1)
        distance = np.minimum(
            distance, np.linalg.norm(r - axis * w[:, :, None], axis=-1).min(1)
        )
    return np.minimum(lim, distance)


def broad(x, faces, labels, g):
    # Split shaft and butt from the blade by geometric support.
    out = {}
    head = g[0][g[2]][:, :, 1].min(1) > 0.5
    for group in (head, ~head):
        if not np.any(group):
            continue
        p = g[0][g[2][group]].reshape(-1, 3)
        c = np.zeros_like(p)
        idx = np.arange(len(p)).reshape(-1, 3)
        lower, upper = p.min(0), p.max(0)
        b = faces
        for a in np.argsort(upper - lower):
            if not len(b):
                break
            axis = x[:, a]
            i, j, k = b.T
            low = np.minimum(np.minimum(axis[i], axis[j]), axis[k])
            high = np.maximum(np.maximum(axis[i], axis[j]), axis[k])
            b = b[(low <= upper[a]) & (high >= lower[a])]
        if len(b):
            for k, v in overlap(x, b, labels, (p, c, idx)).items():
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
        "asset": prop.model(CLIP).ASSET,
        "source_sha256": prop.model(CLIP).PIN,
        "scale": prop.model(CLIP).SCALE,
        "grip_fit": "Original retractable sickle and scythe with 17.45 mm uniform grip radius.",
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


def chain_geometry(cord, i):
    base = cord["nodes"][i]
    parts = []
    for tag, x, Q in [
        ("spool", cord["origin"][i], cord["rotation"][i]),
        ("weight", base[-1], np.eye(3)),
    ]:
        p, c, f = prop.geometry(tag)
        parts.append((x + p @ Q.T, c, f))
    for a, b in zip(base[:-1], base[1:]):
        y = unit(b - a)
        x = unit(np.cross(y, np.eye(3)[abs(y).argmin()]))
        radial = 0.005 * (
            np.outer(np.cos(np.arange(6) * np.pi / 3), x)
            + np.outer(np.sin(np.arange(6) * np.pi / 3), np.cross(x, y))
        )
        parts.append(prop.solid([a + radial, b + radial], prop.STEEL))
    return prop.merge(parts)


def views(CLIP, q, data, delta, labels):
    cord = dict(np.load(OUT / (CLIP + "_chain.npz"))) if CLIP == prop.CHAIN else None
    frames = [int(j * 4) for j in KEY[CLIP]]
    sheet = Image.new("RGB", (4 * 336, 196 * len(frames)), (12, 16, 24))
    dr = ImageDraw.Draw(sheet)
    for row, i in enumerate(frames):
        v, n, c, faces = pose(q, delta, data, i)
        op, oc, idx = prop.geometry(CLIP)
        Q = q["rotation"][i]
        o = q["origin"][i]
        p = op @ Q.T + o
        if cord:
            p, oc, idx = prop.merge([(p, oc, idx), chain_geometry(cord, i)])
        p, oc = p[idx].reshape(-1, 3), oc[idx].reshape(-1, 3)
        idx = np.arange(len(p)).reshape(-1, 3)
        tris = p[idx]
        norm = unit(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]))
        indices = np.concatenate([faces, idx + len(v)])
        V, N, C = (
            np.vstack([v, p]),
            np.vstack([n, np.repeat(norm, 3, axis=0)]),
            np.vstack([c, (oc.clip(0, 1) ** 0.4545) * 255]),
        )
        near = o if cord else o + Q @ [0, prop.RIGHT, 0]
        far = cord["origin"][i] if cord else o + Q @ [0.0, prop.LEFT, 0.0]
        for col, (yaw, anchor, span) in enumerate(
            [
                (6, [0, 1.35, 0.1], 4.85),
                (-83, [0, 1.35, 0.25], 4.85),
                (-63, near, 0.33),
                (63, far, 0.33),
            ]
        ):
            axis = R.from_euler("y", yaw, degrees=True).as_matrix()
            if col > 1:
                if not cord:
                    axis = R.from_euler("y", -90, degrees=True).as_matrix() @ axis
                axis = (cord["rotation"][i] if cord and col == 3 else Q) @ axis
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
    cord = dict(np.load(OUT / (CLIP + "_chain.npz"))) if CLIP == prop.CHAIN else None
    g = prop.geometry(CLIP)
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
        other = local
        extra = {}
        if cord:
            other = (v - cord["origin"][i]) @ cord["rotation"][i]
            secondary = broad(other, faces, labels, prop.geometry("spool"))
            hits.update({"left grip " + u: t for u, t in secondary.items()})
            points = cord["nodes"][i]
            # Exact point-to-triangle distances at the weight and chain
            # samples. Midpoints of the sample intervals are bounded by
            # the Lipschitz constant of distance to the nearest triangle.
            test = np.linspace(points[:-1], points[1:], 5, axis=1).reshape(-1, 3)
            tree = cKDTree(test)
            lim = 0.067
            c = v[faces]
            cent = c.mean(1)
            radius = np.max(np.linalg.norm(c - cent[:, None], axis=2), axis=1)
            # AABB prefilter before separating thin faces from the curve
            good = (
                (cent >= test.min(0) - lim - radius[:, None])
                & (cent <= test.max(0) + lim + radius[:, None])
            ).all(1)
            close = c[good][
                tree.query(cent[good], distance_upper_bound=lim + radius.max())[0]
                <= lim + radius[good]
            ]
            dist = surface_distance(test, close, lim)
            step = np.max(np.linalg.norm(np.diff(points, axis=0), axis=1)) / 8
            extra = dict(
                weight_margin_mm=1000 * (dist[-1] - prop.BALL),
                cord_margin_mm=1000 * (dist.min() - 0.005 - step),
            )
            if min(extra.values()) <= 0:
                hits["cord"] = 1
        tree = cKDTree(v[core])
        d = dict(extra)
        for side, mask in masks.items():
            f = (other if side == "Left" else local)[mask]
            target = prop.seat(side, CLIP)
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
        d["arm_core"] = {s: contact(v, arms[s], body, data[1]) for s in arms}
        d["digits_mm"] = {
            n: round(
                float(
                    (
                        np.linalg.norm(
                            (other if n.startswith("Left") else local)[ids][:, [0, 2]],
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
