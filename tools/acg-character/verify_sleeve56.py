"""Read-only replay gate for the frozen Amemori 56g candidate."""
import argparse
import json

from paint_release import inputs
from tailor56 import BASE, PORT, REF, ROOT, SOURCE, live_digest, report, require, routes, sha


def evidence():
    paths = [*routes().values(), ROOT / "stage.json", ROOT / "live.json", ROOT / "review.cjs"]
    paths.extend(REF / name for name in routes() if name.startswith("chr_"))
    paths.extend(ROOT.glob("live.json-*.jpg"))
    return {p.relative_to(BASE).as_posix(): p for p in paths}


def verify(live=False):
    pins = json.loads((SOURCE / "tailor56-evidence.json").read_bytes())
    files = evidence()
    missing = sorted(k for k in pins if k not in files or not files[k].is_file())
    require(not missing, f"Restore matching local artifacts under {BASE}: {missing}")
    require(pins.keys() == files.keys(), "Unexpected evidence files in the frozen room")
    for key, path in files.items():
        require(sha(path) == pins[key], f"Archived file changed: {path}")
    require(json.loads((ROOT / "stage.json").read_bytes())["port"] == PORT, "Wrong room port")
    inputs()
    studio = (ROOT / "studio.js").read_text(encoding="utf8")
    for name in ("tension56.js", "skirt56.js"):
        require((SOURCE / name).read_text(encoding="utf8").strip() in studio, f"Player helper drift: {name}")
    if live:
        for route, path in routes().items():
            require(live_digest(route, PORT) == sha(path), f"Wrong served bytes: {route}")
        print(f"Matched {len(routes())} served routes on port {PORT}")
    report()
    print(f"Verified {len(pins)} local artifacts, 72 samples and 48 contact screens. Visual review remains open.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also verify the existing local server")
    verify(parser.parse_args().live)
