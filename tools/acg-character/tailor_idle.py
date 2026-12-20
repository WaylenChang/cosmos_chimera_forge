"""Rebuild the idle study, check matched evidence and isolate garment findings."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from paint_release import BASE, ROLES, require, sha
from resume_tailor import ROLE, live_digest, verify_receipt
from stage_tailor35 import stage, windows
import stage_tailor39

SOURCE = Path(__file__).parent
ROOM = BASE / "tailor44"
PINS = {
    41: "f68a7a3e1ad0afd1f269d49d99b598d669dd0dcdb454b63ea5c6487207caebb5",
    42: "815d8ee41cf0a9de5279ebf589566d7108a93758e5483d662c9d75e5d193e031",
    43: "2fc51e3513c443aef87b49868d771221ec7c6c526c2dde167ec6408d563dd54e",
    44: "946c379fe63f4140429e5320bfbc7ec70a1d0421b70b637c8d2a7e39d36771de",
    45: "4f8c90cb12d54f9eadf6d66fbdb8d9ad8dbb6d5fe349a84760576ebc7eb4c195",
}


def rebuild(version=44):
    files = stage_tailor39.rebuild()
    with tempfile.TemporaryDirectory() as tmp:
        studio = Path(tmp) / "studio.js"
        studio.write_bytes(files["studio.js"].replace(b"\r\n", b"\n"))
        for number in range(41, version + 1):
            patch = (SOURCE / f"tailor{number}.patch").read_text(encoding="utf8")
            subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--no-index",
                            "--include=studio.js", "-"], cwd=tmp, input=patch.encode(), check=True)
            files["studio.js"] = windows(studio.read_text(encoding="utf8"))
            require(hashlib.sha256(files["studio.js"]).hexdigest() == PINS[number],
                    f"Studio drift at {number}")
    for ext in ("js", "cjs"):
        files["audit." + ext] = windows((SOURCE / ("tailor_idle." + ext)).read_text(encoding="utf8"))
    return files


def ledger(folder, version, model):
    verify_receipt(folder, {"studio.js": PINS[version], ROLE + "-astra_fit.glb": model})
    rows = {}
    for line in (folder / "rows.jsonl").read_bytes().splitlines():
        row = json.loads(line)
        style = row["style"]
        key = f"{ROLE}-{style}-92"
        require(style not in rows and row["key"] == key and row["role"] == ROLE and
                row["clip"] == "chr_idle" and row["index"] == 92 and row["fps"] == 30
                and len(row["rims"]) == 2, f"Invalid or duplicate sample in {folder}")
        for i in range(11):
            require((folder / f"{key}-{i}.jpg").stat().st_size > 0, f"Empty frame {key}-{i}")
        rows[style] = row
    require(set(rows) == {"original", "alternate"}, f"Incomplete styles in {folder}")
    return rows


def extent(m):
    full = m["full"]
    require(len(full) == 2 and all(len(face) == 57 and all(len(c) == 41 for c in face)
                                  for face in full), "Incomplete panel grid")
    pts = [p for face in full for col in face[:52] for p in col[10:]]
    axis = m["axis"]
    require(len(axis) == 3 and abs(sum(x*x for x in axis)-1) < 1e-5, "Invalid opening axis")
    return -min(p[2] for p in pts), max(sum(x*y for x, y in zip(p, axis, strict=True)) for p in pts)


def compare_arm(control, m):
    require(len(m["lengths"]) == 228 and len(m["tape"]) == 20 and
            all(abs(a-b) < .001 and a > 0 for a, b, _ in m["lengths"]) and
            all(abs(x) < .001 for x in m["tape"]), "Longitudinal length drift")
    require(not m["crosses"] and m["seam"] < .001 and m["lipAngle"] < .002 and
            m["error"] < .001 and m["min"] > 0, "Opening or seam drift")
    require(len(m["grid"]) == 2 and all(len(a) == 4 and len(a[-1]) == 41 and a[-1] == b[-1]
            for a, b in zip(m["grid"], control["grid"], strict=True)), "Changed 43 rim")
    before = extent(control)
    after = extent(m)
    require(after[0] <= before[0] and after[1] < 0, "Rear reach or protrusion regression")
    return before, after


def check(prior, current, garment):
    contacts = False
    for style, row in current.items():
        # The wrist broad phase may reject all faces. Check input presence separately.
        require(row["contact"]["cloth"] and row["loaded"] == {} and
                all(row[k]["hands"] and
                    row[k]["results"] == {} for k in ("hand", "contact")), "Missing probe or contact")
        for side, old, new in zip(("left", "right"), prior[style]["rims"], row["rims"], strict=True):
            before, after = compare_arm(old, new)
            print(style, side, "rear / signed protrusion (mm)",
                  *(round(x, 1) for x in before), "->", *(round(x, 1) for x in after))
        other = garment[style]
        require(other["rims"] == row["rims"], "Unmatched garment pose")
        probe = other["outfit"]
        require(probe["hands"] and probe["cloth"] and isinstance(probe["results"], dict),
                "Missing bottoms or sleeve geometry")
        hits = probe["results"]
        contacts |= bool(hits)
        print(style, "bottoms contact pairs", len(hits))
    return contacts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path)
    parser.add_argument("--port", type=int)
    parser.add_argument("--version", type=int, choices=[43, 44, 45], default=44)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--control", type=Path, help="Fresh 43 ledger paired with --capture")
    parser.add_argument("--capture", type=Path, help="Fresh idle ledger including the outfit probe")
    parser.add_argument("--require-clear", action="store_true")
    args = parser.parse_args()
    if args.control and not args.capture:
        parser.error("--control requires --capture")
    if args.capture and args.live:
        parser.error("--live verifies the archived 44 viewer only")
    if bool(args.stage) != (args.port is not None):
        parser.error("Supply --stage and --port together")
    if args.stage:
        if args.live or args.capture or args.require_clear or args.port in (18381, 18382, 18383, 18384, 18385, 18386):
            parser.error("Stage separately on a fresh port")
        stage(rebuild(args.version), args.stage, args.port)
        return
    if args.version == 43 or (args.version == 45 and not args.capture):
        parser.error("Use --stage or supply --capture for version 45")
    files = rebuild(args.version)
    for name in ("studio.js", *(role + ".glb" for role in ROLES)):
        digest = hashlib.sha256(files[name]).hexdigest()
        if not args.capture:
            require(sha(ROOM / name) == digest, "Staged drift: " + name)
        if args.live:
            route = name.replace(".glb", "-astra_fit.glb")
            require(live_digest(route, 18386) == digest, "Wrong live build: " + route)
    model = hashlib.sha256(files[ROLE + ".glb"]).hexdigest()
    prior = ledger(args.control or ROOM / "prior", 43, model)
    current = ledger(args.capture or ROOM / "h", args.version, model)
    if args.capture:
        for row in current.values():
            for scope in ("hand", "contact", "outfit"):
                require(row[scope]["tested"] > 0, f"Empty {scope} input")
    garment = current if args.capture else ledger(ROOM / "outfit", 44, model)
    if args.version == 45:
        for row in current.values():
            for arm in row["rims"]:
                # Rounded millimetres, from the elbow transition to the facing.
                for face in arm["full"]:
                    for j in range(17, 41):
                        heights = [col[j][1] for col in face[30:52]]
                        require(all(a >= b for a, b in zip(heights, heights[1:])),
                                "Idle panel folds back upward")
    hits = check(prior, current, garment)
    print("Matched idle evidence. Visual approval remains open.")
    if hits:
        print("OPEN: sleeve intersects bottoms. See outfit.results in the ledger.")
        if args.require_clear:
            raise SystemExit(2)


if __name__ == "__main__":
    main()
