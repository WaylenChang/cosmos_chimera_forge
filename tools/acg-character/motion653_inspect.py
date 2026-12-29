"""Separate regression study. The design module does not read previous clips."""

import json
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from PIL import Image, ImageDraw
import motion430_skin as sk
from motion434_screen import fk
import motion517_fit as fit
import motion517_verify as verify
from motion653_body import (
    h,
    read,
    geometry,
    OUT,
    DENSE,
    CLIP,
    TARGET,
    require,
    patch,
    HIT,
    degrees,
)
from motion445_skin import test
from motion430_fist import surface, deform, candidates, intersections

CONTROL = h.BASE / "astraArt18/fitting/motion641"


def control(doc, arr, js):
    (action,) = [x for x in doc["animations"] if x["name"] == CLIP]
    out = {}
    for ch in action["channels"]:
        sampler = action["samplers"][ch["sampler"]]
        name = doc["nodes"][ch["target"]["node"]]["name"]
        path = ch["target"]["path"]
        if name == "Hips" and path == "translation":
            out["hip"] = arr(sampler["output"])
            out["time"] = arr(sampler["input"]).reshape(-1)
        elif path == "rotation":
            out[name] = arr(sampler["output"])
    gear = json.loads(js.split("const kit433=")[1].split(";")[0])
    for side, pre in zip(h.SIDES, ["left_", ""]):
        out[pre + "mount"] = np.array(gear[side]["mount"]).reshape(4, 4).T
    return out


def smooth(doc, arr, js):
    # Use the viewer's actual smoothing and 517 support transfer on the 641 mesh.
    prev = verify.SOURCE.with_name("studio.js").read_text(encoding="utf-8")

    def code(src):
        return src[
            src.index("function softenWeights(geo){") : src.index(
                "// Roll the gluteal fold"
            )
        ]

    require(code(prev) == code(js), "Smoothing changed")
    j, w = verify.playback(doc, arr)
    tree = cKDTree(fit.mesh(doc, arr, fit.SKIN)[0])
    changes = {}
    for key in [fit.SKIN] + fit.parts("Left") + fit.parts("Right"):
        node = next(n for n in doc["nodes"] if n.get("name") == key)
        a = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
        ids = tree.query(arr(a["POSITION"]))[1] if key != fit.SKIN else slice(None)
        changes[a["JOINTS_0"]] = j[ids]
        changes[a["WEIGHTS_0"]] = w[ids]
    return lambda i: changes[i] if i in changes else arr(i)


def tile(draw, blocks, eye, right, center, extent):
    x, n, c = [np.vstack([b[i] for b in blocks]) for i in (0, 1, 2)]
    f = np.ascontiguousarray(
        np.vstack(
            [
                b[3].astype(np.int32) + sum(len(g[0]) for g in blocks[:i])
                for i, b in enumerate(blocks)
            ]
        ),
        np.int32,
    )
    return sk.tile(draw, x, n, (None, f, c), right, eye, center, extent)


