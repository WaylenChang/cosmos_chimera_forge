"""Paired 445-pose and 471-prediction skin review. Runtime re-clearance is separate."""

import argparse
import json
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R
from motion471_palm import OUT, STAGE, MODEL, observed, SIDES, NAMES, check, read
from motion445_skin import classify, test
from motion434_screen import skin_mesh, fk
from motion432_fist import tile_view
from motion431_legs import rotate


def predictions(doc, arr, k):
    j = observed(k)
    q = {b: p[:, 3:] for b, p in j.items()}
    n = len(j["Root"])
    q.update(time=np.arange(n) / 30, hip=np.zeros((n, 3)))
    m, D = fk(doc, arr, q)
    patch = np.load(OUT / (k + ".npz"))
    changes = {b: patch[b][:n] for b in patch if b != "time"}
    m1, D1 = fk(doc, arr, q | changes)
    # 445 views were collected after dynamic fitted translations. Register
    # orientations on the distal phalanges before restoring observed centres.
    labels = [b for b in j if b.endswith("Distal")]
    ref = np.stack(
        [j[b][:, :3] - j[b.replace("Distal", "Intermediate")][:, :3] for b in labels],
        axis=1,
    )
    actual = np.stack(
        [
            m[b][:, :3, 3] - m[b.replace("Distal", "Intermediate")][:, :3, 3]
            for b in labels
        ],
        axis=1,
    )
    align = R.align_vectors(ref.reshape(-1, 3), actual.reshape(-1, 3))[0].as_matrix()
    residual = np.linalg.norm(actual @ align.T - ref, axis=2).max()
    check(residual < 1e-5, "Failed to recover orientation")
    pos = {b: (v[:, :3] - j["Hips"][:, :3]) @ align for b, v in j.items()}
    parent = {
        doc["nodes"][i]["name"]: node["name"]
        for node in doc["nodes"]
        if "name" in node
        for i in node.get("children", [])
        if "name" in doc["nodes"][i]
    }
    anchors = {side + "Hand" for side in SIDES}
    for b in D:
        p = b
        while p not in j and p in parent:
            p = parent[p]
        if p in j and p != "Root":
            # Digits move rigidly about the fixed wrist. All other centres retain
            # measured 445 offsets, including fitted hip and spine translations.
            if any(p.startswith(side) for side in SIDES) and p.endswith(
                ("Proximal", "Intermediate", "Distal")
            ):
                p = next(v for v in anchors if p.startswith(v[:-4]))
            D[b][:, :3, 3] += pos[p] - m[p][:, :3, 3]
            D1[b][:, :3, 3] += pos[p] - m1[p][:, :3, 3]
    return pos, D, D1, align, float(residual)


def process(doc, arr, data, k, views):
    pos, D, D1, align, err = predictions(doc, arr, k)
    names, x, n, c, faces, j, w = data
    tags = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    labels = np.array([classify(v) for v in tags])
    groups = ["Left", "Right", "Trunk", "Head", "LeftLeg", "RightLeg"]
    tris = {b: faces[(labels[faces] == b).any(1)] for b in groups}
    checks = [(a, b) for a in SIDES for b in groups[2:]] + [("Left", "Right")]
    before = {a + "-" + b: {} for a, b in checks}
    after = {a + "-" + b: {} for a, b in checks}
    f0 = {
        "chr_command_overload": [7, 14, 19],
        "chr_command_recall": [8, 10, 14],
        "chr_pet_xs": [19, 30, 43],
        "chr_sup_ally": [11, 16, 22],
        "chr_sup_self": [11, 16, 22],
    }[k]
    row = 0
    sheet = Image.new("RGB", (336 * 4, 196 * len(f0) * 2), (12, 16, 24))
    draw = ImageDraw.Draw(sheet)
    for i in f0 if views else range(len(pos["Hips"])):
        for label, mat, report in [("445", D, before), ("471", D1, after)]:
            transform = np.stack([mat[b][i, :3] for b in names])
            M = np.einsum("ntij,nt->nij", transform[j], w)
            v = np.einsum("nij,nj->ni", M[:, :, :3], x) + M[:, :, 3]
            if not views:
                t = {b: v[tri] for b, tri in tris.items()}
                for a, b in checks:
                    count = test(t[a], t[b])
                    if count:
                        report[a + "-" + b][i] = count
                continue
            v = v @ align.T
            norm = np.einsum("nij,nj->ni", M[:, :, :3], n) @ align.T
            left = pos["LeftHand"][i] @ align.T
            right = pos["RightHand"][i] @ align.T
            center = pos["Chest"][i] @ align.T
            for col, (yaw, at, span) in enumerate(
                [
                    (0, center, 1.65),
                    (-80, center, 1.7),
                    (25, left, 0.43),
                    (-25, right, 0.43),
                ]
            ):
                rot = rotate("y", yaw)
                idx = (
                    faces
                    if col < 2
                    else faces[(np.max(abs(v - at), 1) < 0.235)[faces].any(1)]
                )
                img = tile_view(
                    (v - at) * (0.185 / span),
                    norm,
                    (None, idx, c),
                    rot[:, 0],
                    rot[:, 2],
                    np.zeros(3),
                )
                sheet.paste(img, (336 * col, 196 * row))
                draw.text(
                    (336 * col + 9, 196 * row + 5),
                    label + " key " + str(i),
                    fill="white",
                )
            row += 1
    if views:
        sheet.save(OUT / (k + ".png"))
    else:
        print(
            k,
            {b: list(r) for b, r in before.items() if r},
            {b: list(r) for b, r in after.items() if r},
            flush=True,
        )
        (OUT / (k + ".json")).write_text(
            json.dumps(
                dict(
                    view_keys=len(pos["Hips"]),
                    registration_error_m=err,
                    before=before,
                    after=after,
                ),
                indent=2,
            ),
            encoding="utf8",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--views", action="store_true")
    parser.add_argument("--clips", nargs="+")
    args = parser.parse_args()
    _, doc, arr = read(STAGE / MODEL)
    data = skin_mesh(doc, arr)
    for k in args.clips or NAMES:
        process(doc, arr, data, k, args.views)
