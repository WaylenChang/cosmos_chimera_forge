"""Stage once or verify the selected local Amemori fitting Release."""
import argparse
import json
import amemori_room
from hashlib import sha256
from urllib.request import urlopen
from pathlib import Path

from verify_fit63 import BASE, digest, require

MANIFEST = json.loads(Path(__file__).with_name("amemori-release828.json").read_bytes())
ROLE = MANIFEST["role"]
VERSION = MANIFEST["selection"]
PORT = MANIFEST["port"]
DEST = BASE / ("release-" + VERSION)
KEY = f"local:chr_protagonist_{ROLE}:astra_fit"

ENTRY = f"/character-skill-demo.html?character=chr_protagonist_{ROLE}&version={KEY}&gait=atk_sword_2h_sweep_r"
URL = f"http://127.0.0.1:{PORT}"


def replace_once(data, before, after):
    require(data.count(before.encode()) == 1, before)
    return data.replace(before.encode(), after.encode())


def build(folder):
    for name, expected in MANIFEST["inputs"].items():
        source = BASE / MANIFEST["source"] / name
        require(digest(source) == expected, name)
        if name not in MANIFEST["generated"]:
            (folder / name).hardlink_to(source)
            continue
        data = source.read_bytes()
        if name == "studio.js":
            label = "828C · 雨森 戰鬥循環".encode()
            require(data.count(label) == 2, "Unexpected role labels")
            data = data.replace(label, b"Release " + label)
        elif name == "verify.cjs":
            data = replace_once(data, ":19747/", f":{PORT}/")
        else:
            raise ValueError(name)
        (folder / name).write_bytes(data)
    (folder / "stage.json").write_text(json.dumps(dict(port=PORT)), encoding="ascii")


def verify(folder=DEST, live=False):
    require(json.loads((folder / "stage.json").read_bytes()) == {"port": PORT}, "Port drift")
    amemori_room.verify(folder, live, MANIFEST, URL, ENTRY)
    if live:
        # The viewer rewrites the revision hooks before serving pinned controls.
        with urlopen(URL + "/room.js", timeout=15) as response:
            require(sha256(response.read()).hexdigest() == MANIFEST["served_controls"], "Controls drift")


def stage():
    amemori_room.stage(DEST, build, verify)


def serve():
    amemori_room.serve(DEST, MANIFEST, ENTRY)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    for mode in ("stage", "live", "serve"):
        modes.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    if args.stage:
        stage()
    verify(live=args.live)
    print(f"Amemori Release {VERSION} verified. {URL}/", flush=True)
    if args.serve:
        serve()
