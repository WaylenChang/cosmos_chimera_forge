"""Review 434 FK, wrist direction and skinned reverse/front/profile views."""

import argparse
import json
from hashlib import sha256
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial.transform import Rotation as R
from human_deformation import read, unit
from motion431_legs import SOURCE, profile, check, rotate
from motion432_fist import tile_view
import motion434_spade as tool

BASE = tool.OUT.parent
OUT = BASE / "screen"


def fk(doc, arr, q):
    bind = profile(doc, arr)
    nodes = doc["nodes"]
    ids = doc["skins"][0]["joints"]
    names = [nodes[i]["name"] for i in ids]
    parent = {k: i for i in ids for k in nodes[i].get("children", ()) if k in ids}
    m = {}
    for i, k in zip(ids, names):
        p = nodes[parent[i]]["name"] if i in parent else None
        rest = np.linalg.inv(bind[p]) @ bind[k] if p else bind[k]
        local = np.tile(rest, (len(q["time"]), 1, 1))
        if k in q:
            local[:, :3, :3] = R.from_quat(q[k]).as_matrix()
        if k == "Hips":
            local[:, :3, 3] = q["hip"]
        m[k] = m[p] @ local if p else local
    delta = {k: m[k] @ np.linalg.inv(bind[k]) for k in names}
    return m, delta


def peak(v):
    i = np.argmax(v)
    return dict(max=float(v[i]), frame=int(380 + i * 2))


def metrics(m, delta, q, centres):
    out = {}
    out["centres_error_m"] = {
        k: peak(np.linalg.norm(v - m[k][:, :3, 3], axis=1)) for k, v in centres.items()
    }
    for s, sign in [("Left", 1), ("Right", -1)]:
        hand = s + "Hand"
        wrist = m[hand][:, :3, 3]
        fore = unit(wrist - m[s + "LowerArm"][:, :3, 3])
        palm = delta[hand][:, :3, 0] * sign
        dot = (fore * palm).sum(1)
        angle = np.degrees(np.arccos(np.clip(dot, -1, 1)))
        # Infer the actual contact axis from the rest hand and the authored
        # grip model. The forward palm ray is independent of the tool.
        anchor = wrist + 0.066 * palm - 0.0385 * delta[hand][:, :3, 1]
        local = np.einsum("nji,nj->ni", q["rotation"], anchor - q["edge"])
        target = tool.MODES["press"][s]
        radial = local - target
        radial[:, 0 if sign == 1 else 1] = 0
        local_r = R.from_quat(q[hand])
        jumps = np.degrees((local_r[1:] * local_r[:-1].inv()).magnitude())
        out[s] = dict(
            wrist_bend_deg=peak(angle),
            local_wrist_step_deg=peak(np.r_[0, jumps]),
            radial_offset_mm=peak(np.linalg.norm(radial, axis=1) * 1000),
            anchor_min_m=local.min(0).tolist(),
            anchor_max_m=local.max(0).tolist(),
        )
    print({s: out[s] for s in ["Left", "Right"]}, flush=True)
    print(
        "FK error max m",
        max(v["max"] for v in out["centres_error_m"].values()),
        flush=True,
    )
    return out


def skin_mesh(doc, arr):
    nodes = doc["nodes"]
    names = [nodes[i]["name"] for i in doc["skins"][0]["joints"]]
    xyz = []
    normal = []
    tri = []
    color = []
    joints = []
    weight = []
    for name in ("Fitting surface", "Lug sole", "Lug sole.001"):
        node = next(n for n in nodes if n.get("name") == name)
        p = doc["meshes"][node["mesh"]]["primitives"][0]
        a = p["attributes"]
        tri.append(
            arr(p["indices"]).astype(np.int64).reshape(-1, 3) + sum(map(len, xyz))
        )
        xyz.append(arr(a["POSITION"]))
        normal.append(arr(a["NORMAL"]))
        joints.append(arr(a["JOINTS_0"]).astype(int))
        weight.append(arr(a["WEIGHTS_0"]))
        color.append(
            np.tile(
                [144, 203, 233] if name == "Fitting surface" else [93, 126, 153],
                (len(xyz[-1]), 1),
            )
        )
    x, n, c, f, j, w = [
        np.concatenate(v) for v in [xyz, normal, color, tri, joints, weight]
    ]
    tags = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    for s, base in [("Left", [97, 220, 175]), ("Right", [249, 152, 108])]:
        mask = np.array(
            [
                v.startswith(s)
                and any(
                    d in v
                    for d in (
                        "Hand",
                        "Thumb",
                        "Index",
                        "Middle",
                        "Ring",
                        "Little",
                        "LowerArm",
                    )
                )
                for v in tags
            ]
        )
        c[mask] = base
    return names, x, n, c, f, j, w


