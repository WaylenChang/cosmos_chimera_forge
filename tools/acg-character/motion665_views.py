"""Render 428 fit and eye overlays on 445/475 mounted tracks in room and head axes."""

import numpy as np
from PIL import Image, ImageDraw
from motion665_study import (
    setup,
    mesh,
    posed,
    capture,
    fk,
    dense,
    clips,
    tags,
    OUT,
    parts,
)
from motion653_inspect import tile
import motion430_skin as sk
from motion445_skin import deform_blocks


def render(doc, src, arr, k, tag, q, indices, file, comparison=False):
    m, d = fk(doc, arr, q)
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    x, n, j, w, faces = mesh(doc, src, "Fitting surface")
    keep = x[:, 1] > 1.05
    faces = faces[keep[faces].all(1)]
    owner = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    colors = np.tile([143, 179, 202], (len(x), 1))
    tones = dict(
        Head=[245, 181, 143],
        RightHand=[221, 162, 110],
        RightThumb=[255, 94, 92],
        RightIndex=[255, 187, 51],
        RightMiddle=[107, 229, 149],
        RightRing=[107, 162, 249],
        RightLittle=[226, 138, 245],
        LeftHand=[59, 162, 192],
    )
    for part, c in tones.items():
        colors[np.char.startswith(owner, part)] = c
    eyes = []
    for base, c in [
        ("Iris", [142, 53, 34]),
        ("Almond sclera", [255, 255, 246]),
        ("Pupil", [44, 19, 10]),
        ("Catchlight", [255, 255, 255]),
        ("Brow", [57, 32, 46]),
        ("Winged eyelid", [36, 20, 38]),
        ("Lower lash", [36, 20, 38]),
    ]:
        for suffix in ("", ".001"):
            eyes.append((mesh(doc, src, base + suffix), c))
    glove = [(mesh(doc, src, key), [54, 61, 79]) for key in parts("Right")]
    sk.W = sk.H = 277
    sheet = Image.new("RGB", (len(indices) * sk.W, sk.H * 5))
    drawer = sk.renderer()
    for ix, num in enumerate(indices):
        i = round(num * 4)
        mats = np.stack([d[b][i] for b in names])
        v = deform_blocks(mats[:, :3], j, w, x)
        norm = mats.copy()
        norm[:, :3, 3] = 0
        normal = deform_blocks(norm[:, :3], j, w, n)
        block = v, sk.unit(normal), colors, faces

        def accessory(thing):
            geom, c = thing
            a, r = posed(mats, geom)
            return (
                a,
                sk.unit(np.einsum("ijk,ik->ij", r, geom[1])),
                np.tile(c, (len(a), 1)),
                geom[-1],
            )

        body = [block] + [accessory(a) for a in eyes]
        worn = body + [accessory(a) for a in glove]
        head = m["Head"][i, :3, 3]
        h = d["Head"][i, :3, :3]
        hand = m["RightHand"][i, :3, 3]
        f = d["RightHand"][i, :3, :3]
        fingers = (m["RightMiddleIntermediate"][i, :3, 3] + hand) / 2
        center = head + [0, -0.03, 0]
        crop = x[:, 0] < -0.47
        detail = [(v, sk.unit(normal), colors, faces[crop[faces].all(1)])]
        configs = [
            (body, [0, 0, 1], [1, 0, 0], center, 0.78),
            (worn, h[:, 2], h[:, 0], head + h[:, 1] * 0.04, 0.43),
            (body, h[:, 0], -h[:, 2], head + h[:, 1] * 0.04 + h[:, 2] * 0.08, 0.49),
            (body, [-0.73, 0.23, 0.65], [0.65, 0, 0.73], (head + hand) / 2, 0.49),
            (body, -h[:, 0], h[:, 2], head + h[:, 2] * 0.085, 0.208)
            if comparison
            else (detail, -f[:, 1], f[:, 2], fingers, 0.20),
        ]
        for row, (b, eye, right, at, width) in enumerate(configs):
            im = tile(drawer, b, eye, right, at, width)
            ImageDraw.Draw(im).text(
                (7, 5),
                (str((641, 665, 445)[num // 3]) + " f" + str(3 + num % 3))
                if comparison
                else (str(tag) + " f" + str(num)),
                fill="white",
            )
            sheet.paste(im, (ix * sk.W, row * sk.H))
    sheet.save(OUT / file, quality=94)


if __name__ == "__main__":
    doc, arr, src, _, _ = setup()
    for k, tag, frames in zip(
        clips, tags, [[8, 10, 11, 12, 13, 14, 16], [5, 6, 7, 7.25, 7.5, 7.75, 8, 9]]
    ):
        q, _ = capture(doc, arr, k, tag)
        render(doc, src, arr, k, tag, dense(q), frames, k + ".jpg")
