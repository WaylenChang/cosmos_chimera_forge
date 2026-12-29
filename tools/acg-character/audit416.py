"""Compare the final skinned walls and contacts on identical playback histories."""

import collections
import json
import sys
from unittest.mock import patch

import audit415
import check415
import stage416 as stage
import time415
from focus411 import PRIORITY, catalog, metrics, compare
from measure328 import read
from view415 import shot

ROOM = stage.ROOM
CONTROL = ["focus415_1798203474692578300", "focus415_1798203818623381300"]


def paths(clips, folder, control):
    data = {}
    for clip in clips:
        name = clip["name"]
        idx = next(i for i, (_, n, _) in enumerate(catalog) if name == n)
        values, hits, pieces = metrics(idx, clip)
        rows = clip["rows"]
        data[name] = dict(
            peaks=values,
            poses=len(rows),
            arm=sum(sum(map(len, r["hits"])) for r in rows),
            leg=sum(sum(len(h) for k, h in r["thighs"]) for r in rows),
            sleeveLength=max(q[1] for r in rows for q in r["panels"]),
            area=[fn(q[2] for r in rows for q in r["strain"]) for fn in (min, max)],
            wall=sum(q["opposed"] + q["reversed"] for r in rows for q in r["walls"]),
            gauge=max(q[4] for r in rows for q in r["panels"]),
        )
        if name in control:
            old = metrics(idx, control[name])
            delta = compare(old, (values, hits, pieces))

            def count(entries):
                return collections.Counter((j, k, limb) for j, k, limb, *_ in entries)

            before, after = count(old[1]), count(hits)
            delta["newPieces"] = sorted(set(after) - set(before))
            delta["increases"] = sorted(
                [(v, *key) for key, v in (after - before).items()], reverse=True
            )
            for k, label in [
                (4, "inverted"),
                (5, "opposed"),
                (9, "extension"),
                (10, "compression"),
                (11, "width"),
            ]:
                delta[label] = sorted(
                    [
                        (p[k] - old[2][key][k], *key)
                        for key, p in pieces.items()
                        if p[k] > old[2][key][k] + 0.001
                    ],
                    reverse=True,
                )
            (folder / f"vs415-{idx}.json").write_text(json.dumps(delta, indent=1))
            data[name].update(
                newlyAffected=len(delta["newPieces"]), worst=delta["increases"][:3]
            )
        print(
            name,
            [round(v, 2) for v, j in values],
            {k: v for k, v in data[name].items() if k != "peaks"},
            flush=True,
        )
    return data


def report(folder):
    controls = {}
    for name in CONTROL:
        path = stage.source.ROOM / name
        assert read(path, "served")["studio.js"] == stage.PIN
        assert (
            read(path, "mount") == read(folder, "mount")
            and read(path, "catalog") == catalog
        )
        controls.update({c["name"]: c for c in read(path, "result")})
    assert read(folder, "catalog") == catalog
    summary = paths(read(folder, "result"), folder, controls)
    (folder / "summary416.json").write_text(json.dumps(summary, indent=1))
    return summary


def audit(names):
    # Use the same 414 reference selection and deferred draw as the 415 survey.
    audit415.stage = stage
    result = audit415.run(names)
    folder = ROOM / result["current"]
    assert read(folder, "served")["studio.js"] == stage.release.digest(
        ROOM / "studio.js"
    )
    report(folder)
    return folder


def paired():
    folder = shot(ROOM, [["pet_s", 8], ["climb_move", 15]])
    check415.compare(folder)
    check415.ROOM = ROOM
    check415.remount()
    return folder


def measure(room, name):
    if name in (
        "climb_move",
        "run",
        "idle",
        "walk",
        "mine_pick",
        "craft_forge",
        "climb_idle",
    ):
        return time415.measure(room, name, 20000, 96)
    # Only a subset of the catalog can be selected via the gait query string.
    # Ask the existing room selector before starting the unchanged warm-up.
    from measure328 import run

    def select(candidate, parity, room, strip, script):
        def edit(code, probe, out):
            code = script(code, probe, out)
            check = " if(process.env.DENSE&&await ev("
            assert code.count(check) == 1
            target = json.dumps("chr_" + name)
            expression = f"""(()=>{{
              const id=[...asset.actualClips].find(([,c])=>c.name==={target})?.[0];
              if(!id)throw Error('Unknown requested motion');
              selectMotion(id);
              return views[0].clip.name;
            }})()"""
            return code.replace(
                check, " await ev(" + json.dumps(expression) + ");" + check
            )

        return run(candidate, parity, room, strip, edit)

    with patch.object(time415, "run", select):
        return time415.measure(room, name, 20000, 96)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "report":
        for name in args[1:]:
            report(ROOM / name)
    elif args and args[0] == "live":
        stage.check(live=True)
        for name in args[1:]:
            measure(ROOM, name)
    elif args == ["pair"]:
        stage.check(live=True)
        paired()
    else:
        audit(PRIORITY[1:] if args == ["more"] else PRIORITY[:1])
