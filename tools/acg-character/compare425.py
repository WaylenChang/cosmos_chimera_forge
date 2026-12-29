"""Populate the existing synchronized gait viewer and verify the shared pose history."""

import json
import sys

import numpy as np

import compare424
import stage425 as stage
from measure328 import read

BASE = stage.base.ROOM / "match1798248333028761600"


def gait(folder):
    snapshots = read(folder, "result")["snapshots"]
    assert read(folder, "mount") == read(BASE, "mount")
    for a, b in zip(snapshots, read(BASE, "result")["snapshots"], strict=True):
        assert all(a[k] == b[k] for k in ("clip", "clock", "phase", "j", "bones", "calls"))
    values = {}
    seams = read(folder, "seams423")
    for name in ("walk", "run"):
        clip = "chr_" + name
        rows = [r for r in snapshots if r["clip"] == clip]
        assert [r["j"] for r in rows] == list(range(35))
        points = np.array([[p[1] for p in r["panels"]] for r in rows]).reshape(35, 4, 21, 15, 3)
        assert np.isfinite(points).all()
        delta = 1000 * (points[:, 0, :, -1] - points[:, 2, :, -1])
        distance = np.linalg.norm(delta[:, -1], axis=1)
        width = np.abs(delta[:, :, 0])
        flare = width[:, -1] - width[:, 0]
        stats = seams[clip]
        values[name] = dict(
            tipDistanceMm=float(np.median(distance)),
            relativeWidthMm=float(np.median(flare)),
            dropMm=stats["drop"][1],
            tipMotionMm=stats["tip"][1],
            swingMm=stats["swing"][1],
            reversals=stats["reverse"],
        )
        for j in (0, 5, 6, 8, 12, 15, 16, 21, 22, 26, 34):
            assert (folder / f"{clip}-{j}.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    return values


def build(candidate):
    data, result = [], {}
    for version, note, folder in (
        ("423", "早期對照", compare424.BASE),
        ("424", "原版彎肘修正", BASE),
        ("425", "共用自然垂袖", candidate),
    ):
        for name, pin in read(folder, "served").items():
            assert stage.release.digest(folder.parent / name.replace("-astra_fit", "")) == pin
        metrics = gait(folder)
        result[version] = metrics
        labels = {k: [v["tipMotionMm"], v["swingMm"]] for k, v in metrics.items()}
        data.append([version, note, f"../{folder.parent.name}/{folder.name}", labels])
    template = (stage.base.ROOM / "compare424.html").read_text(encoding="utf8")
    start = template.index("const data=") + len("const data=")
    end = template.index(";\nconst $=", start)
    page = template[:start] + json.dumps(data, ensure_ascii=False) + template[end:]
    page = stage.replace(page, "開啟 424", "開啟 425")
    page = stage.replace(page, "19236/", "19237/")
    (stage.ROOM / "compare425.html").write_text(page, encoding="utf8")
    (candidate / "gait425.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    build(stage.ROOM / sys.argv[1])
