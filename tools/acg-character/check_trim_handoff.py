"""Offline C153 evidence check. Optionally compare the three 19829 lab inputs.

No launcher, staging, publishing or Drive access. The historical Drive record
establishes identity at delivery, not present remote availability.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path, PurePosixPath
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

import amemori_release153 as release

DATA = Path(__file__).resolve().parents[2] / ".local/release-c153-20270102"
RECEIPT = "0f0696317d20e7be85b125f8967e4edbe3637ffe18cd90ee5b6f134a8aec573c"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def members(path, expected):
    with ZipFile(path) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) and set(names) == set(expected) | {"SHA256SUMS.txt"},
                "ZIP inventory drift")
        lines = z.read("SHA256SUMS.txt").decode("utf-8").splitlines()
        require(sorted(lines) == sorted(v["sha256"] + "  " + k for k, v in expected.items()),
                "Embedded digest list differs from the external inventory")
        for name, record in expected.items():
            p = PurePosixPath(name)
            require(not p.is_absolute() and ".." not in p.parts and "\\" not in name and ":" not in name,
                    "Unsafe ZIP path")
            require(z.getinfo(name).file_size == record["bytes"], name)
            with z.open(name) as f:
                require(hashlib.file_digest(f, "sha256").hexdigest() == record["sha256"], name)


def compare(source, final, count, measurements=False):
    captures = []
    for folder in (source, final):
        capture = read(folder / "capture.json")
        require(not capture["errors"] and capture["initial"] == capture["restored"] == 99, folder)
        captures.append(capture)
    if measurements:
        a, b = [v["samples"] for v in captures]
        require(len(a) == 64 and a == b and len({r["tag"] for r in a}) == len(a), "Measurement drift")
    def images(folder):
        return {p.relative_to(folder): digest(p) for p in folder.rglob("*.png")}
    a, b = images(source), images(final)
    require(len(a) == count and a == b, "Render inventory or pixel file mismatch")


def audit(live_lab):
    receipt = DATA / "drive-verified.json"
    require(digest(receipt) == RECEIPT, "C153 delivery record changed")
    record = read(receipt)
    pointer = DATA / "current-C153.json"
    selected = read(pointer)
    require(selected["release"] is True and selected["version"] == record["version"] == release.VERSION == "C153"
            and selected["previous_version"] == "C150", "Selection changed")
    remote = {row["id"]: row for row in record["current"] + record["evidence"]}
    require(len(remote) == 6 and len(record["backup"]) == 3, "Delivery coverage")
    for row in selected["files"] + selected["evidence"]:
        r = remote[row["id"]]
        require(r["parent_ids"] and row["bytes"] == int(r["size"]) and
                row["sha256"] == r["sha256_checksum"] and Path(row["name"]).name == r["title"], row["name"])
    require(any(digest(pointer) == r["sha256_checksum"] for r in record["current"]), "Selection bytes")
    release.verify()
    for name, sha in release.MANIFEST["files"].items():
        require(digest(DATA / name) == sha and sha in {f["sha256"] for f in selected["files"]}, name)
    for kind in ("release", "review"):
        path = DATA / ("C153-" + kind + ".zip")
        row = next(r for r in record["evidence"] if r["title"] == path.name)
        require(digest(path) == row["sha256_checksum"], path)
        members(path, read(DATA / (kind + "-members.json")))
    for src, dst, n in (("source", "final1", 44), ("cast1", "final1cast", 29)):
        compare(DATA / src / release.ROLE, DATA / dst / release.ROLE, n, src == "source")
    print("C153 staged assets, archived delivery record, two ZIPs, 73 PNG pairs and 64 measurements match.")
    if live_lab:
        for name in release.MANIFEST["source"]:
            with urlopen("http://127.0.0.1:19829/" + name, timeout=60) as reply:
                require(hashlib.file_digest(reply, "sha256").hexdigest() == release.MANIFEST["served"][name],
                        "Lab differs from labelled C153 snapshot: " + name)
        print("19829 labelled player, actor and viewer match C153.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live-lab", action="store_true", help="Use the running lab on port 19829")
    try:
        audit(parser.parse_args().live_lab)
    except (OSError, KeyError, ValueError, BadZipFile, StopIteration) as exc:
        sys.exit("C153 check failed: " + str(exc))
