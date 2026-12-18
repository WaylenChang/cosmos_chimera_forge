"""Read-only comparison of ordered character room captures. Python 3.11+."""
import argparse
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROLES = ("roen", "amemori_sumiha", "yeh_chengxi")
ORDER = (1, 2, 3, 5, 4, 6, 12, 13, 14, 15, 16, 33, 34, 35, 36, 37,
         7, 8, 9, 10, 11, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27,
         28, 29, 30, 31, 32, 0, 12, 17)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate_rows(rows, order=ORDER):
    visits = []
    keys = []
    for i, row in enumerate(rows):
        stamp, scene, clip = row["time"], row["row"], row["clip"]
        require(row["index"] == i and type(scene) is int and isinstance(clip, str) and clip,
                f"Malformed sample {i}")
        require(type(stamp) in (float, int) and math.isfinite(stamp) and stamp >= 0,
                f"Invalid time at {i}")
        if stamp == 0:
            visits.append(scene)
        else:
            require(i and keys[-1][1:3] == (scene, clip) and stamp > keys[-1][3],
                    f"Discontinuous sample {i}")
        require(isinstance(row["body"], list), f"Missing body result at {i}")
        for left, right, count, segment in row["body"]:
            require(isinstance(left, str) and isinstance(right, str) and left and right
                    and type(count) is int and count > 0 and type(segment) in (int, float)
                    and math.isfinite(segment) and segment >= 0, f"Malformed hit at {i}")
        keys.append((len(visits), scene, clip, stamp))
    require(tuple(visits) == order, "Wrong scene sequence or incomplete capture")
    return keys


def totals(rows):
    counts = [sum(hit[2] for hit in row["body"]) for row in rows]
    chest = sum(n for row in rows for a, b, n, _ in row["body"]
                if any(part in a + b for part in ("Chest", "Spine")))
    return dict(n=len(rows), positive=sum(x > 0 for x in counts), pairs=sum(counts),
                chest=chest, peak=max(counts))


def compare(before, after, order=ORDER):
    keys = validate_rows(before, order)
    require(keys == validate_rows(after, order), "Clip, occurrence or sample time mismatch")
    result = dict(previous=totals(before), current=totals(after), added=[], cleared=[])
    for key, a, b in zip(keys, before, after, strict=True):
        if bool(a["body"]) != bool(b["body"]):
            result["added" if b["body"] else "cleared"].append(key)
    return result


def evidence(root, version, role, suffix, expected_hash):
    key = role + suffix
    directory = root / f"pass{version}" / "audit" / key
    model = root / ("pass30" if role == "amemori_sumiha" else f"pass{version}")
    model = model / role / "candidate" / f"chr_protagonist_{key}.glb"
    body = read(directory / "body.json")
    require(body["sha256"] == expected_hash == digest(model), f"Model drift: {model}")
    rows = body["frames"]
    capture = read(directory / "capture.json")
    require(capture["role"] == role and capture["lod"] is bool(suffix), "Wrong role or LOD")
    require(capture["frames"] == len(rows) and capture["bones"] == len(capture["names"]),
            "Capture dimensions disagree")
    require((directory / "extra.bin").stat().st_size == len(rows) * capture["bones"] * 64,
            "Matrix file length mismatch")
    require(capture["clips"] == [r["clip"] for r in rows if r["time"] == 0]
            and len(set(capture["clips"])) == 29, "Clip coverage mismatch")
    labels = read(directory / "labels.json")
    for row, label in zip(rows, labels, strict=True):
        require((row["row"], row["clip"], row["time"]) == (label["j"], label["clip"], label["t"]),
                "Capture labels disagree with scan")
    if role == "amemori_sumiha":
        require(len(capture["cuffs"]) == len(ORDER) and
                all(x["carries"] == 2 for x in capture["cuffs"]), "Cuff state transfer incomplete")
    return rows


def inspect(root):
    current = root / "Art/_incoming/current"
    receipt = read(ROOT / "docs/pipeline/characters/motion39-receipt.json")
    errors = []
    results = {}
    for name, expected in receipt.items():
        path = root / name
        try:
            require(path.resolve().is_relative_to(root) and path.is_file(), f"Missing input: {name}")
            require(digest(path) == expected, f"Changed input: {name}")
        except (ValueError, OSError) as exc:
            errors.append(str(exc))
    if errors:
        return results, errors
    old = read(current / "pass38/summary.json")["body"]
    new = read(current / "pass39/summary.json")["results"]
    for role in ROLES:
        for suffix in ("", "_LOD1"):
            key = role + suffix
            try:
                a = evidence(current, 38, role, suffix, old[key]["sha256"])
                b = evidence(current, 39, role, suffix, new[key]["model"])
                diff = compare(a, b)
                for side in ("previous", "current"):
                    require(all(new[key][side][k] == n for k, n in diff[side].items()),
                            f"Stale summary: {side}")
                results[key] = diff
            except (OSError, TypeError, KeyError, ValueError) as exc:
                errors.append(f"{key}: {exc}")
    return results, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Checkout or restored project root")
    parser.add_argument("--json", action="store_true", help="Include each added and cleared sample")
    args = parser.parse_args()
    results, errors = inspect(args.root.resolve())
    if args.json:
        print(json.dumps(dict(results=results, errors=errors, acceptance="unassessed")))
    else:
        for key, diff in results.items():
            a, b = diff["previous"], diff["current"]
            print(f"{key} ({b['n']} samples): hits {a['positive']} -> {b['positive']}, "
                  f"added {len(diff['added'])}, cleared {len(diff['cleared'])}, "
                  f"pairs {a['pairs']} -> {b['pairs']}, chest {a['chest']} -> {b['chest']}")
        for issue in errors[:10]:
            print(issue)
        if errors:
            print(f"{len(errors)} issue(s). Use --json for the full list. No fallback.")
        print("Recorded evidence only. Naturalness, severity and release remain unassessed.")
    return 2 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
