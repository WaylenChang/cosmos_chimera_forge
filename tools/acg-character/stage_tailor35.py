"""Rebuild the frozen Tailor 35 viewer in memory or stage an independent copy."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

from check_astra22 import require
from inspect_tailor import pins
from paint_release import BASE, inputs

SOURCE = Path(__file__).with_name("tailor35")


def windows(text):
    return text.replace("\n", "\r\n").encode("utf8")


def rebuild():
    files = inputs()
    # The patch uses LF offsets against the exact pinned Release, never a live checkout.
    with tempfile.TemporaryDirectory() as tmp:
        studio = Path(tmp) / "studio.js"
        studio.write_bytes(files["studio.js"].replace(b"\r\n", b"\n"))
        patch = (SOURCE / "studio.patch").read_text(encoding="ascii")
        subprocess.run(["git", "apply", "--no-index", "--unidiff-zero", "-"],
                       input=patch.encode("ascii"), cwd=tmp, check=True)
        text = studio.read_text(encoding="utf8")
    # Keep the localized product marker byte-identical to the selected candidate.
    old = "\u672c\u6a5f Release"
    require(text.count(old) == 1, "Unexpected label")
    files["studio.js"] = windows(text.replace(old, "\u670d\u88dd\u5019\u9078 35"))
    for name in ("audit.js", "audit.cjs"):
        text = (SOURCE / name).read_text(encoding="ascii")
        files[name] = windows(text.rstrip() + ("\n" * (5 if name == "audit.cjs" else 1)))
    files = {name: files[name] for name in pins(35)}
    for name, digest in pins(35).items():
        require(hashlib.sha256(files[name]).hexdigest() == digest, "Reconstruction drift: " + name)
    return files


def stage(files, destination, port):
    require(1024 <= port <= 65535 and port not in (18375, 18376, 18377), "Use a fresh port")
    require(destination.parent.resolve() == BASE.resolve(), "Use a new fitting sibling")
    destination.mkdir(exist_ok=False)
    for name, data in files.items():
        if name == "audit.cjs":
            require(data.count(b"127.0.0.1:18377/") == 1, "Unexpected audit route")
            data = data.replace(b"127.0.0.1:18377/", f"127.0.0.1:{port}/".encode())
            # Refuse a reused output directory before the runner can overwrite receipts.
            guard = b"require('node:fs').mkdirSync(require('node:path').resolve(__dirname,process.env.OUT));\r\n"
            data = guard + data
            (destination / "verify.cjs").write_bytes(data)
        (destination / name).write_bytes(data)
    (destination / "stage.json").write_text(json.dumps({"port": port}), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path)
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    if (args.stage is None) != (args.port is None):
        parser.error("Supply --stage and --port together")
    data = rebuild()
    print("Verified Tailor 35 studio, runner, probe and three models")
    if args.stage:
        stage(data, args.stage, args.port)
        print("Staged", args.stage)

