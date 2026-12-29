"""Reconstruct skin from saved 479 channels and audit both grips and vessel clearance."""

import json
import hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as R, Slerp
import motion430_skin as sk
import motion430_fist as hand
from motion430_axe import tool_hits
from motion433_check import surface
from motion449_check import order_all
from motion450_replace import tracks
from motion479_body import h, require, read, SOURCE, OUT, NAME, COUNT
import motion479_prop as prop


def load():
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong model")
    data = dict(np.load(OUT / (NAME + ".npz")))
    p = dict(np.load(OUT / "world.npz"))
    time, hip, q = tracks({NAME: data})[NAME]
    require(
        len(q) == 53 and len(time) == COUNT and np.allclose(hip, p["Hips"]), "Channels"
    )
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    times = np.arange((COUNT - 1) * 2 + 1) * 0.5

    def sample(v):
        return Slerp(np.arange(COUNT), R.from_quat(v))(times).as_quat()

    params = {(k, "rotation"): sample(v) for k, v in q.items()}
    params["Hips", "translation"] = np.stack(
        [np.interp(times, np.arange(COUNT), x) for x in hip.T], axis=1
    )
    w = h.pose(doc["nodes"], order, params, len(times))
    require(
        max(np.max(np.abs(w[k][::2, :3, 3] - v)) for k, v in p.items()) < 1e-5,
        "FK mismatch",
    )
    g, n, f, labels = surface(doc, arr)

    def skin_at(i):
        return hand.deform(g, {k: w[k][i] @ inv[k] for k in g}, n) / 1000

    return data, w, skin_at, f, labels, q


def fingers(data, w, v, f, labels):
    mesh = prop.geometry()["paddle"]
    pts, c, idx = mesh
    report = {}
    for side, y in [("Right", prop.UPPER), ("Left", 0)]:
        m = np.linalg.inv(
            w[side + "Hand"][0]
            @ (data["mount"] if side == "Right" else data["left_mount"])
        )
        x = (v @ m[:3, :3].T + m[:3, 3]) * 1000
        accepted = np.isin(
            labels, [side + "Hand"] + [side + d + t for d in h.DIGITS for t in h.LINKS]
        )
        hf = f[accepted]
        hl = labels[accepted]
        hits = tool_hits(x, hf, hl, pts, idx)
        crossed = hand.intersections(x, hf, hl, hand.candidates(x, hf))
        grip = pts[
            (np.abs(pts[:, 1] - y) < (0.056 if y else 0.077))
            & (pts[:, 1] <= y + 0.055001)
        ]
        if y == 0:
            grip = pts[(np.isclose(pts[:, 1], -0.076) | np.isclose(pts[:, 1], 0.055))]
        planes = ConvexHull(grip * 1000).equations
        tri = x[hf]
        samples = np.stack(
            [
                *tri.transpose(1, 0, 2),
                tri.mean(1),
                *((tri + np.roll(tri, 1, 1)) * 0.5).transpose(1, 0, 2),
            ]
        )
        gap = (samples @ planes[:, :3].T + planes[:, 3]).max(2).min(0)
        offsets = {d: float(gap[hl == side + d + "Distal"].min()) for d in h.DIGITS}
        report[side] = dict(
            crossings=dict(hits), self_crossings=dict(crossed), support_mm=offsets
        )
    return report


