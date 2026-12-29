"""Compare both bare skin solves at the original clocks and at the event."""

from motion701_plant import setup, soles, h, FILE, OUT, np, json, BONES, unit, digest
from motion445_skin import test, classify
from motion671_verify import projector
from motion430_fist import surface, deform
from motion502_digits import test_points
from PIL import Image, ImageDraw
import motion430_skin as sk
import sys
import csv


def review():
    doc, arr, t, q, pose, inv, x = setup()
    stored = json.loads((OUT / "support.json").read_bytes())
    assert digest(FILE) == stored["npz_sha256"]
    with np.load(FILE) as data:
        assert np.array_equal(t, data["time"])
        candidate = q | {(k, "rotation"): data[k] for k in BONES}
    names, v0, color, faces, idx, w, groups = x
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
    label = np.array([classify(k) for k in tags])
    surface_groups = {
        k: faces[(label[faces] == k).any(1)]
        for k in ["Left", "Right", "Trunk", "Head", "LeftLeg", "RightLeg"]
    }
    pairs = [("Left", "Right"), ("LeftLeg", "RightLeg")]
    for side, hue in zip(h.SIDES, ([85, 220, 189], [255, 153, 103])):
        for k in ["Sole", "Fingers", "Hand"]:
            color[groups[side + k]] = hue
        foot = np.isin(tags, [side + "Toes", side + "Foot"])
        surface_groups[side + "Feet"] = faces[foot[faces].any(1)]
        surface_groups[side + "Upper"] = faces[
            ((tags[faces] == side + "UpperArm") & (abs(v0[faces, 0]) > 0.22)).all(1)
        ]
        far = (
            np.linalg.norm(
                v0[faces] - np.linalg.inv(inv[side + "UpperLeg"])[:3, 3], axis=2
            ).min(1)
            > 0.205
        )
        surface_groups[side + "Knee"] = faces[
            ((label[faces] == side + "Leg").all(1)) & far
        ]
        pairs.extend(
            [
                (k, g)
                for k in [side, side + "Upper"]
                for g in [
                    "Head",
                    "Trunk",
                    "LeftLeg",
                    "RightLeg",
                    "LeftFeet",
                    "RightFeet",
                ]
            ]
        )
        pairs.extend([(side + "Knee", g) for g in ["Trunk", "Head"]])
    pairs.extend(
        [("LeftFeet", "RightFeet"), ("LeftFeet", "RightLeg"), ("RightFeet", "LeftLeg")]
    )
    vfaces = np.ascontiguousarray(faces, dtype=np.int32)
    place = projector(v0, idx, w, len(names))
    keys = [0, 6, 12, 18, 24, 29, 30, 32, 38, 44, 48]
    views = "view" in sys.argv
    if views:
        draw = sk.renderer()
        sk.W = sk.H = 195
        atlas = Image.new("RGB", (sk.W * len(keys), sk.H * 8))
    records = {}
    metrics = []
    for li, (which, qs) in enumerate([("698", q), ("701", candidate)]):
        m = pose(qs, 4)
        V = soles(m, inv, x)
        if not li:
            ref = {s: int(v[120, :, 1].argmin()) for s, v in V.items()}
            first = {s: v[0, ref[s]].copy() for s, v in V.items()}
        records[which] = info = {
            "hits": {},
            "same_marker_mm": {},
            "skin_min_mm": 1e6,
            "toe_heel": {},
        }
        for s, verts in V.items():
            point = verts[:, ref[s]][:, [0, 2]]
            info["same_marker_mm"][s] = float(
                np.linalg.norm(point - point[120], axis=1).max() * 1000
            )
            toes = v0[groups[s + "Sole"], 2] > 0.10
            heel = v0[groups[s + "Sole"], 2] < -0.02
            info["toe_heel"][s] = {}
            for region, mask in [("toe", toes), ("heel", heel)]:
                low = 1000 * verts[:, mask, 1].min(1)
                info["toe_heel"][s][region] = [
                    float(low.min()),
                    float(low[120]),
                    float(low.max()),
                ]
        for i in range(193):
            if views and i / 4 not in keys:
                continue
            mats = np.stack([(m[b][i] @ inv[b])[:3] for b in names])
            v = place(mats)
            if not views:
                info["skin_min_mm"] = min(
                    info["skin_min_mm"], float(1000 * v[:, 1].min())
                )
                row = {"version": which, "frame": i / 4}
                for s in h.SIDES:
                    for k in ["UpperLeg", "LowerLeg", "Foot", "Hand"]:
                        row[s + k] = " ".join(map(str, m[s + k][i, :3, 3].round(6)))
                    row[s + "Sole_mm"] = round(
                        1000 * float(v[groups[s + "Sole"], 1].min()), 5
                    )
                    row[s + "Marker_xz_mm"] = " ".join(
                        map(str, (1000 * V[s][i, ref[s], [0, 2]]).round(4))
                    )
                metrics.append(row)
                if i % 4:
                    continue
                hits = {
                    a + "-" + b: n
                    for a, b in pairs
                    if (n := test(v[surface_groups[a]], v[surface_groups[b]]))
                }
                if hits:
                    info["hits"][str(i / 4)] = hits
                    print(which, i / 4, hits, flush=True)
                continue
            key = i // 4
            a, b, c = v[vfaces].transpose(1, 0, 2)
            normal = sk.unit(
                np.column_stack(
                    [
                        np.bincount(
                            vfaces.ravel(), weights=np.repeat(g, 3), minlength=len(v)
                        )
                        for g in np.cross(b - a, c - a).T
                    ]
                )
            )
            for view, (right, depth, center, width) in enumerate(
                [
                    ([1, 0, 0], [0.08, 0.04, 1], [0, 0.78, 0.10], 1.9),
                    ([0, 0, 1], [-1, 0.05, 0], [0, 0.78, 0.09], 1.9),
                    ([1, 0, 0], [0, 1, 0], [-0.08, 0, 0.08], 0.86),
                    ([0, 0, 1], [-1, 0.09, 0.13], [-0.09, 0.18, 0.10], 0.73),
                ]
            ):
                tile = sk.tile(
                    draw, v, normal, (None, vfaces, color), right, depth, center, width
                )
                pen = ImageDraw.Draw(tile)
                z = unit(np.array(depth))
                up = unit(np.cross(z, right))

                def screen(pt):
                    return tuple(
                        sk.W
                        * (
                            0.5
                            + np.array([np.cross(up, z), -up])
                            @ (np.asarray(pt) - center)
                            / width
                        )
                    )

                if view == 3:
                    pen.line(
                        [screen([-0.10, 0, k]) for k in [-0.4, 0.65]],
                        fill="#e7bf4a",
                        width=1,
                    )
                    for s in h.SIDES:
                        a = first[s].copy()
                        a[0] = -0.10
                        pen.line(
                            [screen(a + [0, y, 0]) for y in [0, 0.072]], fill="#e7bf4a"
                        )
                if view == 2:
                    for s in h.SIDES:
                        px, py = screen(V[s][120, ref[s]])
                        pen.ellipse([px - 4, py - 4, px + 4, py + 4], outline="#e7bf4a")
                pen.text(
                    (4, 4),
                    f"{which} f{key}" + (" FX" if key == 30 else ""),
                    fill="white",
                    stroke_width=1,
                    stroke_fill="black",
                )
                atlas.paste(tile, (keys.index(key) * sk.W, (view * 2 + li) * sk.H))
        if not views:
            print(
                which,
                info["same_marker_mm"],
                info["skin_min_mm"],
                info["toe_heel"],
                flush=True,
            )
    if views:
        atlas.save(OUT / "compare.jpg", quality=94)
    else:
        records["pairs"] = pairs
        records["digits"] = {}
        for s in h.SIDES:
            f, labels, g, x0 = surface(doc, arr, s)
            ids = [
                np.flatnonzero([k.startswith(b) for k in labels])
                for b in list(h.DIGITS) + ["Hand"]
            ]
            for i in range(193):
                verts = deform(g, {k: m[k][i] @ inv[k] for k in g}, len(x0))
                counts = test_points(verts, f, ids, labels)
                if counts:
                    records["digits"][s + str(i / 4)] = dict(counts)
        with (OUT / "samples.csv").open("w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(metrics[0]))
            wr.writeheader()
            wr.writerows(metrics)
        (OUT / "skin.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    review()
