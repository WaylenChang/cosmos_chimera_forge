"""Shared local fitting Release checks and server."""
import tempfile
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

from stage_astra22 import room
from verify_fit63 import BASE, digest, require

def verify(folder, live, MANIFEST, URL, ENTRY):
    checks = MANIFEST["inputs"] | MANIFEST["generated"]
    for name, expected in checks.items():
        require(digest(folder / name) == expected, f"Release drift in {name}")
        if live and (name == "studio.js" or name.endswith((".glb", ".bin")) or name == "original.json"):
            path = name.replace(".glb", "-astra_fit.glb")
            with urlopen(URL + "/" + path, timeout=30) as response:
                require(sha256(response.read()).hexdigest() == expected, path)
    if live:
        with urlopen(URL + "/", timeout=15) as response:
            require(response.url == URL + ENTRY, response.url)


def stage(DEST, build, verify):
    if DEST.exists():
        verify()
        return
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        target = Path(tmp) / DEST.name
        target.mkdir()
        build(target)
        verify(target)
        target.rename(DEST)


def serve(DEST, MANIFEST, ENTRY):
    with room(DEST) as server:
        class Selected(server.RequestHandlerClass):
            def do_GET(self):
                if self.path == "/":
                    self.send_response(302)
                    self.send_header("Location", ENTRY)
                    self.end_headers()
                else:
                    super().do_GET()

            def end_headers(self):
                self.send_header("Cross-Origin-Opener-Policy", "same-origin")
                self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
                super().end_headers()
        server.RequestHandlerClass = Selected
        for name in MANIFEST["inputs"]:
            if name == "room.js" or name.endswith((".bin", ".json")):
                server.room_overrides["/" + name] = DEST / name
        server.serve_forever()