def record(doc, arr, q, label, sheet, row, draw):
    m, d = fk(doc, arr, q)
    joints = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    mats = np.stack([d[k] for k in joints], axis=1)
    result = {"samples": len(mats)}
    eye = [fit.mesh(doc, arr, key) for key in ("Iris", "Iris.001")]
    top = []
    sight = []
    focus = []
    iris = [[], []]
    for side, pre in zip(h.SIDES, ["left_", ""]):
        hand = fit.hand_mesh(doc, arr, side)
        gloves = [fit.mesh(doc, arr, k) for k in fit.parts(side)]
        p, n, c, f, _ = geometry(side)
        g = m[side + "Hand"] @ q[pre + "mount"]
        faces, labels, groups, total = surface(doc, arr, side)
        crossings = {}
        rec = {}
        for i, driver in enumerate(mats):
            points = p @ g[i, :3, :3].T + g[i, :3, 3]
            if side == "Left":
                bottom = []
                for k, geo in enumerate(eye):
                    v = fit.posed(driver, geo)[0]
                    bottom.append(v[:, 1].min())
                    iris[k].append(v.mean(0))
                y = min(bottom)
                top.append(float(1000 * (y - points[:, 1].max())))
                # Conservative lower bound from the bottom of either eye, extending to the target.
                slope = (TARGET[1] - y) / (TARGET[2] - min(a[-1][2] for a in iris))
                sight.append(
                    float(
                        1000
                        * np.min(
                            y
                            + slope * (points[:, 2] - max(a[-1][2] for a in iris))
                            - points[:, 1]
                        )
                    )
                )
                focus.append(
                    degrees(
                        d["Head"][i, :3, 2], TARGET - (iris[0][-1] + iris[1][-1]) / 2
                    )
                )
            if (
                i == 0
                or i == HIT * int(round(1 / (30 * q["time"][1])))
                or i == len(mats) - 1
            ):
                vertices = deform(groups, {k: v[i] for k, v in d.items()}, len(total))
                hits = intersections(
                    vertices, faces, labels, candidates(vertices, faces)
                )
                if hits:
                    crossings[str(i)] = dict(hits)
        i = round(HIT / 30 / q["time"][1])
        driver = mats[i]
        mat = g[i]

        def skin(mesh, color):
            xyz, jr = fit.posed(driver, mesh)
            v = (xyz - mat[:3, 3]) @ mat[:3, :3]
            normal = np.einsum("ijk,ik->ij", jr, mesh[1]) @ mat[:3, :3]
            return (
                v,
                sk.unit(normal),
                np.tile(color, (len(v), 1)),
                np.asarray(mesh[-1], dtype=int),
            )

        leather = [skin(a, [64, 69, 88]) for a in gloves]
        bare = skin(hand, [244, 178, 130])
        tool = (p, n, 255 * c, f)
        thumb = leather[-1][0]
        body = bare[0]
        sign = 1 if side == "Left" else -1
        rec.update(
            thumb_leather_min_mm=(1000 * thumb.min(0)).round(2).tolist(),
            thumb_leather_max_mm=(1000 * thumb.max(0)).round(2).tolist(),
            gusset_across_handle_axis_mm=round(
                float(-1000 * (sign * thumb[:, 0]).min()), 2
            ),
            thumb_center_y_mm=round(float(1000 * thumb[:, 1].mean()), 2),
            thumb_over_skin_mm=round(
                float(1000 * cKDTree(body).query(thumb)[0].max()), 2
            ),
            self_hits=crossings,
            skin_tool_hits_at_f6=test(body[bare[3]], p[f]),
            leather_tool_hits_at_f6=[test(x[fc], p[f]) for x, _, _, fc in leather],
        )
        result[side] = rec
        for k, (view, right) in enumerate(
            [
                ([-0.49 * sign, 0.35, -1], [-1, 0, 0.49 * sign]),
                ([-1 * sign, 0.18, -0.27], [0, 0, sign]),
                ([-0.28 * sign, 1, -0.39], [1, 0, 0]),
            ]
        ):
            for show in (False, True):
                image = tile(
                    draw,
                    [bare, tool] + (leather if show else []),
                    view,
                    right,
                    [0, 0.01, -0.013],
                    0.172,
                )
                ImageDraw.Draw(image).text(
                    (5, 4),
                    label + " " + side + (" glove" if show else " bare"),
                    fill="white",
                )
                sheet.paste(
                    image, ((3 * (side == "Right") + k) * sk.W, (2 * row + show) * sk.H)
                )
    result.update(
        front_clearance_mm=top, ray_clearance_mm=sight, head_to_target_deg=focus
    )
    return result


def blocked(x, target, tri):
    a, b, c = tri.transpose(1, 0, 2)
    h = np.cross(target - x, c - a)
    det = ((b - a) * h).sum(1)
    scale = np.divide(1, det, where=abs(det) > 1e-11, out=np.zeros_like(det))
    v = x - a
    u = (v * h).sum(1) * scale
    r = np.cross(v, b - a)
    w = (r @ (target - x)) * scale
    t = ((c - a) * r).sum(1) * scale
    return bool(np.any((u >= 0) & (w >= 0) & (u + w <= 1) & (t > 0) & (t < 1)))


