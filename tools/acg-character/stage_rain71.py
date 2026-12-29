"""Create an independent Amemori revision from verified study 71, without starting a room."""
import argparse
import re
import shutil
import socket

from verify_rain71 import BASE, PINS, check, digest, load, require

INPUTS = ("base.glb", "model.py", "build.py", "studio.js", "probe.js", "audit.py",
          "editable.py", "start.py", "capture.cjs")


def stage(source, dest, port):
    require(1024 <= port <= 65535, "Choose a loopback port from 1024 to 65535")
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", port))
    edits = {}
    for name, token, replacement, expected in (
        ("start.py", b"18671", str(port).encode(), 1),
        ("capture.cjs", b"18671", str(port).encode(), 1),
        ("editable.py", b"Sumiha71.blend", b"Sumiha.blend", 2),
    ):
        data = (source / name).read_bytes()
        require(data.count(token) == expected, "Unexpected template " + name)
        edits[name] = data.replace(token, replacement)
    dest.mkdir(exist_ok=False)
    for name in INPUTS:
        target = dest / name
        if name in edits:
            target.write_bytes(edits[name])
        else:
            shutil.copyfile(source / name, target)
            require(digest(target) == digest(source / name), name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="New folder name under the fitting root")
    parser.add_argument("port", type=int)
    args = parser.parse_args()
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.name), "Use a single study name")
    source = check(71, load(PINS)["71"])
    dest = BASE / args.name
    stage(source, dest, args.port)
    print(f"Staged source only in {dest}. Run python -B build.py there before serving.")
