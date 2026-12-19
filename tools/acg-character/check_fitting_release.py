"""Verify the selected local fitting Release and 40b viewer inputs, read-only."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import static_room  # noqa: E402
from check_astra40b import evidence_paths, inspect_role, shared, ROLES  # noqa: E402

RECEIPT = ROOT / "docs/pipeline/characters/fitting-release-evidence.json"


def paths():
    result = set(evidence_paths())
    result.update(static_room.release_resources().values())
    result.update(ROOT / name for name in (
        "character-skill-demo.html", "tools/character-room/studio.js",
        "tools/character-room/release-resources.json", "tools/acg-character/check_fitting_release.py"))
    result.update((static_room.release_room / name) for name in ("enabled", "show/panel.html", "show/style.css"))
    for role in ROLES:
        result.add(static_room.art / role / "final.glb")
        for angle in ("front", "3quarter", "side", "back"):
            result.add(static_room.art / role / "refs" / ("chr_protagonist_" + role + "_01_portrait_" + angle + ".png"))
    result.update((static_room.art / "fitting/props").glob("tryon_action_*.glb"))
    return result


def fingerprint():
    result = {}
    for path in sorted(paths()):
        path = path.resolve(strict=True)
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError("Invalid release input: " + str(path))
        with path.open("rb") as stream:
            result[path.relative_to(ROOT).as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fingerprint", action="store_true", help="Print a new post-cleanup receipt to stdout")
    args = parser.parse_args()
    try:
        shared(False)
        for role in ROLES:
            inspect_role(role)
        current = fingerprint()
        if args.fingerprint:
            print(json.dumps(current, indent=2, sort_keys=True))
            return
        expected = json.loads(RECEIPT.read_bytes())
        drift = sorted(k for k in current.keys() | expected.keys() if current.get(k) != expected.get(k))
        if drift:
            raise ValueError("Release input drift: " + ", ".join(drift))
        print("Local fitting Release and 40b inputs:", len(current), "hashes match")
        print("Receipt is a post-cleanup snapshot, not proof of historical capture or Unity acceptance.")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(str(exc))


if __name__ == "__main__":
    main()
