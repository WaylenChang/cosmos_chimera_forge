"""Read-only audit of the local Astra 21 to 22 handoff. Python 3.11+."""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "docs/pipeline/characters/astra22-evidence.json"
ROLES = ("roen", "yeh_chengxi", "amemori_sumiha")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def glb(path):
    with path.open("rb") as stream:
        magic, version, size, length, kind = struct.unpack("<4s4I", stream.read(20))
        require((magic, version, size, kind) == (b"glTF", 2, path.stat().st_size, 0x4E4F534A), path)
        doc = json.loads(stream.read(length))
        n, kind = struct.unpack("<II", stream.read(8))
        require(kind == 0x004E4942 and size == 28 + length + n, path)
        return doc, hashlib.file_digest(stream, "sha256").digest()


def check_model(source, candidate, removed):
    old, binary = glb(source)
    new, actual = glb(candidate)
    require(binary == actual, "Changed binary payload")
    for key in ("animations", "skins", "accessors", "bufferViews", "materials"):
        require(old[key] == new[key], f"Changed {key}")
    require(len(new["skins"][0]["joints"]) == 276, "Unexpected rig")
    require(new["scenes"][0]["extras"].get("singleSurface") is True, "Missing surface flag")
    counts = {"body": 0, "dressed": 0}
    for a, b in zip(old["nodes"], new["nodes"], strict=True):
        tag = a.get("extras", {}).get("fittingOnlyLayer")
        if tag:
            counts[tag] += 1
        if tag == "dressed":
            require("mesh" not in b and "skin" not in b, "Duplicate skin still active")
            continue
        if "mesh" in a:
            require(old["meshes"][a["mesh"]] == new["meshes"][b["mesh"]], a.get("name"))
        if "wardrobeMeshes" in a.get("extras", {}):
            for i, j in zip(a["extras"]["wardrobeMeshes"], b["extras"]["wardrobeMeshes"], strict=True):
                require(old["meshes"][i] == new["meshes"][j], "Wardrobe remap failed")
        for key in ("translation", "rotation", "scale", "matrix", "children", "skin"):
            require(a.get(key) == b.get(key), f"Changed node {key}")
    require(counts == {"body": 1, "dressed": removed}, "Unexpected source skins")
    require(len(old["meshes"]) - len(new["meshes"]) == removed, "Unexpected mesh delta")
    tags = [n["extras"]["fittingOnlyLayer"] for n in new["nodes"]
            if "fittingOnlyLayer" in n.get("extras", {})]
    require(tags == ["body"], "Invalid candidate skin inventory")
    return [c["name"] for c in new["animations"]]


def check_rows(ledger, pairs, switches, rows, tools):
    names = [c[0] for c in ledger]
    require(len(set(names)) == len(names) == len(pairs) == 158, "Clip inventory")
    require(len(rows) == 316, "Incomplete playback")
    require(len(switches) == len(tools) == 13, "Manual prop count")
    require({x["tool"] for x in switches} == {t["tool_id"] for t in tools}, "Manual prop IDs")
    require(all(x["covered"] > 0 and x["gripVertices"] > 0 for x in switches), "Manual grip")
    for j, (name, _, seconds) in enumerate(ledger):
        p = pairs[j]
        tool = next((t["tool_id"] for t in tools if name in t["mapped_clips"]), None)
        require(p["name"] == name and p["frames"] == math.ceil(30 * seconds) + 1, name)
        require(0 < p["visibleFaces"] < p["totalFaces"] and p["vertices"] > 0, name)
        require(p.get("tool") == tool and bool(p["activeGrip"]) == bool(tool), name)
        for offset, layer in ((0, "body"), (158, "dressed")):
            row = rows[offset + j]
            interrupt = j % 8 == 4
            previous = names[(j + (37 if interrupt else -1)) % 158]
            require((row["name"], row["layer"], row["from"]) == (name, layer, previous), name)
            require(row["entry"] and row["interrupt"] == interrupt and row["frames"] >= 2, name)
            require(row.get("prop") == tool and row["duration"] == seconds, name)
            require(all(math.isfinite(row[k]) and row[k] >= 0
                        for k in ("loopMM", "entryMM", "peakMM", "maxStep")), name)
            if layer == "dressed":
                require(row["edges"] and all(math.isfinite(v) and v > 0 for _, v in row["edges"]), name)
    peak = max(rows, key=lambda r: r["loopMM"])
    return sum(p["frames"] for p in pairs), peak["name"], peak["loopMM"]


def audit(workspace):
    base, run = workspace / "review21", workspace / "review22"
    for rel, expected in load(SNAPSHOT)["files"].items():
        path = (workspace / rel).resolve(strict=True)
        require(path.is_relative_to(workspace) and sha(path) == expected, f"Snapshot drift: {rel}")
    files = ["studio.js", "inspect.js", "verify.cjs", *(r + ".glb" for r in ROLES)]
    require([sha(run / f) for f in files] == load(run / "run-hashes.json"), "Playback inputs changed")
    tools = load(ROOT / "Art/_incoming/astraArt18/fitting/props/tools.json")["tools"]
    sources = load(run / "sources.json")
    for role in ROLES:
        file = role + ".glb"
        meta = sources[role]
        require(sha(base / file) == meta["source"] and sha(run / file) == meta["candidate"], role)
        names = check_model(base / file, run / file, meta["removed"])
        ledger = load(run / (role + "-motion.json"))
        require(names == [x[0] for x in ledger], f"{role} clip order")
        rows = [json.loads(line) for line in (run / (role + "-show.jsonl")).read_bytes().splitlines()]
        n, clip, gap = check_rows(ledger, load(run / (role + "-paired.json")),
                                  load(run / (role + "-switch.json")), rows, tools)
        print(f"{role}: {n} paired samples, {len(rows)} plays, max wrap step {gap:.2f} mm in {clip}")
    print("Historical receipts consistent. No fresh playback or visual acceptance.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, nargs="?", default=Path.cwd())
    try:
        audit(parser.parse_args().workspace.resolve(strict=True))
    except (OSError, KeyError, TypeError, ValueError, IndexError, struct.error) as exc:
        parser.error(str(exc))
