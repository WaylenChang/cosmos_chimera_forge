"""Validate independent relaxed-hand variation and draw both grips."""

import json
import numpy as np
from PIL import Image, ImageDraw
from motion570_check import (
    sk,
    read,
    SRC,
    skin_mesh,
    pose,
    fk,
    geometry,
    B,
    H,
    LOW,
    G,
    OUT,
    evidence,
    deform_blocks,
    classify,
    test,
    require,
)


def run():
    _, doc, arr = read(SRC)
    data = skin_mesh(doc, arr)
    names, x, _, _, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    groups = np.array([classify(k) for k in labels])
    hand = faces[(groups[faces] == "Right").any(1)]
    body = faces[
        np.isin(groups[faces], ["Left", "Trunk", "Head", "LeftLeg", "RightLeg"]).any(1)
    ]
    draw = sk.renderer()
    sk.W = sk.H = 205
    sheet = Image.new("RGB", (sk.W * 3, sk.H * 4))
    shield, _, sf = geometry(True)["shield"]
    report = {}
    for row, (clip, i) in enumerate([(B, 48), (H, 8), (LOW, 44), (G, 56)]):
        count = evidence()[clip]["frames"]
        n = 4 * (count - 1) + 1
        q = dict(np.load(OUT / "shield_only" / (clip + f"_{n}.npz")))
        sparse = dict(np.load(OUT / "shield_only" / (clip + f"_{count}.npz")))
        require(
            all(
                np.array_equal(item, q[k][::4] if len(q[k]) == n else q[k])
                for k, item in sparse.items()
            ),
            "Bare subset",
        )
        paired = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        m, d = fk(doc, arr, q)
        hits = {}
        for t in range(n):
            v = deform_blocks(np.stack([d[k][t, :3] for k in names]), j, w, x)
            pp = (shield @ q["left_rotation"][t].T + q["left_origin"][t])[sf]
            for k, other in [("shield", pp), ("body", v[body])]:
                hv = v[hand]
                low = hv.min((0, 1))
                high = hv.max((0, 1))
                a, b, c = other.transpose(1, 0, 2)
                hit = (
                    (np.minimum(np.minimum(a, b), c) <= high)
                    & (np.maximum(np.maximum(a, b), c) >= low)
                ).all(1)
                if hit.any() and test(hv, other[hit]):
                    hits.setdefault(k, []).append(t / 4)
        print(clip, n, hits, flush=True)
        report[clip] = dict(samples=n, hits=hits)
        v, nrm, col, f = pose(q, d, data, i)
        # Use the project handle reference to frame the empty palm only.
        grip = m["RightHand"][i] @ paired["mount"]
        a = (v - grip[:3, 3]) @ grip[:3, :3]
        nx = nrm @ grip[:3, :3]
        ix = f[(np.linalg.norm(a[f], axis=2) < 0.17).any(axis=1)]
        for k, (hor, eye) in enumerate(
            [
                ([0, 0, -1], [1, 0.18, -0.12]),
                ([0, 0, 1], [-1, 0.18, -0.12]),
                ([-1, 0, 0], [0, 0.68, -1]),
            ]
        ):
            pic = sk.tile(
                draw,
                a,
                nx,
                (None, np.ascontiguousarray(ix, np.int32), col),
                hor,
                eye,
                [0, 0, 0],
                0.245,
            )
            if not k:
                ImageDraw.Draw(pic).text(
                    (5, 5), f"{clip.split('_')[-1]} {i / 4:g} Right", fill="white"
                )
            sheet.paste(pic, (k * sk.W, row * sk.H))
    sheet.save(OUT / "free_hand.jpg", quality=96)
    (OUT / "relaxed.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    require(not any(r["hits"] for r in report.values()), "Unarmed right crossings")


if __name__ == "__main__":
    run()
