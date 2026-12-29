"""Extract image-space upper-body reference points from a documented forge take."""

from pathlib import Path
import csv
import hashlib
from importlib.metadata import distribution
import json
import re
import subprocess
import tempfile

import cv2
import mediapipe as mp
import numpy as np

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming/motion429/forge"
VIDEO = BASE / "mohko.webm"
MODEL = BASE / "pose_landmarker_full.task"
VIDEO_HASH = "e9ca15991e26a3f47003e77ade84db11d48155375802b0c7a872d264c8822ddd"
MODEL_HASH = "5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1"
N = 125
X0 = 160
NAMES = [
    "left_shoulder",
    "right_shoulder",
    "left_elbow",
    "right_elbow",
    "left_wrist",
    "right_wrist",
]


ALL_NAMES = [
    "nose",
    "left_eye_inner",
    "left_eye",
    "left_eye_outer",
    "right_eye_inner",
    "right_eye",
    "right_eye_outer",
    "left_ear",
    "right_ear",
    "mouth_left",
    "mouth_right",
    *NAMES,
    "left_pinky",
    "right_pinky",
    "left_index",
    "right_index",
    "left_thumb",
    "right_thumb",
    "left_hip",
    "right_hip",
    "left_knee",
    "right_knee",
    "left_ankle",
    "right_ankle",
    "left_heel",
    "right_heel",
    "left_foot_index",
    "right_foot_index",
]


def raw_frame(result, i, ms):
    image = result.pose_landmarks
    world = result.pose_world_landmarks
    if len(image) != len(world) or (
        image and (len(image[0]) != 33 or len(world[0]) != 33)
    ):
        raise ValueError("Unpaired raw landmark arrays")
    for idx, name in enumerate(ALL_NAMES):
        row = dict(
            frame0=i + 4050,
            pts_ms=ms,
            landmark_id=idx,
            joint=name,
            x_px=None,
            y_px=None,
            crop_x=None,
            crop_y=None,
            crop_z=None,
            visibility=None,
            presence=None,
            world_x_m=None,
            world_y_m=None,
            world_z_m=None,
            world_visibility=None,
            world_presence=None,
            source="no_detection",
            warnings="",
            arm_screen_candidate=False,
        )
        warnings = []
        if idx >= 27:
            warnings.append("feet_excluded_occluded_or_offscreen")
        elif idx >= 23:
            warnings.append("lower_body_unverified_anvil")
        elif idx >= 17:
            warnings.append("digit_proxy_only")
        elif idx < 11:
            warnings.append("face_unverified_hat")
        elif idx == 15:
            warnings.append("support_wrist_anvil_risk")
        if image:
            p, w = image[0][idx], world[0][idx]
            if not np.isfinite(
                [p.x, p.y, p.z, w.x, w.y, w.z, p.visibility, p.presence]
            ).all():
                raise ValueError("Nonfinite landmark")
            row.update(
                x_px=X0 + p.x * 1080,
                y_px=p.y * 1080,
                crop_x=p.x,
                crop_y=p.y,
                crop_z=p.z,
                visibility=p.visibility,
                presence=p.presence,
                world_x_m=w.x,
                world_y_m=w.y,
                world_z_m=w.z,
                world_visibility=w.visibility,
                world_presence=w.presence,
                source="monocular_estimate",
            )
            inside = 0 <= p.x < 1 and 0 <= p.y < 1
            confident = min(p.visibility, p.presence) >= 0.65
            if not inside:
                warnings.append("out_of_crop")
            if not confident:
                warnings.append("low_confidence_or_occlusion")
            row["arm_screen_candidate"] = 11 <= idx <= 16 and inside and confident
        row["warnings"] = "|".join(warnings)
        yield row