def views(sheet, draw, col, i, v, faces, w, data, meshes):
    groups = [(v, np.tile([0.76, 0.82, 0.88], (len(v), 1)), faces)]
    for k, (pts, c, f) in meshes.items():
        if k == "paddle":
            pts = pts @ data["rotation"][i].T + data["origin"][i]
        elif k == "cauldron":
            pts = pts + data["cauldron_origin"]
        else:
            pts = pts @ data["liquid_rotation"][i].T + data["liquid_origin"]
        groups.append((pts, c, f))
    groups.append(
        (
            np.array([[-2, 0, -2], [2, 0, -2], [-2, 0, 2], [2, 0, 2]]),
            np.tile([0.19, 0.26, 0.30], (4, 1)),
            np.array([[0, 2, 1], [2, 3, 1]]),
        )
    )
    x = np.vstack([g[0] for g in groups])
    c = np.vstack([g[1] for g in groups])
    ix = np.ascontiguousarray(
        np.vstack(
            [g[2] + sum(len(k[0]) for k in groups[:j]) for j, g in enumerate(groups)]
        ),
        dtype=np.int32,
    )
    a, b, d = x[ix].transpose(1, 0, 2)
    normals = sk.unit(
        np.column_stack(
            [
                np.bincount(ix.ravel(), weights=np.repeat(y, 3), minlength=len(x))
                for y in np.cross(b - a, d - a).T
            ]
        )
    )
    target = [0, 0.80, 0.17]
    center = data["origin"][i] + data["rotation"][i, :, 1] * 0.060
    vessel = data["liquid_origin"]
    shots = [
        ([1, 0, 0], [0, 0.17, 1], target, 1.78),
        ([0, 0, 1], [-1, 0.07, 0.05], target, 1.78),
        ([0, 0, -1], [1, 0.04, 0.15], target, 1.78),
        ([1, 0, 0], [0.65, 0.18, 1], center, 0.378),
        ([1, 0, 0], [-0.65, 0.18, 1], center, 0.378),
        ([1, 0, 0], [0, 1, 0.51], vessel + [0, 0.03, 0], 0.62),
        ([1, 0, 0], [0, 0.04, 1], vessel + [0, 0.065, 0], 0.59),
        ([-1, 0, 0], [0, 0.22, -1.0], center, 0.345),
    ]
    for row, (right, z, p, width) in enumerate(shots):
        faces_view = ix
        if row == 6:
            start = len(faces) + len(groups[1][2])
            stop = start + len(groups[2][2]) + len(groups[3][2])
            section = ix[start:stop]
            keep = section[x[section, 2].mean(1) < vessel[2]]
            faces_view = np.ascontiguousarray(np.vstack([ix[:start], keep]))
        if row == 7:
            near = ix[: len(faces)]
            keep = near[x[near, 2].mean(1) > center[2] - 0.111]
            faces_view = np.ascontiguousarray(np.vstack([keep, ix[len(faces) :]]))
        tile = sk.tile(
            draw, x, normals, (None, faces_view, c * 255), right, z, p, width
        )
        ImageDraw.Draw(tile).text((6, 5), f"f{i}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


SAMPLES = [0, 6, 13, 20, 28, 35, 42, 49, 55, 166]


def preview(data, w, skin_at, f):
    draw = sk.renderer()
    sk.W = sk.H = 228
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 8 * sk.H))
    meshes = prop.geometry()
    for j, i in enumerate(SAMPLES):
        views(sheet, draw, j, i, skin_at(2 * i), f, w, data, meshes)
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)


