"""Stage once or verify the rollback Amemori fitting Release."""
import argparse
import json
import amemori_room
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

from verify_fit63 import BASE, digest, require

MANIFEST = json.loads(Path(__file__).with_name("amemori-324F.json").read_bytes())
ROLE = MANIFEST["role"]
VERSION = MANIFEST["selection"]
PORT = MANIFEST["port"]
DEST = BASE / ("release-" + VERSION)
KEY = f"local:chr_protagonist_{ROLE}:astra_fit"
ENTRY = f"/character-skill-demo.html?character=chr_protagonist_{ROLE}&version={KEY}"
URL = f"http://127.0.0.1:{PORT}"


def replace_once(data, before, after):
    require(data.count(before.encode()) == 1, before)
    return data.replace(before.encode(), after.encode())


def build(folder):
    for name, expected in MANIFEST["inputs"].items():
        origin = "hang61fit63c" if name.endswith((".bin", ".json")) else MANIFEST["source"]
        data = (BASE / origin / name).read_bytes()
        require(sha256(data).hexdigest() == expected, name)
        if name == "studio.js":
            # Only the selected role may display the Release label.
            data = replace_once(data, "'rain82silk92 \u00b7 \u624b\u7e6a\u67d4\u5149'",
                f"(o.value==='{KEY}'?'Release {VERSION}':'rain82silk92')+' \u00b7 \u624b\u7e6a\u67d4\u5149'")
            data = replace_once(data, "'\u672c\u6a5f\u8a66\u8863 \u00b7 rain82silk92'",
                f"(currentKey==='{KEY}'?'Release {VERSION}':'\u672c\u6a5f\u8a66\u8863 \u00b7 rain82silk92')")
        if name == "verify.cjs":
            data = replace_once(data, ":19128/", f":{PORT}/")
        (folder / name).write_bytes(data)
    (folder / "stage.json").write_text(json.dumps(dict(port=PORT)), encoding="ascii")


def verify(folder=DEST, live=False):
    amemori_room.verify(folder, live, MANIFEST, URL, ENTRY)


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