def save_raw(raw, compressed, reversed_x):
    if len(raw) != 33 * N:
        raise ValueError("Incomplete raw take")
    for i in range(N):
        for r in raw[33 * i : 33 * (i + 1)]:
            if reversed_x[i] or (compressed[i] and r["landmark_id"] in (12, 14, 16)):
                r["warnings"] += "|" + (
                    "reversed_x" if reversed_x[i] else "short_projection"
                )
                r["warnings"] = r["warnings"].strip("|")
                r["arm_screen_candidate"] = False
    with (BASE / "pose33_raw.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=raw[0])
        writer.writeheader()
        writer.writerows(raw)


def load_frames():
    # Decode exactly the original presentation samples. Never transcode audio.
    with tempfile.TemporaryFile() as log:
        raw = subprocess.check_output(
            [
                "ffmpeg",
                "-hide_banner",
                "-ss",
                "162",
                "-copyts",
                "-i",
                str(VIDEO),
                "-map",
                "0:v:0",
                "-frames:v",
                str(N),
                "-vf",
                f"showinfo,crop=1080:1080:{X0}:0",
                "-fps_mode",
                "passthrough",
                "-pix_fmt",
                "rgb24",
                "-f",
                "rawvideo",
                "-",
            ],
            stderr=log,
        )
        log.seek(0)
        pts = list(map(int, re.findall(rb"\bpts:\s*(\d+) pts_time:", log.read())))[:N]
    if pts != list(range(162007, 162007 + 40 * N, 40)):
        raise ValueError("Source PTS changed")
    return zip(pts, np.frombuffer(raw, np.uint8).reshape(N, 1080, 1080, 3))


def extract():
    for path, digest in ((VIDEO, VIDEO_HASH), (MODEL, MODEL_HASH)):
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Changed file {path.name}")
    vision = mp.tasks.vision
    options = vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=vision.RunningMode.IMAGE,
        num_poses=1,
    )
    rows = []
    tiles = []
    raw = []
    with vision.PoseLandmarker.create_from_options(options) as solver:
        for i, (ms, rgb) in enumerate(load_frames()):
            image = mp.Image(
                image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)
            )
            result = solver.detect(image)
            raw.extend(raw_frame(result, i, ms))
            landmarks = result.pose_landmarks[0] if result.pose_landmarks else None
            vis = cv2.resize(rgb, (300, 300))
            dots = {}
            for idx, joint in enumerate(NAMES, 11):
                row = dict(
                    frame0=i + 4050,
                    pts_ms=ms,
                    joint=joint,
                    x_px=None,
                    y_px=None,
                    visibility=None,
                    presence=None,
                    status="no_detection",
                )
                if landmarks:
                    p = landmarks[idx]
                    row.update(
                        visibility=p.visibility,
                        presence=p.presence,
                        status="low_confidence",
                    )
                    if (
                        min(p.visibility, p.presence) >= 0.65
                        and 0 <= p.x < 1
                        and 0 <= p.y < 1
                    ):
                        row.update(
                            x_px=X0 + p.x * 1080, y_px=p.y * 1080, status="estimate"
                        )
                        dots[idx] = (round(p.x * 300), round(p.y * 300))
                rows.append(row)
            for j, point in dots.items():
                color = (255, 130, 10) if j % 2 == 0 else (30, 235, 255)
                if j - 2 in dots:
                    cv2.line(vis, point, dots[j - 2], color, 2)
                cv2.circle(vis, point, 4, color, -1)
            cv2.putText(
                vis,
                f"{ms / 1000:.3f} s",
                (8, 22),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2,
            )
            tiles.append(vis)
    if len(rows) != N * 6:
        raise ValueError("Incomplete take")
    with (BASE / "pose.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for i in range(5):
        sheet = np.vstack(
            [np.hstack(tiles[j : j + 5]) for j in range(i * 25, (i + 1) * 25, 5)]
        )
        if not cv2.imwrite(
            str(BASE / f"pose{162 + i}.jpg"), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR)
        ):
            raise IOError("Failed contact sheet")
    counts = {
        k: sum(r["status"] == "estimate" and r["joint"] == k for r in rows)
        for k in NAMES
    }
    points = np.array([[r["x_px"], r["y_px"]] for r in rows], dtype=float).reshape(
        N, 6, 2
    )
    valid = np.isfinite(points).all(2)
    # Scene-specific warnings. In this shot the working arm stays
    # on image left. This test would be wrong for crossed arms.
    reversed_x = (points[:, 0::2, 0] < points[:, 1::2, 0]).any(1)
    forearm_px = np.linalg.norm(points[:, 3] - points[:, 5], axis=-1)
    compressed = forearm_px < 0.55 * np.nanmedian(forearm_px)
    save_raw(raw, compressed, reversed_x)
    dist = distribution("mediapipe")
    data = dict(
        mediapipe_distribution=dist.version,
        mediapipe_author=dist.metadata["Author"],
        raw_33_rows=len(raw),
        raw_detected_frames=sum(r["source"] == "monocular_estimate" for r in raw[::33]),
        counts=counts,
        all_six=int(valid.all(1).sum()),
        right_chain=int(valid[:, 1::2].all(1).sum()),
        reversed_x_ms=[rows[6 * i]["pts_ms"] for i in np.where(reversed_x)[0]],
        short_right_forearm_ms=[rows[6 * i]["pts_ms"] for i in np.where(compressed)[0]],
        forearm_px_min_median_max=[
            float(v) for v in np.nanpercentile(forearm_px, [0, 50, 100])
        ],
        video_sha256=VIDEO_HASH,
        model_sha256=MODEL_HASH,
        mediapipe=mp.__version__,
    )
    (BASE / "quality.json").write_text(
        json.dumps(data, indent=2, allow_nan=False), encoding="utf8"
    )
    print(json.dumps(data))


if __name__ == "__main__":
    extract()
