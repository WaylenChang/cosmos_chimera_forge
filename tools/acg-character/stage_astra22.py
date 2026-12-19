"""Make a new working copy or serve one via the existing Astra room."""
import argparse
import json
import shutil
import sys
from pathlib import Path

from check_astra22 import ROOT, ROLES, audit, require, sha

INPUTS = ("studio.js", "inspect.js", "paired.js", "switch.js", "verify.cjs",
          *(role + ".glb" for role in ROLES))


def stage(workspace, dest, port):
    require(1024 <= port <= 65535, "Use an unprivileged loopback port")
    require(not dest.exists(), "Choose an unused directory")
    audit(workspace)
    source = workspace / "review22"
    runner = (source / "verify.cjs").read_text(encoding="utf8")
    origin = "http://127.0.0.1:18352/"
    require(runner.count(origin) == 1, "Unexpected viewer route")
    dest.mkdir()
    for name in INPUTS:
        if name == "verify.cjs":
            text = runner.replace(origin, f"http://127.0.0.1:{port}/")
            (dest / name).write_text(text, encoding="utf8", newline="\n")
        else:
            shutil.copyfile(source / name, dest / name)
    record = dict(port=port, initial={name: sha(dest / name) for name in INPUTS})
    (dest / "stage.json").write_text(json.dumps(record, indent=2), encoding="utf8")
    print(f"Staged inputs only at {dest}")


def room(directory):
    sys.path.insert(0, str(ROOT / "tools"))
    import static_room as host

    port = json.loads((directory / "stage.json").read_bytes())["port"]
    require(1024 <= port <= 65535, "Invalid room port")
    require(f"http://127.0.0.1:{port}/" in (directory / "verify.cjs").read_text(encoding="utf8"),
            "Runner and server ports differ")
    files = {"/studio.js": directory / "studio.js"}
    props = host.art / "fitting/props"
    files["/shared/tools.json"] = props / "tools.json"
    files.update({"/shared/" + p.name: p for p in props.glob("tryon_action_*.glb")})
    for role in ROLES:
        files[f"/{role}-astra_fit.glb"] = directory / (role + ".glb")
        files[f"/{role}-astra_art.glb"] = host.art / role / "final.glb"
        files.update({"/" + p.name: p for p in (host.art / role / "refs").glob("*.png")})
    require(all(p.is_file() for p in files.values()), "Incomplete room inputs")
    server = host.ThreadingHTTPServer(("127.0.0.1", port), host.Preview)
    server.room_revision = "40b"
    server.room_layers = ["walk40b", "stride", "shoulder40", "studio"]
    server.room_overrides = files
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    create = commands.add_parser("stage")
    create.add_argument("workspace", type=Path)
    create.add_argument("directory", type=Path)
    create.add_argument("--port", type=int, required=True)
    commands.add_parser("serve").add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.mode == "stage":
        stage(args.workspace.resolve(strict=True), args.directory.resolve(), args.port)
    else:
        with room(args.directory.resolve(strict=True)) as server:
            print(f"Staged Astra room on http://127.0.0.1:{server.server_port}/", flush=True)
            server.serve_forever()
