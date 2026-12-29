"""671. Compare 667 and fixed ledge support in actor space, metres."""

from motion671_climb import OUT
from motion671_climb import (
    inputs,
    CLIP,
    fk,
    np,
    R,
    skin_mesh,
    SIDES,
    EDGE,
    TOP,
    support,
)
from motion445_skin import test, classify
from motion652_check import live, fixture, tile_view, rotate, Image, ImageDraw
from motion652_support import unit, axis_rotation, plane
import csv
import sys


def load():
    doc, arr, inv, q, m, d = inputs()
    patch = dict(np.load(OUT / (CLIP + ".npz")))
    assert np.array_equal(q["time"], patch["time"])
    return doc, arr, inv, q, patch


def projector(x, idx, w, k):
    from scipy.sparse import csr_matrix

    xyz = np.column_stack([x, np.ones(len(x))])
    cols = (idx[:, :, None].astype(np.int64) * 4 + np.arange(4)[None, None, :]).ravel()
    vals = (w[:, :, None] * xyz[:, None, :]).ravel()
    ptr = np.arange(len(x) + 1) * idx.shape[1] * 4
    csr = csr_matrix((vals, cols, ptr), shape=(len(x), k * 4))
    csr.eliminate_zeros()

    def deform(mats):
        return csr @ mats.transpose(0, 2, 1).reshape(-1, 3)

    return deform