def posed(i, parts, delta, q, spade):
    names, x, n, c, f, j, w = parts
    transform = np.stack([delta[k][i, :3] for k in names])
    m = np.einsum("ntij,nt->nij", transform[j], w)
    v = np.einsum("nij,nj->ni", m[:, :, :3], x) + m[:, :, 3]
    normal = np.einsum("nij,nj->ni", m[:, :, :3], n)
    p, tn, tc = spade
    return (
        np.vstack([v, p @ q["rotation"][i].T + q["edge"][i]]),
        np.vstack([normal, tn @ q["rotation"][i].T]),
        np.vstack([c, np.clip(tc, 0, 1) ** 0.4545 * 255]),
        np.vstack([f, len(x) + np.arange(len(p)).reshape(-1, 3)]),
    )


def tile(data, center, yaw, width, arm=False):
    v, n, c, tri = data
    if arm:
        mask = np.abs(v - center).max(1) < 0.4
        tri = tri[mask[tri].any(1)]
    axes = rotate("y", yaw)
    im = tile_view(
        (v - center) * (0.185 / width),
        n,
        (None, tri, c),
        axes[:, 0],
        axes[:, 2],
        np.zeros(3),
    )
    return im if arm else im.crop((75, 0, 261, 196))


def proximity(m, delta, q):
    # Centreline screen, not a mesh intersection test. Keep the signed
    # forward projection to distinguish front and back solutions.
    keys = ["LeftLowerArm", "RightLowerArm", "LeftHand", "RightHand"]
    centres = {k: v[:, :3, 3] for k, v in m.items()}
    chest = centres["Chest"]
    direction = delta["UpperChest"][:, :3, 2]
    samples = np.linspace(0.0, 1.0, 25)[:, None]

    def segment(a, b):
        return a[:, None, :] + samples * (b - a)[:, None, :]

    def minimum(v):
        i = int(np.argmin(v))
        return dict(min_mm=round(float(v[i]) * 1000, 2), frame=380 + i * 2)

    def closest(sa, sb):
        d = np.linalg.norm(sa[:, :, None, :] - sb[:, None, :, :], axis=-1)
        return minimum(d.min(axis=(1, 2)))

    control = q["edge"] + 1.032 * q["rotation"][:, :, 1]
    segments = {
        "Chest": segment(chest, centres["UpperChest"]),
        "Neck": segment(centres["Neck"], centres["Head"]),
        "RightThigh": segment(centres["RightUpperLeg"], centres["RightLowerLeg"]),
        "LeftThigh": segment(centres["LeftUpperLeg"], centres["LeftLowerLeg"]),
    }
    items = {
        s + "Forearm": segment(centres[s + "LowerArm"], centres[s + "Hand"])
        for s in ["Left", "Right"]
    }
    items["Tool"] = segment(q["edge"], control)
    report = {
        k + "-" + n: closest(a, b)
        for k, a in items.items()
        for n, b in segments.items()
    }
    for k in keys + ["Top"]:
        p = control if k == "Top" else centres[k]
        v = ((p - chest) * direction).sum(1)
        report[k + " forward from chest"] = dict(
            **minimum(v), behind_frames=(380 + 2 * np.flatnonzero(v < 0)).tolist()
        )
    print(
        "Min proxy gaps (mm)",
        {k: (v["min_mm"], v["frame"]) for k, v in report.items()},
        flush=True,
    )
    return report


