"""Use reviewed playback to classify visual impact, retaining raw contact scans."""
import hashlib
import json
from collections import Counter
from pathlib import Path

BODY = {"body", "skin", "Torso", "Body surface"}
OUTCOMES = {"inner_local", "outer_crossing", "large_overlap", "unknown"}


def fingerprint(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def evaluate(scan_path, review_path=None):
    scan = json.loads(scan_path.read_text(encoding="utf-8-sig"))
    if "pairs" in scan:
        pairs = scan["pairs"]
    elif "tank" in scan:
        pairs = [[scan["tank"], name] for name in scan["against"]]
    else:
        pairs = [["Compass", name] for name in scan["targets"]]
    if not pairs or any(len(pair) != 2 for pair in pairs) or not scan["clips"]:
        raise ValueError("Empty scan or invalid pair list")
    footwear = pairs[0] == ["L_Boot", "skin"]
    observations = {}
    roll_playback = {}
    playback = {}
    if review_path is not None:
        report = json.loads(review_path.read_text(encoding="utf-8-sig"))
        if report["scan_sha256"] != fingerprint(scan_path) or report["model_sha256"] != scan["sha256"]:
            raise ValueError("Contact review does not match scan and model")
        for row in report.get("roll_playback", []):
            clip = row["clip"]
            known = {"chr_roll_dodge": "roll", "chr_run": "run", "chr_jump": "jump",
                     "squat_to_stand": "support", "chr_idle": "idle"}
            profile = known.get(clip, scan.get("clip_profiles", {}).get(clip, clip))
            if (clip not in scan["clips"] or profile != "roll"
                    or clip in roll_playback or row["result"] not in {"clear", "visible_defect"}):
                raise ValueError("Invalid whole-roll playback review")
            if not row["note"].strip() or fingerprint(review_path.parent / row["evidence"]) != row["evidence_sha256"]:
                raise ValueError("Missing roll playback evidence or changed file")
            roll_playback[clip] = row["result"]
        for row in report.get("playback", []):
            clip = row["clip"]
            if (clip not in scan["clips"] or clip in playback or clip in roll_playback
                    or row["result"] not in {"clear", "minor", "visible_defect"}
                    or row.get("watched_1x") is not True or not row["note"].strip()):
                raise ValueError("Invalid whole-clip visual review")
            video = review_path.parent / row["evidence"]
            if (video.suffix.lower() not in {".mp4", ".webm", ".mov", ".gif"}
                    or not video.stat().st_size or fingerprint(video) != row["evidence_sha256"]):
                raise ValueError("Missing or changed playback evidence")
            playback[clip] = row["result"]
        for row in report.get("observations", []):
            key = row["clip"], row["frame"], tuple(row["pair"])
            if key in observations or row["result"] not in OUTCOMES:
                raise ValueError("Duplicate contact or invalid classification")
            if not row["note"].strip() or fingerprint(review_path.parent / row["evidence"]) != row["evidence_sha256"]:
                raise ValueError("Missing contact explanation or changed geometry evidence")
            observations[key] = row["result"]
    totals = Counter()
    first = {}
    for clip, frames in scan["clips"].items():
        if not frames:
            raise ValueError("Missing scan frames")
        if clip in playback or clip in roll_playback:
            result = "visual_" + playback[clip] if clip in playback else "roll_" + roll_playback[clip]
            totals[result] += 1
            first.setdefault(result, (clip, None, None))
        for index, row in enumerate(frames):
            frame = row[0] if footwear else index
            values = row[1:1+len(pairs)] if footwear else row
            if len(values) != len(pairs) or any(type(v) is not int or v < 0 for v in values):
                raise ValueError("Missing or invalid intersection counts")
            for pair, count in zip(pairs, values):
                if not count:
                    continue
                key = clip, frame, tuple(pair)
                if clip in playback or clip in roll_playback:
                    observations.pop(key, None)
                    continue
                result = observations.pop(key, "unknown") if BODY.intersection(pair) else "object_or_self"
                totals[result] += 1
                first.setdefault(result, key)
    if observations:
        raise ValueError("Review contains unmatched contacts")
    return dict(totals), first


def assess(scan, review=None):
    counts, first = evaluate(scan, review)
    failures = {k:n for k,n in counts.items() if k not in {"inner_local", "roll_clear", "visual_clear", "visual_minor"}}
    print(scan.name, "實播片段與未覆蓋的配對幀", counts, "首個位置", first)
    return not failures


def command(args):
    return int(not assess(args.scan, args.review))


def require_adoptable(scan):
    sidecar = scan.with_suffix(".contacts.json")
    if not assess(scan, sidecar if sidecar.exists() else None):
        raise ValueError(f"Unresolved or failed contact review: {scan.name}")
