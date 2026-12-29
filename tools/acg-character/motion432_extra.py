"""Restore the elbow flexion frame in inverted expansion takes, keeping hand motion.

Input is motion429 with the original expansion tracks. Output uses the motion430
solve(doc, arr) contract plus two UpperArm tracks. The hand design has one owner.
"""

# ruff: noqa: E402 -- set worker thread limits before loading numerical libraries.
import os

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import csv
import numpy as np
from scipy.spatial.transform import Rotation as R

import motion430_extra as base
import motion429_hands as hands
from human_deformation import read

OUT = base.ART / "motion432/extra"
TRIAL = base.ART / "astraArt18/fitting/motion430/amemori_sumiha.glb"


def unit(x):
    return x / np.maximum(1e-10, np.linalg.norm(x, axis=-1, keepdims=True))


def plane(world, inv, side):
    """Resolve the bend direction against the bind anterior axis, accounting for bone offsets."""
    upper = side + "UpperArm"
    a, b, c = (world[side + k][:, :3, 3] for k in ("UpperArm", "LowerArm", "Hand"))
    axis, fore = unit(b - a), unit(c - b)
    tangent = unit(np.cross(axis, (world[upper] @ inv[upper])[:, :3, 2]))
    bend = unit(np.cross(tangent, axis))

    def dot(v, w):
        return np.sum(v * w, axis=1)

    offset = np.degrees(np.arctan2(dot(fore, tangent), dot(fore, bend)))
    return np.degrees(np.arccos(dot(axis, fore).clip(-1, 1))), offset


def solve(doc, arr):
    updates = base.solve(doc, arr)
    order, inv, _ = hands.rig(doc, arr)
    recalibrated = 0
    for name, t, data in hands.clips(doc, arr, order):
        if name not in updates:
            continue
        world = hands.pose(doc["nodes"], order, data, len(t))
        for side in hands.SIDES:
            upper, fore = side + "UpperArm", side + "LowerArm"
            U = R.from_quat(data[upper, "rotation"])
            F = R.from_quat(updates[name][fore])
            flex, offset = plane(world, inv, side)
            strong = flex > 12
            if strong.any() and np.min(np.abs(offset[strong])) > 160:
                # One calibration in the source joint's local coordinates. A constant
                # correction also commutes with SLERP throughout each key interval.
                # Avoid tracking a noisy bend direction as the elbow straightens.
                bias = np.angle(np.mean(np.exp(1j * np.deg2rad(offset[strong]))))
                shaft = unit(np.array(doc["nodes"][order[fore][0]]["translation"]))
                correction = R.from_rotvec(shaft * bias)
                U = U * correction
                F = correction.inv() * F
                recalibrated += 1
            updates[name][upper] = base.quat(U)
            updates[name][fore] = base.quat(F)
    if recalibrated != 38:
        raise ValueError(
            f"Unexpected source arm calibration count {recalibrated}. Expected unmodified motion429."
        )
    return updates


def ring(part, side, inv):
    # Use all vertices in the central 3 mm bind band. Check their actual influences.
    groups, faces, color, x = part
    center = np.linalg.inv(inv[side + "LowerArm"])[0, 3]
    keep = np.where(abs(x[:, 0] - center) < 0.0015)[0]
    patch = {}
    for key, (idx, points) in groups.items():
        sel, source, target = np.intersect1d(idx, keep, return_indices=True)
        if len(sel):
            w = np.zeros((len(keep), 4))
            w[target] = points[source]
            patch[key] = w @ inv[key].T
    if len(keep) < 30 or set(patch) != {side + "LowerArm", side + "UpperArm"}:
        raise ValueError((side, len(keep), patch.keys()))

    def spread(pts):
        return np.linalg.svd(pts - pts.mean(axis=-2, keepdims=True), compute_uv=False)[
            ..., 1
        ]

    scale = spread(x[keep])

    def ratio(world):
        vertices = sum(m @ world[k][:, :3].transpose(0, 2, 1) for k, m in patch.items())
        return spread(vertices) / scale

    return ratio


