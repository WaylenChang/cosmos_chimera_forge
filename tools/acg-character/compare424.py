"""Compare final skinned material at matched bone and clock samples."""

import sys
import json
from pathlib import Path
import numpy as np
import stage424 as stage
import trace420
from measure328 import read

ROOT = stage.ROOM.parent
TARGET = ROOT / "perf414/match1798247297357928800"
BASE = ROOT / "cloth423/match1798224661162761200"


def motion(folder):
    rows = read(folder, "result")["snapshots"]
    assert read(folder, "mount") == read(TARGET, "mount")
    for a, b in zip(read(TARGET, "result")["snapshots"], rows, strict=True):
        assert all(a[k] == b[k] for k in ("clip", "clock", "phase", "j", "bones"))
        assert a["calls"] + (0 if folder == TARGET else 2) == b["calls"]
    for name in ("chr_walk", "chr_run"):
        clip = [x for x in rows if x["clip"] == name]
        p = np.array([[q[1] for q in r["panels"]] for r in clip]).reshape(
            -1, 4, 21, 15, 3
        )
        sep = 1000 * np.linalg.norm(p[:, 0, -1, -1] - p[:, 2, -1, -1], axis=-1)
        m = trace420.metrics(clip)
        print(
            folder.name,
            name,
            "spacing",
            np.percentile(sep, [0, 50, 100]).round(1),
            "lip flips",
            m["reverse"],
            {
                k: m[k][1]
                for k in (
                    "drop",
                    "lip",
                    "lip_bend",
                    "tip",
                    "free",
                    "swing",
                    "skirt_bend",
                    "jump",
                )
            },
        )


def contact(folder):
    for clip in read(folder, "result"):
        rows = clip["rows"]
        print(clip["name"], "arm leg wall length")
        for r in rows:
            print(
                round(r["t"] * 30),
                sum(map(len, r["hits"])),
                sum(len(x) for k, x in r["thighs"]),
                sum(x["reversed"] + x["opposed"] for x in r["walls"]),
                [round(x[1], 1) for x in r["panels"]],
            )


def build(folder):
    from PIL import Image

    data = []
    for label, note, d in (
        ("414", "動態參考", TARGET),
        ("423", "調整前", BASE),
        ("424", "彎肘垂袖", folder),
    ):
        for name, pin in read(d, "served").items():
            assert (
                stage.release.digest(d.parent / name.replace("-astra_fit", "")) == pin
            )
        motion(d)
        rows = read(d, "result")["snapshots"]
        values = {}
        for action in ("walk", "run"):
            clip = [x for x in rows if x["clip"] == "chr_" + action]
            assert [x["j"] for x in clip] == list(range(35))
            for n in (0, 5, 6, 8, 12, 15, 16, 21, 22, 26, 34):
                with Image.open(d / f"chr_{action}-{n}.png") as im:
                    assert im.getbbox() and im.getbbox()[3] - im.getbbox()[1] > 200
            stats = trace420.metrics(clip)
            values[action] = [stats["tip"][1], stats["swing"][1]]
        data.append([label, note, "../" + d.parent.name + "/" + d.name, values])
    page = Path(__file__).with_name("compare420.html").read_text(encoding="utf8")
    for old, new in [
        ("開啟 420", "開啟 424"),
        ("19232/", "19236/"),
        ('value="atk_axe_1h_dash">單手斧衝刺', 'value="run">跑步'),
        ('value="getup">起身', 'value="walk">走路'),
        ("(name==='getup'?33:30)", "34"),
        ('value="4" step="1"', 'value="1" step="1"'),
        (
            "該動作首輪的逐步中位數，包含回到起點的一步",
            "每段 35 個姿勢的逐步中位數，含循環銜接",
        ),
        ("DATA420", json.dumps(data, ensure_ascii=False)),
    ]:
        assert page.count(old) == 1, old
        page = page.replace(old, new)
    (stage.ROOM / "compare424.html").write_text(page, encoding="utf8")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--build"]:
        build(stage.ROOM / sys.argv[2])
        sys.exit()
    for d in sys.argv[1:]:
        p = {"414": TARGET, "423": BASE}.get(d, stage.ROOM / d)
        (motion if p.name.startswith("match") else contact)(p)
