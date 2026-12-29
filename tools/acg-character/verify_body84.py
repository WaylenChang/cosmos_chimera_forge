"""Read-only replay of the Amemori body archive. Run from the repository root."""
import argparse
from hashlib import sha256
from http.client import HTTPConnection
import json
from math import isfinite

from body83 import build, model, target

PINS = {
    "studio.js": "b93e24935b34bf250f1a8a2640c9dd635b305c9a6a7449e1952a704243cced6e",
    "amemori_sumiha-astra_fit.glb": "0d23a4d257b1a701bd5e5a8223532691172840f27d1b303979e42b1cf990f2f1",
}
CAT = "e626359d920c01af4c947add2609569dd1f2d8bada33212ce905fb4e9a23b8d9"
PHASE = {103:15, 114:15, 115:12, 116:12, 129:30, 132:12, 154:12, 155:9,
         156:12, 57:15, 60:12, 61:12, 80:18, 87:6, 91:18, 98:15}
DENSE = {14, 27, 45, 53, 67, 73, 75, 86, 90, 94, 102, 108, 110, 111, 113, 120, 124, 130, 135, 136}
OTHER = set(range(158)) - PHASE.keys()
OUTFIT = dict.fromkeys("middle bottoms hat footwear hands ear pack".split(), "original")
OUTFIT.update(dict.fromkeys(["inner", "outer", "studio_frames"], "off"))
JOINTS = {"joint:Body-" + side + limb for side in "LR" for limb in ("UpperArm", "UpperLeg")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def check_mount(mount):
    require(mount["role"] == "amemori_sumiha" and mount["layer"] == "dressed"
            and mount["bend"] is True and mount["outfit"] == OUTFIT, "Wrong initial mount")


def verify_inputs(live):
    require(build() == (target / "studio.js").read_text(encoding="utf8"), "Rebuild differs")
    require(read(target / "stage.json")["port"] == 18843, "Wrong stage")
    for route, digest in PINS.items():
        path = target / (model if route.endswith(".glb") else route)
        require(sha256(path.read_bytes()).hexdigest() == digest, f"Changed {path}")
        if live:
            conn = HTTPConnection("127.0.0.1", 18843, timeout=15)
            try:
                conn.request("GET", "/" + route)
                response = conn.getresponse()
                require(response.status == 200 and sha256(response.read()).hexdigest() == digest,
                        f"Wrong live {route}")
            finally:
                conn.close()


def wrist_pair(value):
    return len(value) == 2 and all(len(hand) == 3 and all(isfinite(x) for x in hand) for hand in value)


def check_clip(row, clip, index, n):
    label = f"{index} {clip[0]}"
    require((row["index"], row["id"], row["D"]) == (index, clip[0], clip[2]), label)
    require(row["samples"] == [j/n for j in range(n)], "Phase drift " + label)
    require(len(row["rows"]) == len(row["wrists"]) == n, "Partial capture " + label)
    for j, (hits, wrists) in enumerate(zip(row["rows"], row["wrists"])):
        require(wrist_pair(wrists), f"Invalid wrist {label} {j}")
        for key, values in hits.items():
            require(key in JOINTS, f"Non-joint crossing {label} {j}/{n} {key}")
            require(len(values) == 1 and type(values[0]) is int and values[0] > 0, "Invalid joint count")


def match_pose(hits, wrists, reference, j):
    require(hits == reference["rows"][j], f"Contact drift {reference['id']} {j}")
    require(wrist_pair(wrists) and all(abs(x-y) <= 1e-9
            for a, b in zip(wrists, reference["wrists"][j]) for x, y in zip(a, b)),
            f"Wrist drift {reference['id']} {j}")


def verify_archive():
    data = {}
    for folder, indices, n in (("review84", PHASE.keys(), 36), ("other84", OTHER, 12),
                               ("dense84", DENSE, 36), ("worn84", PHASE.keys(), 1)):
        root = target / folder
        require(read(root / "served.json") == PINS, "Wrong receipt " + folder)
        cat = (root / "cat.json").read_bytes()
        require(sha256(cat).hexdigest() == CAT, "Wrong catalog " + folder)
        catalog = json.loads(cat)
        require({p.name for p in root.glob("[0-9]*.json")} == {f"{i}.json" for i in indices},
                "Incomplete or unexpected clips " + folder)
        for i in sorted(indices):
            row = read(root / f"{i}.json")
            if folder == "worn84":
                require((row["index"], row["j"], row["outfit"]) == (i, PHASE[i], OUTFIT),
                        f"Wrong mounted view {i}")
                match_pose(row["hits"], row["wrists"], data[i], PHASE[i])
                for camera in (0, 1):
                    image = (root / f"{i}-{camera}.jpg").read_bytes()
                    require(image.startswith(b"\xff\xd8") and image.endswith(b"\xff\xd9"),
                            f"Missing JPEG markers {i} {camera}")
                continue
            check_clip(row, catalog[i], i, n)
            if folder == "dense84":
                for j, hits in enumerate(data[i]["rows"]):
                    match_pose(hits, data[i]["wrists"][j], row, j*3)
            data[i] = row
    poses = [hits for row in data.values() for hits in row["rows"]]
    totals = len(data), len(poses), sum(map(bool, poses))
    require(totals == (158, 2760, 457), f"Archive drift {totals}")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also check served model and player bytes")
    parser.add_argument("--compare", help="Compare a fresh check_body84.cjs folder against archived phases")
    args = parser.parse_args()
    verify_inputs(args.live)
    archive = verify_archive()
    print("158 clips, 2760 distinct samples, 457 shoulder/hip folds, 0 non-joint hits, 16 mounted checks")
    if args.compare:
        root = target / args.compare
        require(read(root / "served.json") == PINS, "Different player or model")
        require(sha256((root / "cat.json").read_bytes()).hexdigest() == CAT, "Wrong catalog")
        check_mount(read(root / "mount.json"))
        plan = read(root / "plan.json")
        ids = plan["ids"]
        phases = plan["phases"]
        require(ids and phases and len(set(ids)) == len(ids) and len(set(phases)) == len(phases),
                "Empty or repeated samples")
        require({p.name for p in root.glob("[0-9]*.json")} == {f"{i}.json" for i in ids}, "Incomplete run")
        for i in ids:
            row = read(root / f"{i}.json")
            ref = archive[i]
            require((row["index"], row["id"], row["D"], row["samples"]) == (i, ref["id"], ref["D"], phases)
                    and len(row["wrists"]) == len(row["rows"]) == len(phases), "Invalid capture")
            for j, phase in enumerate(phases):
                match_pose(row["rows"][j], row["wrists"][j], ref, ref["samples"].index(phase))
        print(f"Matched {len(ids)*len(phases)} fresh poses, live player = {plan['live']}")
