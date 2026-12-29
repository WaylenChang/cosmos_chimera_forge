"""Verify the 147 sleeve handoff without modifying rooms or replay evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen

import numpy as np
from resume_amemori import ROOT, MODEL, GLB
from resume_silk114 import digest, require
from resume_silk133 import CLIPS, PLAYER, compare, read
import shoulder139

BASE = ROOT / "rain82silk141"
ROOM = ROOT / "rain82silk147"
PROBE = "aba11e61f26d399bd12783a28c29565f135f4688e4e973980056ad62c267e3ef"
PINS = {
    ROOT / "rain82silk133/studio.js": PLAYER,
    shoulder139.room
    / "contact.js": "9fd47a9f8c30925c2b2ac7aba59b6857dfda854aebf0594482c3da3657680337",
    shoulder139.room
    / "shoulder/result.json": "350983cfa9eb55452844ab7f01bd2763588d3fd62654db075cf3b42c216347f8",
    BASE
    / "live/result.json": "3a89e35ddc07817eb29a32512f04ac9cba466eb9018af8ba507ad316bf56f9d9",
    ROOM
    / "live/result.json": "5799d0573014cd2fa070531b00ee991c9d61db07aa57d299cde832322cc6df84",
    BASE / "motion.js": PROBE,
    ROOM / "motion.js": PROBE,
    ROOM
    / "verify.cjs": "3158ce82ca931a0d624e6ea3feeb07f4d547af42d5b0c2465459d1c1d0102962",
}


def panel_metrics(x):
    """Stations are ordered by material row and column, in world metres."""
    require(
        x.shape[1:] == (4, 9, 15, 3) and np.isfinite(x).all(), "Invalid sleeve grid"
    )
    y = x[..., 1] * 1000
    up = y[:, :, 8] - y[:, :, 6]
    root = x[:, :, :4, 0]

    def norm(v):
        return np.linalg.norm(v, axis=-1)

    seam = norm(x[:, ::2, [0, 8]] - x[:, 1::2, [0, 8]]).max() * 1000
    require(seam < 0.01, "Open sampled crown or hem")
    a, b, c, d = x[:, :, :-1, :-1], x[:, :, :-1, 1:], x[:, :, 1:, :-1], x[:, :, 1:, 1:]
    area = (norm(np.cross(b - a, c - a)) + norm(np.cross(b - d, c - d))) * 5000
    return up, dict(
        full_up=int((up > 0).sum()),
        near_up=int((up[:, :, :6] > 0).sum()),
        peak_mm=max(0.0, float(up.max())),
        seam_mm=float(seam),
        root_step_mm=float(1000 * norm(np.roll(root, -1, axis=0) - root).max()),
        root_span_mm=float(1000 * norm(np.diff(x[:, :, :4, :4], axis=3)).max()),
        upper_lower_cm2=[
            float(g.sum((2, 3)).mean()) for g in (area[:, :, :2], area[:, :, 2:])
        ],
        upward_mm=float(np.maximum(0, np.diff(y[:, :, 5:], axis=2)).sum(axis=2).mean()),
    )


def audit(old, new, shoulders):
    report = compare(old, new)
    for i, frames in enumerate((old, new)):
        fit = shoulder139.distances(shoulders, frames)
        for name in CLIPS:
            report[name][i]["shoulder_mm"] = np.percentile(
                fit[name], [50, 95, 100]
            ).tolist()
    for name, n in CLIPS.items():
        previous = None
        for frames, m in zip((old, new), report[name], strict=True):
            rows = [r["values"] for r in frames if r["name"] == name and not r["hold"]]
            require(
                all(
                    [p["side"] for p in row] == ["Right", "Right", "Left", "Left"]
                    for row in rows
                ),
                "Panel order",
            )
            require(
                all(isinstance(p.get("hits"), list) for row in rows for p in row),
                "Missing arm probe",
            )
            m["arm_hits"] = [
                [j, f, len(p["hits"])]
                for j, row in enumerate(rows)
                for f, p in enumerate(row)
                if p["hits"]
            ]
            x = np.array([[p["points"] for p in row] for row in rows]).reshape(
                n, 4, 9, 15, 3
            )
            up, extra = panel_metrics(x)
            m.update(extra)
            if previous is not None:
                before, grid = previous
                require(
                    name != "chr_walk" or np.array_equal(x, grid), "Walking changed"
                )
                m["new_upturns"] = [
                    [int(j), int(f), int(c * 4)]
                    for j, f, c in np.argwhere((up > 0) & (before <= 0))
                ]
            previous = up, x
    return report


def verify(live=False, candidate=None):
    for path, expected in PINS.items():
        require(digest(path) == expected, f"Archive drift at {path}")
    for version in (141, 147):
        subprocess.run(
            [
                sys.executable,
                "-B",
                Path(__file__).with_name("silk_arm.py"),
                str(version),
            ],
            check=True,
        )
    require(
        json.loads((ROOM / "stage.json").read_bytes())["port"] == 18948, "Stage drift"
    )
    if live:
        for route, expected in (
            ("studio.js", digest(ROOM / "studio.js")),
            (MODEL, GLB),
        ):
            with urlopen("http://127.0.0.1:18948/" + route, timeout=20) as response:
                require(
                    hashlib.sha256(response.read()).hexdigest() == expected,
                    f"Live drift at {route}",
                )
    ref = shoulder139.reference()
    current = read(ROOM / "live", ROOM)
    report = audit(read(BASE / "live", BASE), current, ref)
    for name, (old, m) in report.items():
        require(
            not old["arm_hits"] and not m["arm_hits"], f"Arm intersections in {name}"
        )
        require(not m["new_upturns"], f"New upturns in {name}")
        if name != "chr_walk":
            require(m["up"] == 0, f"Free hem inversion in {name}")
    if candidate:
        require(digest(candidate.parent / "motion.js") == PROBE, "Probe mismatch")
        report = audit(current, read(candidate, candidate.parent), ref)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live", action="store_true", help="Also check the served 147 player and GLB"
    )
    parser.add_argument(
        "--compare",
        type=Path,
        help="Compare another matching capture to 147. Requires unchanged shoulder covers.",
    )
    parser.add_argument("--json", action="store_true")
    opts = parser.parse_args()
    result = verify(opts.live, opts.compare)
    if opts.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        print("147 -> trial" if opts.compare else "141 -> 147")
        for clip, pair in result.items():
            print(clip)
            for m in pair:
                print(
                    f"  up free/near {m['up']}/{m['near_up']} peak {m['peak_mm']:.2f} mm, arm hits {sum(row[2] for row in m['arm_hits'])}, shoulder median/p95/max {np.round(m['shoulder_mm'], 2)} mm, root step {m['root_step_mm']:.1f} mm, local {m['lower_mm']:.2f} mm/step"
                )
            print("  new upturn samples", len(pair[1]["new_upturns"]))
        print(
            "Sampled evidence only. Review underarm folds, stretch and motion separately."
        )
