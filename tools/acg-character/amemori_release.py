"""Stage or verify the selected Amemori room. The 828C combat room has its own launcher."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import queue
import shutil
import sys
import tempfile
from urllib.request import urlopen

from check_amemori_study import ROOT, MODEL, digest, load_index, require, verify as verify_study

MANIFEST = json.loads(Path(__file__).with_name("amemori-release.json").read_bytes())
VERSION = MANIFEST["selection"]
ROLE = MANIFEST["role"]
PORT = MANIFEST["port"]
BASE = ROOT / "Art/_incoming/astraArt18/fitting"
DEST = BASE / ("release-" + VERSION)
URL = f"http://127.0.0.1:{PORT}"
ENTRY = MANIFEST["entry"]
CAST = ROOT / ".local/cast-1230"


def labelled(source):
    text = source.decode("utf8")
    old = "   const text=window.p3Before?'P2 細節精修 · 19865':'多視角精修 · 待確認';"
    require(text.count(old) == 1, "Unexpected original viewer label")
    new = """   const lead=source.includes('amemori_sumiha-');
   ctl.options[0].textContent=lead?'Release C150 · 雨森':'多視角精修 · 輕量化';
   const text=window.p3Before?'P2 細節精修 · 19865':lead?'Release C150 · 雨森':'多視角精修 · 待確認';"""
    return text.replace(old, new).encode("utf8")


def verify(folder=DEST, live=False):
    for file, expected in MANIFEST["files"].items():
        require(digest(folder / file) == expected, "Release drift " + file)
    spec = json.loads((folder / "motion.json").read_bytes())
    require(spec["roles"][ROLE]["sha256"] == digest(folder / MODEL), "Motion binding")
    require(json.loads((folder / "stage.json").read_bytes()) == {"port": PORT}, "Port")
    if live:
        with urlopen(URL + "/", timeout=30) as reply:
            require(reply.url == URL + ENTRY, "Landing page")
        for route, expected in MANIFEST["served"].items():
            with urlopen(URL + "/" + route, timeout=90) as reply:
                require(reply.status == 200 and hashlib.file_digest(reply, "sha256").hexdigest() == expected,
                        "Served bytes differ " + route)


def stage():
    if DEST.exists():
        verify()
        return
    index = load_index()
    verify_study(index, VERSION, ROOT / ".local")
    row = index[VERSION]
    source = ROOT / ".local" / row["folder"] / row["slot"]
    require(digest(source / "SHA256SUMS.txt") == MANIFEST["source_manifest"], "Source drift")
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        target = Path(tmp) / DEST.name
        target.mkdir()
        for file in MANIFEST["files"]:
            if file == "studio.js":
                (target / file).write_bytes(labelled((source / file).read_bytes()))
            elif file == "stage.json":
                (target / file).write_text(json.dumps({"port": PORT}), encoding="ascii")
            else:
                shutil.copyfile(source / file, target / file)
        verify(target)
        target.rename(DEST)


def cast_server():
    def load(name):
        path = CAST / (name + ".py")
        require(digest(path) == MANIFEST["host"][name], "Cast host drift " + name)
        spec = importlib.util.spec_from_file_location("release_" + name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    # The original room imports its local queue.py under the standard library name.
    sys.path.insert(0, str(CAST))
    try:
        sys.modules["queue"] = load("queue")
        host = load("cloud_room")
    finally:
        sys.modules["queue"] = queue
        sys.path.remove(str(CAST))
    return host.server(4, PORT - 19866)


def serve():
    with cast_server() as server:
        require(server.server_address == ("127.0.0.1", PORT), "Unexpected bind")
        for route, file in MANIFEST["overrides"].items():
            server.room_overrides["/" + route] = DEST / file

        class Selected(server.RequestHandlerClass):
            def do_GET(self):
                if self.path == "/":
                    self.send_response(302)
                    self.send_header("Location", ENTRY)
                    self.end_headers()
                else:
                    super().do_GET()

        server.RequestHandlerClass = Selected
        print("Serving", URL, flush=True)
        server.serve_forever()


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
