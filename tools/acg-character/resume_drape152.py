"""Verify the archived Amemori cloth handoff without rebuilding the room."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

from resume_amemori import ROOT, GLB, MODEL
from resume_silk114 import MOUNT, digest, require

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / "cloth152_pins.json").read_bytes())
LATEST = "drape152"
ROOM = ROOT / ("rain82" + LATEST)
# Comparison probes are saved under the new room but served by its control.
CONTROLS = {
    ("fall150", "arm149"): "hem149",
    ("fall150", "control"): "hem149",
    ("drape152", "control"): "join151",
}


def check_receipt(folder, player):
    served = json.loads((folder / "served.json").read_bytes())
    require(
        served == {"studio.js": player, MODEL: GLB}, f"Wrong player or GLB in {folder}"
    )
    require(
        json.loads((folder / "mount.json").read_bytes()) == MOUNT,
        f"Wrong outfit in {folder}",
    )


def verify_room(key, root=ROOT):
    room = root / ("rain82" + key)
    require(digest(room / "amemori_sumiha.glb") == GLB, f"Model drift in {room}")
    for file, expected in PINS[key].items():
        p = room / file
        require(digest(p) == expected, f"Archived file changed: {p}")
        if p.name == "result.json":
            source = CONTROLS.get((key, p.parent.name), key)
            check_receipt(p.parent, PINS[source]["studio.js"])


def check_cycle(folder):
    rows = json.loads((folder / "result.json").read_bytes())["results"]
    require([r["j"] for r in rows] == list(range(81)), f"Cycle gap in {folder}")
    import numpy as np

    p = np.array([r["points"] for r in rows])
    require(
        p.shape == (81, 4, 41, 3) and np.isfinite(p).all(),
        "Unexpected opening topology",
    )
    rise = np.maximum(0, np.diff(p[15:35, :, 7:, 1], axis=2)).sum(axis=2)
    return float(rise.max() * 1000)


def verify(history=False, live=False):
    for key in PINS if history else ("join151", LATEST):
        verify_room(key)
    require(
        json.loads((ROOM / "stage.json").read_bytes()) == {"port": 18953},
        "Unexpected room port",
    )
    before = check_cycle(ROOT / "rain82join151/cycle3")
    after = check_cycle(ROOM / "cycleSoft")
    require(after < 0.1 and after < before, "Opening reversal in archived stroke")
    print(
        f"Stroke frames 15-34, peak accumulated lip rise {before:.2f} -> {after:.2f} mm",
        flush=True,
    )
    checks = [["check_drape152.py"] + (["--live"] if live else [])]
    if history:
        checks.extend(
            [
                [s]
                for s in ("check_join151.py", "check_fall150.py", "check_sleeve150.py")
            ]
        )
    for script, *args in checks:
        subprocess.run([sys.executable, "-B", str(HERE / script), *args], check=True)
    print(
        "Verified stored samples. Review compression, motion and contact gaps separately."
    )
    review = ROOM / "review.html"
    if review.is_file():
        print(review)
    else:
        print(
            "Review missing. Recreate it with python -B tools/acg-character/review152.py"
        )

    if live:
        print("Served 152 player and model match. No browser playback was measured.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--history",
        action="store_true",
        help="Include skirt and gait evidence back to 148",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--live", action="store_true", help="Also compare both served 152 files"
    )
    mode.add_argument(
        "--serve",
        action="store_true",
        help="Serve verified files on the original port without staging",
    )
    args = parser.parse_args()
    verify(args.history, args.live)
    if args.serve:
        import wasm97

        wasm97.DST = ROOM
        wasm97.serve()
