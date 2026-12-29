"""Read-only handoff check. Verify recorded inputs and samples, never visual approval."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import median
from urllib.request import urlopen

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming/astraArt18/fitting"
ROLES = ("roen", "yeh_chengxi", "amemori_sumiha")
STYLES = ("original", "alternate")
TIMES = {92: 0, 94: .4, 120: 9 / 22}
PAIRS = (("seat81c", "seat81c3pack", ROLES), ("rain82c", "rain82cpack", ROLES[2:]))


def require(ok, context):
    if not ok:
        raise ValueError(context)


def digest(stream):
    return hashlib.file_digest(stream, "sha256").hexdigest()


def ledger(path, expected):
    rows = {}
    for line in path.read_bytes().splitlines():
        r = json.loads(line)
        key = f"{r['role']}-{r['style']}-{r['index']}"
        require(key == r["key"] and key not in rows, (path, key))
        rows[key] = r
    require(set(rows) == expected, (path, expected ^ set(rows)))
    return rows


def verify(root, roles, live):
    receipt = json.loads((root / "review/served.json").read_bytes())
    port = json.loads((root / "stage.json").read_bytes())["port"]
    files = {"studio.js"} | {r + "-astra_fit.glb" for r in roles}
    require(set(receipt) == files, root)
    for name in sorted(files):
        with (root / name.replace("-astra_fit", "")).open("rb") as stream:
            require(digest(stream) == receipt[name], (root, name))
        if live:
            with urlopen(f"http://127.0.0.1:{int(port)}/{name}", timeout=30) as stream:
                require(digest(stream) == receipt[name], (port, name))
    return receipt


def paired(a, b):
    key = a["key"]
    idle = a["index"] == 92
    modes = ["dressed", "inner", "outer"] if idle else ["dressed"]
    require([f["mode"] for f in a["fit"]] == modes, key)
    require(a["clip"] == b["clip"] and len(b["fit"]) == 1, key)
    f = b["fit"][0]
    for view in a["fit"]:
        require(view["time"] == f["t"] == TIMES[a["index"]], key)
        require(view["outfit"]["pack"] == "off", key)
        require(view["gap"] is None or 0 <= view["gap"] < 1e-5, key)
    require(f["drift"] == 0, key + " garment or joint drift")
    if idle:
        require(f["recovered"] and f["off"] == f["on"] == 0, key + " remount")
    require(len(f["contact"]) == 2 and all(f["contact"]), key)
    gaps = [x for band in f["contact"] for _, left, right, _ in band for x in (left, right)]
    require(all(math.isfinite(x) and x >= 0 for x in gaps), key)
    require(not f["results"], (key, list(f["results"])))
    return gaps


def check_pair(off, on, roles, live):
    roots = [BASE / off, BASE / on]
    a, b = [verify(root, roles, live) for root in roots]
    require(all(a[k] == b[k] for k in a if k.endswith(".glb")), on)
    expected = {f"{r}-{s}-{i}" for r in roles for s in STYLES for i in TIMES}
    plain, loaded = [ledger(root / "review/rows.jsonl", expected) for root in roots]
    for role in roles:
        gaps = []
        for key in sorted(expected):
            if plain[key]["role"] != role:
                continue
            gaps.extend(paired(plain[key], loaded[key]))
            for root, count in zip(roots, (24, 8) if plain[key]["index"] == 92 else (3, 3)):
                for i in range(count):
                    image = root / "review" / f"{key}-{i}.jpg"
                    require(image.read_bytes().endswith(b"\xff\xd9"), image)
        print(off, on, role, "6 matched poses, edge median/max mm", median(gaps), max(gaps))


def gait():
    root = BASE / "fit80i"
    expected = {f"{r}-{s}-{i}" for r in ROLES for s in STYLES for i in (120, 137)}
    rows = ledger(root / "motion/rows.jsonl", expected)
    require(verify(root, ROLES, False) == json.loads((root / "motion/served.json").read_bytes()), root)
    for key, r in rows.items():
        steps = {120: 22, 137: 32}[r["index"]]
        require(r["remount"] == 0 and r["steps"] == steps, key)
        require([f["frame"] for f in r["fit"]] == list(range(steps + 1)), key)
        for f in r["fit"]:
            if f["results"]:
                print("Historical contact", key, f["frame"], sorted(f["results"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also compare the four local endpoints")
    parser.add_argument("--gait", action="store_true", help="List historical 80i contacts separately")
    args = parser.parse_args()
    for pair in PAIRS:
        check_pair(*pair, args.live)
    if args.gait:
        gait()
