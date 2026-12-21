"""Read-only local evidence checks for fitting 59–63. Optional CSV uses exclusive creation."""
import argparse
import csv
from hashlib import sha256
from http.client import HTTPConnection
import json
import math
from pathlib import Path
import subprocess
import sys

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
BASE = ROOT / "Art/_incoming/astraArt18/fitting"
PINS = TOOLS / "fit63-evidence.json"
ROEN, YEH, RAIN = "roen", "yeh_chengxi", "amemori_sumiha"
ROLES = (ROEN, YEH, RAIN)
STYLES = ("original", "alternate")
CLIPS = {92: "chr_idle", 120: "chr_run", 137: "chr_walk"}
PHASES = {92: (0, 15, 30, 45), 120: (0, 6, 12, 17), 137: (0, 8, 17, 25)}
STAGES = {"hang61a": ROLES, "hang61c": ROLES, "hang61d": (ROEN,),
          "hang61fit62e": (ROEN, YEH), "hang61fit63c": (YEH,)}
LATEST = "hang61fit63c"


def require(ok, context):
    if not ok:
        raise ValueError(context)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def images(folder):
    h = sha256()
    for f in sorted(folder.glob("*.jpg")):
        h.update(f.name.encode() + bytes.fromhex(digest(f)))
    return h.hexdigest()


def check_inputs(room, roles, pins):
    review = room / "review"
    for key, expected in pins.items():
        actual = images(review) if key == "images" else digest(room / key)
        require(actual == expected, f"Drift in {room.name}/{key}")
    receipt = json.loads((review / "served.json").read_bytes())
    names = {"studio.js", "original.json", "original.bin", "alternate.bin"}
    names.update(f"{clip}-{style}.bin" for clip in CLIPS.values() for style in STYLES)
    names.update(f"{role}-astra_fit.glb" for role in roles)
    require(receipt.keys() == names, f"Incomplete receipt in {room.name}")
    for name in names:
        file = name.replace("-astra_fit", "")
        require(digest(room / file) == receipt[name], f"Served mismatch {room.name}/{name}")
        if name != "studio.js":
            require(digest(BASE / "hang61a" / file) == receipt[name], f"Control drift {name}")
    return receipt


def rows(folder, roles):
    result = {}
    for raw in (folder / "rows.jsonl").read_bytes().splitlines():
        row = json.loads(raw)
        role, style, index = row["role"], row["style"], row["index"]
        key = role, style, index
        require(key not in result and row["key"] == f"{role}-{style}-{index}"
                and CLIPS[index] == row["clip"], f"Duplicate or invalid row {key}")
        result[key] = row["fit"]
    require(result.keys() == {(r, s, i) for r in roles for s in STYLES for i in CLIPS},
            f"Incomplete role/style/action set in {folder}")
    return result


def garment(key, samples, front, replay=False):
    role, style, index = key
    idle = index == 92
    modes = ("body", "middle", "inner", "outer", "dressed", "loaded", "remount") if idle else ("dressed", "loaded")
    if idle and replay:
        modes = (*modes[:-1], "unloaded", "remount")
    expected = [(m, t) for m in modes for t in ((0,) if idle else (0, .25, .5, .75))]
    require([(f["mode"], f["time"]) for f in samples] == expected, f"Pose order {key}")
    gaps, widths = [], []
    for i, f in enumerate(samples):
        mode, outfit = f["mode"], f["outfit"]
        require(f["start"] == i * (3 if idle else 1), f"Shot order {key}")
        loaded = mode == "loaded" or (replay and mode == "remount")
        require(outfit["pack"] == (style if loaded else "off"), f"Pack {key}")
        if replay:
            straps = {n for n in f["seen"] if n.split(".")[0] == "Shoulder strap"}
            require(straps == ({"Shoulder strap", "Shoulder strap.001"} if loaded else set()),
                    f"Visible straps {key}/{mode}")
        for slot in ("middle", "outer"):
            active = mode not in ("inner", "middle", "outer") or slot == mode
            require(outfit[slot] == (style if active else "off"), f"Outfit {key}/{slot}")
            part = {"middle": "Jersey", "outer": "Windbreaker"} if role == ROEN else {"middle": "Underlayer", "outer": "Blouse"}
            require((part[slot] in f["seen"]) == (active and mode != "body"), f"Visibility {key}/{slot}")
        if mode in ("middle", "dressed", "loaded", "unloaded", "remount"):
            require(f["gap"] is not None and 0 <= f["gap"] < 1e-5, f"Seam {key}")
            gaps.append(f["gap"])
        if front and mode in ("outer", "dressed", "loaded", "unloaded", "remount"):
            w = f["widths"]
            require(len(w) == 4 and all(math.isfinite(x) and x > 0 for x in w)
                    and all(a < b for a, b in zip(w, w[1:])), f"Opening {key}")
            widths.append(w)
    if idle:
        require(samples[4]["outfit"] == samples[6]["outfit"] and
                samples[4].get("widths") == samples[6].get("widths"), f"Unload drift {key}")
        if replay:
            require(samples[5]["outfit"] == samples[7]["outfit"] and
                    samples[5]["widths"] == samples[7]["widths"], f"Remount drift {key}")
    return len(gaps), len(widths)


