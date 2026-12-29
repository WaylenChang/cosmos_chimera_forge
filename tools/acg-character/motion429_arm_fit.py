"""Shoulder-relative diagnostic only. Keep raw 3D estimates separate from screen data."""

import csv
import json
from hashlib import sha256
from itertools import groupby
import numpy as np

from motion429_rig import SIDES, SHA, OUT, require

DIR = OUT / "forge"
SOURCE = DIR / "pose33_raw.csv"
TARGET = OUT / "rig.json"
GRID = range(162007, 167007, 40)


def angle(a, b):
    return float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))


def extract_samples():
    frames = {t: {} for t in GRID}
    with SOURCE.open(encoding="utf8") as f:
        for row in csv.DictReader(f):
            t = int(row["pts_ms"])
            idx = int(row["landmark_id"])
            require(
                t in GRID and 0 <= idx < 33 and idx not in frames[t],
                "Invalid frame or duplicate",
            )
            require(int(row["frame0"]) == 4050 + GRID.index(t), "Time drift")
            if row["arm_screen_candidate"] == "True":
                require(
                    11 <= idx <= 16 and row["source"] == "monocular_estimate",
                    "Unexpected candidate",
                )
                require(
                    row["joint"]
                    == SIDES[(idx - 11) % 2].lower()
                    + "_"
                    + ["shoulder", "elbow", "wrist"][(idx - 11) // 2],
                    "Swapped labels",
                )
                require(
                    min(float(row[k]) for k in ("visibility", "presence")) >= 0.65,
                    "Low confidence",
                )
            else:
                require(row["arm_screen_candidate"] == "False", "Missing marker")
            frames[t][idx] = row
    require(all(len(x) == 33 for x in frames.values()), "Missing raw rows")
    return frames


def fit(chain, lengths, last):
    p = np.array([[float(r[f"world_{k}_m"]) for k in "xyz"] for r in chain])
    delta = np.diff(p, axis=0)
    raw_len = np.linalg.norm(delta, axis=1)
    require(np.isfinite(p).all() and np.min(raw_len) > 1e-7, "Degenerate limbs")
    u = delta / raw_len[:, None]
    xyz = np.vstack((np.zeros(3), np.cumsum(u * lengths[:, None], axis=0)))
    check = np.diff(xyz, axis=0)
    err = float(np.max(abs(np.linalg.norm(check, axis=1) - lengths)))
    direction_err = float(np.max(abs(check / lengths[:, None] - u)))
    require(max(err, direction_err) < 1e-10, "Fit changed length or direction")
    n = np.cross(*u)
    magnitude = np.linalg.norm(n)
    normal = n / magnitude if magnitude >= 0.15 else None
    result = dict(
        shoulder_elbow_wrist_m=xyz.tolist(),
        raw_lengths_m=raw_len.tolist(),
        length_error_m=err,
        direction_max_component_error=direction_err,
        elbow_bend_from_straight_deg=angle(*u),
        plane_sine=float(magnitude),
        plane_normal=normal.tolist() if normal is not None else None,
        step_deg=None,
        plane_step_deg=None,
        flags=[],
        input_warnings=[r["warnings"] for r in chain if r["warnings"]],
    )
    if normal is None:
        result["flags"].append("unstable_plane")
    if last is not None:
        prev, prev_n = last
        steps = [angle(a, b) for a, b in zip(u, prev)]
        result["step_deg"] = steps
        if max(steps) > 30:
            result["flags"].append("segment_step_over_30")
        if normal is not None and prev_n is not None:
            result["plane_step_deg"] = angle(normal, prev_n)
            if result["plane_step_deg"] > 90:
                result["flags"].append("plane_reversal")
    return result, (u, normal)


def main():
    rig = json.loads(TARGET.read_bytes())
    require(rig["target_sha256"] == SHA and rig["units"] == "metres", "Wrong target")
    lengths = {
        s: np.array([rig["bones"][s + k]["length_m"] for k in ("LowerArm", "Hand")])
        for s in SIDES
    }
    require(np.allclose(*lengths.values(), atol=1e-6), "Unexpected bind asymmetry")
    out = []
    last = dict.fromkeys(SIDES)
    for t, rows in extract_samples().items():
        frame = {"pts_ms": t, "frame0": 4050 + GRID.index(t), "chains": {}}
        for j, s in enumerate(SIDES):
            chain = [rows[k + j] for k in (11, 13, 15)]
            if not all(r["arm_screen_candidate"] == "True" for r in chain):
                last[s] = None
                frame["chains"][s] = None
                continue
            frame["chains"][s], last[s] = fit(chain, lengths[s], last[s])
        if all(frame["chains"].values()):
            # Specific to this frontal take, using 3D camera x only.
            frame["shoulder_x_order_ok"] = float(rows[11]["world_x_m"]) > float(
                rows[12]["world_x_m"]
            )
        out.append(frame)
    summary = {}
    for side in SIDES:
        data = [(r["pts_ms"], r["chains"][side]) for r in out if r["chains"][side]]
        steps = [max(d["step_deg"]) for _, d in data if d["step_deg"]]
        planes = [
            d["plane_step_deg"] for _, d in data if d["plane_step_deg"] is not None
        ]
        summary[side] = dict(
            complete=len(data),
            target_m=lengths[side].tolist(),
            median_raw_m=np.median(
                [d["raw_lengths_m"] for _, d in data], axis=0
            ).tolist(),
            adjacent_samples=len(steps),
            max_step_deg=max(steps, default=None),
            adjacent_planes=len(planes),
            max_plane_step_deg=max(planes, default=None),
            max_length_error_m=max(d["length_error_m"] for _, d in data),
            flagged_ms={
                k: [t for t, d in data if k in d["flags"]]
                for k in ("unstable_plane", "plane_reversal", "segment_step_over_30")
            },
        )
    both = ["shoulder_x_order_ok" in f for f in out]
    summary["both"] = sum(both)
    summary["longest_consecutive_both"] = max(
        (len(list(g)) for valid, g in groupby(both) if valid), default=0
    )
    summary["unexpected_3d_shoulder_order_ms"] = [
        r["pts_ms"] for r in out if r.get("shoulder_x_order_ok") is False
    ]
    report = dict(
        apply=False,
        full_body="REJECT",
        reasons=[
            "No reliable feet, root motion or ground contact",
            "No validated digits, handle or tool contact",
            "Monocular depth uncertainty and missing arm chains",
        ],
        target_sha256=SHA,
        rig_sha256=sha256(TARGET.read_bytes()).hexdigest(),
        source_sha256=sha256(SOURCE.read_bytes()).hexdigest(),
        space="MediaPipe estimated world axes, shoulder-relative metres per arm. No camera alignment to character. No pixel or screen-coordinate input to 3D fit.",
        method="Each eligible arm retains its two unit vectors with Amemori bind lengths. Missing chains stay null. Temporal steps only between consecutive 40 ms observations. Elbow plane normal is upper cross forearm. Sine under 0.15 is unstable. Steps over 30 degrees and plane changes over 90 are review markers only.",
        summary=summary,
        frames=out,
    )
    (DIR / "arm_fit.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
