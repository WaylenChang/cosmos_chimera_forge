"""Bare mesh checks for close-up support, world-space contact and arm direction."""

from motion652_support import OUT, NAMES, STAGE, MODEL, read, h, data, source, np, R
from motion434_screen import skin_mesh
from scipy.spatial.transform import Slerp
from motion445_skin import classify, test
from motion432_fist import tile_view
from motion431_legs import rotate
from PIL import Image, ImageDraw
import csv
import sys


def live(q, step):
    t = np.arange(len(q["time"]))
    u = np.arange(t[-1] * step + 1) / step
    p = {
        k: Slerp(t, R.from_quat(v))(u).as_quat()
        for k, v in q.items()
        if k not in ("time", "hip")
    }
    p["time"] = u / 30
    p["hip"] = np.stack([np.interp(u, t, x) for x in q["hip"].T], axis=1)
    return p


def box(frame, vault):
    if vault:
        return np.array([-0.386, 0.59725, 0.760 - 0.065 * frame]), np.array(
            [0.100, 0.59725, 0.098]
        )
    return np.array([0, -0.022, 0.58]), np.array([1.24, 0.022, 1.3])


def fixture(pos, hf):
    tri = []
    norm = []
    for k in range(3):
        for sign in (-1, 1):
            e = np.eye(3)
            h0 = pos + sign * hf[k] * e[k]
            a, b = (e[(k + d) % 3] * hf[(k + d) % 3] for d in [1, 2])
            tri.extend(
                [
                    [h0 + a + b, h0 + a - b, h0 - a - b],
                    [h0 + a + b, h0 - a - b, h0 - a + b],
                ]
            )
            norm.extend([sign * e[k]] * 2)
    fs, ns = [], []
    for t, n in zip(tri, norm):
        tiles = [t]
        for i in range(4):
            res = []
            for a, b, c in tiles:
                ab = (a + b) / 2
                ac = (a + c) / 2
                bc = (b + c) / 2
                res.extend([[a, ab, ac], [b, bc, ab], [c, ac, bc], [ab, bc, ac]])
            tiles = res
        fs.extend(tiles)
        ns.extend([n] * len(tiles) * 3)
    v = np.asarray(fs).reshape(-1, 3)
    return (
        v,
        np.asarray(ns),
        np.tile([67, 137, 151], (len(v), 1)),
        np.arange(len(v)).reshape(-1, 3),
    )