def changes(key, before, after):
    role, style, index = key
    expected = [(m, i) for m in ("off", "on") for i in PHASES[index]]
    for group in (before, after):
        require([(s["mode"], s["i"]) for s in group] == expected, f"Contact clock {key}")
    for a, b in zip(before, after):
        if a["i"] == 0:
            require(a["info"] and a["info"].keys() == b["info"].keys(), f"Missing attachments {key}")
        for pair in sorted(a["hits"].keys() | b["hits"].keys()):
            old, new = a["hits"].get(pair, 0), b["hits"].get(pair, 0)
            require(all(type(v) is int and v >= 0 for v in (old, new)), pair)
            if old == new:
                continue
            if role == ROEN and pair.startswith("outer/Monitor") and "Fitting surface" in pair:
                raise ValueError(f"Earcup regression {key}")
            status = "new" if not old else "cleared" if not new else "changed"
            yield role, style, CLIPS[index], a["mode"], a["i"], pair, old, new, status


def live(receipt):
    # Restrict the optional check to the documented loopback room. Never follow redirects.
    for name, expected in receipt.items():
        conn = HTTPConnection("127.0.0.1", 18580, timeout=12)
        try:
            conn.request("GET", "/" + name)
            response = conn.getresponse()
            require(response.status == 200 and sha256(response.read()).hexdigest() == expected,
                    f"Live mismatch {name}")
        finally:
            conn.close()
    print("63c live inputs match the Yeh receipt.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--contacts", type=Path, help="New CSV for changed attachment pairs")
    parser.add_argument("--replay", help="Fresh 63c sibling with the extended pack test")
    args = parser.parse_args()
    pins = json.loads(PINS.read_bytes())
    for name, value in pins["inputs"].items():
        require(digest(BASE / name) == value, f"Input drift {name}")
    subprocess.run([sys.executable, "-B", str(TOOLS / "check_strap60.py"), "strap60d"], check=True)
    archives = {}
    for stage, roles in STAGES.items():
        room = BASE / stage
        receipt = check_inputs(room, roles, pins[stage])
        archives[stage] = rows(room / "review", roles)
        if "fit" in stage:
            counts = [garment(k, v, stage == LATEST) for k, v in archives[stage].items()]
            print(stage, "seam and opening samples", *map(sum, zip(*counts)))
        if stage == LATEST and args.live:
            live(receipt)
    if args.replay:
        room = BASE / args.replay
        require(room.parent == BASE and room.name.startswith("hang61fit63"), "Expected 63 sibling")
        current = check_inputs(room, (YEH,), {})
        require(current == json.loads((BASE / LATEST / "review/served.json").read_bytes()),
                "Replay changed the viewer or its inputs")
        captures = rows(room / "review", (YEH,))
        for key, samples in captures.items():
            garment(key, samples, True, replay=True)
            for i in range(24 if key[2] == 92 else 8):
                shot = room / "review" / f"{key[0]}-{key[1]}-{key[2]}-{i}.jpg"
                require(shot.read_bytes().startswith(bytes.fromhex("ffd8")), f"Invalid image {shot}")
        print("63c replay verified, including both idle pack remounts.")
    data = []
    for key, before in archives["hang61a"].items():
        stage = "hang61d" if key[0] == ROEN else "hang61c"
        data.extend(changes(key, before, archives[stage][key]))
    for role in ROLES:
        print(role, "new / cleared pair samples", *(sum(r[0] == role and r[-1] == s for r in data)
                                                     for s in ("new", "cleared")))
    if args.contacts:
        with args.contacts.open("x", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow("role style clip pack frame pair old_cuts new_cuts status".split())
            writer.writerows(data)
    print("Archive verified. Contacts include construction joins. No visual or release approval.")


if __name__ == "__main__":
    main()

