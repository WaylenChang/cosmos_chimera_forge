"""Review the original silent reference at frame level. Retain only projected landmarks and provenance."""

import json
import csv
import sys
from hashlib import sha256
import numpy as np
import motion444_video as clip

OUT = clip.OUT.with_name("motion771")
KEY = "chr_atk_sword_1h_front"


def run():
    _, box, phases = clip.OBS[KEY]
    url = clip.DEMOS["post"][1]
    frames = clip.pictures(url, 166)
    pins = json.loads((OUT.parent / "motion649/source.json").read_bytes())
    assert sha256(frames.tobytes()).hexdigest() == pins["post167"]
    assert sha256(clip.MODEL.read_bytes()).hexdigest() == pins["model"]
    if "--inspect" in sys.argv:
        import base64

        tiles = [
            frames[i, 90:302, 180:380]
            for i in (13, 20, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 35, 38, 41)
        ]
        sheet = np.vstack(
            [np.hstack(tiles[i : i + 4]) for i in range(0, len(tiles), 4)]
        )
        print(
            base64.b64encode(clip.cv2.imencode(".jpg", sheet[:, :, ::-1])[1]).decode()
        )
        return
    OUT.mkdir(exist_ok=True)
    # A detector ensemble provides screen observations only. Do not infer depth or assign occluded wrists.
    passes = [
        clip.detector(frames[:61], roi, tracking)
        for roi in (box, (155, 53, 401, 318), (190, 80, 363, 308))
        for tracking in [True, False]
    ]
    rows = []
    for i in range(4, 61):
        for j in clip.CORE:
            candidates = np.array([p[i, j] for p in passes])
            mask = np.isfinite(candidates).all(1) & (candidates[:, 2:].min(1) >= 0.65)
            if not mask.any():
                continue
            points = candidates[mask, :2]
            med = np.median(points, 0)
            valid = np.linalg.norm(points - med, axis=1) <= 9
            if sum(valid) < 2:
                continue
            used = points[valid]
            x, y = np.median(used, axis=0)
            if not (box[0] <= x <= box[2] and box[1] <= y <= box[3]):
                continue
            subset = np.flatnonzero(mask)[valid]
            rows.append(
                dict(
                    frame=i,
                    phase=next(b for b, low, high in phases if low <= i <= high),
                    joint=clip.ALL_NAMES[j],
                    x=round(x, 2),
                    y=round(y, 2),
                    votes=len(used),
                    separate=bool(len(set(subset % 2)) == 2),
                    spread=round(np.linalg.norm(used - [x, y], axis=1).max(), 2),
                )
            )
    with (OUT / "observations.csv").open("w", newline="") as fd:
        w = csv.DictWriter(fd, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    info = dict(
        video=url,
        clip=KEY,
        model=pins["model"],
        rgb_sha256=pins["post167"],
        canvas=[566, 318],
        rate=30,
        observed=[4, 60],
        target="post ahead, screen right",
        source_split=28,
        rows=len(rows),
    )
    (OUT / "reference.json").write_text(json.dumps(info, indent=2))
    print(info)
    for i in range(20, 39):
        print(
            i,
            [
                (r["joint"], r["x"], r["y"], r["votes"])
                for r in rows
                if r["frame"] == i
                and r["joint"].startswith("right_")
                and r["joint"].endswith(("shoulder", "elbow", "wrist"))
            ],
        )


if __name__ == "__main__":
    run()
