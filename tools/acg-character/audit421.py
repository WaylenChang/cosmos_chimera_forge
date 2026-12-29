"""Compare the 421 viewer against the matching 420 controls and 414 references."""

import json
import sys
import audit415
import audit416
import check419
import stage421 as stage
import time415
import trace420
from measure328 import read
from probe416 import evaluate

ROOM = stage.ROOM
PRIORITY = ["chr_getup", "chr_atk_axe_1h_dash"]
CONTROLS = [
    "focus415_1798221904610982400",
    "focus415_1798221994428232200",
    "control416_1798221958927956700",
]


def wall_deltas(folder, clips, ref):
    def flags(row):
        return [w["opposed"] + w["reversed"] for w in row["walls"]]

    changes = {}
    for clip in clips:
        name = clip["name"]
        pairs = zip(ref[name]["rows"], clip["rows"], strict=True)
        changes[name] = [
            (v - u, j, k, u, v)
            for j, (before, after) in enumerate(pairs)
            for k, (u, v) in enumerate(zip(flags(before), flags(after), strict=True))
            if v > u
        ]
    data = dict(columns=["added", "step", "wallIndex", "420", str(stage.VERSION)], increases=changes)
    (folder / "wall-deltas421.json").write_text(json.dumps(data, indent=1))


def report(folder):
    ref = {}
    for name in CONTROLS:
        control = stage.base.ROOM / name
        assert read(control, "mount") == read(folder, "mount")
        assert read(control, "catalog") == read(folder, "catalog")
        assert read(control, "served")["studio.js"] == stage.PIN
        ref.update({c["name"]: c for c in read(control, "result")})
    clips = read(folder, "result")
    for c in clips:
        assert [r["t"] for r in c["rows"]] == [r["t"] for r in ref[c["name"]]["rows"]]
    wall_deltas(folder, clips, ref)
    result = audit416.paths(clips, folder, ref)
    for c in clips:
        name = c["name"]
        i = next(i for i, (_, n, _) in enumerate(audit415.catalog) if n == name)
        (folder / f"vs415-{i}.json").replace(folder / f"vs420-{i}.json")
        result[name]["widthMin"] = min(x[0] for r in c["rows"] for x in r["strain"])
        result[name]["widthMax"] = max(x[1] for r in c["rows"] for x in r["strain"])
    (folder / "summary421.json").write_text(json.dumps(result, indent=2))
    return folder


def audit(names):
    audit415.stage = stage
    if names == ["chr_walk"]:
        return report(evaluate({"chr_walk": None}, stage, False))
    return report(ROOM / audit415.run(names)["current"])


def live(name):
    folder = time415.measure(ROOM, name, 20000, 96)
    assert read(folder, "served")["studio.js"] == stage.release.digest(
        ROOM / "studio.js"
    )
    return folder


def pair():
    folder = trace420.capture(stage)
    trace420.report(folder)
    ref = stage.base.ROOM / "match1798221778911625300"
    target = stage.stage414.ROOM / "match1798219779164349300"
    for control in (ref, target):
        assert read(control, "mount") == read(folder, "mount")
        assert read(control, "served")["studio.js"] == stage.release.digest(
            control.parent / "studio.js"
        )
        a, b = [read(d, "result")["snapshots"] for d in (control, folder)]
        assert len(a) == len(b) == 65
        for x, y in zip(a, b, strict=True):
            for key in ("clip", "j", "clock", "phase", "bones"):
                assert x[key] == y[key], (key, x["clip"], x["j"])
            assert [s[0] for s in x["geometry"]] == [
                s[0]
                for s in y["geometry"]
                if control == ref or not s[0].startswith("Pleat_inset419_")
            ]
            assert y["calls"] == x["calls"] + (0 if control == ref else 2)
    assert max(m["err"] for y in b for m in y["insets"]) < 1e-6
    print("Clocks, poses, calls and insets matched across both wraps", flush=True)
    return folder


if __name__ == "__main__":
    stage.check()
    for item in sys.argv[1:] or ["priority"]:
        if item == "priority":
            audit(PRIORITY)
        elif item == "walk":
            audit(["chr_walk"])
        elif item == "pair":
            pair()
        elif item == "remount":
            check419.stage = stage
            print(check419.remount())
        elif item.startswith("live-"):
            live(item[5:])
        else:
            report(ROOM / item)
