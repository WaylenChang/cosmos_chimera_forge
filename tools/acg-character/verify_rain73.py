"""Check the local Amemori 72 and 73 handoff without writing to Art."""
import argparse
from base64 import b64decode
import json
from pathlib import Path
import subprocess

from verify_rain71 import (BASE, MODEL, ROUTE, SUBJECT, check_live, check_model,
                           check_parts, digest, glb, load, require)

PINS = Path(__file__).with_name("rain73.json")
DENSE = {75, 86, 94, 103, 120, 137, 158}
CLOTH = DENSE - {103} | {69, 83, 92, 115}
LAPELS = {"Lapel", "Lapel.001", "Lacquer braid", "Lacquer braid.001"}
GROUPS = {
    "sleeve": ("Left sleeve", "Right sleeve"),
    "skirt": ("Red skirt", "Over skirt"),
    "glove": ("Left glove", "Right glove"),
    "boot": ("Left boot", "Right boot"),
}
for pair in ("Left sleeve/Right sleeve", "Left sleeve/Over skirt",
             "Right sleeve/Over skirt", "Over skirt/Red skirt"):
    GROUPS[pair] = (pair,)


def phases(i, study):
    if i not in DENSE:
        return {"0.4"}
    return {str(k / 10) for k in range(1, 10)} | {"0", "1" if study == 72 else "0.99"}


def rows(path, catalog, study=73, cloth=False):
    expected = {(i, t) for i in (CLOTH if cloth else range(len(catalog))) for t in phases(i, study)}
    records = {}
    with path.open(encoding="utf-8-sig") as stream:
        for line in stream:
            i, *name, t, record = json.loads(line)
            key = (i, t)
            require(key in expected and key not in records, f"{path}: extra or duplicate {key}")
            require(name == ([] if cloth else [catalog[i][1]]), f"{path}: action drift {i}")
            records[key] = record
    require(records.keys() == expected, f"{path}: missing samples {sorted(expected - records.keys())[:5]}")
    return records


def compare(before, after):
    require(before and before.keys() == after.keys(), "Unpaired samples")
    for label, fields in GROUPS.items():
        def totals(data):
            result = {}
            for key, row in data.items():
                require(all(type(row.get(f)) is int and row[f] >= 0 for f in fields),
                        f"Invalid or missing {label} counts at {key}")
                result[key] = sum(row[f] for f in fields)
            return result
        a, b = totals(before), totals(after)
        yield (label, sum(v > 0 for v in a.values()), sum(v > 0 for v in b.values()),
               sum(not a[k] and b[k] > 0 for k in a), sum(b[k] > a[k] for k in a),
               sum(a.values()), sum(b.values()))


def check_frames(control, trial, name, i):
    for data in (control, trial):
        require(data["name"] == name and set(data["frames"]) == phases(i, 73), f"Pose grid {i}")
    for t, frame in control["frames"].items():
        bones = b64decode(frame["bones"], validate=True)
        other = b64decode(trial["frames"][t]["bones"], validate=True)
        require(len(bones) >= 276 * 64 and len(bones) % 64 == 0 and bones == other,
                f"Matrix mismatch {name} at {t}")


def check_attributes(model):
    for mesh in model["meshes"]:
        for p in mesh["primitives"]:
            attrs = p["attributes"]
            n = model["accessors"][attrs["POSITION"]]["count"]
            for stream in (attrs, *p.get("targets", [])):
                for key, idx in stream.items():
                    require(model["accessors"][idx]["count"] == n, f"{mesh.get('name')} {key} length")


def verify(study, matrices=False, summary=True):
    pins = load(PINS)
    stage = BASE / f"rain{study}"
    for name, expected in pins[str(study)].items():
        require(digest(stage / name) == expected, f"Study {study} drift: {name}")
    base = BASE / "release-63c" / MODEL
    require(digest(base) == digest(stage / "base.glb"), "63c base mismatch")
    candidate = glb(stage / MODEL)
    require(len(candidate[0]["skins"][0]["joints"]) == 276, "Skeleton drift")
    check_attributes(candidate[0])
    owners = check_model(glb(base), candidate)
    check_parts(load(stage / "groups.json"), owners)
    require(len(candidate[0]["animations"]) == 158, "Animation count")
    expected = {ROUTE: digest(stage / MODEL), "studio.js": digest(stage / "studio.js")}
    for run in (("confirmed",) if study == 72 else ("soft", "final")):
        require(load(stage / run / "served.json") == expected, f"Stale receipt {run}")
    catalog = load(stage / ("confirmed" if study == 72 else "final") / "catalog.json")
    require(len(catalog) == 159 and len({c[0] for c in catalog}) == 159, "Catalog drift")
    if study == 72:
        data = rows(stage / "test6/results.jsonl", catalog, 72)
        for key, record in data.items():
            require(set(record) == LAPELS and all(v == [0]*8 for v in record.values()), f"Lapel screen {key}")
        print("72: 229 cropped collar samples. Final room confirmation covers three poses.")
    else:
        baseline = pins["72"]
        require(load(stage / "before/served.json") == {ROUTE: baseline[MODEL], "studio.js": baseline["studio.js"]},
                "Incorrect 72 control")
        for run in ("before", "soft"):
            folder = stage / run
            require((folder / "done.txt").read_text().strip() == "159", f"Incomplete capture {run}")
            rows(folder / "cloth.jsonl", catalog, cloth=True)
        if matrices:
            for i, (_, name, _) in enumerate(catalog):
                check_frames(load(stage / f"before/{i}.json"), load(stage / f"soft/{i}.json"), name, i)
            print("229 matching bone matrix arrays")
        if summary:
            print("73: group, affected 72, affected 73, new, higher, pairs 72, pairs 73")
        for row in compare(*(rows(stage / run / "audit.jsonl", catalog) for run in ("before", "soft"))):
            if summary:
                print(*row)
    return stage


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=int, choices=(72, 73), default=73)
    parser.add_argument("--matrices", action="store_true", help="Read all raw 73 paired pose dumps")
    parser.add_argument("--live", type=int)
    parser.add_argument("--cdp", type=int)
    args = parser.parse_args()
    if args.matrices and args.study != 73:
        parser.error("--matrices requires study 73")
    if args.cdp is not None and args.live is None:
        parser.error("--cdp requires --live")
    if any(p is not None and not 1 <= p <= 65535 for p in (args.cdp, args.live)):
        parser.error("Invalid port")
    stage = verify(args.study, args.matrices)
    if args.live:
        check_live(args.live, stage)
        if args.cdp:
            subprocess.run(["node", str(PINS.with_name("check_room_refs.cjs")), str(args.live),
                            str(args.cdp), SUBJECT], check=True, timeout=75)
    print("Historical screen only. Geometry, visual review and adoption remain separate.")
