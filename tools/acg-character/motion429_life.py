"""Measure seven original local reference videos, without importing donor animation."""

from pathlib import Path
from hashlib import sha256
import json
import sys
import subprocess

import cv2
import mediapipe as mp
import numpy as np

from motion429_pose import MODEL, MODEL_HASH, BASE, ALL_NAMES

FILES = dict(
    fish_cast="fishing_cast_ref",
    fish_wait="fishing_wait_ref",
    interact_pickup="squat_pickup_ref",
    cook_camp="cooking_stir_female_ref",
    handbook_open="reading_book_ref",
    climb_move="athletic_pole_climbing",
    glide="standard_paragliding_glide",
)
TARGET = json.loads((BASE.parent / "rig.json").read_bytes())
BONES = TARGET["bones"]
OUT = BASE.parent / "life_fit"
REQUIRED = [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32]


def unit(x):
    d = np.linalg.norm(x)
    if d < 1e-5 or not np.isfinite(d):
        raise ValueError("Degenerate reference axis")
    return x / d


def basis(lateral, up):
    x = unit(lateral)
    z = unit(np.cross(x, up))
    return np.column_stack([x, np.cross(z, x), z])


def normalize(p):
    # Hip-relative coordinates only. Retain yaw change between shoulder and pelvis.
    up = (p[11] + p[12] - p[23] - p[24]) / 2
    pelvis = basis(p[23] - p[24], up)
    thorax = basis(p[11] - p[12], up)

    def origin(key):
        return np.array(BONES[key]["origin_m"])

    hip = origin("Hips")
    points = {"Hips": np.zeros(3)}
    peak = 0
    for j, side in enumerate(["Left", "Right"]):
        points[side + "UpperArm"] = thorax @ (origin(side + "UpperArm") - hip)
        points[side + "UpperLeg"] = pelvis @ (origin(side + "UpperLeg") - hip)
        for a, b, i, k in [
            ("UpperArm", "LowerArm", 11, 13),
            ("LowerArm", "Hand", 13, 15),
            ("UpperLeg", "LowerLeg", 23, 25),
            ("LowerLeg", "Foot", 25, 27),
            ("Foot", "Toes", 27, 31),
        ]:
            length = BONES[side + b]["length_m"]
            points[side + b] = points[side + a] + length * unit(p[k + j] - p[i + j])
            peak = max(
                peak, abs(np.linalg.norm(points[side + b] - points[side + a]) - length)
            )
    if peak > 1e-8:
        raise ValueError("Stretched target segment")
    return dict(
        hip_frame=pelvis.tolist(),
        chest_frame=thorax.tolist(),
        points={k: v.tolist() for k, v in points.items()},
        length_error_m=float(peak),
    )


def run(src, key):
    path = src / ("chr_" + key) / (FILES[key] + ".mp4")
    stream = cv2.VideoCapture(str(path))
    pts = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "frame=best_effort_timestamp_time",
                "-of",
                "json",
                str(path),
            ]
        )
    )["frames"]
    if not stream.isOpened() or not pts:
        raise RuntimeError(str(path))
    vision = mp.tasks.vision
    config = vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=vision.RunningMode.IMAGE,
        num_poses=2,
    )
    frames = []
    span = peak = active = 0
    with vision.PoseLandmarker.create_from_options(config) as solver:
        for i, t in enumerate(pts):
            ok, frame = stream.read()
            if not ok:
                raise ValueError("Short video")
            out = solver.detect(
                mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB),
                )
            )
            row = dict(
                pts=float(t["best_effort_timestamp_time"]),
                people=len(out.pose_landmarks),
                fit=None,
            )
            if i and row["pts"] <= frames[-1]["pts"]:
                raise ValueError("Non-increasing time")
            if len(out.pose_landmarks) == 1:
                marks = out.pose_landmarks[0]
                world = np.array([[v.x, v.y, v.z] for v in out.pose_world_landmarks[0]])
                row["image_xy_visibility_presence"] = [
                    [v.x, v.y, v.visibility, v.presence] for v in marks
                ]
                row["world"] = world.tolist()
                row["unreliable"] = [
                    ALL_NAMES[k]
                    for k in REQUIRED
                    if not (
                        0 <= marks[k].x < 1
                        and 0 <= marks[k].y < 1
                        and min(marks[k].visibility, marks[k].presence) >= 0.65
                    )
                ]
                if not row["unreliable"]:
                    row["fit"] = normalize(world)
            frames.append(row)
            active = active + 1 if row["fit"] else 0
            span += bool(row["fit"])
            peak = max(peak, active)
    if stream.read()[0]:
        raise ValueError("Unmapped frame")
    stream.release()
    summary = dict(
        clip="chr_" + key,
        source=path.name,
        sha256=sha256(path.read_bytes()).hexdigest(),
        target_sha256=TARGET["target_sha256"],
        n=len(frames),
        eligible=span,
        longest=peak,
        first=frames[0]["pts"],
        last=frames[-1]["pts"],
        apply=False,
        limitation="Monocular hip-relative limb directions only. Camera heading, contacts, hand detail, tools and source rights unverified.",
    )
    (OUT / (key + ".json")).write_text(
        json.dumps(
            dict(summary=summary, names=ALL_NAMES, frames=frames), allow_nan=False
        )
    )
    print(key, len(pts), span, peak, flush=True)
    return summary


if __name__ == "__main__":
    if sha256(MODEL.read_bytes()).hexdigest() != MODEL_HASH:
        raise ValueError("Unverified model")
    OUT.mkdir(exist_ok=True)
    reports = [run(Path(sys.argv[1]), k) for k in FILES]
    (OUT / "summary.json").write_text(json.dumps(reports, indent=2))
