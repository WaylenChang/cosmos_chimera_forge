"""One integrated candidate per character, with evidence bound to the reviewed bytes."""
import os
import re
from pathlib import Path

from quality_gate import digest, require, words
from review_iterations import read, staged_json

CURRENT = Path(__file__).resolve().parents[2] / "Art/_incoming/current"
IMAGE = {".png", ".jpg", ".jpeg", ".webp"}
MEDIA = {".mp4", ".webm", ".mov", ".gif"}


# Counts come from the reviewed technical report. A missing count is not zero.
MOTION_CHECKS = ("body_crossings", "wrist_violations", "finger_faults")
HELD_CHECKS = ("held_body_crossings", "grip_faults", "equipment_faults")


def motion_template():
    return dict.fromkeys((*MOTION_CHECKS, *HELD_CHECKS, "held", "finger_exceptions",
                          "wrist_reference", "switches", "mesh", "loadouts", "exception_evidence"))


def motion_status(data):
    if not isinstance(data, dict):
        return "待驗"
    checks = MOTION_CHECKS + HELD_CHECKS
    for key in checks:
        value = data.get(key)
        if type(value) is int and value > 0:
            return "待修"
    held = data.get("held")
    if type(held) is not bool:
        return "待驗"
    counts = MOTION_CHECKS + (HELD_CHECKS + ("finger_exceptions",) if held else ())
    if any(type(data.get(k)) is not int or data[k] < 0 for k in counts):
        return "待驗"
    if not held and any(data.get(k) is not None for k in (*HELD_CHECKS, "finger_exceptions")):
        return "待驗"
    if not all(words(data.get(k)) for k in ("wrist_reference", "switches", "loadouts")):
        return "待驗"
    if data.get("mesh") != "evaluated":
        return "待驗"
    if held and data["finger_exceptions"] and not words(data.get("exception_evidence")):
        return "待驗"
    return "通過"


def add_review(commands):
    p = commands.add_parser("review", help="Prepare or verify the current character review")
    p.add_argument("role")
    p.add_argument("--prepare", choices=("look", "motion"))
    p.add_argument("--release", action="store_true", help="Require full technical review")


def snapshot(root, scope):
    require(scope in ("look", "motion"), "Unknown review scope")
    candidate = root / "candidate"
    require(candidate.is_dir() and candidate.resolve() == candidate, "Missing or redirected candidate")
    assets = {}
    for p in sorted(candidate.rglob("*")):
        require(p.resolve() == p, f"Redirected asset {p}")
        if p.is_file():
            require(p.stat().st_size, f"Empty asset {p}")
            assets[p.relative_to(root).as_posix()] = digest(p)
    for ext in (".blend", ".glb"):
        allowed = {root.name + ext}
        if ext == ".glb":
            allowed.add(root.name + "_LOD1.glb")
        for p in candidate.glob("*" + ext):
            require(p.name in allowed, f"Extra top-level candidate {p.name}")
    for suffix in (".blend", ".glb"):
        require("candidate/" + root.name + suffix in assets, f"Missing {root.name}{suffix}")
    proof = {}
    kinds = dict(reference=IMAGE, overall=IMAGE, worst=IMAGE, technical={".json", ".txt", ".md", ".csv"})
    if scope == "motion":
        kinds["playback"] = MEDIA
    for key, extensions in kinds.items():
        files = [p for p in (root / "qa").glob(key + ".*") if p.suffix.lower() in extensions]
        require(len(files) <= 1, f"Ambiguous evidence {key}")
        if files:
            p = files[0]
            require(p.is_file() and p.resolve() == p and p.stat().st_size, f"Invalid evidence {p}")
            proof[key] = [p.name, digest(p)]
    require(len({v[1] for v in proof.values()}) == len(proof), "Duplicate evidence")
    return dict(schema="compact-1", role=root.name, scope=scope, assets=assets, proof=proof)


def verify(path):
    card = read(path)
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]*", card["role"]), "Invalid character ID")
    root = CURRENT.resolve() / card["role"]
    require(root.parent == CURRENT.resolve() and path.resolve() == root / "qa/review.json", "Wrong review path")
    for key, value in snapshot(root, card["scope"]).items():
        require(card[key] == value, f"Changed {key}, prepare a fresh review")
    return card


def review(args):
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]*", args.role), "Invalid character ID")
    root = CURRENT.resolve() / args.role
    path = root / "qa/review.json"
    require(path.resolve() == path, "Redirected review")
    if args.prepare:
        require(not args.release, "Prepare separately from release verification")
        data = snapshot(root, args.prepare)
        previous = read(path) if path.exists() else {}
        require(any(previous.get(k) != v for k, v in data.items()), "Already prepared")
        if previous and previous["assets"] != data["assets"]:
            prior = previous["proof"]
            for key in ("overall", "technical"):
                if key in prior and key in data["proof"]:
                    require(prior[key][1] != data["proof"][key][1], f"Stale {key} after candidate change")
        fields = ["overall", "worst", "technical"]
        if args.prepare == "motion":
            fields.append("playback")
        data.update(reviewer="", coverage="local", repair_defects=previous.get("repair_defects", {}),
                    review={k: dict(result="pending", note="") for k in fields})
        if args.prepare == "motion":
            data["review"]["playback"]["watched_1x"] = False
            data["motion_checks"] = motion_template()
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = staged_json(path, data)
        try:
            if previous:
                require(read(path) == previous, "Review changed while preparing")
                os.replace(tmp, path)
            else:
                with path.open("xb") as output:
                    output.write(tmp.read_bytes())
        finally:
            tmp.unlink(missing_ok=True)
        print("已建待驗表", path)
        return 0
    card = verify(path)
    rows = card["review"]
    art = ("overall", "worst", "playback") if card["scope"] == "motion" else ("overall", "worst")
    require(set(rows) == {*art, "technical"}, "Review rows differ from scope")
    require(card["coverage"] in ("local", "full"), "Invalid coverage")
    def status(key):
        row = rows[key]
        require(row["result"] in ("pending", "pass", "fail"), f"Unknown result {key}")
        if row["result"] == "fail":
            return "待修"
        if key == "playback" and row.get("watched_1x") is not True:
            return "待驗"
        if (row["result"] == "pending" or not words(card["reviewer"]) or not words(row["note"])
                or key not in card["proof"] or (key == "overall" and "reference" not in card["proof"])):
            return "待驗"
        return "通過"
    results = {key: status(key) for key in (*art, "technical")}
    if card["scope"] == "motion":
        checks = motion_status(card.get("motion_checks"))
        if checks == "待修" or results["technical"] == "通過":
            results["technical"] = checks
        print("人體、腕部與握持", checks)
    if args.release and card["coverage"] != "full" and results["technical"] == "通過":
        results["technical"] = "待全驗"
    print("美術", *(f"{k}={results[k]}" for k in art), "技術", results["technical"], card["coverage"])
    return int(any(v != "通過" for v in results.values()))
