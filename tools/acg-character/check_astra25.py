"""Verify the external Astra handoff or stage an isolated copy of review25."""
import argparse
import csv
import json
import math
import shutil
from pathlib import Path

from check_astra22 import ROOT, ROLES, check_rows, load, require, sha
from stage_astra22 import INPUTS

SNAPSHOT = ROOT / "docs/pipeline/characters/astra25-evidence.json"
SHOTS = ("rear", "side", "front", "run", "bend", "alt", "gear", "altRear")
DIGITS = {"Thumb", "Index", "Middle", "Ring", "Little"}


def verify_files(work, expected):
    for rel, digest in expected.items():
        path = (work / rel).resolve(strict=True)
        require(path.is_relative_to(work) and sha(path) == digest, f"Missing or changed input: {rel}")


def check_shots(before, after):
    for tag, a, b in zip(SHOTS, before, after, strict=True):
        outfit = dict(b["outfit"])
        require(len(outfit) == len(b["outfit"]) == len(a["outfit"]), tag)
        require(outfit == dict(a["outfit"]), f"Outfit mismatch: {tag}")
        require(outfit["pack"] == ("original" if tag == "gear" else "off"), tag)
        require(outfit["bottoms"] == ("alternate" if tag.startswith("alt") else "original"), tag)
        require(all(a[key] == b[key] for key in ("name", "clock", "yaw")), f"Pose mismatch: {tag}")
        require(a["visible"] and b["visible"], f"Empty shot: {tag}")


def check_wardrobe(data):
    count, pieces = data["initial"]
    require(data["initial"] == data["restored"] and min(count, pieces) > 0, "Default visibility")
    off = {slot: (faces, n) for slot, faces, n in data["totals"]}
    require(set(off) == {"outer", "bottoms", "footwear", "pack"}, "Missing removal")
    require(off["bottoms"][1] == 0 and off["bottoms"][0] > count, "Bottoms removal")
    require(off["footwear"][0] > count and off["pack"] == (count, pieces), "Coverage mismatch")


def check_knees(rows):
    for row in rows:
        require(len(row["knees"]) == 2, "Missing leg")
        for knee in row["knees"]:
            low, high, step = (knee[k] for k in ("low", "high", "step"))
            require(0 < low <= high < math.inf and 0 <= step < math.inf, "Invalid knee sample")


def contacts(switches):
    stats = []
    for entry in switches:
        require(set(entry["stats"]) == DIGITS, f"Digit coverage: {entry['tool']}")
        stats.extend(entry["stats"].values())
    require(len(stats) == 65, "Incomplete manual contact probes")
    for item in stats:
        require(all(0 <= item[k] < math.inf for k in ("hits", "mm", "inside", "uncertain")),
                "Invalid finger measurement")
    return (sum(x["hits"] for x in stats), sum(x["mm"] > 2 for x in stats),
            sum(x["uncertain"] for x in stats))


def playback(run, tools, with_knees):
    total = 0
    for role in ROLES:
        path = run / (role + "-show.jsonl")
        lines = path.read_bytes().splitlines() if path.exists() else []
        require(len(lines) <= 316, f"Extra plays: {role}")
        total += len(lines)
        if len(lines) != 316:
            continue
        rows = [json.loads(line) for line in lines]
        check_rows(load(run / (role + "-motion.json")), load(run / (role + "-paired.json")),
                   load(run / (role + "-switch.json")), rows, tools)
        if with_knees:
            check_knees(rows)
    return total


def recovered(run, count):
    """This run lost its original monitor. No fallback to the legacy summary."""
    failure = sha(run / "failure.txt")
    status = (run / "status.html").read_text(encoding="utf8")
    marker = run / "recovery.json"
    if not marker.exists():
        print("No recovery receipt. Check recovery.log and the original Node process.")
        return False
    saved = load(marker)
    require(saved["failure"] == failure, "Unmatched original failure")
    require(count == 948 and saved["shows"] == [sha(run / (r + "-show.jsonl")) for r in ROLES],
            "Recovery receipt mismatch")
    require("STOPPED" not in status and "Playback completed after monitor recovery" in status,
            "Recovered receipts but missing final status. Inspect recovery.log.")
    return True


