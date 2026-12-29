"""Reconstruct skin from saved 487 channels, check ore impact and both grip transforms."""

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

from motion487_body import h, require, read, SOURCE, OUT, NAME
import motion487_prop as prop


def load(count):
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong model")
    data = dict(np.load(OUT / (NAME + f"_{count}.npz")))
    p = dict(np.load(OUT / "world.npz"))
    time, hip, q = (
        data["time"],
        data["hip"],
        {
            k: data[k]
            for k in json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
        },
    )
    require(
        len(q) == 53
        and len(time) == count
        and np.allclose(hip, p["Hips"][:: 140 // (count - 1)]),
        "Channels",
    )
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    times = np.arange(561) * ((count - 1) / 560)

    def sample(v):
        return Slerp(np.arange(count), R.from_quat(v))(times).as_quat()

    params = {(k, "rotation"): sample(v) for k, v in q.items()}
    params["Hips", "translation"] = np.stack(
        [np.interp(times, np.arange(count), x) for x in hip.T], axis=1
    )
    w = h.pose(doc["nodes"], order, params, len(times))
    require(
        max(
            np.max(
                np.abs(w[k][:: 560 // (count - 1), :3, 3] - v[:: 140 // (count - 1)])
            )
            for k, v in p.items()
        )
        < 1e-5,
        "FK mismatch",
    )
    g, n, f, labels = surface(doc, arr)

    def skin_at(i):
        return hand.deform(g, {k: w[k][i] @ inv[k] for k in g}, n) / 1000

    return data, w, skin_at, f, labels, q


def fingers(data, w, v, f, labels):
    mesh = prop.geometry()["pickaxe"]
    pts, c, idx = mesh
    report = {}
    for side in h.SIDES:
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
        grip = pts[:60]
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


def offsets(data, w):
    r = w["RightHand"] @ data["mount"]
    left = w["LeftHand"] @ data["left_mount"]
    m = np.linalg.inv(r) @ left
    mm = np.linalg.norm(m[:, :3, 3], axis=1) * 1000
    angle = np.degrees(R.from_matrix(m[:, :3, :3]).magnitude())
    x = prop.geometry()["pickaxe"][0]
    y = (x @ r[:, :3, :3].transpose(0, 2, 1) + r[:, None, :3, 3])[:, :, 1].min(1)
    return dict(
        max_slip_mm=float(mm.max()),
        max_angle_deg=float(angle.max()),
        worst_key=mm.argmax() / 16,
        impact_key=y.argmin() / 16,
        low_gap_mm=float((y.min() - data["ore_origin"][1]) * 1000),
    )


def views(sheet, draw, col, i, v, faces, w, data, meshes):
    groups = [(v, np.tile([0.76, 0.82, 0.88], (len(v), 1)), faces)]
    for k, (pts, c, f) in meshes.items():
        if k == "pickaxe":
            pts = pts @ data["rotation"][i].T + data["origin"][i]
        elif k == "ore":
            pts = pts + data["ore_origin"]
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
    target = [0, 0.952, 0.36]
    r = data["rotation"][i]
    center = data["origin"][i] - 0.095 * r[:, 1]
    head = w["Head"][4 * i, :3, 3]
    tip = data["ore_origin"]
    shots = [
        ([1, 0, 0], [0, 0.14, 1], target, 2.18),
        ([0, 0, 1], [-1, 0.07, 0.05], target, 2.18),
        ([0, 0, -1], [1, 0.04, 0.15], target, 2.18),
        (np.cross(r[:, 1], r @ [1, 0.14, 1]), r @ [1, 0.14, 1], center, 0.390),
        (np.cross(r[:, 1], r @ [-1, 0.11, 1]), r @ [-1, 0.11, 1], center, 0.390),
        ([0, 0, 1], [-1, 0.02, 0.09], head + [0, 0.06, 0.09], 0.83),
        ([0, 0, 1], [-1, 0.11, 0.0], tip + [0, 0.134, 0], 0.65),
    ]
    for row, (right, z, p, width) in enumerate(shots):
        fi = ix
        if row in [3, 4]:
            subset = ix[: len(faces)]
            fi = np.ascontiguousarray(
                np.vstack(
                    [
                        subset[
                            np.linalg.norm(x[subset].mean(1) - center, axis=1) < 0.178
                        ],
                        ix[len(faces) : len(faces) + len(groups[1][2])],
                    ]
                )
            )
        tile = sk.tile(draw, x, normals, (None, fi, c * 255), right, z, p, width)
        ImageDraw.Draw(tile).text((6, 5), f"f{i / 4:g}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


SAMPLES = [0, 24, 36, 44, 48, 52, 56, 60, 64, 68, 88, 120, 140]


def preview(data, w, skin_at, f):
    draw = sk.renderer()
    sk.W = sk.H = 210
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 7 * sk.H))
    meshes = prop.geometry()
    for j, i in enumerate(SAMPLES):
        views(sheet, draw, j, i, skin_at(4 * i), f, w, data, meshes)
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)


def verify():
    from motion472_check import nearest

    runs = {}
    raw = {}
    for n in [36, 141]:
        d, w, s, f, labels, q = load(n)
        runs[n] = offsets(d, w)
        raw[n] = d
        runs[n]["max_joint_step_deg"] = float(
            max(
                np.degrees(
                    (R.from_quat(v[1:]) * R.from_quat(v[:-1]).inv()).magnitude().max()
                )
                for v in q.values()
            )
        )
    for k in raw[36]:
        x, y = raw[36][k], raw[141][k]
        require(np.array_equal(x, y[::4] if len(y) == 141 else y), "Mismatch " + k)
    preview(d, w, s, f)
    r = w["RightHand"] @ d["mount"]
    report = dict(
        comparison=runs,
        frames=[j / 4 for j in SAMPLES],
        fingers=fingers(d, w, s(0), f, labels),
    )
    pick, _, indices = prop.geometry()["pickaxe"]
    planes = ConvexHull(pick[:60]).equations
    head_ids = np.unique(f[labels == "Head"])
    digits = [d + t for d in h.DIGITS for t in h.LINKS]
    ids = {
        side: np.unique(f[np.isin(labels, [side + x for x in ["Hand"] + digits])])
        for side in h.SIDES
    }
    others = ~np.isin(labels, [s + k for s in h.SIDES for k in ["Hand"] + digits])
    remaining = f[others]
    torso = np.unique(
        f[np.isin(labels, ["Spine", "UpperChest", "Chest", "Head", "Neck"])]
    )
    arms = {
        s: np.unique(f[np.isin(labels, [s + k for k in ["LowerArm", "Hand"] + digits])])
        for s in h.SIDES
    }
    contacts = {}
    readings = []
    for i in sorted(set(range(0, 561, 4)) | set(range(176, 277))):
        v = s(i)
        local = (v - r[i, :3, 3]) @ r[i, :3, :3]
        shaft = np.linalg.norm(local[:, [0, 2]], axis=1)
        near = (
            (local[:, 1] > -0.291)
            & (local[:, 1] < 0.615)
            & (
                (shaft < 0.04)
                | (
                    (abs(local[:, 0]) < 0.06)
                    & (local[:, 1] > 0.43)
                    & (abs(local[:, 2]) < 0.30)
                )
            )
        )
        overlap = near[remaining].any(1)
        if overlap.any():
            hits = tool_hits(
                local * 1000, remaining[overlap], labels[others][overlap], pick, indices
            )
            if hits:
                contacts[i] = dict(hits)
        row = dict(
            base_key=i / 16,
            head_axis_mm=float(1000 * shaft[head_ids].min()),
            left_offset_mm=float(
                1000
                * (local[ids["Left"]] @ planes[:, :3].T + planes[:, 3]).max(1).min()
            ),
            right_offset_mm=float(
                1000
                * (local[ids["Right"]] @ planes[:, :3].T + planes[:, 3]).max(1).min()
            ),
            ore_separation_z_mm=float(
                1000 * (d["ore_origin"][2] - 0.27 - v[:, 2].max())
            ),
        )
        if i % 4 == 0:
            for side in h.SIDES:
                row[side + "_trunk_mm"] = nearest(v, arms[side], torso)
            row["arms_mm"] = nearest(v, arms["Left"], arms["Right"])
        readings.append(row)
        if i % 100 == 0:
            print("sample", i, flush=True)
    report["sampling"] = len(readings)
    report["minimum"] = {
        k: min(r[k] for r in readings if k in r) for k in readings[0] if k != "base_key"
    }
    report["contacts"] = contacts
    report["tip"] = d["ore_origin"].tolist()
    report["ground_drift_mm"] = max(
        float(
            np.linalg.norm(
                w[s + "Foot"][:, :3, 3] - w[s + "Foot"][0, :3, 3], axis=1
            ).max()
            * 1000
        )
        for s in h.SIDES
    )
    (OUT.parent / "samples.json").write_text(
        json.dumps(readings, indent=2), encoding="utf8"
    )
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    print(report)
    require(not contacts and min(report["minimum"].values()) > 0, "Potential contact")
    require(
        runs[141]["impact_key"] == 16 and runs[141]["max_slip_mm"] < 0.5, "Impact drift"
    )


if __name__ == "__main__":
    verify()
