"""Audit all available 412 action samples against archived full-resolution measurements."""

import argparse
import json

from PIL import Image
import numpy as np

from focus412 import PRIORITY, catalog
from measure328 import read
from perf407 import CONTROL
from stage412 import ROOM, inputs, release

REF = release.BASE / "paint326/all326v1"


def compare(path, reference, mount, mining=None):
    expected = inputs()[0]["inputs"]
    release.require(
        read(path, "mount") == mount and read(path, "catalog") == catalog, "Mount or catalog drift"
    )
    release.require(
        read(path, "served")
        == {
            "studio.js": expected["studio.js"],
            "amemori_sumiha-astra_fit.glb": expected["amemori_sumiha.glb"],
        },
        "Served inputs changed",
    )
    reports = []
    for clip in read(path, "result"):
        key = clip["name"]
        control = reference[key]
        source = REF
        if mining is not None and key == "chr_mine_pick":
            source = mining
            control = read(source, "result")[0]
            for row in control["rows"]:
                release.require(len(row.pop("rig412")) == 276 * 16, "Missing control rig")
        release.require(all(clip[k] == control[k] for k in ("id", "name", "duration")), "Action drift")
        differences = []
        retries = []
        for j, (a, b) in enumerate(zip(control["rows"], clip["rows"], strict=True)):
            release.require(set(a) | {"fit412"} == set(b), "Measurement fields changed")
            for k in a:
                if k != "fitMs" and a[k] != b[k]:
                    differences.append((j, k))
            if b["fit412"]["retry412"]:
                retries.append(j)
        name = str(next(i for i, (_, n, _) in enumerate(catalog) if n == key)) + ".jpg"
        a, b = [np.array(Image.open(p / name).convert("RGB"), dtype=np.int16) for p in (source, path)]
        delta = np.abs(b - a)
        reports.append(
            dict(
                action=key,
                reference=source.name,
                steps=len(clip["rows"]),
                differences=differences,
                retries=retries,
                sheetPixelsChanged=int(np.any(delta, axis=2).sum()),
                sheetMax=int(delta.max()),
                sheetMAE=float(delta.mean()),
            )
        )
    (path / ("matched.json" if mining is not None else "audit.json")).write_text(
        json.dumps(reports, indent=2)
    )
    print(path.name, json.dumps(reports), flush=True)
    return reports


def audit(complete=False, mining=None):
    reference = {
        c["name"]: c
        for line in (REF / "clips.jsonl").open(encoding="utf8")
        for c in json.loads(line)
        if c["name"] in PRIORITY
    }
    mount = read(release.BASE / "perf405" / CONTROL[405], "mount")
    if mining is not None:
        release.require(
            mining.parent == release.DEST and mining.name.startswith("mine412_deferred_"),
            "Expected an independent Release 326 deferred replay",
        )
        expected = {
            "studio.js": release.MANIFEST["generated"]["studio.js"],
            "amemori_sumiha-astra_fit.glb": release.MANIFEST["inputs"]["amemori_sumiha.glb"],
        }
        release.require(
            read(mining, "mount") == mount
            and read(mining, "catalog") == catalog
            and read(mining, "served") == expected,
            "Mining control drift",
        )
    reports = [
        r
        for folder in sorted(ROOM.glob("focus412_*"))
        if (folder / "review.json").is_file()
        for r in compare(folder, reference, mount, mining)
    ]
    covered = {r["action"] for r in reports}
    if complete:
        release.require(covered == set(PRIORITY), "Incomplete focus set")
    print("Measured", sum(r["steps"] for r in reports), "pending", sorted(set(PRIORITY) - covered))
    release.require(reports and all(not r["differences"] for r in reports), "Measured motion differs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mining-control", help="Deferred 326 receipt folder name. The default is the original archive."
    )
    name = parser.parse_args().mining_control
    audit(complete=bool(name), mining=release.DEST / name if name else None)
