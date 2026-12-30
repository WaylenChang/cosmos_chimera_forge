"""Pair full-skin probes by clip and clock, retaining new and worsened cases."""
from collections import Counter
import json
import math
from pathlib import Path
import sys

from check_collar_handoff import BASE, require
from free_motion1229 import CLIPS
from duo1229 import PLAYER, TARGET, digest

ROOT = BASE / "review1229"


def read(folder, name):
    return json.loads((folder / (name + ".json")).read_bytes())


def compare(candidate):
    reference = ROOT / "before"
    before = read(reference, "plan")
    after = read(candidate, "plan")
    require(after["clips"] == before["clips"] == list(CLIPS), "Partial sample plan")
    require(before["served"]["studio.js"] == PLAYER, "Unexpected reference")
    require(after["served"]["studio.js"] == digest((TARGET / "studio.js").read_bytes()), "Stale player")
    result = {}
    for role in ("roen", "yeh_chengxi"):
        key = role + "-astra_fit.glb"
        require(before["served"][key] == after["served"][key], key)
        a, b = [read(d, role + "-mount") for d in (reference, candidate)]
        for field in ("catalog", "key", "role", "bones", "triangles", "layer"):
            require(a[field] == b[field], (role, field))
        require(b["outfit"]["pack"] == "original" and not b["isolate"], "Hidden equipment")
        totals, details = Counter(), {}
        for name in CLIPS:
            old, new = [read(d, role + "-" + name) for d in (reference, candidate)]
            for k in ("index", "id", "samples", "D"):
                require(old[k] == new[k], (role, name, k))
            require(b["catalog"][new["index"]] == [new["id"], name, new["D"]], new["id"])
            phases = new["samples"]
            require(len(set(phases)) == len(phases) >= 8, (role, name))
            stat, cases, wrist = Counter(), [], 0
            for phase, r, s, u, v in zip(phases, old["rows"], new["rows"],
                                        old["wrists"], new["wrists"], strict=True):
                require(len(u) == len(v) == 2, name)
                for left, right in zip(u, v):
                    delta = math.dist(left, right) * 1000
                    require(math.isfinite(delta), "Invalid hand position")
                    wrist = max(wrist, delta)
                x, y = [{k: val[0] for k, val in row.items() if not k.startswith("joint:")}
                        for row in (r, s)]
                stat.update(poses=1, before=bool(x), after=bool(y), cleared=bool(x and not y),
                            new=bool(y and not x), added_pair=bool(y.keys() - x.keys()),
                            worse=any(y[k] > x[k] for k in y.keys() & x.keys()),
                            folds_before=any(k.startswith("joint:") for k in r),
                            folds_after=any(k.startswith("joint:") for k in s))
                if x or y:
                    cases.append(dict(phase=phase, before=x, after=y))
            totals.update(stat)
            details[name] = dict(counts=dict(stat), peak_wrist_mm=round(wrist, 3), cases=cases)
            if stat["after"] or wrist > .001:
                print(role, name, stat["before"], "->", stat["after"], "peak wrist mm", round(wrist, 3))
        result[role] = dict(totals=dict(totals), clips=details)
        print(role, dict(totals))
    (candidate / "comparison.json").write_text(json.dumps(result, indent=2), encoding="utf8")


if __name__ == "__main__":
    compare(ROOT / sys.argv[1])
