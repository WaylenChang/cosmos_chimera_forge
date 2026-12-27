"""Recompute the 812 cold and warm gates from saved foreground submissions."""

import argparse
import json
import math
import sys
from pathlib import Path

LANES = {"Left", "Right", "waist"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def window(rows):
    gaps = [b["stamp"] - a["stamp"] for a, b in zip(rows, rows[1:])]
    require(all(math.isfinite(g) and g > 0 for g in gaps), "invalid timestamps")
    elapsed = (rows[-1]["stamp"] - rows[0]["stamp"]) / 1000
    fps = len(gaps) / elapsed
    start, end = rows[0]["debt"], rows[-1]["debt"]
    passed = (elapsed >= 20 and 30 <= fps < 30.09 and
              max(start, end) < 1 / 30 and end - start <= .001)
    worst = max(gaps)
    at = gaps.index(worst) + 1
    return {"fps": fps, "pass": passed, "worst": worst, "at": rows[at]["steps"],
            "p95": sorted(gaps)[int(.95 * len(gaps))],
            "late": sum(g > 2000 / 30 for g in gaps),
            "entry": start * 1000, "end": end * 1000,
            "peak": max(r["debt"] for r in rows) * 1000}


def evaluate(data):
    require(data["hidden"] is False and data["freeze"] is False, "inactive capture")
    require(set(data["lanes"]) == LANES and
            all(lane["errors"] == 0 for lane in data["lanes"].values()), "worker error")
    rows = data["raw"][:727]
    require(len(rows) == 727 and rows[0]["steps"] == 0, "missing submission")
    first = rows[0]
    require(len(first["done810"]) == 3, "missing lane")
    for i, row in enumerate(rows):
        require(row["initial"] == first["initial"] and
                all(row[k] == first[k] + i for k in ("steps", "paints", "body")) and
                row["done810"] == [v + i for v in first["done810"]] and
                abs(row["time"] - i / 30) < 1e-6 and math.isfinite(row["debt"]) and
                row["tri"] > 0 and row["calls"] > 0, f"invalid submission {i}")
    cold, warm = window(rows), window(rows[96:])
    return cold, warm, cold["pass"] and warm["pass"] and cold["late"] == 0


def audit(batch, expected):
    entries = read(batch / "review.json")
    # The original 812 writer placed untagged runs in the stage directory.
    legacy = batch.name.startswith("812")
    stage = batch if legacy else batch.parent
    timed = [e for e in entries if "cold" in e or "warm" in e or "continuous" in e]
    require(len(timed) == expected > 0, "unexpected timed run count")
    seen = set()
    passed = gaps = 0
    for entry in timed:
        name = entry["receipt"]
        folder = (stage / name).resolve()
        require(folder.parent == stage.resolve() and folder.name == name and
                name.startswith("check-") and name not in seen, "invalid or reused receipt")
        seen.add(name)
        tag = entry.get("tag", stage.name if legacy else None)
        require(tag == stage.name and read(folder / "errors.json") == []
                and entry["errors"] == [0, 0, 0], f"{name} identity or errors")
        cold, warm, ok = evaluate(read(folder / "data.json"))
        saved = read(folder / "summary.json")
        require(all(k in saved for k in ("cold", "warm", "continuous", "errors")) and
                all(entry[k] == v for k, v in saved.items()), f"{name} summary drift")
        for key, result in (("cold", cold), ("warm", warm)):
            require(all(entry[key][k] == v for k, v in result.items()),
                    f"{name} {key} disagrees with raw submissions")
        require(entry["continuous"] is ok, f"{name} continuous flag drift")
        passed += ok
        gaps += cold["late"]
        print(name, entry["task"], "PASS" if ok else "FAIL",
              f"cold={cold['fps']:.5f} warm={warm['fps']:.5f}",
              f"gaps={cold['late']} worst={cold['worst']:.2f}ms tick={cold['at']}",
              f"end_debt={cold['end']:.2f}ms")
    print(f"continuous={passed}/{expected} intervals={expected * 726} gaps={gaps}")
    return int(passed != expected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path)
    parser.add_argument("--expected", type=int, required=True)
    args = parser.parse_args()
    args.batch = args.batch.resolve()
    try:
        sys.exit(audit(args.batch, args.expected))
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError) as error:
        print(f"Invalid evidence: {error}", file=sys.stderr)
        sys.exit(2)
