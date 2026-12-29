"""Reconstruct skin from saved 511 channels and audit pinch and plant."""

import json
import hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R, Slerp
import motion430_skin as sk
import motion430_fist as hand
from motion430_axe import tool_hits
from motion433_check import surface
from motion449_check import order_all

from motion511_body import h, require, read, SOURCE, OUT, NAME
import motion511_prop as prop


def load(count=165):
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
        and np.allclose(hip, p["Hips"][:: 164 // (count - 1)]),
        "Channels",
    )
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    times = np.arange(657) * (count - 1) / 656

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
                np.abs(w[k][:: 656 // (count - 1), :3, 3] - v[:: 164 // (count - 1)])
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


def distance(t, p):
    # Shortest distance between berry center and a skin triangle, including edges.
    def dot(x, y):
        return np.sum(x * y, axis=-1)

    a, b, c = t.transpose(1, 0, 2)
    normal = np.cross(b - a, c - a)
    dst = dot(normal, normal)
    value = dot(p - a, normal) ** 2 / np.maximum(dst, 1.0e-32)
    inside = dst > 1.0e-30
    best = np.full(len(t), np.inf)
    for x, y in [(a, b), (b, c), (c, a)]:
        d = y - x
        inside &= dot(np.cross(d, p - x), normal) >= 0.0
        u = np.clip(dot(p - x, d) / np.maximum(dot(d, d), 1.0e-30), 0.0, 1.0)
        v = p - x - d * u[:, None]
        best = np.minimum(best, dot(v, v))
    return np.sqrt(np.where(inside, value, best))


def views(sheet, draw, col, i, v, faces, w, data, meshes):
    groups = [(v, np.tile([0.76, 0.82, 0.88], (len(v), 1)), faces)]
    for k, (pts, c, f) in meshes.items():
        if k == "berry":
            pts = pts @ data["rotation"][i].T + data["origin"][i]
        else:
            pts = pts + data["plant_origin"]
        groups.append((pts, c, f))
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
    target = [0, 0.76, 0.18]
    focus = w["RightIndexIntermediate"][i * 4, :3, 3]
    passive = w["LeftMiddleProximal"][i * 4, :3, 3]
    shots = [
        ([1, 0, 0], [-0.1, 0.06, 1], target, 1.75),
        ([0, 0, 1], [-1, 0.08, 0.03], target, 1.75),
        ([0, 0, -1], [1, 0.14, 0.07], target, 1.75),
        ([1, 0, 0], [0.1, 0.21, 1], focus, 0.224),
        ([0, 0, -1], [1, -0.18, 0.32], focus, 0.211),
        ([0, 0, 1], [-1, -0.36, 0.2], focus, 0.208),
        ([1, 0, 0], [0.21, 0.6, 1], passive, 0.284),
        ([1, 0, 0], [0.05, 1, 0.13], target, 1.03),
    ]
    for row, (right, z, p, width) in enumerate(shots):
        tile = sk.tile(draw, x, normals, (None, ix, c * 255), right, z, p, width)
        ImageDraw.Draw(tile).text((6, 5), f"f{i / 4:g}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


SAMPLES = [0, 24, 48, 60, 68, 72, 76, 80, 84, 88, 94, 104, 120, 140, 164]


def preview(data, w, skin_at, f):
    draw = sk.renderer()
    sk.W = sk.H = 210
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 8 * sk.H))
    meshes = prop.geometry()
    for j, i in enumerate(SAMPLES):
        views(sheet, draw, j, i, skin_at(i * 4), f, w, data, meshes)
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)


def verify():
    from motion472_check import nearest

    report = {"versions": {}}
    grid = np.arange(657) / 16
    x, c, tri = prop.geometry()["plant"]
    x = x + prop.BASE
    require(abs(x[:, 1].min()) < 0.0001, "Root")
    for n in [42, 165]:
        data, w, skin_at, f, labels, q = load(n)
        origin = np.stack(
            [np.interp(grid, np.linspace(0, 41, n), o) for o in data["origin"].T],
            axis=1,
        )
        require(
            np.allclose(origin[:353], prop.TARGET)
            and np.all(np.linalg.norm(origin[353:] - prop.TARGET, axis=1) > 0),
            "Release time",
        )
        slip = max(
            np.linalg.norm(
                w[s + "Foot"][:, :3, 3] - w[s + "Foot"][0, :3, 3], axis=1
            ).max()
            for s in h.SIDES
        )
        keep = {
            s: np.isin(
                labels,
                [s + "Hand"] + [s + d + link for d in h.DIGITS for link in h.LINKS],
            )
            for s in h.SIDES
        }
        hf = f[keep["Right"]]
        hl = labels[keep["Right"]]
        selected = {d: np.char.startswith(hl, "Right" + d) for d in h.DIGITS}
        hold = []
        for i in range(240, 657):
            v = skin_at(i)
            gap = distance(v[hf], origin[i]) * 1000 - prop.RADIUS * 1000
            hold.append([float(gap[use].min()) for use in selected.values()])
        hold = np.array(hold)
        report["versions"][n] = dict(
            min_hand_gap_mm=float(hold.min()),
            pinch_min_mm=hold[96:, :2].min(0).tolist(),
            pinch_max_mm=hold[96:, :2].max(0).tolist(),
            foot_drift_mm=float(slip * 1000),
            max_step_deg=float(
                np.rad2deg(
                    max(
                        (R.from_quat(a[:-1]).inv() * R.from_quat(a[1:]))
                        .magnitude()
                        .max()
                        for a in q.values()
                    )
                )
            ),
        )
        print(n, report["versions"][n], flush=True)
    preview(data, w, skin_at, f)
    digit_contacts = {}
    hits = {}
    rows = []
    core = np.unique(
        f[
            np.isin(
                labels,
                [
                    "LeftUpperLeg",
                    "RightUpperLeg",
                    "Hips",
                    "Chest",
                    "Spine",
                    "UpperChest",
                    "Head",
                    "Neck",
                    "LeftLowerLeg",
                    "RightLowerLeg",
                ],
            )
        ]
    )
    arms = {s: np.unique(f[keep[s] | (labels == s + "LowerArm")]) for s in h.SIDES}
    for i in range(0, 657, 4):
        v = skin_at(i)
        row = dict(
            key=i / 16,
            berry_stem_mm=float(
                (distance(x[tri], origin[i]).min() - prop.RADIUS) * 1000
            ),
        )
        for s in h.SIDES:
            row[s + "_body_mm"] = nearest(v, arms[s], core)
            if i % 32 == 0 or i in [300, 308, 316, 324, 332, 336, 352, 356, 656]:
                faces = f[keep[s]]
                bad = hand.intersections(
                    v * 1000, faces, labels[keep[s]], hand.candidates(v * 1000, faces)
                )
                if bad:
                    digit_contacts[f"{i}_{s}"] = dict(bad)
        rows.append(row)
        # Skinned triangle candidates near any portion of the stem or foliage.
        close = ((v >= x.min(0) - 0.025) & (v <= x.max(0) + 0.025)).all(1)
        mask = close[f].any(1)
        if mask.any():
            active = f[mask]
            lo = v[active].min((0, 1))
            hi = v[active].max((0, 1))
            relevant = tri[((x[tri].max(1) >= lo) & (x[tri].min(1) <= hi)).all(1)]
            if len(relevant):
                bad = tool_hits(v * 1000, active, labels[mask], x, relevant)
                if bad:
                    hits[str(i)] = dict(bad)
        if i % 160 == 0:
            print(i, flush=True)
    report["skin_min"] = {k: min(r[k] for r in rows) for k in rows[0] if k != "key"}
    report.update(
        hand_hits=digit_contacts,
        plant_hits=hits,
        skin_samples=len(rows),
        detach_mm=rows[88]["berry_stem_mm"],
        after_detach_mm=rows[89]["berry_stem_mm"],
    )
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    (OUT.parent / "samples.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )
    print(str(report)[:1600])
    require(
        not hits
        and not digit_contacts
        and hold.min() > 0
        and hold[96:, :2].max() < 1.3
        and report["after_detach_mm"] > 0,
        "Pinch",
    )
    require(min(report["skin_min"].values()) > -0.005, "Target collision")


if __name__ == "__main__":
    verify()