def verify(data, w, skin_at, f, labels, q):
    from motion472_check import nearest

    right = w["RightHand"] @ data["mount"]
    left = w["LeftHand"] @ data["left_mount"]
    require(
        np.max(abs(right[::2, :3, :3] - data["rotation"])) < 1e-5
        and np.max(abs(right[::2, :3, 3] - data["origin"])) < 1e-5,
        "Right mount",
    )
    require(
        all(
            np.allclose(v[0], v[-1], atol=1e-6)
            for v in list(q.values())
            + [data["origin"], data["hip"], data["rotation"], data["liquid_rotation"]]
        ),
        "Loop discontinuity",
    )
    rel = np.linalg.inv(right) @ left
    report = dict(
        frames=SAMPLES,
        samples=len(right),
        source=h.MODEL,
        mount_mm=float(np.linalg.norm(rel[:, :3, 3], axis=1).max() * 1000),
        mount_deg=float(np.degrees(R.from_matrix(rel[:, :3, :3]).magnitude()).max()),
        foot_drift_mm=max(
            float(
                np.linalg.norm(
                    w[s + "Foot"][:, :3, 3] - w[s + "Foot"][0, :3, 3], axis=1
                ).max()
                * 1000
            )
            for s in h.SIDES
        ),
        max_step_deg=max(
            float(
                np.degrees(
                    (R.from_quat(a[1:]) * R.from_quat(a[:-1]).inv()).magnitude()
                ).max()
            )
            for a in q.values()
        ),
        grip=fingers(data, w, skin_at(0), f, labels),
    )
    meshes = prop.geometry()
    stick, _, ix = meshes["paddle"]
    # Include linear playback of the paddle center and spherical orientation interpolation.
    path = right.copy()
    path[1::2, :3, 3] = (data["origin"][1:] + data["origin"][:-1]) / 2
    path[1::2, :3, :3] = Slerp(np.arange(COUNT), R.from_matrix(data["rotation"]))(
        np.arange(COUNT - 1) + 0.5
    ).as_matrix()
    dev = []
    for hand_pose in (right, left):
        diff = np.linalg.inv(path) @ hand_pose
        dev.append(
            np.linalg.norm(diff[:, :3, 3], axis=1)
            + 0.20 * R.from_matrix(diff[:, :3, :3]).magnitude()
        )
    report["max_grip_offset_bound_mm_for_linear_playback"] = float(1000 * np.max(dev))
    # A circular cylinder inscribed in the 64-sided walls gives a conservative bound.
    points = stick @ path[:, :3, :3].transpose(0, 2, 1) + path[:, None, :3, 3]
    y = points[:, :, 1]
    radial = np.linalg.norm((points - prop.CAULDRON)[:, :, [0, 2]], axis=2)
    tip = path[:, :3, 3] + path[:, :3, 1] * prop.LOW
    bottom = np.min(y, axis=1) - prop.FLOOR
    immersed = prop.LEVEL - tip[:, 1]
    in_pot = stick[ix, 1].min(1) < -0.15
    inside = np.unique(ix[in_pot])
    require(
        y[:, np.setdiff1d(np.arange(len(stick)), inside)].min() > prop.RIM,
        "Upper shaft below rim",
    )
    wall = prop.INSIDE * np.cos(np.pi / 64) - radial[:, inside].max(1)
    orbital = tip[:, [0, 2]] - prop.CAULDRON[[0, 2]]
    angle = np.unwrap(np.arctan2(orbital[:, 1], -orbital[:, 0]))
    report["turns"] = float((angle[-1] - angle[0]) / (2 * np.pi))
    report["pitch_deg_max"] = float(np.degrees(np.arccos(path[:, 1, 1])).max())
    for key, a in [
        ("floor_gap_mm", bottom),
        ("wall_gap_mm", wall),
        ("immersion_mm", immersed),
        ("tip_radius_mm", np.linalg.norm(orbital, axis=1)),
    ]:
        report[key] = [float(a.min() * 1000), float(a.max() * 1000)]
    require(
        min(bottom.min(), wall.min(), immersed.min()) > 0
        and np.all(np.diff(angle) > 0),
        "Blade path",
    )
    names = ["LowerArm", "Hand"] + [d + t for d in h.DIGITS for t in h.LINKS]
    arms = {s: np.unique(f[np.isin(labels, [s + k for k in names])]) for s in h.SIDES}
    trunk = np.unique(
        f[np.isin(labels, ["Spine", "Chest", "UpperChest", "Neck", "Head"])]
    )
    vessel, _, vf = meshes["cauldron"]
    vessel += prop.CAULDRON
    # Test the exposed paddle against every body group outside its controlled wrist patches.
    keep = ~np.isin(labels, [s + k for s in h.SIDES for k in names if k != "LowerArm"])
    distal = f[keep]
    dlabels = labels[keep]
    hits = {}
    rows = []
    for i in range(len(right)):
        v = skin_at(i)
        core = v[v[:, 1] <= prop.RIM + 0.012]
        distance = np.linalg.norm((core - prop.CAULDRON)[:, [0, 2]], axis=1)
        # Slab envelopes of the cauldron and pedestal. Extra margin at every transition.
        envelope = np.select(
            [core[:, 1] <= 0.091, core[:, 1] < 0.45, core[:, 1] < 0.55],
            [0.159, 0.106, 0.14],
            default=0.210,
        )
        gap = float((distance - envelope).min() * 1000)
        if gap < 0:
            near = np.flatnonzero(
                (v[:, 1] < 0.91)
                & (np.linalg.norm((v - prop.CAULDRON)[:, [0, 2]], axis=1) < 0.224)
            )
            mask = np.isin(f, near).any(1)
            cross = tool_hits(v * 1000, f[mask], labels[mask], vessel, vf)
            if cross:
                hits[f"vessel_{i}"] = dict(cross)
        local = (v - path[i, :3, 3]) @ path[i, :3, :3]
        near = np.where(
            (local[:, 1] > -0.44)
            & (local[:, 1] < 0.28)
            & (np.linalg.norm(local[:, [0, 2]], axis=1) < 0.055)
        )[0]
        mask = np.isin(distal, near).any(1)
        if mask.any():
            cross = tool_hits(local * 1000, distal[mask], dlabels[mask], stick, ix)
            if cross:
                hits[f"paddle_{i}"] = dict(cross)
        row = dict(
            key=i * 0.5,
            pedestal_mm=gap,
            hand_pair_mm=nearest(v, arms["Right"], arms["Left"]),
        )
        for s in h.SIDES:
            row[s + "_to_trunk_mm"] = nearest(v, arms[s], trunk)
        rows.append(row)
        if i % 60 == 0:
            print("sample", i, flush=True)
    report["minima"] = {k: min(row[k] for row in rows) for k in rows[0] if k != "key"}
    report["crossings"] = hits
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )
    (OUT.parent / "samples.json").write_text(
        json.dumps(rows, indent=2, allow_nan=False), encoding="utf8"
    )
    print(report)
    require(
        not hits
        and all(
            not g["crossings"] and not g["self_crossings"]
            for g in report["grip"].values()
        ),
        "Crossings",
    )
    require(
        report["max_grip_offset_bound_mm_for_linear_playback"]
        < min(min(g["support_mm"].values()) for g in report["grip"].values()),
        "Subframe slip",
    )


if __name__ == "__main__":
    data, w, skin_at, f, labels, q = load()
    preview(data, w, skin_at, f)
    verify(data, w, skin_at, f, labels, q)
