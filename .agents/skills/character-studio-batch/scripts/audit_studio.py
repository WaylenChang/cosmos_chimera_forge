"""Reconcile a closed December 28 studio batch without starting workers or changing files."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

DONOR = "5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def child(root, name):
    path = (root / name).resolve(strict=True)
    require(not Path(name).anchor and path.is_relative_to(root.resolve()), f"Outside {root}: {name}")
    return path


def reconcile(roster, lanes):
    roles = set(roster)
    require(roles and len(roles) == len(roster), "Empty or duplicate roster")
    receipts = {}
    observed = set()
    for lane in lanes:
        require(lane["mode"] == "stopped" and not lane.get("child"), "Lane is not closed")
        for row in lane["rows"]:
            role = row["role"]
            require(role in roles and re.fullmatch(r"chr_[a-z0-9_]+", role), f"Unexpected role {role}")
            observed.add(role)
            if row["status"] == "waiting" and not row.get("started"):
                continue
            require(row["status"] == "checked" and row.get("receipt"), f"Inspect {role}")
            require(receipts.setdefault(role, row["receipt"]) == row["receipt"],
                    f"Conflicting source receipts for {role}")
    require(observed == roles, "Incomplete lane inventory")
    return receipts


def verify_role(root, entry, rig, source, note):
    role = root.name
    require(entry == read(root / "20261228_current.json") and entry["role"] == role,
            f"Selection mismatch for {role}")
    require(rig["status"] == "ready" and "DELIVERED / TECHNICAL CHECKS PASSED" in note
            and note in (root / "20261228_STATUS.md").read_text(encoding="utf8"),
            f"Review status for {role}")
    folder = child(root, rig["folder"])
    receipt = read(folder / "verification.json")
    original = child(root, entry["original"])
    seal = read(child(original, source))
    stats = receipt["stats"]
    require(entry["receipt"] == rig["folder"] + "/verification.json"
            and receipt["role"] == role and receipt["source"] == source
            and receipt["source_sha"] == seal["sha256"] and not seal["flags"]
            and receipt["donor_sha256"] == DONOR and stats["core"] == 53
            and stats == entry["stats"] and all(rig[k] == v for k, v in stats.items()),
            f"Rig or source mismatch for {role}")
    surface = read(folder / "surface_test.json")
    require(surface == receipt["surface"] and surface["passed"] and surface["vertices"] > 0,
            f"Surface check failed for {role}")
    clips = set(receipt["glb_checks"])
    require(len(clips) == stats["clips"] > 0 and clips == set(surface["actions"]),
            f"Clip coverage mismatch for {role}")
    for kind in ("blend", "glb"):
        record = receipt["readback"][kind]
        actions = set(record["action_names"])
        companions = {name + " | face" for name in clips} if kind == "blend" else set()
        require(clips <= actions <= clips | companions and not record["missing_files"],
                f"Reopen mismatch for {role} {kind}")
        path = child(root, entry[kind])
        require(path == folder / ("Amemori428." + kind), f"Unexpected model path for {role}")
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        require(actual == receipt["sha256"][kind] == entry["sha256"][kind],
                f"Changed file {path}")
    return len(clips)


def audit(job, characters):
    roster = [r["role"] for r in read(job / "inventory.json")]
    receipts = reconcile(roster, [read(job / lane / "state.json")
                                  for lane in (".", "lane_B", "lane_C", "lane_D")])
    quota = read(job / "quota/policy.json")
    rig = read(job / "rig428/state.json")
    claims = read(job / "claims/state.json")
    require(quota["closed"] and rig["mode"] == claims["mode"] == "done", "Batch still open")
    entries = read(characters / "_studio_20261228/current_models.json")["models"]
    require(set(receipts) == set(rig["rows"]) == set(claims["notes"]) == set(entries),
            "Studio, rig, note and index roles disagree")
    total = sum(verify_role(child(characters, role), entries[role], rig["rows"][role],
                            source, claims["notes"][role]) for role, source in receipts.items())
    return dict(roles=len(roster), verified=len(receipts), clips=total, closed=quota["detected"],
                remaining=[role for role in roster if role not in receipts])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("characters", type=Path, help="Mounted characters directory")
    parser.add_argument("--job", type=Path, default=Path("Art/_incoming/ensemble_1228"))
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.job, args.characters), indent=2))
    except (OSError, KeyError, TypeError, ValueError) as error:
        sys.exit(f"Studio audit stopped: {error}")
