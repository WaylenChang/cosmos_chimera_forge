"""Assemble the local comparison page only from completed, matching receipts."""

import json
from pathlib import Path
import sys

from audit416 import ROOM, CONTROL, PRIORITY, read, stage, audit415
from focus411 import metrics, catalog

HERE = Path(__file__).resolve().parent
NAMES = ["深蹲與回正", "起身", "攀爬", "採礦", "單手斧衝刺"]
TITLES = {"climb_move": "攀爬", "run": "跑步", "idle": "待機", "pet_s": "深蹲與回正"}
PAIRS = ["match1798201614625418700", "match1798203446434231200"]


def unpack(folder, pin):
    assert read(folder, "served")["studio.js"] == pin
    assert read(folder, "catalog") == catalog
    assert read(folder, "mount") == read(stage.source.ROOM / CONTROL[0], "mount")
    for clip in read(folder, "result"):
        action = clip["name"]
        i = next(k for k, (_, n, _) in enumerate(catalog) if n == action)
        rows = clip["rows"]
        peaks, hits, pieces = metrics(i, clip)
        longest = max(
            (p[1], j, f, p[-1])
            for j, row in enumerate(rows)
            for f, p in enumerate(row["panels"])
        )
        area = min(
            (p[2], j, f)
            for j, row in enumerate(rows)
            for f, p in enumerate(row["strain"])
        )
        sleeve = [sum(map(len, row["hits"])) for row in rows]
        skirt = [sum(len(h) for _, h in row["thighs"]) for row in rows]
        inverted = [
            sum(p["opposed"] + p["reversed"] for p in row["walls"]) for row in rows
        ]
        worst = max((v[4] + v[5], j, k) for (j, k), v in pieces.items())
        jpg = folder / f"{i}.jpg"
        assert jpg.is_file()
        yield (
            action,
            dict(
                image="../" + jpg.relative_to(ROOM.parent).as_posix(),
                count=len(rows),
                peaks=[[v, -j] for v, j in peaks],
                arm=sum(sleeve),
                leg=sum(skirt),
                sleevePath=longest,
                area=area,
                worstPiece=worst,
                wall=sum(inverted),
                armFrames=sum(x > 0 for x in sleeve),
                legFrames=sum(x > 0 for x in skirt),
            ),
        )


def build(job, supplemental=()):
    assert read(job, "progress")["done"]
    pin = stage.release.digest(ROOM / "studio.js")
    folders = [ROOM / r for r in (job / "receipts.txt").read_text().splitlines()]
    for name in supplemental:
        assert name.startswith("live") and name[4:].isdigit()
        path = ROOM / name
        assert path not in folders and (path / "timing415.json").is_file()
        folders.append(path)
    current = [p for p in folders if (p / "summary416.json").exists()]
    pairs = [p for p in folders if (p / "pair415.json").exists()]
    assert len(pairs) == 1 and len(current) == 2
    sources = [
        (stage.stage414.ROOM, audit415.CONTROL, stage.source.PIN),
        (stage.source.ROOM, CONTROL, stage.PIN),
        (ROOM, [f.name for f in current], pin),
    ]
    versions = []
    for (root, names, digest), pair in zip(
        sources, PAIRS + [pairs[0].name], strict=True
    ):
        clips = dict(row for folder in names for row in unpack(root / folder, digest))
        assert set(clips) == set(PRIORITY)
        assert read(root / pair, "served")["studio.js"] == digest
        for key, i in [("chr_pet_s", 8), ("chr_climb_move", 15)]:
            path = root / pair / f"{key}-{i}.png"
            assert path.is_file()
            clips[key]["native"] = "../" + path.relative_to(ROOM.parent).as_posix()
            clips[key]["frame"] = i
        versions.append(dict(room=root.name, digest=digest, clips=clips))
    times = []
    for name in folders:
        if not (name / "timing415.json").exists():
            continue
        record = read(name, "timing415")
        assert record["served"]["studio.js"] == pin
        record["label"] = TITLES[record["clip"][4:]]
        times.append(record)
    assert {r["clip"][4:] for r in times} == set(TITLES)
    if (job / "baseline.txt").exists():
        for name in (job / "baseline.txt").read_text().splitlines():
            record = read(stage.source.ROOM / name, "timing415")
            assert record["served"]["studio.js"] == stage.PIN
            record["label"] = TITLES[record["clip"][4:]]
            times.append(record)
    times.sort(key=lambda r: r["folder"])
    for r in times:
        version = "416" if r["served"]["studio.js"] == pin else "415"
        r["label"] = version + " " + r["label"]
    info = dict(
        versions=versions,
        labels=dict(zip(PRIORITY, NAMES, strict=True)),
        times=times,
        seconds=[read(f, "versus414")["elapsed"] for f in current],
    )
    dest = ROOM / (job.name + ".html")
    source = (HERE / "review416.html").read_text(encoding="utf8")
    assert source.count("__RECEIPTS__") == 1
    dest.write_text(source.replace("__RECEIPTS__", json.dumps(info)), encoding="utf8")
    dest.with_suffix(".json").write_text(json.dumps(info, indent=1), encoding="utf8")
    print(dest)
    for key in PRIORITY:
        for version in versions:
            r = version["clips"][key]
            print(
                key,
                version["room"],
                r["arm"],
                r["leg"],
                [round(v, 2) for v, j in r["peaks"]],
                r["sleevePath"],
                r["area"],
                r["wall"],
                r["worstPiece"],
            )


if __name__ == "__main__":
    build(ROOM.parent / sys.argv[1], sys.argv[2:])
