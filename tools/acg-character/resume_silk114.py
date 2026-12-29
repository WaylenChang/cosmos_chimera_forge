"""Verify the selected Amemori sleeve room and compare mounted cloth motion."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.request import urlopen

import numpy as np
from resume_amemori import ROOT, MODEL, GLB

ROOM = ROOT / "rain82silk114"
PLAYER = "bff982fa4a573c01526fd885a8ef66bb55a7420e2dbe3a44d6efe05dd80e57cf"
CONTROL = ROOT / "rain82silk115" / "base"
CAPTURE = "1e228ae7e44b0edd2e48b56c58159b0b0c2f9d962d2ea9ddcedfdc08566713e8"
MOUNT = dict(
    layer="dressed",
    role="amemori_sumiha",
    bend=True,
    outfit={
        **dict.fromkeys(
            "pack middle bottoms hat footwear hands ear".split(), "original"
        ),
        **dict.fromkeys("inner outer studio_frames".split(), "off"),
    },
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def verify(live=False):
    for route, file, expected in (
        ("studio.js", "studio.js", PLAYER),
        (MODEL, "amemori_sumiha.glb", GLB),
    ):
        require(digest(ROOM / file) == expected, f"Unexpected local {file}")
        if live:
            with urlopen("http://127.0.0.1:18915/" + route, timeout=20) as response:
                require(
                    hashlib.sha256(response.read()).hexdigest() == expected,
                    f"Unexpected served {route}",
                )
    require(
        json.loads((ROOM / "stage.json").read_bytes())["port"] == 18915,
        "Wrong study port",
    )
    require(
        digest(CONTROL / "result.json") == CAPTURE,
        "Missing or changed eight-action control",
    )
    for path in [CONTROL, ROOM / "trial", ROOM / "trialhit", ROOM / "scan114"]:
        receipts(path, ROOM)
    print("114 verified", "including HTTP inputs" if live else "offline")


def receipts(folder, room):
    pins = json.loads((folder / "served.json").read_bytes())
    require(pins[MODEL] == GLB == digest(room / "amemori_sumiha.glb"), "Model drift")
    require(pins["studio.js"] == digest(room / "studio.js"), "Player drift")
    require(json.loads((folder / "mount.json").read_bytes()) == MOUNT, "Outfit drift")
    require((folder / "result.json").is_file(), f"Incomplete capture {folder}")


def residual(points):
    """RMS nonrigid displacement per step in mm, fitting each panel separately."""
    p = points.reshape(len(points), 4, -1, 3)
    require(len(p) >= 2 and np.isfinite(p).all(), "Invalid points")
    p = p - p.mean(axis=2, keepdims=True)
    a, b = p[:-1], p[1:]
    u, _, vt = np.linalg.svd(a.swapaxes(-1, -2) @ b)
    u[:, :, :, 2] *= np.sign(np.linalg.det(u @ vt))[..., None]
    return 1000 * np.sqrt(np.mean(np.sum((a @ u @ vt - b) ** 2, axis=-1), axis=(0, 2)))


def compare(old, new):
    groups = {}
    for a, b in zip(old, new, strict=True):
        require(
            all(a[k] == b[k] for k in ("name", "j", "t", "bones", "loads")),
            "Pose or load drift",
        )
        require(len(a["values"]) == len(b["values"]) == 4, "Missing panels")
        require(
            [x["n"] for x in a["values"]] == [x["n"] for x in b["values"]],
            "Panel drift",
        )
        groups.setdefault(a["name"], []).append((a, b))
    require(len(groups) == 8, "Expected eight matched actions")
    report = {}
    for name, pairs in groups.items():
        frames = [a for a, b in pairs]
        require(
            [a["j"] for a in frames] == list(range(len(frames)))
            and frames[-2]["t"] == 0
            and frames[-1]["t"] == frames[1]["t"],
            "Missing wrap",
        )
        times = np.array([a["t"] for a in frames[:-2]])
        require(times[0] == 0 and np.all(np.diff(times) > 0), "Invalid timestamps")
        report[name] = {}
        for i, label in enumerate(["control", "candidate"]):
            grid = np.array(
                [[v["points"] for v in pair[i]["values"]] for pair in pairs]
            ).reshape(len(pairs), 4, 9, 15, 3)
            require(np.isfinite(grid).all(), "Invalid wrap or grid")
            data = {}
            for region, col in [("lower", 4), ("distal", 11)]:
                patch = grid[:, :, 2:, col:]
                mm = residual(patch[:-2])
                data[region] = dict(
                    rms_mm=float(np.sqrt(np.mean(mm**2))),
                    panel_mm=mm.tolist(),
                    wrap_mm=residual(patch[-3:-1]).tolist(),
                )
            report[name][label] = data
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument(
        "--mount", action="store_true", help="Use the existing ROOM_CDP_PORT session"
    )
    parser.add_argument(
        "--compare", type=Path, help="Candidate capture directory inside its own room"
    )
    parser.add_argument("--output", type=Path, help="New JSON file for the comparison")
    opts = parser.parse_args()
    verify(opts.live or opts.mount)
    if opts.mount:
        subprocess.run(
            ["node", Path(__file__).with_name("mount114.cjs"), json.dumps(MOUNT)],
            check=True,
        )
    if opts.compare:
        receipts(opts.compare, opts.compare.parent)
        old, new = [
            json.loads((p / "result.json").read_bytes())["results"]
            for p in (CONTROL, opts.compare)
        ]
        result = compare(old, new)
        print("Action | lower 114 -> candidate | distal 114 -> candidate (mm/step)")
        for name, row in result.items():
            print(
                name,
                *[
                    f"{row['control'][r]['rms_mm']:.4f} -> {row['candidate'][r]['rms_mm']:.4f}"
                    for r in ("lower", "distal")
                ],
            )
        if opts.output:
            with opts.output.open("x", encoding="utf8") as f:
                json.dump(result, f, indent=2, allow_nan=False)


if __name__ == "__main__":
    main()
