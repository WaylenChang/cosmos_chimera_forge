"""Verify, restore or serve Amemori's selected fitting room on loopback."""

import argparse
import hashlib
import json
import mimetypes
import shutil
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / "amemori-release153.json").read_bytes())
VERSION = MANIFEST["selection"]
ROLE = MANIFEST["role"]
PORT = MANIFEST["port"]
ENTRY = MANIFEST["entry"]
URL = f"http://127.0.0.1:{PORT}"
BASE = HERE.parent.parent / "Art/_incoming/astraArt18/fitting"
DEST = HERE if (HERE / "room/studio.js").is_file() else BASE / ("release-" + VERSION)


def inventory():
    return {
        **MANIFEST["files"],
        **{"room/" + k: v for k, v in MANIFEST["served"].items()},
    }


def verify(folder=DEST, live=False):
    for name, expected in inventory().items():
        with (folder / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError("Release drift " + name)
    if not live:
        return
    with urlopen(URL + "/", timeout=30) as reply:
        if reply.url != URL + ENTRY:
            raise ValueError("Unexpected landing page")
    for route, expected in MANIFEST["served"].items():
        with urlopen(URL + "/" + route, timeout=60) as reply:
            if hashlib.file_digest(reply, "sha256").hexdigest() != expected:
                raise ValueError("Served bytes differ " + route)


def stage(archive):
    if DEST.exists():
        verify()
        return
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with (
        ZipFile(archive) as source,
        tempfile.TemporaryDirectory(dir=DEST.parent) as tmp,
    ):
        target = Path(tmp) / DEST.name
        for name in inventory():
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with source.open(name) as stream, path.open("xb") as out:
                shutil.copyfileobj(stream, out)
        verify(target)
        target.rename(DEST)


class FittingRoom(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urlsplit(self.path).path
        if route == "/":
            self.send_response(302)
            self.send_header("Location", ENTRY)
            self.end_headers()
            return
        name = route[1:]
        if name not in MANIFEST["served"]:
            self.send_error(404)
            return
        path = DEST / "room" / name
        mime = mimetypes.guess_type(name)[0] or "application/octet-stream"
        if name.startswith("__local_review__/"):
            mime = "application/json"
        if name.endswith(".js"):
            mime = "text/javascript"
        with path.open("rb") as stream:
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(path.stat().st_size))
            self.send_header("Cross-Origin-Opener-Policy", "same-origin")
            self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            shutil.copyfileobj(stream, self.wfile)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--stage", metavar="RELEASE_ZIP", type=Path)
    modes.add_argument("--live", action="store_true")
    modes.add_argument("--serve", action="store_true")
    args = parser.parse_args()
    if args.stage:
        stage(args.stage)
    verify(live=args.live)
    print(f"Amemori Release {VERSION} verified. {URL}/", flush=True)
    if args.serve:
        with ThreadingHTTPServer(("127.0.0.1", PORT), FittingRoom) as server:
            server.socket.listen(64)
            server.serve_forever()


if __name__ == "__main__":
    main()
