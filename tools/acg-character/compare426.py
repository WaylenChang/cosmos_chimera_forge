"""Populate the existing synchronized gait viewer and verify the shared pose history."""

import json
import sys

import numpy as np

import stage426 as stage
from measure328 import read

BASE = stage.base.ROOM / "match1798250111223672100"


def gait(folder):
    snapshots = read(folder, "result")["snapshots"]
    assert read(folder, "mount") == read(BASE, "mount")
    for a, b in zip(snapshots, read(BASE, "result")["snapshots"], strict=True):
        assert all(
            a[k] == b[k] for k in ("clip", "clock", "phase", "j", "bones", "calls")
        )
    values = {}
    seams = read(folder, "seams423")
    for name in ("walk", "run"):
        clip = "chr_" + name
        rows = [r for r in snapshots if r["clip"] == clip]
        assert [r["j"] for r in rows] == list(range(35))
        points = np.array([[p[1] for p in r["panels"]] for r in rows]).reshape(
            35, 4, 21, 15, 3
        )
        assert np.isfinite(points).all()
        delta = 1000 * (points[:, 0, :, -1] - points[:, 2, :, -1])
        distance = np.linalg.norm(delta[:, -1], axis=1)
        width = np.abs(delta[:, :, 0])
        flare = width[:, -1] - width[:, 0]
        gap = 1000 * np.linalg.norm(points[:, ::2] - points[:, 1::2], axis=-1)
        assert np.max(gap[:, :, -1]) < 0.001
        stats = seams[clip]
        values[name] = dict(
            openingMm=np.percentile(gap[:, :, 16, -1], [5, 50, 95]).tolist(),
            lowerBandMm=np.percentile(gap[:, :, 14:19, 10:], [5, 50, 95]).tolist(),
            tipDistanceMm=float(np.median(distance)),
            relativeWidthMm=float(np.median(flare)),
            dropMm=stats["drop"][1],
            tipMotionMm=stats["tip"][1],
            swingMm=stats["swing"][1],
            reversals=stats["reverse"],
        )
        for j in (0, 5, 6, 8, 12, 15, 16, 21, 22, 26, 34):
            assert (
                (folder / f"{clip}-{j}.png")
                .read_bytes()
                .startswith(b"\x89PNG\r\n\x1a\n")
            )
    return values


def build(candidate):
    data, result = [], {}
    for version, note, folder in (
        ("425", "自然垂袖基準", BASE),
        ("426", "裁片長度與開合", candidate),
    ):
        for name, pin in read(folder, "served").items():
            assert (
                stage.release.digest(folder.parent / name.replace("-astra_fit", ""))
                == pin
            )
        metrics = gait(folder)
        result[version] = metrics
        labels = {k: [v["openingMm"][1], v["dropMm"]] for k, v in metrics.items()}
        data.append([version, note, f"../{folder.parent.name}/{folder.name}", labels])
    template = (stage.base.ROOM / "compare425.html").read_text(encoding="utf8")
    for old, new in [
        ("repeat(3,", "repeat(2,"),
        ("三欄", "兩欄"),
        ("三個視角", "兩個視角"),
        ("袖尖與裙擺", "垂袖開合"),
        (
            "袖尖變形扣除平移與旋轉，裙擺位移以各裙片腰點為基準。",
            "開合量取兩片布在第 32 排外緣的直線距離，底縫保持閉合。",
        ),
        ("袖尖變形", "下擺開合"),
        ("裙擺位移", "垂落高度"),
    ]:
        assert old in template
        template = template.replace(old, new)
    start = template.index("const data=") + len("const data=")
    end = template.index(";\nconst $=", start)
    page = template[:start] + json.dumps(data, ensure_ascii=False) + template[end:]
    page = stage.replace(page, "開啟 425", "開啟 426")
    page = stage.replace(page, "19237/", "19238/")
    (stage.ROOM / "compare426.html").write_text(page, encoding="utf8")
    (candidate / "gait426.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    build(stage.ROOM / sys.argv[1])
