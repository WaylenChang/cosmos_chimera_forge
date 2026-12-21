"""Verify or serve the selected local fitting room without changing the study."""
import argparse
import json
from http.client import HTTPConnection
from hashlib import sha256
from stage_astra22 import room
from verify_fit63 import BASE, PINS, ROLES, digest, require

SOURCE = BASE / "hang61fit63c"
PORT = 18581
DEST = BASE / "release-63c"


def verify():
    evidence = json.loads(PINS.read_bytes())
    for folder in (SOURCE, BASE / "hang61a"):
        require(digest(folder / "review/served.json") == evidence[folder.name]["review/served.json"],
                "Receipt drift " + folder.name)
    receipt = json.loads((SOURCE / "review/served.json").read_bytes())
    pins = json.loads((BASE / "hang61a/review/served.json").read_bytes())
    for role in ROLES:
        key = role + "-astra_fit.glb"
        receipt[key] = pins[key]
    for name, expected in receipt.items():
        path = SOURCE / name.replace("-astra_fit", "")
        require(digest(path) == expected, name)
    script = (SOURCE / "studio.js").read_bytes()
    for old, new in [("服裝候選 58 · 袖擺", "本機 Release · 63c"),
                     ("Release · 手繪柔光", "Release 63c · 手繪柔光")]:
        require(script.count(old.encode()) == 1, old)
        script = script.replace(old.encode(), new.encode())
    receipt["studio.js"] = sha256(script).hexdigest()
    runner = (SOURCE / "verify.cjs").read_bytes().replace(b":18580/", b":18581/")
    files = {"studio.js": script, "stage.json": json.dumps(dict(port=PORT)).encode(),
             "verify.cjs": runner}
    if not DEST.exists():
        DEST.mkdir()
        for name, data in files.items():
            (DEST / name).write_bytes(data)
        for role in ROLES:
            name = role + ".glb"
            (DEST / name).write_bytes((SOURCE / name).read_bytes())
    for name, data in files.items():
        require((DEST / name).read_bytes() == data, name)
    for role in ROLES:
        require(digest(DEST / (role + ".glb")) == receipt[role + "-astra_fit.glb"], role)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--serve", action="store_true")
    mode.add_argument("--live", action="store_true")
    args = parser.parse_args()
    receipt = verify()
    if args.live:
        for name, expected in receipt.items():
            conn = HTTPConnection("127.0.0.1", PORT, timeout=20)
            try:
                conn.request("GET", "/" + name)
                response = conn.getresponse()
                require(response.status == 200 and sha256(response.read()).hexdigest() == expected, name)
            finally:
                conn.close()
    print("Release 63c verified", len(receipt), "inputs", flush=True)
    if args.serve:
        with room(DEST) as server:
            for name in receipt:
                server.room_overrides.setdefault("/" + name, SOURCE / name)
            server.serve_forever()
