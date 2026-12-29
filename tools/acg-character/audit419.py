"""Run mounted, dressed fixed steps first. Time live viewer ticks separately."""

import json
import sys

import audit415
import audit416
import stage419 as stage
import time415
from focus411 import catalog
from measure328 import read
from probe416 import evaluate

ROOM = stage.ROOM
BASELINES = [
    "focus415_1798205893237698600",
    "focus415_1798205476501201200",
    "control416_1798206283946371800",
]
PRIORITY = ["chr_getup", "chr_atk_axe_1h_dash"]


def report(folder):
    ref = {}
    for name in BASELINES:
        p = stage.base.ROOM / name
        assert read(p, "served")["studio.js"] == stage.PIN
        assert read(p, "mount") == read(folder, "mount")
        assert read(p, "catalog") == read(folder, "catalog") == catalog
        ref.update({c["name"]: c for c in read(p, "result")})
    assert read(folder, "served")["studio.js"] == stage.release.digest(
        ROOM / "studio.js"
    )
    clips = read(folder, "result")
    summary = audit416.paths(clips, folder, ref)
    for c in clips:
        i = next(i for i, (_, name, _) in enumerate(catalog) if name == c["name"])
        (folder / f"vs415-{i}.json").replace(folder / f"vs416-{i}.json")
        summary[c["name"]]["widthMin"] = min(
            t[0] for r in c["rows"] for t in r["strain"]
        )
    (folder / "summary419.json").write_text(json.dumps(summary, indent=2))
    return folder


def audit(names):
    audit415.stage = stage
    if names == ["chr_walk"]:
        return report(evaluate({"chr_walk": None}, stage, False))
    return report(ROOM / audit415.run(names)["current"])


def live(name):
    stage.check()
    folder = (
        time415.measure(ROOM, name, 20000, 96)
        if "chr_" + name in PRIORITY
        else audit416.measure(ROOM, name)
    )
    assert read(folder, "served")["studio.js"] == stage.release.digest(
        ROOM / "studio.js"
    )
    return folder


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "live":
        for name in args[1:] or [k[4:] for k in PRIORITY]:
            live(name)
    elif args and args[0] == "report":
        for name in args[1:]:
            report(ROOM / name)
    else:
        audit(["chr_" + name for name in args] or PRIORITY)