def sightline(doc, arr, q, label, sheet, row, draw):
    from motion434_screen import skin_mesh
    from motion607_check import pose

    m, d = fk(doc, arr, q)
    data = skin_mesh(doc, arr)
    joints = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    eyes = [fit.mesh(doc, arr, k) for k in ["Iris", "Iris.001"]]
    indices = [0, 3, 5, 6, 7, 8, 11, 21]
    keys = [int(round(k / (30 * q["time"][1]))) for k in indices]
    rays = []
    for i, t in enumerate(q["time"]):
        mats = np.stack([d[k][i] for k in joints])
        blocks = []
        for side, pre in zip(h.SIDES, ["left_", ""]):
            p, n, c, f, _ = geometry(side)
            g = m[side + "Hand"][i] @ q[pre + "mount"]
            blocks.append((p @ g[:3, :3].T + g[:3, 3], n @ g[:3, :3].T, 255 * c, f))
        e = []
        for eye in eyes:
            x, r = fit.posed(mats, eye)
            e.append(
                (
                    x,
                    np.einsum("ijk,ik->ij", r, eye[1]),
                    np.tile([255, 199, 51], (len(x), 1)),
                    eye[-1],
                )
            )
        rays.append(
            [blocked(v.mean(0), TARGET, blocks[0][0][blocks[0][3]]) for v, _, _, _ in e]
        )
        if i not in keys:
            continue
        normal = pose(q, d, data, i)
        for r, (view, right) in enumerate(
            [([0, 0, 1], [1, 0, 0]), ([1, 0.05, 0.05], [0, 0, -1])]
        ):
            image = tile(
                draw, [normal] + blocks + e, view, right, [0, 1.04, 0.16], 1.61
            )
            ImageDraw.Draw(image).text(
                (6, 4), label + "  f" + str(round(t * 30)), fill="white"
            )
            sheet.paste(image, (keys.index(i) * sk.W, (2 * row + r) * sk.H))
    return rays


def main():
    _, doc, arr = read(CONTROL / "amemori_sumiha.glb")
    js = (CONTROL / "studio.js").read_bytes()
    prev = control(doc, arr, js.decode())
    smoothed = smooth(doc, arr, js.decode())
    new = dict(np.load(DENSE))
    thin = dict(np.load(DENSE.with_name(CLIP + "_22.npz")))
    for k, a in new.items():
        require(
            np.array_equal(thin[k], a[::4] if a.ndim and a.shape[0] == 85 else a),
            "Subset " + k,
        )
    print("Patch size", len(patch(js)))
    sk.W = sk.H = 260
    sheet = Image.new("RGB", (6 * sk.W, 4 * sk.H))
    sight = Image.new("RGB", (8 * sk.W, 4 * sk.H))
    draw = sk.renderer()
    result = {}
    for i, (q, label) in enumerate([(prev, "641"), (new, "653")]):
        r = record(doc, smoothed, q, label, sheet, i, draw)
        r["shield_blocks_iris_center"] = sightline(
            doc, smoothed, q, label, sight, i, draw
        )
        print("Blocked frames", sum(map(any, r["shield_blocks_iris_center"])))
        result[label] = r
        print(
            label,
            r["samples"],
            min(r["front_clearance_mm"]),
            min(r["ray_clearance_mm"]),
            max(r["head_to_target_deg"]),
            r["Left"],
            r["Right"],
        )
    result["step_deg"] = {
        k: float(np.rad2deg((r[1:] * r[:-1].inv()).magnitude()).max())
        for k, v in new.items()
        if v.shape == (85, 4)
        for r in [R.from_quat(v)]
    }
    q = new
    i = HIT * 4
    direction = q["left_rotation"][i, :, 2]
    result["contact"] = dict(
        frame30=HIT,
        point=q["impact"].tolist(),
        normal=direction.tolist(),
        incoming_velocity_axis=(
            (q["impact"] - TARGET) / np.linalg.norm(TARGET - q["impact"])
        ).tolist(),
        error_deg=degrees(direction, TARGET - q["impact"]),
    )
    (OUT / "comparison.json").write_text(json.dumps(result, indent=1))
    sheet.save(OUT / "grips.jpg", quality=95)
    sight.save(OUT / "sight.jpg", quality=94)
    print(result["contact"], max(result["step_deg"].values()))


if __name__ == "__main__":
    main()
