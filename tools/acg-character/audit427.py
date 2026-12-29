"""Compare the original two draw ranges with the single painted sleeve surface."""

import sys
from collections import Counter
from unittest.mock import patch
import json
import numpy as np
import probe416
import survey315
import stage427
from measure328 import read

BASE = stage427.base.ROOM
CONTROLS = [
    "control416_1798253153296746900",
    "control416_1798253226791374200",
    "control416_1798253259607721500",
]


def capture(actions):
    src = survey315.probe()
    assert src.count("for(const geo of [q.geo,q.binding])") == 2
    src = src.replace(
        "for(const geo of [q.geo,q.binding])",
        "for(const geo of new Set([q.geo,q.binding]))",
    )
    with patch.object(survey315, "probe", return_value=src):
        return probe416.evaluate(
            {"chr_" + name: [] for name in actions}, stage427, False
        )


def contacts(row):
    return Counter((f, *hit) for f, hits in enumerate(row["hits"]) for hit in hits)


def compare(folder):
    refs = {}
    for name in CONTROLS:
        f = BASE / name
        assert read(f, "served")["studio.js"] == stage427.PIN
        assert read(f, "mount") == read(folder, "mount") and read(f, "catalog") == read(
            folder, "catalog"
        )
        refs.update({c["name"]: c for c in read(f, "result")})
    assert (
        read(folder, "served")["amemori_sumiha-astra_fit.glb"]
        == read(BASE / CONTROLS[0], "served")["amemori_sumiha-astra_fit.glb"]
    )
    out = {}
    for clip in read(folder, "result"):
        name = clip["name"]
        ref = refs[name]
        assert all(clip[k] == ref[k] for k in ["id", "duration"])
        added = []
        removed = []
        allhits = []
        for i, (u, v) in enumerate(zip(ref["rows"], clip["rows"], strict=True)):
            assert u["t"] == v["t"]
            before, after = map(contacts, [u, v])
            added.extend((i, *hit) for hit in (after - before).elements())
            removed.extend((i, *hit) for hit in (before - after).elements())
            allhits.extend((i, *hit) for hit in after.elements())

        def metrics(c):
            w = [wall for r in c["rows"] for wall in r["walls"]]
            return dict(
                arm=sum(sum(contacts(r).values()) for r in c["rows"]),
                area=float(np.mean([abs(row["areaPct"]) for row in w])),
                flags=sum(x["reversed"] + x["opposed"] for x in w),
            )

        old, new = metrics(ref), metrics(clip)
        print(
            name,
            len(clip["rows"]),
            old,
            new,
            "added",
            len(added),
            "removed",
            len(removed),
            flush=True,
        )
        print(
            "added by step",
            sorted(Counter(a[0] for a in added).items()),
            "by limb",
            Counter(a[2] for a in added),
            "columns",
            Counter(a[4] // 5 for a in added),
        )
        out[name] = dict(
            control=old, candidate=new, added=added, removed=removed, hits=allhits
        )
    (folder / "contacts427.json").write_text(json.dumps(out))
    return out


if __name__ == "__main__":
    compare(
        stage427.ROOM / sys.argv[1]
        if sys.argv[1].startswith("control416_")
        else capture(sys.argv[1:])
    )