def audit():
    from PIL import Image, ImageDraw
    import motion430_skin as skin

    OUT.mkdir(exist_ok=True, parents=True)
    _, doc, arr = read(base.MODEL)
    updates = solve(doc, arr)
    _, trial, get = read(TRIAL)
    order, inv, tips = hands.rig(trial, get)
    parts = {s: skin.surface(trial, get, s) for s in hands.SIDES}
    rings = {s: ring(parts[s], s, inv) for s in hands.SIDES}
    nodes = trial["nodes"]
    parents = {j: i for i, n in enumerate(nodes) for j in n.get("children", [])}

    def include(i):
        if i in parents:
            include(parents[i])
        order[nodes[i]["name"]] = (
            i,
            nodes[parents[i]]["name"] if i in parents else None,
        )

    for i in trial["skins"][0]["joints"]:
        if any(nodes[i]["name"] in p[0] for p in parts.values()):
            include(i)
    raster = skin.renderer()
    rows = []
    pictures = []
    for name, t, data in hands.clips(trial, get, order):
        if name not in updates:
            continue
        old = hands.pose(nodes, order, data, len(t))
        prev = hands.measure(name, t, data, old, order, inv, tips, {})
        for key, q in updates[name].items():
            data[key, "rotation"] = q.astype(np.float32).astype(float)
        new = hands.pose(nodes, order, data, len(t))
        curr = hands.measure(name, t, data, new, order, inv, tips, {})
        compare = []
        for pre, post in zip(prev, curr):
            side = pre["side"]
            assert side == post["side"]

            def error(k):
                return np.linalg.norm((old[k] - new[k])[:, :3, 3], axis=1).max()

            drift = max(
                error(side + k) for k in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
            )
            palmerr = abs((new[side + "Hand"] - old[side + "Hand"])[:, :3, :3]).max()
            if drift > 1e-6 or palmerr > 1e-5:
                raise ValueError((name, side, drift, palmerr))
            flex, orig = plane(old, inv, side)
            _, adj = plane(new, inv, side)
            a, b = rings[side](old), rings[side](new)
            k = int(np.argmin(a))
            replaced = bool((abs(orig - adj) > 110).any())

            def plane_error(x):
                return float(np.max(abs(x[flex > 12]))) if (flex > 12).any() else None

            rows.append(
                dict(
                    clip=name,
                    side=side,
                    keys=len(t),
                    recalibrated=replaced,
                    worst_old_key=k,
                    worst_new_key=int(np.argmin(b)),
                    old_min_spread=float(a.min()),
                    new_min_spread=float(b.min()),
                    min_improvement=float((b - a).min()),
                    origin_error_m=drift,
                    palm_matrix_error=palmerr,
                    old_max_roll_deg=pre["forearm_twist_abs_deg"],
                    new_max_roll_deg=post["forearm_twist_abs_deg"],
                    old_max_bend_offset_deg=plane_error(orig),
                    new_max_bend_offset_deg=plane_error(adj),
                    new_max_step_deg=post["forearm_step_deg"],
                )
            )
            if replaced:
                for frame in [old, new]:
                    xyz, normal, _, _ = skin.posed(parts[side], frame, inv, k)
                    arm, elbow, wrist = (
                        frame[side + j][k, :3, 3]
                        for j in ("UpperArm", "LowerArm", "Hand")
                    )
                    x, y = unit(wrist - elbow), unit(arm - elbow)
                    front = unit(np.cross(x, y))
                    compare.append(
                        (
                            skin.tile(
                                raster,
                                xyz,
                                normal,
                                parts[side],
                                x,
                                front + 0.12 * x,
                                elbow,
                                0.245,
                            ),
                            skin.tile(
                                raster,
                                xyz,
                                normal,
                                parts[side],
                                x,
                                unit(0.52 * front - y),
                                elbow,
                                0.245,
                            ),
                        )
                    )
        if compare:
            assert len(compare) == 4
            pictures.append((name, [r["worst_old_key"] for r in rows[-2:]], compare))
    with (OUT / "comparison.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for offset in range(0, len(pictures), 4):
        block = pictures[offset : offset + 4]
        sheet = Image.new("RGB", (1362, len(block) * 426), (9, 15, 24))
        pen = ImageDraw.Draw(sheet)
        for j, (name, keys, frames) in enumerate(block):
            for col, views in enumerate(frames):
                label = ("L" if col < 2 else "R") + (
                    "  430" if col % 2 == 0 else "  432"
                )
                label += "  k" + str(keys[col // 2])
                if col == 0:
                    label += "  " + name
                pen.text(
                    (col * 340 + 4, j * 426 + 3),
                    label,
                    font=skin.font(16),
                    fill="#76e1f8" if col % 2 else "#f2cf82",
                )
                for v, tile in enumerate(views):
                    sheet.paste(tile, (col * 340, j * 426 + 25 + 200 * v))
        sheet.save(
            OUT / f"comparison_{offset // 4 + 1:02d}.jpg", quality=94, subsampling=0
        )
    active = [r for r in rows if r["recalibrated"]]
    if len(active) != 38 or len(rows) != 74:
        raise ValueError(len(active))
    print(len(rows), sum(r["keys"] for r in rows), len(active))
    for key in (
        "old_min_spread",
        "new_min_spread",
        "min_improvement",
        "old_max_roll_deg",
        "new_max_roll_deg",
        "origin_error_m",
        "palm_matrix_error",
        "new_max_bend_offset_deg",
        "new_max_step_deg",
    ):
        print(key, min(r[key] for r in active), max(r[key] for r in active))
    print("others", min(r["new_min_spread"] for r in rows if not r["recalibrated"]))


if __name__ == "__main__":
    audit()
