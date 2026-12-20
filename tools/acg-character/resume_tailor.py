"""Check the requested Tailor control against staged files, receipts and loopback."""
import argparse
import hashlib
from http.client import HTTPConnection
import json

import stage_tailor39 as control
from paint_release import BASE, ROLES, require, sha

ROOM = BASE / "tailor39"
PORT = 18381
ROLE = "amemori_sumiha"


def verify_receipt(folder, expected):
    receipt = json.loads((folder / "served.json").read_bytes())
    for route, digest in expected.items():
        require(receipt.get(route) == digest, f"{folder.name}: missing or stale {route}")


def live_digest(route, port=PORT):
    conn = HTTPConnection("127.0.0.1", port, timeout=15)
    try:
        conn.request("GET", "/" + route)
        with conn.getresponse() as response:
            require(response.status == 200, f"{route}: HTTP {response.status}")
            return hashlib.file_digest(response, "sha256").hexdigest()
    finally:
        conn.close()


def verify(files, live=False):
    require(json.loads((ROOM / "stage.json").read_bytes())["port"] == PORT, "Wrong room port")
    routes = {"studio.js": "studio.js", **{r + "-astra_fit.glb": r + ".glb" for r in ROLES}}
    expected = {}
    for route, name in routes.items():
        digest = hashlib.sha256(files[name]).hexdigest()
        require(sha(ROOM / name) == digest, f"Staged file drift: {name}")
        expected[route] = digest
    for folder, roles in (("final30", [ROLE]), ("final60", [ROLE]),
                          ("others", [r for r in ROLES if r != ROLE])):
        names = ["studio.js", *(r + "-astra_fit.glb" for r in roles)]
        verify_receipt(ROOM / folder, {name: expected[name] for name in names})
    control.check(ROOM)
    if live:
        for route, digest in expected.items():
            require(live_digest(route) == digest, f"Wrong live build: {route}")
        character = "chr_protagonist_" + ROLE
        print(f"http://127.0.0.1:{PORT}/character-skill-demo.html?"
              f"character={character}&version=local:{character}:astra_fit")
    print("Tailor 39 identity and sampled gait checks passed. No visual or release approval.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also verify the running viewer")
    args = parser.parse_args()
    verify(control.rebuild(), args.live)
