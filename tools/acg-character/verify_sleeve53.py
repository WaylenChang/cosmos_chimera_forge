"""Verify the archived Tailor 53 study and optionally sample its running room."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess

from resume_tailor import live_digest
from tailor47 import BASE, ROLE, SOURCE, check, require, sha, viewer

ROOM = BASE / "tailor53-room"
BAKE = BASE / "tailor53/final"
PORT = 18404
URL = (f"http://127.0.0.1:{PORT}/character-skill-demo.html?character=chr_protagonist_{ROLE}"
       f"&version=local:chr_protagonist_{ROLE}:astra_fit&pose=sleeve")
FRAMES = [0, 18, 24.5, 30.5, 31, 33, 36, 38, 40, 44, 46, 48.5, 50, 54, 57, 58, 63, 72.5, 78, 93, 108, 122, 132, 136, 140, 143, 145, 149, 153, 158, 159, 161.5, 168, 185]
STYLES = ("original", "alternate", "original")


def verify_room(live):
    pins = json.loads((SOURCE / "tailor53-evidence.json").read_bytes())
    for path, digest in pins.items():
        require(sha(BASE / path) == digest, f"Archived input changed: {path}")
    check(BAKE, 53)
    expected = viewer(53)
    require(json.loads((ROOM / "stage.json").read_bytes())["port"] == PORT, "Wrong room port")
    routes = {}
    for name in ("studio.js", ROLE + ".glb"):
        digest = hashlib.sha256(expected[name]).hexdigest()
        require(sha(ROOM / name) == digest, f"Room differs from rebuild: {name}")
        routes[name.replace(".glb", "-astra_fit.glb")] = digest
    for name in ("original.json", "original.bin", "alternate.bin"):
        routes[name] = sha(BAKE / name)
    if live:
        for name, digest in routes.items():
            require(live_digest(name, PORT) == digest, f"Wrong served bytes: {name}")
        print("Room and both served grids verified", URL)


def verify_samples(rows):
    ledgers = {s: list(map(json.loads, (BAKE / (s + ".jsonl")).read_bytes().splitlines()))
               for s in set(STYLES)}
    expected = [(s, i) for s in STYLES for i in FRAMES]
    require([(r["style"], r["i"]) for r in rows] == expected, "Sample order or remount")
    warnings = set()
    for row in rows:
        style, frame = row["style"], row["i"]
        require(row["clip"] == "clip:study:chr_sleeve_cycle" and
                abs(row["time"] * 30 - frame) < .0001, f"Clock or clip mismatch at {frame}")
        require(0 <= row["angle"] < .01, f"Lip axis at {frame}")
        for panel, ref in zip(row["data"], ledgers[style][int(frame)]["data"], strict=True):
            error = abs(panel["width"] - ref["width"])
            require(panel["side"] == ref["side"] and math.isfinite(error), "Wrong panel or width")
            if frame == int(frame):
                require(error < .00001, f"Wrong cut at {style} {frame}")
            elif error > .001 * ref["width"]:
                warnings.add(f"{style} {panel['side']} frame {frame} row vs previous key {error*1000:.3f} mm")
            for key in ("band", "bandY", "bandZ", "height"):
                values = panel[key]
                target = ref["heights" if key == "height" else key]
                require(len(values) == len(target) and all(map(math.isfinite, values)), key)
                if frame == int(frame):
                    require(max(abs(a-b) for a, b in zip(values, target)) < .00001,
                            f"Rendered {key} differs from bake at {style} {frame}")
    for start in range(0, len(rows), len(FRAMES)):
        group = rows[start:start+len(FRAMES)]
        for lo, hi, sign in ((18, 78, 1), (108, 168, -1)):
            phase = [r for r in group if lo <= r["i"] <= hi]
            for left, right in zip(phase, phase[1:]):
                for a, b in zip(left["data"], right["data"]):
                    for key in ("height", "bandY"):
                        rebound = max(sign * (v-u) for u, v in zip(a[key], b[key]))
                        if key == "height":
                            require(rebound < .0001, f"Hem rebound at {right['i']} on {a['side']}")
                        elif rebound > .0001:
                            warnings.add(f"{right['style']} {a['side']} frame {right['i']} face reversal {rebound*1000:.3f} mm")
                for first in (0, 2):
                    for j in range(4):
                        change = sum(b["bandY"][j] - a["bandY"][j] for a, b in
                                     zip(left["data"][first:first+2], right["data"][first:first+2])) / 2
                        require(sign * change < .0001, f"Centreline rebound at {right['i']}")
    for warning in sorted(warnings):
        print("REVIEW", warning)
    print("Matched", len(rows), "room samples including remount. Open diagnostics:", len(warnings))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also compare five loopback routes")
    parser.add_argument("--capture", type=Path, help="Resample a running room to a new JSON file")
    args = parser.parse_args()
    verify_room(args.live or args.capture is not None)
    path = ROOM / "live53.json"
    if args.capture:
        path = args.capture.resolve()
        require(not path.exists() and path.parent.is_dir(), "Choose a fresh file in an existing folder")
        subprocess.run(["node", SOURCE / "sample_sleeve.cjs", URL, path, json.dumps(FRAMES)],
                       check=True, timeout=180)
    verify_samples(json.loads(path.read_bytes()))


if __name__ == "__main__":
    main()
