"""Confirm exact rig and sampler agreement with the reviewed trial for each covered ID."""

from collections import Counter
import csv
import json
from functools import lru_cache
import numpy as np
from human_deformation import read
from motion430_stage import require, room, MODEL, ENTRY
import motion484_stage as original
import motion667_stage as latest


@lru_cache(maxsize=2)
def source(tag):
    p = original.STAGE.with_name("motion" + tag)
    meta = json.loads((p / (tag + ".json")).read_bytes())
    room.verify(p, False, meta, "", ENTRY)
    _, doc, arr = read(p / MODEL)
    clips = {c["name"]: c for c in doc["animations"]}
    require(len(clips) == len(doc["animations"]), "duplicate clip")
    return doc, arr, clips


def main(combined=latest):
    with (combined.OUT.parent / "motion438/register.csv").open(
        encoding="utf-8-sig"
    ) as f:
        rows = list(csv.DictReader(f))
    d, a, clips = source(combined.OUT.name[6:])
    require(
        set(clips) == {r["clip"] for r in rows} and len(rows) == 213, "combined catalog"
    )
    summary = []
    for r in sorted(rows, key=lambda x: x["study"]):
        if not r["preview"]:
            continue
        tag = r["study"]
        key = r["clip"]
        if int(tag) > int(combined.OUT.name[6:]):
            continue
        src, b, old = source(tag)
        require(src["nodes"] == d["nodes"], "node mismatch")
        for x, y in zip(src["skins"], d["skins"], strict=True):
            u, v = dict(x), dict(y)
            i, j = (
                u.pop("inverseBindMatrices", None),
                v.pop("inverseBindMatrices", None),
            )
            require(
                u == v
                and (
                    (i is None and j is None)
                    or (i is not None and j is not None and np.array_equal(b(i), a(j)))
                ),
                "bind mismatch",
            )
        before = old[key]
        after = clips[key]
        require(before["channels"] == after["channels"], key + " channels")
        for s, t in zip(before["samplers"], after["samplers"], strict=True):
            require(
                s.get("interpolation", "LINEAR") == t.get("interpolation", "LINEAR")
                and all(np.array_equal(b(s[f]), a(t[f])) for f in ("input", "output")),
                key + " curves",
            )
        views = combined.OUT.parent / ("motion" + tag) / "views"
        if tag == "580":
            views = views.parent / "original/views"
        doc = json.loads((views / (key + ".json")).read_bytes())
        require(
            doc["clip"] == key
            and len(doc["frames"]) == doc["n"]
            and len(doc["cols"]) >= 4
            and (views / (key + ".jpg")).is_file(),
            key + " capture",
        )
        summary.append(
            dict(
                clip=key,
                batch=r["batch"],
                study=tag,
                channels=len(after["channels"]),
                samples=len(doc["cols"]),
                steps=doc["n"],
            )
        )
    require(len([r for r in summary if r["batch"] != "428"]) == 55, "expansion")
    out = combined.OUT / "agreement.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    print(len(clips), len(summary), Counter(x["batch"] for x in summary))
    print(
        "Fixed steps",
        sum(r["steps"] for r in summary),
        "poses",
        sum(r["samples"] for r in summary),
    )


if __name__ == "__main__":
    main()
