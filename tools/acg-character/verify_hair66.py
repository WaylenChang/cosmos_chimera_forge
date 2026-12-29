"""Check Amemori lock studies and compare matched views without changing evidence."""

import argparse
from hashlib import sha256
from http.client import HTTPConnection
import json
import os
from pathlib import Path, PureWindowsPath
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[2] / "Art/_incoming"
VIEWS = "front left45 right45 profile other reverse top rear inner".split()
MODEL = "amemori_sumiha.glb"
ROUTES = {"amemori_sumiha-astra_fit.glb": MODEL, "studio.js": "studio.js"}
PIN = Path(__file__).with_name("hair66.json")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def record(folder):
    """Prepare local receipts only for a fresh study. Historical pins stay separate."""
    from PIL import Image

    receipt = folder / "hashes.json"
    sheet = folder / "sheet.png"
    require(not receipt.exists() and not sheet.exists(), "Existing evidence")
    names = [
        MODEL,
        "Amemori.blend",
        "build.py",
        "probe.py",
        "edit.py",
        "check.py",
        "studio.js",
        "stage.json",
        "serve.py",
        "capture.js",
        "verify.cjs",
        "served.json",
        "source.json",
        "locks.json",
        "contacts.json",
    ]
    names.extend(view + ".png" for view in VIEWS)
    files = [folder / name for name in names]
    rows = [
        {"Algorithm": "SHA256", "Path": str(path), "Hash": digest(path)}
        for path in files
    ]
    grid = Image.new("RGB", (2400, 2400))
    for i, view in enumerate(VIEWS):
        with Image.open(folder / (view + ".png")) as im:
            require(im.size == (800, 800), f"Unexpected frame size {view}")
            grid.paste(im, (800 * (i % 3), 800 * (i // 3)))
    with sheet.open("xb") as f:
        grid.save(f, "PNG")
    rows.append({"Algorithm": "SHA256", "Path": str(sheet), "Hash": digest(sheet)})
    with receipt.open("x", encoding="utf8") as f:
        json.dump(rows, f, indent=2)


def verify(folder, pins, live=False, new=False):
    for route, name in ROUTES.items():
        require(
            load(folder / "served.json")[route] == digest(folder / name),
            f"Capture source drift {route}",
        )
    if not new:
        check_receipts(folder, pins)
    check_model(folder, live)
    if new:
        record(folder)
        check_receipts(folder, pins)


def check_receipts(folder, pins):
    for name, expected in pins.items():
        require(digest(folder / name) == expected, f"Changed {folder / name}")
    receipts = load(folder / "hashes.json")
    names = set()
    for item in receipts:
        name = PureWindowsPath(item["Path"]).name
        require(
            name not in names and digest(folder / name) == item["Hash"].lower(),
            f"Receipt mismatch {folder / name}",
        )
        names.add(name)
    required = {
        "Amemori.blend",
        MODEL,
        "build.py",
        "studio.js",
        "locks.json",
        "contacts.json",
        "sheet.png",
        *(v + ".png" for v in VIEWS),
    }
    require(required <= names, f"Missing receipts {required - names}")


def check_model(folder, live):
    for route, name in ROUTES.items():
        expected = digest(folder / name)

        if live:
            conn = HTTPConnection(
                "127.0.0.1", load(folder / "stage.json")["port"], timeout=15
            )
            try:
                conn.request("GET", "/" + route)
                reply = conn.getresponse()
                require(
                    reply.status == 200
                    and sha256(reply.read()).hexdigest() == expected,
                    f"Wrong room or stale bytes {route}",
                )
            finally:
                conn.close()
    with (folder / MODEL).open("rb") as f:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", f.read(20))
        require(
            (magic, version, size, kind)
            == (b"glTF", 2, (folder / MODEL).stat().st_size, b"JSON"),
            "Invalid GLB",
        )
        g = json.loads(f.read(length))
    locks = load(folder / "locks.json")
    contacts = load(folder / "contacts.json")
    require(
        set(contacts) == set(locks) - {"Scalp_00"}
        and all(v[0] > 0 for v in contacts.values()),
        "Missing scalp overlap",
    )
    nodes = [n for n in g["nodes"] if n.get("extras", {}).get("reviewLayer") == "hair"]
    require(
        {n["name"] for n in nodes} == set(locks)
        and len({n["mesh"] for n in nodes}) == len(nodes) == len(locks),
        "Lock inventory mismatch",
    )
    rear = {}
    for n in nodes:
        name = n["name"]
        meta = n["extras"]
        spec = locks[name]
        group = spec["group"]
        require(
            json.loads(meta["design"]) == spec
            and meta["hairLayer"] == spec["layer"]
            and meta["hairGroup"] == group,
            name,
        )
        attrs = g["meshes"][n["mesh"]]["primitives"][0]["attributes"]
        require({"COLOR_0", "NORMAL", "JOINTS_0", "WEIGHTS_0"} <= attrs.keys(), name)
        z = g["accessors"][attrs["POSITION"]]["min"][2]
        rear[group] = max(rear.get(group, 0), -1000 * z)
    print(
        f"{folder.name}: {len(contacts)} locks, rear extent in mm: knot {rear['Knot']:.2f}, back {rear['Back']:.2f}, difference {rear['Knot'] - rear['Back']:.2f}"
    )


def compare(folders, output):
    from PIL import Image

    sheet = Image.new("RGB", (400 * len(VIEWS), 400 * len(folders)))
    for row, folder in enumerate(folders):
        for col, view in enumerate(VIEWS):
            with Image.open(folder / (view + ".png")) as im:
                require(im.size == (800, 800), f"Unexpected frame size {view}")
                sheet.paste(im.resize((400, 400)), (400 * col, 400 * row))
    with output.open("xb") as f:
        sheet.save(f, "PNG")


def capture(folder, output):
    """Reuse the dedicated browser and keep the archived shots read-only."""
    port = int(os.environ["ROOM_CDP_PORT"])
    require(0 < port < 65536, "Invalid ROOM_CDP_PORT")
    output = output.resolve()
    require(not output.is_relative_to(folder), "Choose a separate capture folder")
    output.mkdir()
    subprocess.run(
        ["node", "verify.cjs", "detail", "amemori_sumiha"],
        cwd=folder,
        env=dict(os.environ, OUT=str(output)),
        check=True,
        timeout=120,
    )
    require(
        load(output / "served.json") == load(folder / "served.json"),
        "Capture inputs changed",
    )
    compare([output], output / "strip.png")
    from PIL import Image, ImageChops, ImageStat

    drift = {}
    for view in VIEWS:
        name = view + ".png"
        with Image.open(folder / name) as old, Image.open(output / name) as new:
            diff = ImageChops.difference(old.convert("RGB"), new.convert("RGB"))
            drift[view] = {
                "bbox": diff.getbbox(),
                "mean_abs_rgb": ImageStat.Stat(diff).mean,
            }
    (output / "drift.json").write_text(json.dumps(drift, indent=2), encoding="utf8")
    print("Changed RGB frames:", [v for v, stats in drift.items() if stats["bbox"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rounds", type=int, nargs="*", default=[64, 65, 66])
    parser.add_argument("--live", action="store_true", help="Check the final room only")
    parser.add_argument("--compare", type=Path, metavar="NEW_PNG")
    parser.add_argument(
        "--blender", help="Blender executable for read-only geometry checks"
    )
    parser.add_argument(
        "--capture",
        type=Path,
        metavar="NEW_DIR",
        help="Recapture the final pinned room via ROOM_CDP_PORT",
    )
    parser.add_argument(
        "--record",
        action="store_true",
        help="Create the sheet and local receipts for one new round",
    )
    args = parser.parse_args()
    folders = [ROOT / f"hair{i}" for i in args.rounds]
    pins = load(PIN)
    if args.record:
        require(
            len(folders) == 1 and folders[0].name not in pins and not args.capture,
            "Record one new round only",
        )
        require(
            digest(folders[0] / "capture.js") == pins["hair66"]["capture.js"],
            "Camera script drift",
        )
    for i, folder in enumerate(folders):
        if folder.name not in pins:
            print(f"{folder.name}: local receipts only, no historical pin")
        verify(
            folder,
            pins.get(folder.name, {}),
            (args.live or args.capture is not None) and i == len(folders) - 1,
            new=args.record,
        )
        require(
            digest(folder / "capture.js") == digest(folders[0] / "capture.js"),
            "Camera script drift",
        )
        if args.blender:
            subprocess.run(
                [
                    args.blender,
                    "-b",
                    "--disable-autoexec",
                    str(folder / "Amemori.blend"),
                    "--python-exit-code",
                    "1",
                    "-P",
                    str(Path(__file__).resolve().with_name("check_hair_roots.py")),
                ],
                check=True,
            )
    if args.capture:
        require(folders[-1].name in pins, "Only run reviewed capture scripts")
        capture(folders[-1], args.capture)
    if args.compare:
        compare(folders, args.compare)


if __name__ == "__main__":
    main()
