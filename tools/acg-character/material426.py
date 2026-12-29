"""Summarize 426 in material space. Keep the individual pose and wall regressions."""

import json
import sys
import numpy as np
from measure328 import read
import stage426 as stage

REFERENCE = "review425_1798250108975278600"


def receipts(room, job):
    for line in (room.parent / job / "receipts.txt").read_text().splitlines():
        yield room / line


def clips(room, job):
    data = {}
    pin = stage.release.digest(room / "studio.js")
    for folder in receipts(room, job):
        if not folder.name.startswith("control416_"):
            continue
        assert read(folder, "served")["studio.js"] == pin
        for clip in read(folder, "result"):
            data[clip["name"]] = clip["rows"]
    return data


def measure(rows):
    length = np.array([[q[1] for q in r["panels"]] for r in rows])
    rim = np.array([[q[0] for q in r["panels"]] for r in rows])
    area = np.array([[q["areaPct"] for q in r["walls"]] for r in rows])
    width = np.array([[q[1] for q in r["strain"]] for r in rows])
    flags = np.array([[q["opposed"] + q["reversed"] for q in r["walls"]] for r in rows])
    assert length.shape == area.shape == flags.shape == (len(rows), 4)
    assert all(q["count"] == 4480 for row in rows for q in row["walls"])
    return dict(
        lengthMm=length, rimMm=rim, areaPct=area, widthMm=width, wallFlags=flags
    )


def compare(old, new):
    assert [r["t"] for r in old] == [r["t"] for r in new]
    baseline, trial = measure(old), measure(new)
    output = {}
    for key, a in baseline.items():
        b = trial[key]

        def stats(x):
            return dict(
                meanAbs=float(abs(x).mean()),
                maxAbs=float(abs(x).max()),
                peakIndex=np.unravel_index(abs(x).argmax(), x.shape),
                minimum=float(x.min()),
                maximum=float(x.max()),
                total=float(x.sum()),
            )

        changes = abs(b) - abs(a)
        output[key] = dict(
            before=stats(a),
            after=stats(b),
            increases=sorted(
                (
                    (float(changes[j, k]), int(j), int(k))
                    for j, k in np.argwhere(changes > 0.001)
                ),
                reverse=True,
            ),
        )
        print(
            key,
            *(round(v, 2) for x in (a, b) for v in (abs(x).mean(), abs(x).max())),
            "worst",
            output[key]["increases"][:1],
        )
    return output


if __name__ == "__main__":
    old = clips(stage.base.ROOM, REFERENCE)
    job = sys.argv[1]
    results = {}
    for name, rows in clips(stage.ROOM, job).items():
        print(name, len(rows))
        results[name] = compare(old[name], rows)
    assert set(results) == set(old) and sum(map(len, old.values())) == 149
    progress = read(stage.ROOM.parent / job, "progress")
    assert progress["done"]
    assert not (stage.ROOM.parent / job / "alarm.txt").exists()
    expected = read(stage.ROOM, "426")["inputs"]
    timing = {}
    seen = 0
    for folder in receipts(stage.ROOM, job):
        for name, digest in read(folder, "served").items():
            assert expected[name.replace("-astra_fit", "")] == digest
        if folder.name.startswith("live"):
            t = read(folder, "timing415")
            timing[t["clip"]] = t
            print(
                t["clip"],
                t["passed"],
                t["frames"],
                t["fps"],
                t["p95"],
                t["worst"],
                t["start"],
                t["end"],
            )
        if (folder / "seams423.json").exists():
            assert read(folder, "load_changes") == []
            record = read(folder, "result")
            seen += len(record["snapshots"])
            for name, m in read(folder, "seams423").items():
                print(
                    name,
                    "reverse",
                    m["reverse"],
                    "gap",
                    max(m["gapMaxMm"]),
                    "wraps",
                    m["wraps"],
                )
        if folder.name.startswith("match") and not (folder / "seams423.json").exists():
            base = stage.base.ROOM / "match1798250433826108100"
            assert read(folder, "result")["summary"] == read(base, "result")["summary"]
    assert seen == 170 and set(timing) == set(old)
    (stage.ROOM.parent / job / "material426.json").write_text(
        json.dumps(results, default=int, indent=1)
    )
