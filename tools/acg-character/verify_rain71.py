"""Verify local layered studies and optionally the mounted room. Never write to Art."""
import argparse
from collections import Counter
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path, PureWindowsPath
import struct
import subprocess

from verify_fit63 import BASE, RAIN, digest, require

PINS = Path(__file__).with_name("rain71.json")
MODEL = RAIN + ".glb"
ROUTE = RAIN + "-astra_fit.glb"
SUBJECT = "chr_protagonist_" + RAIN
VIEWS = ("front", "3quarter", "side", "back")
RUNS = {69: ("matched", "review"), 70: ("outer", "held"), 71: ("paired", "review")}


def load(path):
    return json.loads(path.read_bytes())


def reference_paths(items):
    matches = [item for item in items if item["subject"] == SUBJECT and item["version"] == "astra_fit"]
    require(len(matches) == 1, "Missing or ambiguous fitting candidate")
    item = matches[0]
    require(item["path"] == ROUTE, "Unexpected model route")
    expected = [f"{SUBJECT}_01_portrait_{view}.png" for view in VIEWS]
    require(sorted(entry["path"] for entry in item["references"]) == sorted(expected),
            "Expected four approved portraits without duplicates or legacy images")
    return expected


def served(port, name):
    conn = HTTPConnection("127.0.0.1", port, timeout=20)
    try:
        conn.request("GET", "/" + name)
        response = conn.getresponse()
        require(response.status == 200, f"{name} returned {response.status}")
        return response.read()
    finally:
        conn.close()


def check_live(port, stage):
    items = json.loads(served(port, "__local_review__/character-candidates"))["candidates"]
    files = {name: BASE.parent / RAIN / "refs" / name for name in reference_paths(items)}
    files.update({ROUTE: stage / MODEL, "studio.js": stage / "studio.js"})
    for name, path in files.items():
        require(sha256(served(port, name)).hexdigest() == digest(path), "Live mismatch " + name)
    print(f"Verified {len(files)} live resources on {port}")


def glb(path):
    data = path.read_bytes()
    magic, version, size, length, kind = struct.unpack_from("<4sIII4s", data)
    require((magic, version, size, kind) == (b"glTF", 2, len(data), b"JSON"), path)
    end = 20 + length
    require(struct.unpack_from("<I4s", data, end) == (size - end - 8, b"BIN\0"), path)
    return json.loads(data[20:end]), memoryview(data)[end + 8:]


def check_model(base, candidate):
    source, binary = base
    model, buf = candidate
    require(buf[:len(binary)] == binary, "Changed original buffer")
    for field in ("animations", "skins"):
        require(model[field] == source[field], field)
    for field in ("accessors", "bufferViews"):
        require(model[field][:len(source[field])] == source[field], field)
    for i in (*range(233), 1177):
        require(model["meshes"][i] == source["meshes"][i], f"Face, hair or body mesh {i}")
    for i, node in enumerate(source["nodes"]):
        current = model["nodes"][i]
        if i == 277:
            node = dict(node, children=node["children"] + [len(source["nodes"])])
        if "mesh" in node:
            current = dict(current, extras={k: v for k, v in current["extras"].items() if k != "studyPart"})
        require(node == current, f"Changed source node {i}")
    return {n["name"]: n["extras"]["studyPart"] for n in model["nodes"]
            if "studyPart" in n.get("extras", {})}


def check_parts(groups, owners, parts=None):
    require(len(groups) == len(set(groups)) == 22 and set(groups) == set(owners.values()), "Group drift")
    require(len(owners) == 473, "Missing or duplicate named garment")
    if parts is None:
        return
    for group in groups:
        expected = Counter(name for name, owner in owners.items() if owner == group)
        require(Counter(parts[group]["names"]) == expected, f"Rendered membership mismatch: {group}")


def evidence(stage, number):
    """Fingerprint selected evidence as a set, including relative paths."""
    patterns = ["hashes.json", "groups.json", "index.html", "start.py", "editable.py", "report.py"]
    for run in RUNS[number]:
        patterns.extend([f"{run}/served.json", f"{run}/*.jpg", f"{run}/contacts-*.json"])
    patterns += {69: ["capture.cjs"], 70: ["outer/parts.json", "ready.cjs", "held.js", "still.cjs",
                 "original/*.jpg", "original/served.json", "side.jpg"],
                 71: ["before/*.jpg", "before/served.json", "frontref.png", "oblique.png"]}[number]
    files = {p.relative_to(stage).as_posix(): digest(p) for pat in patterns for p in stage.glob(pat)}
    return sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def check(number, pin):
    stage = BASE / f"rain{number}"
    require(evidence(stage, number) == pin, f"Study {number} evidence drift")
    for name, expected in load(stage / "hashes.json").items():
        path = stage.joinpath(*PureWindowsPath(name).parts).resolve()
        require(path.is_relative_to(BASE.parent.resolve()) and digest(path) == expected, name)
    base = BASE / "release-63c" / MODEL
    require(digest(base) == digest(stage / "base.glb"), "63c mismatch")
    owners = check_model(glb(base), glb(stage / MODEL))
    expected = {ROUTE: digest(stage / MODEL), "studio.js": digest(stage / "studio.js")}
    for run in RUNS[number]:
        require(load(stage / run / "served.json") == expected, f"Wrong capture inputs: {run}")
    parts = load(stage / "outer/parts.json") if number == 70 else None
    check_parts(load(stage / "groups.json"), owners, parts)
    require((owners["Lapel"], owners["Lapel.001"]) == ("Under collar", "Top collar"), "Collar owners")
    print(f"Study {number}: {len(set(owners.values()))} groups. Lapel pairs (body, jacket)")
    for clip in (92, 69, 136, 94):
        rows = load(stage / RUNS[number][-1] / f"contacts-{clip}.json")
        print(clip, {owners[n]: (rows[n]["body"], rows[n]["jacket"]) for n in ("Lapel", "Lapel.001")})
    return stage


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=int, choices=RUNS, default=71)
    parser.add_argument("--history", action="store_true", help="Check all three local studies")
    parser.add_argument("--live", type=int, metavar="PORT")
    parser.add_argument("--cdp", type=int, metavar="PORT", help="Existing dedicated Chrome session")
    args = parser.parse_args()
    if args.cdp is not None and args.live is None:
        parser.error("--cdp requires --live")
    for port in (args.live, args.cdp):
        if port is not None and not 1 <= port <= 65535:
            parser.error("Invalid port")
    pins = load(PINS)
    for number in RUNS if args.history else [args.study]:
        check(number, pins[str(number)])
    if args.live is not None:
        check_live(args.live, BASE / f"rain{args.study}")
        if args.cdp is not None:
            subprocess.run(["node", str(PINS.with_name("check_room_refs.cjs")),
                            str(args.live), str(args.cdp), SUBJECT], check=True, timeout=75)
    print("Evidence only. Visual approval, contact clearance and adoption remain separate.")
