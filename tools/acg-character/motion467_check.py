"""Check paired reach, shared prop, contact, and visible placement."""

import json
import sys
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
from motion467_body import OUT, CLIPS, F, TURN, T, rot, check, read, SRC, unit
from motion462_verify import pose, overlap, skin_mesh, fk
from motion432_fist import tile_view
from motion462_prop import geometry

CUP = geometry()["cup"]


def pack():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    data = skin_mesh(doc, arr)
    names, x, n, c, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    actors = []
    stats = {}
    for role, name in enumerate(CLIPS):
        q = dict(np.load(OUT / (name + ".npz")))
        m, delta = fk(doc, arr, q)
        world = dict(np.load(OUT / ("world_" + name[-1] + ".npz")))
        err = max(
            np.linalg.norm(m[k][:, :3, 3] - p, axis=1).max() for k, p in world.items()
        )
        check(err < 0.000001, "Exported FK differs from analytic targets")
        check(
            all(
                np.max(abs(np.linalg.norm(q[k], axis=1) - 1)) < 2e-6
                for k in m
                if k in q
            ),
            "Quaternion drift",
        )
        step = {
            k: float(
                np.rad2deg(
                    (R.from_quat(q[k][1:]) * R.from_quat(q[k][:-1]).inv()).magnitude()
                ).max()
            )
            for k in m
            if k in q
        }
        stats[name] = {"fk_error_mm": float(err * 1000), "max_step_degrees": step}
        for side, sgn in [("Right", -1), ("Left", 1)]:
            A, E, W = [m[side + k][:, :3, 3] for k in ("UpperArm", "LowerArm", "Hand")]
            axis = unit(W - E)
            bend = np.rad2deg(
                np.arccos(
                    (axis * delta[side + "Hand"][:, :3, 0] * sgn).sum(1).clip(-1, 1)
                )
            )
            elbow = np.rad2deg(np.arccos((unit(E - A) * axis).sum(1).clip(-1, 1)))
            lat = np.rad2deg(
                np.arcsin((axis * delta[side + "Hand"][:, :3, 2]).sum(1).clip(-1, 1))
            )
            foot = m[side + "Foot"][:, :3, 3]
            stats[name][side] = dict(
                max_wrist_bend_deg=float(bend.max()),
                max_radial_deg=float(abs(lat).max()),
                elbow_flexion_range_deg=[float(elbow.min()), float(elbow.max())],
                foot_drift_mm=float(
                    1000 * np.linalg.norm(foot - foot[0], axis=1).max()
                ),
            )
        actors.append((q, delta))
        print(
            name,
            sorted(step.items(), key=lambda p: -p[1])[:4],
            stats[name]["Right"],
            flush=True,
        )
    qa, qb = [a[0] for a in actors]
    check(np.allclose(qa["origin"], qb["origin"] @ TURN + T, atol=1e-8), "Shared point")
    check(
        np.allclose(qa["rotation"], TURN @ qb["rotation"], atol=1e-8),
        "Shared orientation",
    )
    check(np.array_equal(qa["time"], qb["time"]), "Clock skew")
    (OUT / "kinematics.json").write_text(json.dumps(stats, indent=1), encoding="utf8")
    return actors, data, labels


def views(actors, data, labels, frames):
    sheet = Image.new("RGB", (336 * 4, 196 * len(frames)), (14, 19, 22))
    draw = ImageDraw.Draw(sheet)
    for row, i in enumerate(frames):
        verts = []
        normals = []
        colors = []
        indices = []
        for a, (q, delta) in enumerate(actors):
            v, n, c, idx = pose(q, delta, data, i)
            if a:
                v = v @ TURN + T
                n = n @ TURN
            indices.append(idx + sum(map(len, verts)))
            verts.append(v)
            normals.append(n)
            colors.append(c)
        q = actors[0][0]
        p, c, idx = CUP
        p = p @ q["rotation"][i].T + q["origin"][i]
        pts = p[idx]
        n = unit(np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0]))
        indices.append(sum(map(len, verts)) + np.arange(3 * len(idx)).reshape(-1, 3))
        verts.append(pts.reshape(-1, 3))
        normals.append(np.repeat(n, 3, axis=0))
        colors.append((c[idx].reshape(-1, 3).clip(0, 1) ** 0.4545) * 255)
        v, n, c, idx = map(np.concatenate, [verts, normals, colors, indices])
        center = q["origin"][i] + np.array([0.025, 0.041, 0])
        for col, (yaw, anchor, span) in enumerate(
            [
                (90, [0, 0.85, 0.39], 3.18),
                (-110, [0, 1.105, 0.39], 1.29),
                (63, center, 0.41),
                (-122, center, 0.39),
            ]
        ):
            axis = rot("y", yaw)
            sel = (
                idx if col < 2 else idx[(np.abs(v - anchor).max(1) < 0.43)[idx].any(1)]
            )
            tile = tile_view(
                (v - anchor) * (0.185 / span),
                n,
                (None, sel, c),
                axis[:, 0],
                axis[:, 2],
                np.zeros(3),
            )
            sheet.paste(tile, (col * 336, row * 196))
            draw.text(
                (col * 336 + 5, row * 196 + 5),
                f"{i:03d}  "
                + (
                    "B + A"
                    if col == 0
                    else "A + B"
                    if col == 1
                    else "GRIP"
                    if col == 2
                    else "BASE"
                ),
                fill="white",
            )
        sheet.crop((0, 0, sheet.width, 196 * (row + 1))).save(OUT / "views.png")


def audit(actors, data, labels, frames):
    result = {}
    faces = data[4]
    hand = np.char.startswith(labels, "Right") & ~np.char.startswith(
        labels, "RightUpperLeg"
    )
    for i in frames:
        parts = []
        row = {}
        for a, (q, delta) in enumerate(actors):
            v = pose(q, delta, data, i)[0]
            local = (v - q["origin"][i]) @ q["rotation"][i]
            hits = overlap(local, faces, labels, CUP)
            if a:
                zone = hand & (local[:, 1] > 0.012) & (local[:, 1] < 0.141)
                g = np.hypot(local[:, 0] + 0.101, local[:, 2]) - 0.0156
            else:
                r = np.hypot(local[:, 0], local[:, 2])
                zone = hand & (r < 0.034)
                g = -local[:, 1]
            row[CLIPS[a]] = dict(
                triangle_crossings=hits,
                grip_gap_mm=float(g[zone].min() * 1000) if zone.any() else None,
            )
            parts.append(v if not a else v @ TURN + T)
        row["nearest_actor_vertices_mm"] = float(
            cKDTree(parts[0][hand]).query(parts[1][hand])[0].min() * 1000
        )
        result[int(i)] = row
        if i % 40 == 0:
            print("contact", i, row, flush=True)
    (OUT / "contact.json").write_text(json.dumps(result, indent=1), encoding="utf8")
    print(
        "crossings",
        [
            (k, i, res[k]["triangle_crossings"])
            for i, res in result.items()
            for k in CLIPS
            if res[k]["triangle_crossings"]
        ][:8],
        flush=True,
    )


if __name__ == "__main__":
    d = pack()
    if "views" in sys.argv:
        views(*d, [0, 63, 96, 117, 132, 154, 213])
    else:
        audit(
            *d,
            F
            if "all" in sys.argv
            else [
                0,
                70,
                82,
                91,
                97,
                106,
                111,
                114,
                122,
                124,
                126,
                130,
                137,
                155,
                188,
                229,
            ],
        )
