"""Reconstruct skin from saved 589 channels and audit standard clearance."""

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

from motion589_body import h, require, read, SOURCE, OUT, NAME, plan
import motion589_prop as prop


def load(count=141):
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
    times = np.arange(561) * (count - 1) / 560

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


def views(sheet, draw, col, i, v, faces, w, data, meshes, pack, labels):
    colors = np.tile([0.82, 0.87, 0.92], (len(v), 1))
    for s, hue in zip(h.SIDES, [[0.36, 0.81, 0.95], [1, 0.62, 0.41]]):
        colors[
            np.unique(
                faces[
                    np.isin(
                        labels,
                        [s + "Hand"] + [s + d + k for d in h.DIGITS for k in h.LINKS],
                    )
                ]
            )
        ] = hue
    pts, c, tri = meshes["banner"]
    body = [(v, colors, faces), pack]
    groups = body + [
        (
            data["banner_position"][i] @ data["rotation"][i].T + data["origin"][i],
            np.sqrt(c),
            tri,
        )
    ]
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
    target = [0, 1.23, 0.14]
    focus = data["origin"][i] + 0.17 * data["rotation"][i, :, 1]
    center = w["RightHand"][i * 4, :3, 3]
    shots = [
        ([1, 0, 0], [0, 0, 1], target, 2.69),
        ([0, 0, 1], [-1, 0.13, 0.02], target, 2.69),
        ([-1, 0, 0], [0.1, 0.08, -1], target, 2.69),
        ([0, 0, -1], [1, 0.13, -0.03], [0, 1.36, 0.12], 1.39),
        ([1, 0, 0], [0.21, 0.16, 1], focus, 0.674),
        ([0, 0, 1], [-1, 0.03, 0.05], center, 0.35),
        ([0, 0, -1], [1, 0.08, 0.05], w["LeftHand"][i * 4, :3, 3], 0.35),
        ([1, 0, 0], [0.0, 0.9, 0.38], [0, 0.32, 0.27], 1.31),
    ]
    for row, (right, z, p, width) in enumerate(shots):
        tile = sk.tile(draw, x, normals, (None, ix, c * 255), right, z, p, width)
        ImageDraw.Draw(tile).text((6, 5), f"f{i / 4:g}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


SAMPLES = [0, 16, 24, 32, 44, 56, 64, 72, 76, 80, 82, 88, 96, 112, 140]


def envelope(points, tool):
    # One cylinder and two tighter boxes enclose shaft, rigid assembly and pleated sheet.
    lx = np.maximum(np.maximum(-0.88 - points[:, 1], points[:, 1] - 0.99), 0)
    radial = np.maximum(0, np.linalg.norm(points[:, ::2], axis=1) - 0.017)

    def gap(q):
        inside = np.maximum(np.maximum(q.min(0) - points, points - q.max(0)), 0)
        return np.sum(inside * inside, axis=1).min()

    return float(
        min(
            np.hypot(radial, lx).min(),
            np.sqrt(gap(tool[96:456])),
            np.sqrt(gap(tool[456:])),
        )
        * 1000
    )


def verify():
    from motion527_check import assemble
    from motion558_pack import capture, joined, posed
    from scipy.spatial import cKDTree

    report = {}
    meshes = prop.geometry()
    base, colors, bf = meshes["banner"]
    for count in (36, 141):
        data, w, skin_at, f, labels, q = load(count)
        mesh = data["banner_position"]
        require(
            np.allclose(mesh[0], base) and np.allclose(mesh[:, :456], base[:456]),
            "Unexpected hardware movement",
        )
        require(np.allclose(mesh[-1], prop.posed(1)), "Banner did not unfold")
        require(
            np.allclose(
                mesh,
                np.asarray(
                    [
                        prop.posed(progress)
                        for progress in plan(np.linspace(0, 35, count))[:, 12]
                    ]
                ),
            ),
            "Vertex order",
        )
        times = np.arange(561) / 16
        orig = np.stack(
            [np.interp(times, np.linspace(0, 35, count), v) for v in data["origin"].T],
            axis=1,
        )
        rot = Slerp(np.linspace(0, 35, count), R.from_matrix(data["rotation"]))(
            times
        ).as_matrix()
        report[str(count)] = {}
        for side in h.SIDES:
            hand_world = w[side + "Hand"]
            desired = orig + rot[:, :, 1] * prop.GRIP[side]
            local = np.linalg.inv(hand_world[0]) @ np.r_[desired[0], 1]
            dist = np.linalg.norm((hand_world @ local)[:, :3] - desired, axis=1)
            report[str(count)][side] = float(dist.max() * 1000)
        report[str(count)]["joint_step_deg"] = float(
            max(
                np.rad2deg(
                    (R.from_quat(u[:-1]).inv() * R.from_quat(u[1:])).magnitude()
                ).max()
                for u in q.values()
            )
        )
        report[str(count)]["min_ground_y"] = float(
            np.min(
                orig[:, 1]
                - 0.88 * rot[:, 1, 1]
                - 0.017 * np.sqrt(np.maximum(0, 1 - rot[:, 1, 1] ** 2))
            )
        )
        print(count, report[str(count)], flush=True)
    raw, doc, arr = read(SOURCE)
    order, inv, _ = h.rig(doc, arr)
    pack = joined(capture(doc, arr))
    draw = sk.renderer()
    sk.W = sk.H = 219
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 8 * sk.H))
    for j, i in enumerate(SAMPLES):
        views(
            sheet,
            draw,
            j,
            i,
            skin_at(i * 4),
            f,
            w,
            data,
            meshes,
            (posed(pack, w, inv, i * 4), np.sqrt(pack[1]), pack[2]),
            labels,
        )
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)
    at, af, ag, _ = assemble()
    hair = np.unique(af[np.isin(ag, [8, 9])])
    head = np.unique(f[np.isin(labels, ["Head", "Neck"])])
    legs = np.unique(
        f[
            np.isin(
                labels,
                [
                    s + k
                    for s in h.SIDES
                    for k in ["Foot", "Toes", "LowerLeg", "UpperLeg"]
                ],
            )
        ]
    )
    arms = {
        s: np.unique(
            f[
                np.isin(
                    labels,
                    [s + "Hand"] + [s + d + k for d in h.DIGITS for k in h.LINKS],
                )
            ]
        )
        for s in h.SIDES
    }
    rows = []
    hits = {}
    for i in range(141):
        j = i * 4
        transform = data["rotation"][i]
        origin = data["origin"][i]

        def local(v):
            return (v - origin) @ transform

        v = local(skin_at(j))
        tool = data["banner_position"][i]
        pts = posed(pack, w, inv, j)
        row = dict(
            key=i / 4,
            head=envelope(v[head], tool),
            legs=envelope(v[legs], tool),
            pack=envelope(local(pts), tool),
            hands=float(
                cKDTree(v[arms["Left"]]).query(v[arms["Right"]])[0].min() * 1000
            ),
        )
        hair_local = local(at(w, j)[hair])
        row["hair"] = envelope(hair_local, tool)
        # Test every hair or ornament triangle in a box crossing the pole plane.
        if row["hair"] < 40:
            aface = np.searchsorted(hair, af[np.isin(ag, [8, 9])])
            near = ((np.abs(hair_local[:, 2]) < 0.15) & (hair_local[:, 1] > 0.25)) | (
                np.linalg.norm(hair_local[:, ::2], axis=1) < 0.09
            )
            trimmed = aface[near[aface].any(1)]
            hc = tool_hits(
                hair_local * 1000, trimmed, np.full(len(trimmed), "hair"), tool, bf
            )
            if hc:
                hits["hair_" + str(i / 4)] = dict(hc)
        # Include every dense key during the entire sweep and deploy.
        near = (np.linalg.norm(v[:, ::2], axis=1) < 0.06) | (
            (v[:, 1] > 0.28) & (v[:, 2] > -0.08)
        )
        test = near[f].any(1)
        cross = tool_hits(v * 1000, f[test], labels[test], tool, bf)
        if cross:
            hits[str(i / 4)] = dict(cross)
        rows.append(row)
        if i % 20 == 0:
            print(i, str(row)[:165], flush=True)
    report.update(
        min_mm={k: min(r[k] for r in rows if k in r) for k in rows[0] if k != "key"},
        skin_hits=hits,
        hair_samples=sum("hair" in r for r in rows),
    )
    (OUT.parent / "samples.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    print(str(report)[:620])
    require(not hits and min(report["min_mm"].values()) > 0, "Crossing")


if __name__ == "__main__":
    verify()
