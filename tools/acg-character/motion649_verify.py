"""Read sparse screen landmarks from the two previously reviewed public demonstrations."""

import csv
import json
from hashlib import sha256
from pathlib import Path
import numpy as np
import motion431_video as shield
import motion444_video as sword
from motion429_pose import MODEL, MODEL_HASH, ALL_NAMES

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion649"


def inspect(k, url, frames, box, phases, detector):
    tracked = detector(frames, box, True)
    independent = detector(frames, box, False)
    out = []
    for label, a, b in phases:

        def score(i):
            p = tracked[i]
            v = np.isfinite(p[:, 0]) & (p[:, 2] >= 0.65) & (p[:, 3] >= 0.65)
            corroborated = (
                np.linalg.norm(p[:, :2] - independent[i, :, :2], axis=-1) < 10
            )
            return (
                v[sword.CORE].sum()
                + 2 * v[11:17].sum()
                + 2 * (v & corroborated)[11:17].sum()
            )

        i = max(range(a, b + 1), key=score)
        p = tracked[i]
        kept = []
        for j in sword.CORE:
            x, y, v, c = p[j]
            if not np.isfinite([x, y, v, c]).all() or min(v, c) < 0.65:
                continue
            other = independent[i, j]
            err = np.linalg.norm(other[:2] - p[j, :2])
            if not (box[0] <= x <= box[2] and box[1] <= y <= box[3]):
                continue
            out.append(
                dict(
                    clip=k,
                    phase=label,
                    frame30=i,
                    joint=ALL_NAMES[j],
                    x=round(x, 1),
                    y=round(y, 1),
                    visibility=round(v, 3),
                    presence=round(c, 3),
                    independent_delta_px=round(err, 1)
                    if np.isfinite(err) and min(other[2:]) >= 0.65
                    else "",
                    url=url,
                )
            )
            if 11 <= j <= 16:
                kept.append(ALL_NAMES[j])
        print(k, label, i, kept)
    if not any("shoulder" in r["joint"] for r in out):
        raise ValueError(k)
    return out


def main():
    if sha256(MODEL.read_bytes()).hexdigest() != MODEL_HASH:
        raise ValueError("model")
    OUT.mkdir(exist_ok=True)
    url = shield.BASE + "motion-shield.mp4"
    n, box = shield.CLIPS["shield"]
    f, h = shield.frames(url, n)
    rows = inspect(
        "chr_perfect_block",
        url,
        f,
        box,
        [
            ("prepare", 10, 20),
            ("incoming", 21, 26),
            ("deflect", 27, 35),
            ("withdraw", 36, 45),
            ("settle", 46, 57),
        ],
        shield.detect,
    )
    url = sword.DEMOS["post"][1]
    post = sword.pictures(url, 166)
    for k in ["chr_atk_sword_1h_front", "chr_atk_sword_1h_sweep"]:
        _, box, phases = sword.OBS[k]
        rows.extend(inspect(k, url, post, box, phases, sword.detector))
    with (OUT / "observations.csv").open("w", encoding="utf-8", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    (OUT / "source.json").write_text(
        json.dumps(
            dict(
                projected_grid=[566, 318],
                rate=30,
                model=MODEL_HASH,
                shield=h,
                post167=sha256(post.tobytes()).hexdigest(),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
