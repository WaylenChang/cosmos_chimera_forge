"""Verify the 822D recovery and pair the same 415 in-room handoffs."""

from pathlib import Path
import csv
import sys
from unittest.mock import patch
from motion823_stage import OUT, base, read, write
import motion822_mounted as mounted


def validate(folder, paths):
    control = read(base.OUT / "check-1798427374229/menu.json")
    assert len(paths) == 91 and all(
        (f.parent / "errors.json").exists() and not read(f.parent / "errors.json")
        for f in paths
        if f.name == "preset-90.json"
    )
    for directory in {f.parent for f in paths}:
        assert read(directory / "menu.json") == control
    results = []
    with patch.object(mounted, "OUT", folder):
        for i, path in enumerate(paths):
            data = read(path)
            assert (
                data["index"] == i and data["want"] == control["presets"][data["title"]]
            )
            first = data["rows"][0]
            assert len(first["done"]) == 3
            for j, row in enumerate(data["rows"]):
                assert row["body"] == first["body"] + j
                assert row["done"] == [v + j for v in first["done"]]
            checked = mounted.preset(path)
            assert len(checked["checks"]) == len(data["want"])
            results.append(checked)
    assert len({r["title"] for r in results}) == 91
    assert sum(len(r["checks"]) for r in results) == 415
    return results


def report(results, dest, control=None):
    rows = []
    for r in results:
        for i, z in enumerate(r["checks"]):
            v = dict(
                index=r["index"],
                title=r["title"],
                slot=i,
                source=r["want"][i],
                destination=z["clip"],
                exchange=z["exchange"],
                step=z["step"][0],
                stepBone=z["step"][1],
                stepAt=z["step"][2],
                delta=z["angularDelta"][0],
                deltaBone=z["angularDelta"][1],
                deltaAt=z["angularDelta"][2],
                hipMm=z["hipStepMm"],
                review=z["flag"],
                originReview=z["originReview"],
            )
            if control is not None:
                old = control[r["index"]]
                assert old["title"] == r["title"] and old["want"] == r["want"]
                other = old["checks"][i]
                assert other["clip"] == z["clip"]
                v.update(
                    previous=other["flag"],
                    oldStep=other["step"][0],
                    oldDelta=other["angularDelta"][0],
                )
            rows.append(v)
    dest.mkdir(exist_ok=True)
    with (dest / "handoffs.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(
        presets=len(results),
        ticks=sum(r["ticks"] for r in results),
        handoffs=len(rows),
        flags=sum(r["review"] for r in rows),
        originReview=sum(r["originReview"] for r in rows),
        maxStep=max(r["step"] for r in rows),
        maxDelta=max(r["delta"] for r in rows),
        soleStepsOver20=sum(r["soleSteps"]["above20mm"] for r in results),
    )
    if control is not None:
        summary.update(
            new=sum(r["review"] and not r["previous"] for r in rows),
            resolved=sum(not r["review"] and r["previous"] for r in rows),
        )
    write(dest / "verified.json", summary)
    print(summary)


def recovery():
    folder = base.OUT
    prior = read(folder / "combos/results.json")
    assert len(prior) == 82
    tail = folder / "check-1798428756273"
    records = validate(
        folder,
        [folder / r["receipt"] for r in prior]
        + [tail / f"preset-{i}.json" for i in range(82, 91)],
    )
    assert records[:82] == prior
    dest = folder / "combos-recovered"
    report(records, dest)
    write(dest / "results.json", records)


def finish(records):
    assert validate(OUT, [OUT / Path(r["receipt"]) for r in records]) == records
    report(records, OUT / "combos", read(base.OUT / "combos-recovered/results.json"))


if __name__ == "__main__":
    if "--control" in sys.argv:
        recovery()
    else:
        finish(read(OUT / "combos/results.json"))
