"""Verify the user-designated motion viewer without modifying an extracted tree."""
import argparse
import hashlib
import json
from pathlib import Path


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(root, receipt):
    root = root.resolve(strict=True)
    manifest = root / "Art/_incoming/current/release36/manifest.json"
    if sha256(manifest) != receipt["manifest_sha256"]:
        raise ValueError("Unrecognized release manifest")
    data = json.loads(manifest.read_bytes())
    if data["release"] != receipt["version"] or data["channel"] != "Release":
        raise ValueError("Incorrect release")
    for name, (size, digest) in data["files"].items():
        path = (root / name).resolve(strict=True)
        if not path.is_relative_to(root) or path.stat().st_size != size or sha256(path) != digest:
            raise ValueError(f"Missing or modified release file: {name}")
    print(data["release"], len(data["files"]), "verified files")
    print(receipt["quality"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    project = Path(__file__).resolve().parents[2]
    record = project / "docs/pipeline/characters/motion36-release.json"
    verify(parser.parse_args().root, json.loads(record.read_bytes()))
