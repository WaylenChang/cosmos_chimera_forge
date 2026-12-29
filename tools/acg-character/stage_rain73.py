"""Stage a fresh editable Amemori study. Keep historical runs and servers intact."""
import argparse
from pathlib import Path
import re
import socket

from verify_rain73 import BASE, MODEL, PINS, digest, load, require, verify

COMMON = ("base.glb", "model.py", "build.py", "studio.js", "probe.js", "start.py", "editable.py")
EXTRA = {72: ("capture.cjs",), 73: ("tailor.py", "contact.js", "apply73.py", "poses.js",
                                 "batch.cjs", "held.cjs", "measure.py", "self73.py")}


def stage(source, dest, study, port):
    require(1024 <= port <= 65535 and port not in (18671, 18672, 18673), "Choose a fresh port")
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", port))
    files = {}
    for name in COMMON + EXTRA[study]:
        data = (source / name).read_bytes()
        if name in ("start.py", "capture.cjs", "held.cjs"):
            token = str(18600 + study).encode()
            require(data.count(token) == 1, f"Unexpected room template {name}")
            data = data.replace(token, str(port).encode())
        files[name] = data
    dest.mkdir(exist_ok=False)
    for name, data in files.items():
        with (dest / name).open("xb") as target:
            target.write(data)
        require((dest / name).read_bytes() == data, name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("port", type=int)
    parser.add_argument("--study", type=int, choices=EXTRA, default=73)
    args = parser.parse_args()
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.name)
            and not Path(args.name).is_reserved(), "Use one new fitting folder name")
    source = verify(args.study)
    if args.study == 73:
        require(digest(BASE / "rain72/studio.js") == load(PINS)["72"]["studio.js"], "72 player drift")
    dest = BASE / args.name
    stage(source, dest, args.study, args.port)
    print(f"Staged {dest}. Run python -B build.py there before edits.")
    print(f"Expected {MODEL} SHA-256: {digest(source / MODEL)}")