def contacts(parts, delta, frames, q):
    """Check selected remote skin pairs using AABBs then triangle crossings.

    A triangle belongs to a group if at least one of its vertices has a
    dominant weight in that group. This is a crossing count, not depth.
    """
    from scipy.spatial import cKDTree
    from motion430_fist import crossing

    names, x, _, _, faces, j, w = parts
    tags = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]

    def mark(v):
        for s in ("Left", "Right"):
            if v.startswith(s) and any(
                d in v
                for d in (
                    "Hand",
                    "Thumb",
                    "Index",
                    "Middle",
                    "Ring",
                    "Little",
                    "LowerArm",
                )
            ):
                return s + "Arm"
            if v in (s + "UpperLeg", s + "LowerLeg"):
                return s + "Leg"
        if v in ("Head", "Neck"):
            return "HeadNeck"
        if v in ("Hips", "Spine", "Chest", "UpperChest"):
            return "Torso"
        return ""

    labels = np.array([mark(v) for v in tags])
    groups = ("LeftArm", "RightArm", "LeftLeg", "RightLeg", "HeadNeck", "Torso")
    face_ids = [faces[(labels[faces] == k).any(1)] for k in groups]
    ids, remap = np.unique(np.vstack(face_ids), return_inverse=True)
    idx = dict(
        zip(
            groups,
            np.split(remap.reshape(-1, 3), np.cumsum(list(map(len, face_ids)))[:-1]),
        )
    )

    def boxes(v):
        lo = v.min(1)
        hi = v.max(1)
        return lo, hi, (lo + hi) * 0.5, (hi - lo).max(1) * 0.5

    def count(arm, target):
        a, b = bounds[arm], bounds[target]
        lo, hi, c, r = b
        lower, h, g, t = a
        keepa = np.flatnonzero(((h >= lo.min(0)) & (lower <= hi.max(0))).all(1))
        if not len(keepa):
            return 0
        keepb = np.flatnonzero(
            ((hi >= lower[keepa].min(0)) & (lo <= h[keepa].max(0))).all(1)
        )
        if not len(keepb):
            return 0
        pairs = cKDTree(g[keepa]).sparse_distance_matrix(
            cKDTree(c[keepb]),
            r[keepb].max() + t[keepa].max(),
            p=np.inf,
            output_type="coo_matrix",
        )
        i, k = keepa[pairs.row], keepb[pairs.col]
        ok = ((lo[k] <= h[i]) & (hi[k] >= lower[i])).all(1)
        if not ok.any():
            return 0
        aa = triangles[arm][i[ok]] * 1000
        bb = triangles[target][k[ok]] * 1000
        return int((crossing(aa, bb) | crossing(bb, aa)).sum())

    # Use the tool's own coordinates so the long shaft has a tight box.
    prop = tool.mesh().arrays()[0].reshape(-1, 3, 3)
    lo, hi, _, _ = boxes(prop)

    def tool_count(tri, i):
        body = (tri - q["edge"][i]) @ q["rotation"][i]
        left, right, _, _ = boxes(body)
        subset = np.flatnonzero(((lo <= right.max(0)) & (hi >= left.min(0))).all(1))
        if not len(subset):
            return 0
        select = np.flatnonzero(
            ((left <= hi[subset].max(0)) & (right >= lo[subset].min(0))).all(1)
        )
        total = 0
        for start in range(0, len(select), 128):
            chunk = select[start : start + 128]
            bi, ai = np.where(
                (
                    (left[chunk, None, :] <= hi[subset])
                    & (right[chunk, None, :] >= lo[subset])
                ).all(2)
            )
            if not len(bi):
                continue
            aa = body[chunk[bi]] * 1000
            bb = prop[subset[ai]] * 1000
            total += int((crossing(aa, bb) | crossing(bb, aa)).sum())
        return total

    vtx = x[ids]
    hits = {arm + "-" + target: {} for arm in groups[:2] for target in groups[2:]}
    hits.update({"Tool-" + target: {} for target in groups[2:]})
    ww = w[ids]
    jj = j[ids]
    for f in frames:
        i = (f - 380) // 2
        transform = np.stack([delta[k][i, :3] for k in names])
        mat = np.einsum("ntij,nt->nij", transform[jj], ww)
        v = np.einsum("nij,nj->ni", mat[:, :, :3], vtx) + mat[:, :, 3]
        triangles = {k: v[ind] for k, ind in idx.items()}
        bounds = {k: boxes(val) for k, val in triangles.items()}
        for target in groups[2:]:
            num = tool_count(triangles[target], i)
            if num:
                hits["Tool-" + target][int(f)] = num
        for arm in groups[:2]:
            for target in groups[2:]:
                num = count(arm, target)
                if num:
                    hits[arm + "-" + target][int(f)] = num
    print("Crossing frames", hits, flush=True)
    return dict(checked_frames=list(map(int, frames)), nonzero_pairs=hits)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", default="")
    parser.add_argument("--metrics-only", action="store_true")
    parser.add_argument(
        "--contacts",
        action="store_true",
        help="Check tool, forearms and hands vs head, trunk and legs. Uses --frames or all 171.",
    )
    parser.add_argument("--frames", type=int, nargs="+")
    args = parser.parse_args()
    check(not args.label or args.label.isalnum(), "Use an alphanumeric version")
    target = OUT / args.label
    target.mkdir(parents=True, exist_ok=True)
    hashes = {}

    def archive(name):
        data = (BASE / "body" / (name + ".npz")).read_bytes()
        hashes[name] = sha256(data).hexdigest()
        return dict(np.load(BytesIO(data)))

    q = archive("pose")
    centres = archive("centres")
    _, doc, arr = read(SOURCE)
    m, delta = fk(doc, arr, q)
    report = metrics(m, delta, q, centres)
    report["sha256"] = hashes
    report["centreline_screen"] = proximity(m, delta, q)
    frames = sorted(
        set(
            [380, 420, 436, 454, 478, 518, 562, 600, 644, 680, 720]
            + [report[s]["wrist_bend_deg"]["frame"] for s in ("Left", "Right")]
        )
    )
    frames = args.frames or frames
    check(
        all(380 <= k <= 720 and k % 2 == 0 for k in frames),
        "Choose even frames from 380 to 720",
    )
    report["sampled_frames"] = [] if args.metrics_only else frames
    (target / "checks.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    check(len(q["time"]) == 171, "Expect 171 frames")
    if args.metrics_only and not args.contacts:
        return
    parts = skin_mesh(doc, arr)
    if args.contacts:
        report["triangle_crossings"] = contacts(
            parts, delta, args.frames or range(380, 721, 2), q
        )
        (target / "checks.json").write_text(
            json.dumps(report, indent=2), encoding="utf8"
        )
    if args.metrics_only:
        return
    obj = tool.mesh().arrays()
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 16)
    sheets = []
    for kind, width, labels in [
        ("body", 186, ["Front", "R profile", "Rear", "L profile"]),
        ("wrists", 336, ["Left side", "Left reverse", "Right side", "Right reverse"]),
    ]:
        sheet = Image.new("RGB", (4 * width, 32 + len(frames) * 199), (11, 17, 25))
        dr = ImageDraw.Draw(sheet)
        for col, label in enumerate(labels):
            dr.text((width * col + 8, 6), label, fill="white", font=font)
        sheets.append((kind, width, sheet, dr))
    for row, f in enumerate(frames):
        i = (f - 380) // 2
        data = posed(i, parts, delta, q, obj)
        top = 32 + row * 199
        for kind, width, sheet, dr in sheets:
            for j in range(4):
                if kind == "body":
                    im = tile(
                        data, np.array([0.09, 0.78, 0.24]), [0, -90, 180, 90][j], 2.98
                    )
                else:
                    side = "Left" if j < 2 else "Right"
                    center = m[side + "Hand"][i, :3, 3]
                    im = tile(data, center, [70, -110, -70, 110][j], 0.55, True)
                sheet.paste(im, (width * j, top))
                dr.text((width * j + 3, top + 3), str(f), fill="white", font=font)
            sheet.crop((0, 0, sheet.width, top + 196)).save(target / (kind + ".png"))
        print(f, flush=True)


if __name__ == "__main__":
    main()