def audit(clip, version="fit", images=True, step=4):
    _, doc, arr = read(STAGE / MODEL)
    _, inv, _ = h.rig(doc, arr)
    q = source(doc, arr, clip)
    if version == "fit":
        patch = dict(np.load(OUT / (clip + ".npz")))
        assert np.array_equal(q["time"], patch["time"])
        q.update(patch)
    vault = clip == NAMES[1]
    q = live(q, step)
    m, d, s = data(doc, arr, inv, q)
    names, x, n, c, faces, idx, w = skin_mesh(doc, arr)
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
    label = np.array([classify(b) for b in tags])
    digit = ["RightHand"] + ["Right" + k + "Distal" for k in h.DIGITS]
    masks = {
        k: np.where(tags == k)[0]
        for k in digit
        + ["RightFoot", "LeftFoot", "RightLowerLeg", "LeftToes", "RightToes"]
    }
    groups = {
        b: faces[(label[faces] == b).any(1)]
        for b in ["Right", "Left", "Trunk", "Head", "LeftLeg", "RightLeg"]
    }
    feet = faces[
        np.isin(tags[faces], ["LeftFoot", "RightFoot", "LeftToes", "RightToes"]).any(1)
    ]
    groups["Feet"] = feet
    pairs = [
        (a, b)
        for a in ["Right", "Left"]
        for b in ["Trunk", "Head", "LeftLeg", "RightLeg", "Feet"]
    ] + [("Right", "Left")]
    marks = (
        [2, 4, 6, 7, 8, 9, 11, 13, 16]
        if vault
        else [12, 16, 19, 20, 21, 23, 26, 31, 44]
    )
    if images:
        sheet = Image.new("RGB", (336 * 4, 196 * len(marks)))
        draw = ImageDraw.Draw(sheet)
    rows = []
    for i, row in enumerate(s):
        frame = i / step
        mats = np.stack([d[b][i, :3] for b in names])
        mm = np.einsum("ntij,nt->nij", mats[idx], w)
        v = np.einsum("nij,nj->ni", mm[:, :, :3], x) + mm[:, :, 3]
        at, radius = box(frame, vault)
        gap = (np.abs(v - at) - radius).max(1) if vault else v[:, 1]
        hit = {}
        if i % step == 0:
            for a, b in pairs:
                count = test(v[groups[a]], v[groups[b]])
                if count:
                    hit[a + "-" + b] = count
        rec = dict(
            frame=frame,
            min_mm=round(1000 * gap.min(), 3),
            part=tags[gap.argmin()],
            vertices_below_1mm=int(sum(gap < -0.001)),
            arm_skin_at_key=hit if i % step == 0 else "",
        )
        rec.update(
            {
                b + "_mm": round(1000 * gap[g].min(), 3)
                for b, g in masks.items()
                if len(g)
            }
        )
        rec.update(
            {
                k: round(v, 3)
                for k, v in zip(
                    ("roll", "bend", "twist", "elbow_flex", "elbow_plane", "palm_down"),
                    row,
                )
            }
        )
        rec.update(
            {
                b: "/".join(map(str, (m[b][i, :3, 3] * 1000).round(2)))
                for b in [
                    "Hips",
                    "RightUpperArm",
                    "RightLowerArm",
                    "RightHand",
                    "LeftHand",
                    "LeftFoot",
                    "RightFoot",
                    "RightLowerLeg",
                ]
            }
        )
        rows.append(rec)
        if images and frame in marks:
            normal = np.einsum("nij,nj->ni", mm[:, :, :3], n)
            p, nn, cc, ff = fixture(at, radius)
            f = np.r_[faces, ff + len(v)]
            vert = np.r_[v, p]
            color = np.r_[c, cc]
            normal = np.r_[normal, nn]
            center = m["Hips"][i, :3, 3] + [0, 0.1, 0.125]
            wrist = m["RightHand"][i, :3, 3]
            views = (
                [
                    (24, -8, center, 3.36),
                    (-81, -10, center, 3.34),
                    (-12, -60, wrist, 0.48),
                    (-96, -6, wrist, 0.52),
                ]
                if vault
                else [
                    (18, -9, center, 3.2),
                    (-80, -8, center, 3.15),
                    (-25, -63, wrist, 0.5),
                    (-102, -5, wrist, 0.52),
                ]
            )
            for col, (yaw, tilt, eye, span) in enumerate(views):
                rot = rotate("y", yaw) @ rotate("x", tilt)
                tile = tile_view(
                    (vert - eye) * (0.185 / span),
                    normal,
                    (None, f, color),
                    rot[:, 0],
                    rot[:, 2],
                    np.zeros(3),
                )
                px, py = col * 336, marks.index(frame) * 196
                sheet.paste(tile, (px, py))
                draw.text(
                    (px + 4, py + 5),
                    f"{version} f{int(frame)}",
                    fill="white",
                    stroke_width=1,
                    stroke_fill="black",
                )
    path = OUT / (clip + "_" + version)
    with path.with_suffix(".csv").open("w", encoding="utf8", newline="") as stream:
        wr = csv.DictWriter(stream, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    if images:
        sheet.save(path.with_suffix(".jpg"), quality=95)
    print(clip, version, "minimum", min(rows, key=lambda v: v["min_mm"]))
    print(
        "arm contacts",
        [(r["frame"], r["arm_skin_at_key"]) for r in rows if r["arm_skin_at_key"]],
    )
    print(
        "support",
        [
            (r["frame"], r["min_mm"], r["RightHand_mm"])
            for r in rows
            if (
                6 <= r["frame"] <= 9
                if vault
                else 19 <= r["frame"] <= 44 and r["frame"] % 1 == 0
            )
        ],
    )


if __name__ == "__main__":
    which = NAMES[int(sys.argv[1])]
    version = sys.argv[2] if len(sys.argv) > 2 else "fit"
    audit(which, version, True, 4 if version == "fit" else 1)