def review(step=1, images=False, surface=True):
    doc, arr, inv, q, patch = load()
    liveq = live(q | patch, step)
    m, d = fk(doc, arr, liveq)
    names, x, n, c, faces, idx, w = skin_mesh(doc, arr)
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
    label = np.array([classify(b) for b in tags])
    groups = {
        k: faces[(label[faces] == k).any(1)]
        for k in ["Left", "Right", "Trunk", "Head", "LeftLeg", "RightLeg"]
    }
    groups["Feet"] = faces[
        np.isin(tags[faces], ["LeftFoot", "RightFoot", "LeftToes", "RightToes"]).any(1)
    ]
    pairs = [
        (side, k)
        for side in SIDES
        for k in ["Trunk", "Head", "LeftLeg", "RightLeg", "Feet"]
    ] + [("Left", "Right")]
    for side in SIDES:
        groups[side + "Upper"] = faces[
            ((tags[faces] == side + "UpperArm") & (np.abs(x[faces, 0]) > 0.220)).all(1)
        ]
        pairs.extend(
            [(side + "Upper", k) for k in ["LeftLeg", "RightLeg", "Head", "Trunk"]]
        )
        far = (
            np.linalg.norm(
                x[faces] - np.linalg.inv(inv[side + "UpperLeg"])[:3, 3], axis=2
            ).min(1)
            > 0.205
        )
        groups[side + "Knee"] = faces[((label[faces] == side + "Leg").all(1)) & far]
        pairs.extend([(side + "Knee", k) for k in ["Head", "Trunk"]])
    checks = {}
    for side in SIDES:
        A, B, H = [side + k for k in ["UpperArm", "LowerArm", "Hand"]]
        axis = unit(
            np.einsum("nji,nj->ni", d[B][:, :3, :3], m[H][:, :3, 3] - m[B][:, :3, 3])
        )

        def D(k):
            return R.from_matrix(d[k][:, :3, :3])

        _, roll = axis_rotation(D(A).inv() * D(B), axis)
        swing, spin = axis_rotation(D(B).inv() * D(H), axis)
        bend, off = plane(m, inv, side)
        normal = np.degrees(np.arccos(d[H][:, 1, 1].clip(-1, 1)))
        sign, mask, target = support(side)
        error = np.linalg.norm(m[H][::step, :3, 3] - target, axis=1) * 1000
        print(
            side,
            "wrist error mm",
            error[mask].max(),
            "roll bend spin",
            *(
                round(np.abs(k).max(), 2)
                for k in [
                    np.degrees(roll),
                    np.degrees(swing.magnitude()),
                    np.degrees(spin),
                ]
            ),
        )
        checks[side] = np.stack(
            [
                np.degrees(roll),
                np.degrees(swing.magnitude()),
                np.degrees(spin),
                bend,
                off,
                normal,
            ],
            axis=1,
        )
    marks = [
        0,
        6,
        12,
        19,
        24,
        29,
        32,
        34,
        36,
        38,
        40,
        42,
        44,
        47,
        50,
        54,
        58,
        64,
        72,
        84,
        104,
    ]
    if images:
        sheet = Image.new("RGB", (336 * 4, 196 * len(marks)))
        pen = ImageDraw.Draw(sheet)
        p, nn, cc, ff = fixture(
            np.array([0, TOP / 2, EDGE + 0.68]), np.array([1, TOP / 2, 0.68])
        )
    rows = []
    place = projector(x, idx, w, len(names))
    for i in range(len(liveq["time"])):
        key = i / step
        if images and key not in marks:
            continue
        mats = np.stack([d[b][i, :3] for b in names])
        v = place(mats)
        if images:
            mm = np.einsum("ntij,nt->nij", mats[idx], w)
            normal = np.einsum("nij,nj->ni", mm[:, :, :3], n)
            center = m["Hips"][i, :3, 3] + [0, 0.02, 0.10]
            V = np.r_[v, p]
            C = np.r_[c, cc]
            N = np.r_[normal, nn]
            faces2 = np.r_[faces, ff + len(v)]
            for col, (yaw, tilt, eye, span) in enumerate(
                [
                    (-151, -14, center, 3.34),
                    (-81, -10, center, 3.33),
                    (62, -63, m["LeftHand"][i, :3, 3], 0.65),
                    (-62, -63, m["RightHand"][i, :3, 3], 0.65),
                ]
            ):
                rot = rotate("y", yaw) @ rotate("x", tilt)
                tile = tile_view(
                    (V - eye) * (0.185 / span),
                    N,
                    (None, faces2, C),
                    rot[:, 0],
                    rot[:, 2],
                    np.zeros(3),
                )
                px, py = 336 * col, 196 * marks.index(key)
                sheet.paste(tile, (px, py))
                pen.text(
                    (px + 4, py + 5),
                    f"f{int(key)}",
                    fill="white",
                    stroke_width=1,
                    stroke_fill="black",
                )
            continue
        g = np.maximum(v[:, 1] - TOP, EDGE - v[:, 2]) * 1000
        rec = dict(
            frame=key,
            min_mm=round(float(g.min()), 3),
            part=tags[g.argmin()],
            low_count=int(sum(g < -0.5)),
            hip_xyz="/".join(map(str, m["Hips"][i, :3, 3].round(5))),
        )
        for side in SIDES:
            for k, metric in zip(
                ["roll", "bend", "spin", "elbow_flex", "elbow_plane", "palm_error"],
                checks[side][i],
            ):
                rec[side + "_" + k] = round(float(metric), 3)
            for bone in ["Hand", "Foot", "LowerLeg", "MiddleDistal"]:
                rec[side + bone + "_mm"] = round(float(g[tags == side + bone].min()), 3)
            rec[side + "Wrist_xyz"] = "/".join(
                map(str, m[side + "Hand"][i, :3, 3].round(5))
            )
        hits = {}
        if surface and i % step == 0:
            for a, b in pairs:
                count = test(v[groups[a]], v[groups[b]])
                if count:
                    hits[a + "-" + b] = count
        rec["hits"] = hits
        if g.min() < -1 or hits:
            print(key, rec["min_mm"], rec["part"], rec["low_count"], hits, flush=True)
        rows.append(rec)
    if images:
        sheet.save(OUT / "check.jpg", quality=93)
    else:
        with (OUT / f"steps_{step}.csv").open(
            "w", newline="", encoding="utf8"
        ) as stream:
            wr = csv.DictWriter(stream, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)


if __name__ == "__main__":
    review(int(sys.argv[1]), "images" in sys.argv, "quick" not in sys.argv)
