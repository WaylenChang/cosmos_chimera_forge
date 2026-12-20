"""Reconstruct the local Tailor 36 viewer and focused walking/running replay."""
import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path

import stage_tailor35 as control

PATCH = Path(__file__).with_name("tailor36.patch")
STUDIO = "3378254618048c33dfa052978c6e0f20bbce262ac078b2ac991e356cd9f6979d"


def rebuild():
    files = control.rebuild()
    names = ("studio.js", "audit.js", "audit.cjs")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in names:
            (root / name).write_bytes(files[name].replace(b"\r\n", b"\n"))
        subprocess.run(["git", "apply", "--no-index", "-"], cwd=root, check=True,
                       input=PATCH.read_bytes().replace(b"\r\n", b"\n"))
        for name in names:
            files[name] = control.windows((root / name).read_text(encoding="utf8"))
    control.require(hashlib.sha256(files["studio.js"]).hexdigest() == STUDIO,
                    "Tailor 36 viewer differs from the reviewed candidate")
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path)
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    if (args.stage is None) != (args.port is None):
        parser.error("Supply --stage and --port together")
    data = rebuild()
    if args.stage:
        control.stage(data, args.stage, args.port)
    print("Verified Tailor 36")
