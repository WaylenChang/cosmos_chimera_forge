"""Inspect the three-character preview audit without modifying it or granting acceptance."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

ROLES = ("roen", "amemori_sumiha", "yeh_chengxi")
SAMPLES = {"finalcheck": 296, "finalinterrupt": 76, "dense": None}
NON_WEAPONS = {"Brace", "Shield", "MirrorShield", "helmet", "ForageBasket"}
SHARED = {"Greatsword", "Spear", "Scythe", "MagicStaff", "WarBanner", "Pickaxe"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_sources(root):
    root = root.resolve()
    manifest = read(root / "dense/version.json")
    required = {"show/rig.js", "show/fit.js", "show/try.js", "physical.py", "dense.cjs"}
    required.update(f"{role}/fix.js" for role in ROLES)
    for name, expected in manifest.items():
        path = (root.parent / name.replace("\\", "/")).resolve()
        require(path.is_relative_to(root), f"Outside run directory: {name}")
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, f"Changed: {name}")
        required.discard(path.relative_to(root).as_posix())
    require(not required, f"Missing source hashes: {sorted(required)}")
    return len(manifest)


def verify_models(current):
    folder = current / "pass30"
    manifest = read(folder / "show/models.json")
    files = {row["file"]: row["sha256"] for row in manifest}
    for role in ROLES:
        for suffix in ("", "_LOD1"):
            name = f"{role}/candidate/chr_protagonist_{role}{suffix}.glb"
            require(hashlib.sha256((folder / name).read_bytes()).hexdigest() == files[name],
                    f"Changed model: {name}")
    return len(ROLES) * 2


def body_indices(data, role, count):
    if role == "roen":
        require(data["samples"] == count, "Roen sample mismatch")
        hits = [int(row["name"][5:]) for row in data["reports"]]
    elif role == "amemori_sumiha":
        require(data["total"] == count, "Amemori sample mismatch")
        hits = [row[0] for row in data["hits"]]
    else:
        require([row["index"] for row in data] == list(range(count)), "Yeh index mismatch")
        require(all(isinstance(row["body"], list) for row in data), "Missing body data")
        hits = [row["index"] for row in data if row["body"]]
    require(all(type(i) is int and 0 <= i < count for i in hits), "Invalid body hit index")
    return sorted(set(hits))


def describe(folder, result):
    role, stage = folder.name, folder.parent.name
    rows = read(folder / "labels.json")
    n = len(rows)
    require(n > 0 and SAMPLES[stage] in (None, n), "Unexpected frame count")
    scenes = {row["row"] for row in rows}
    if stage == "dense":
        require(scenes == set(range(38)), "Incomplete dense scene set")
    equipped, handheld, forbidden = set(), set(), []
    for i, row in enumerate(rows):
        require(math.isfinite(row["time"]), "Invalid timestamp")
        kinds = {item[0] for item in row["equipment"]}
        if kinds:
            equipped.add(i)
        if kinds - NON_WEAPONS:
            handheld.add(i)
        if kinds & SHARED and any(k.endswith("Shield") for k in kinds):
            forbidden.append(i)
    result.update(frames=n, scenes=len(scenes), visible_equipment=len(equipped),
                  visible_weapon_or_tool=len(handheld), shared_with_shield=forbidden)
    body_path = folder / ("body0.json" if role == "roen" else "browser.json")
    if body_path.exists():
        body = read(body_path)
        hits = body_indices(body, role, n)
        if role == "yeh_chengxi":
            require(all(row["clip"] == frame["clip"] and row["time"] == frame["time"]
                        for row, frame in zip(body, rows)), "Mismatched body timeline")
        result["body_frames"] = len(hits)
        result["first_body_hits"] = [
            {key: rows[i][key] for key in ("from", "clip", "time")} | {"index": i}
            for i in hits[:3]
        ]
    physical = read(folder / "physical.json")
    require(physical["tested"] == len(equipped), "Visible equipment count mismatch")
    contacts, gear = set(), set()
    for hit in physical["hits"]:
        require(hit[0] in equipped, "Hit on an unequipped frame")
        (gear if hit[4] == "gear" else contacts).add(hit[0])
    result.update(raw_body_item_frames=len(contacts), item_pair_frames=len(gear))
    digits = read(folder / "digits.json")
    require(all(i in equipped and len(gaps) == 5 and all(math.isfinite(x) and x >= 0 for x in gaps)
                for i, _, _, _, gaps in digits), "Invalid digit sample")
    result["hand_samples"] = len(digits)
    result["review"] = []
    if handheld and not digits:
        raise ValueError("Visible tools without digit measurements")
    if not handheld or not digits:
        result["review"].append("No usable weapon/tool grip coverage")
    if contacts:
        result["review"].append("Classify raw contacts by hand, digit, patch, depth and time")
    require(result.get("body_frames") is not None, "Missing body scan")
    if stage == "dense":
        jumps = read(folder / "jumps.json")
        require(isinstance(jumps, list), "Missing rotation events")
        result["rotation_events_over_30_deg"] = len(jumps)


def inspect(root):
    root = root.resolve()
    report = {"run": root.name, "acceptance": "unverified", "issues": [], "scans": {}}
    issues = report["issues"]
    terminal = root / "dense/terminal"
    report["terminal"] = terminal.read_text().strip() if terminal.exists() else None
    if report["terminal"] != "done":
        issues.append("No successful terminal marker. Check the live process before retrying.")
    errors = (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError)
    try:
        report["verified_source_files"] = verify_sources(root)
    except errors as exc:
        issues.append(f"Source manifest: {exc}")
    try:
        report["verified_candidate_models"] = verify_models(root.parent)
    except errors as exc:
        issues.append(f"Candidate manifest: {exc}")
    for stage in SAMPLES:
        for role in ROLES:
            key = f"{stage}/{role}"
            result = {"body_frames": None}
            report["scans"][key] = result
            try:
                describe(root / key, result)
            except errors as exc:
                issues.append(f"{key}: {exc}")
            if result["body_frames"] or result.get("shared_with_shield"):
                report["acceptance"] = "violations reported"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = inspect(args.run)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("stage/role | frames | body | equipped | weapon/tool | hands | raw body/item | item pairs")
        for name, data in report["scans"].items():
            fields = ("frames", "body_frames", "visible_equipment", "visible_weapon_or_tool",
                      "hand_samples", "raw_body_item_frames", "item_pair_frames")
            print(name, *(data.get(k) if data.get(k) is not None else "?" for k in fields), sep=" | ")
            for warning in data.get("review", []):
                if warning.startswith("No usable"):
                    print("  ", warning)
        print("Rotation events above 30 degrees:", {
            k.split("/")[-1]: v.get("rotation_events_over_30_deg")
            for k, v in report["scans"].items() if k.startswith("dense/")
        })
        print("Acceptance:", report["acceptance"], "| raw contacts include gripping fingers")
        for issue in report["issues"]:
            print(issue)
    return 2 if report["issues"] else int(report["acceptance"] == "violations reported")


if __name__ == "__main__":
    sys.exit(main())
