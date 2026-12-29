"""Compare final skinned crown sampling, pins and motion against 427."""

import sys
import numpy as np
from measure328 import read
import stage428
from PIL import Image


def compare(old, new):
    assert read(old, "mount") == read(new, "mount")
    for folder, stage in [(old, stage428.base), (new, stage428)]:
        assert read(folder, "served")["studio.js"] == stage.release.digest(
            stage.ROOM / "studio.js"
        )
    a, b = [read(p, "result")["snapshots"] for p in (old, new)]
    for before, r in zip(a, b, strict=True):
        assert all(before[k] == r[k] for k in ("clip", "j", "bones", "phase", "joints"))
    x, y = [
        np.array([[p["grid"] for p in s["panels"]] for s in rows]) * 1000
        for rows in (a, b)
    ]
    assert np.array_equal(x[:, :, :16, 0], y[:, :, :16, 0])
    assert np.array_equal(x[:, :, :, -3:-1], y[:, :, :, -3:-1])
    for before, r in zip(a, b, strict=True):
        assert before["hits"] == r["hits"], (before["clip"], before["j"])
    print(
        "pin, cuff max delta mm",
        np.max(abs(x[:, :, :16, 0] - y[:, :, :16, 0])),
        np.max(abs(x[:, :, :, -3:-1] - y[:, :, :, -3:-1])),
    )
    for rows, data in [(a, x), (b, y)]:
        for clip in dict.fromkeys(r["clip"] for r in rows):
            ids = [i for i, r in enumerate(rows) if r["clip"] == clip]
            d = np.linalg.norm(data[ids, ::2, 0, 3] - data[ids, ::2, 0, 0], axis=-1)
            hits = [
                (rows[i]["j"], f, len(h))
                for i in ids
                for f, h in enumerate(rows[i]["hits"])
                if h
            ]
            print(
                clip,
                len(ids),
                "crown 0-3 mm median/max",
                np.round([np.median(d), d.max()], 2),
                "hits",
                hits[:12],
                sum(h[-1] for h in hits),
            )
    sheet = Image.new("RGB", (1136, 880))
    for j, name in enumerate(["000_chr_walk_0.png", "040_chr_run_5.png"]):
        for i, p in enumerate((old, new)):
            sheet.paste(Image.open(p / name).crop((0, 0, 568, 440)), (568 * i, 440 * j))
    sheet.save(new / "shoulders.png")


if __name__ == "__main__":
    compare(stage428.base.ROOM / sys.argv[1], stage428.ROOM / sys.argv[2])
