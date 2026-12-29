"""Read-only recovery and focused motion comparison for Amemori 133."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np

from resume_amemori import ROOT, MODEL, GLB
from resume_silk114 import digest, receipts, require, residual

BASE = ROOT / "rain82silk131"
ROOM = ROOT / "rain82silk133"
CONTROL = ROOT / "rain82silk132" / "control"
PLAYER = "d847b842d319a9a9ab37f02b8e48a1adb531055f5424f9976d9a253724507e65"
PROBE = "e1c34b5d55fc30cfb15c3a2725078b03a35c943d9a7e569b9bb9189785e7d32c"
CLIPS = {"chr_mine_pick": 35, "chr_walk": 32, "chr_run": 22}
PINS = {
    BASE
    / "studio.js": "a476916d139c79f705305ee2c894e2ead2729bc5e5120578c4ab8a4535e39ed9",
    ROOM / "studio.js": PLAYER,
    ROOM / "motion.js": PROBE,
    CONTROL.parent / "motion.js": PROBE,
    Path(__file__).with_name("probe132.js"): PROBE,
    CONTROL
    / "result.json": "25ad7c890675928986ba1165e60de63d42655fc7a42c62e639a27e28af90c1d6",
    ROOM
    / "live/result.json": "9c1e402a2134aaf70cb2f0fe6d02463703357f6dc1eadaf4797978054c1c016c",
}


def read(folder, room):
    receipts(folder, room)
    data = json.loads((folder / "result.json").read_bytes())
    require(data["summary"] == CLIPS, "Wrong action inventory")
    require(
        len(data["results"]) == sum(CLIPS.values()) + 31 * len(CLIPS),
        "Incomplete history",
    )
    return data["results"]


def rms(x):
    return float(np.sqrt(np.mean(x * x)))


def measure(grid, n, bones):
    require(
        grid.shape == (n + 31, 4, 9, 15, 3) and np.isfinite(grid).all(),
        "Bad panel grid",
    )
    require(
        bones.shape == (n + 31, 4416) and np.isfinite(bones).all(), "Bad bone history"
    )
    require(
        np.linalg.norm(grid[:, ::2, -1] - grid[:, 1::2, -1], axis=-1).max() < 1e-5,
        "Open seam",
    )
    band = grid[: n + 1, :, 2:, 6:]
    edge = (band[:n, :, -3, :, 1] - band[:n, :, -1, :, 1]) * 1000
    hold = grid[n:]
    pins = np.concatenate([hold[:, :, 2], hold[:, :, 3:, 0]], axis=2)
    drift = float(1000 * np.linalg.norm(pins - pins[0], axis=-1).max())
    fixed = bool(np.allclose(bones[n:], bones[n], atol=1e-6, rtol=0))
    speed = 1000 * np.linalg.norm(np.diff(hold[:, :, -1, 6:], axis=0), axis=-1)
    return dict(
        up=int((edge < 0).sum()),
        samples=edge.size,
        up_by_panel=(edge < 0).sum(axis=(0, 2)).tolist(),
        drop_mm=float(1000 * np.mean(band[:n, :, 0, :, 1] - band[:n, :, -1, :, 1])),
        arc_mm=float(
            1000 * np.linalg.norm(np.diff(band[:n], axis=2), axis=-1).sum(axis=2).mean()
        ),
        relative_step_mm=rms(
            1000
            * np.linalg.norm(np.diff(band[:, :, -1] - band[:, :, 0], axis=0), axis=-1)
        ),
        worst_mm=float(edge.min()),
        steps=np.flatnonzero((edge < 0).any(axis=(1, 2))).tolist(),
        lower_mm=rms(residual(band)),
        distal_mm=rms(residual(band[:, :, :, -4:])),
        bones_fixed=fixed,
        pin_drift_mm=drift,
        hold_valid=fixed and drift < 0.01,
        early_mm=rms(speed[:5]),
        late_mm=rms(speed[-5:]),
    )


def compare(ref, trial):
    require(
        len(ref) == len(trial) == sum(CLIPS.values()) + 31 * len(CLIPS),
        "Incomplete pair",
    )
    report = {}
    offset = 0
    for clip, n in CLIPS.items():
        end = offset + n + 31
        chunks = [run[offset:end] for run in (ref, trial)]
        for j, (a, b) in enumerate(zip(*chunks, strict=True)):
            require(
                a["name"] == clip and a["j"] == j and a["hold"] == (j >= n),
                "Bad sequence",
            )
            require(
                all(a[k] == b[k] for k in ("name", "j", "t", "hold", "bones")),
                "Pose drift",
            )
            require(
                [(v["side"], v["n"]) for v in a["values"]]
                == [(v["side"], v["n"]) for v in b["values"]],
                "Panel drift",
            )
        report[clip] = [
            measure(
                np.array(
                    [[v["points"] for v in f["values"]] for f in seq], dtype=float
                ).reshape(n + 31, 4, 9, 15, 3),
                n,
                np.array([f["bones"] for f in seq]),
            )
            for seq in chunks
        ]
        offset = end
    return report


def verify(live=False, candidate=None):
    for path, pin in PINS.items():
        require(digest(path) == pin, f"Archive drift: {path}")
    require(
        json.loads((ROOM / "stage.json").read_bytes())["port"] == 18934, "Stage drift"
    )
    if live:
        for route, pin in (("studio.js", PLAYER), (MODEL, GLB)):
            with urlopen("http://127.0.0.1:18934/" + route, timeout=20) as response:
                require(
                    hashlib.sha256(response.read()).hexdigest() == pin,
                    f"HTTP drift: {route}",
                )
    old = read(CONTROL, BASE)
    current = read(ROOM / "live", ROOM)
    if candidate:
        require(digest(candidate.parent / "motion.js") == PROBE, "Probe drift")
        return compare(current, read(candidate, candidate.parent))
    return compare(old, current)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live", action="store_true", help="Also verify the served 133 player and GLB"
    )
    parser.add_argument(
        "--compare", type=Path, help="Compare a new capture directory against 133"
    )
    parser.add_argument("--json", action="store_true")
    opts = parser.parse_args()
    data = verify(opts.live, opts.compare)
    if opts.json:
        print(json.dumps(data, indent=2, allow_nan=False))
    else:
        print("133 -> candidate" if opts.compare else "131 -> 133")
        for clip, (a, b) in data.items():
            print(
                clip,
                f"up {a['up']} -> {b['up']}/{b['samples']} steps {b['steps']}",
                f"lower {a['lower_mm']:.2f} -> {b['lower_mm']:.2f} mm/step",
                f"pin drift {b['pin_drift_mm']:.3f} mm",
                "hold matched"
                if a["hold_valid"] and b["hold_valid"]
                else "HOLD CONFOUNDED",
            )