def audit(work, *, receipts_only=False):
    expected = load(SNAPSHOT)["files"]
    verify_files(work, expected)
    tools = load(ROOT / "Art/_incoming/astraArt18/fitting/props/tools.json")["tools"]
    for number in (23, 24, 25):
        run = work / f"review{number}"
        files = ["studio.js", "inspect.js", "verify.cjs", "paired.js", "switch.js",
                 *(r + "-motion.json" for r in ROLES), *(r + ".glb" for r in ROLES)]
        require([expected[f"{run.name}/{f}"] for f in files] == load(run / "run-hashes.json"),
                f"Playback source mismatch: {run.name}")
        count = playback(run, tools, number >= 24)
        require(number == 25 or count == 948, f"Incomplete historical control: {run.name}")
        print(f"{run.name}: {count}/948 recorded plays. Only complete role ledgers checked.")
    for role in ROLES:
        def same(suffix, versions):
            return len({expected[f"review{n}/{role}{suffix}"] for n in versions}) == 1

        require(same(".glb", (23, 24)), "Knee control GLB drift")
        for suffix in ("-motion.json", "-motion.bin"):
            require(same(suffix, (23, 24, 25)), f"Motion drift: {role}")
        require(same("-knees.json", (24, 25)), f"Run surface drift: {role}")
        check_shots(load(run / "before" / (role + "-shots.json")), load(run / (role + "-shots.json")))
        check_wardrobe(load(run / (role + "-wardrobe.json")))
        hits, gaps, uncertain = contacts(load(run / (role + "-switch.json")))
        with (run / (role + "-strain.csv")).open(encoding="utf8", newline="") as stream:
            peak = max(csv.DictReader(stream), key=lambda x: float(x["afterPeak"]))
        print(f"{role}: {hits} crossed pairs, {gaps} vertex gaps >2 mm, {uncertain} disputed vertices, "
              f"peak {float(peak['afterPeak']):.3f}x {peak['piece']} in {peak['clip']}")
    if receipts_only:
        return count == 948
    complete = recovered(run, count)
    print("Playback receipts complete." if complete else "Playback unconfirmed. Check status and worker identity.")
    print("No live process check, visual approval, second LOD, adoption or Unity acceptance.")
    return complete


def stage(work, name, port):
    require(name and Path(name).name == name and name not in (".", ".."), "Use a new sibling name")
    require(1024 <= port <= 65535 and port not in (18353, 18354, 18355), "Choose an unused room port")
    source, dest = work / "review25", work / name
    require(dest.resolve().parent == work, "Invalid destination")
    dest.mkdir()
    hashes = {}
    expected = load(SNAPSHOT)["files"]
    for file in INPUTS:
        target = dest / file
        shutil.copyfile(source / file, target)
        require(sha(target) == expected["review25/" + file], f"Copy drift: {file}")
        if file == "verify.cjs":
            runner = target.read_text(encoding="utf8")
            origin = "http://127.0.0.1:18355/"
            require(runner.count(origin) == 1, "Unexpected room route")
            target.write_text(runner.replace(origin, f"http://127.0.0.1:{port}/"), encoding="utf8")
        hashes[file] = sha(target)
    (dest / "stage.json").write_text(json.dumps(dict(port=port, initial=hashes), indent=2), encoding="utf8")
    print(f"Staged viewer inputs only: {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--require-complete", action="store_true")
    parser.add_argument("--stage", metavar="SIBLING")
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    if bool(args.stage) != (args.port is not None):
        parser.error("Supply --stage and --port together")
    try:
        work = args.workspace.resolve(strict=True)
        complete = audit(work)
        require(complete or not args.require_complete, "Playback incomplete")
        if args.stage:
            stage(work, args.stage, args.port)
    except (OSError, KeyError, TypeError, ValueError, IndexError) as error:
        parser.error(str(error))
