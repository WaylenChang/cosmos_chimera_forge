"""Measure broad visual mechanics in Nintendo's public, muted gameplay demonstrations.

No audiovisual files, individual skeletal poses or playable animation curves are saved.
"""

from hashlib import sha256
from pathlib import Path
import json
import subprocess

import cv2
import mediapipe as mp
import numpy as np

from motion429_pose import MODEL, MODEL_HASH, ALL_NAMES

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion431/video"
PAGE = "https://zelda.nintendo.com/skyward-sword-hd/gameplay/"
BASE = PAGE[: -len("gameplay/")] + "assets/videos/gameplay/"
CLIPS = {
    "sword": (109, (155, 75, 342, 303)),
    "shield": (91, (172, 126, 314, 301)),
}
CORE = [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32]


def frames(url, count):
    # Decode only visible picture content. Skip the audio stream entirely.
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-discard:a",
            "all",
            "-i",
            url,
            "-map",
            "0:v:0",
            "-an",
            "-vf",
            "fps=30",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    if len(data) != count * 318 * 566 * 3:
        raise ValueError("Source dimensions or rate changed")
    return np.frombuffer(data, np.uint8).reshape((count, 318, 566, 3)), sha256(
        data
    ).hexdigest()


def detect(images, box, tracking=False):
    x, y, r, b = box
    poses = np.full((len(images), 33, 4), np.nan)
    config = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=(
            mp.tasks.vision.RunningMode.VIDEO
            if tracking
            else mp.tasks.vision.RunningMode.IMAGE
        ),
        min_pose_detection_confidence=0.30,
        min_pose_presence_confidence=0.30,
        num_poses=1 if tracking else 2,
    )
    with mp.tasks.vision.PoseLandmarker.create_from_options(config) as solver:
        for i, rgb in enumerate(images):
            crop = cv2.resize(
                rgb[y:b, x:r], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC
            )
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=crop)
            observation = (
                solver.detect_for_video(image, round(i * 1000 / 30))
                if tracking
                else solver.detect(image)
            )
            candidates = []
            for body in observation.pose_landmarks:
                p = np.array(
                    [
                        [x + a.x * (r - x), y + a.y * (b - y), a.visibility, a.presence]
                        for a in body
                    ]
                )
                hip = p[23:25, :2].mean(axis=0)
                if (
                    198 <= hip[0] <= 304
                    and 158 <= hip[1] <= 258
                    and p[27:29, 1].mean() > 228
                ):
                    candidates.append(p)
            if len(candidates) == 1:
                poses[i] = candidates[0]
    return poses


def rounded(x):
    return round(float(x), 1)


def summarize(poses):
    good = (
        (np.min(poses[:, :, 2:], axis=2) >= 0.65)
        & (poses[:, :, 0] >= 0)
        & (poses[:, :, 0] < 566)
        & (poses[:, :, 1] >= 0)
        & (poses[:, :, 1] < 318)
    )
    measures = {}
    for name, a, b, c in [
        ("left_knee", 23, 25, 27),
        ("right_knee", 24, 26, 28),
        ("left_elbow", 11, 13, 15),
        ("right_elbow", 12, 14, 16),
    ]:
        u = poses[:, a, :2] - poses[:, b, :2]
        v = poses[:, c, :2] - poses[:, b, :2]
        visible = (
            good[:, [a, b, c]].all(axis=1)
            & (np.linalg.norm(u, axis=1) > 5)
            & (np.linalg.norm(v, axis=1) > 5)
        )
        theta = np.rad2deg(
            np.arctan2(abs(u[:, 0] * v[:, 1] - v[:, 0] * u[:, 1]), (u * v).sum(axis=1))
        )[visible]
        measures[name] = {
            "sample_count": len(theta),
            "median_included_degrees": rounded(np.median(theta))
            if len(theta) >= 5
            else None,
        }
    stance = good[:, [27, 28, 11, 12]].all(axis=1)
    ankles = np.abs(poses[:, 27, 0] - poses[:, 28, 0])
    return dict(
        sampled=len(poses),
        detected=int(np.isfinite(poses[:, 0, 0]).sum()),
        visible={ALL_NAMES[k]: int(good[:, k].sum()) for k in CORE},
        all_core=int(good[:, CORE].all(axis=1).sum()),
        aggregate_projection=measures,
        median_ankle_span_px=rounded(np.median(ankles[stance]))
        if stance.sum() >= 5
        else None,
    )


def main():
    if sha256(MODEL.read_bytes()).hexdigest() != MODEL_HASH:
        raise ValueError("Unexpected pose model")
    for name, (count, box) in CLIPS.items():
        url = BASE + "motion-" + name + ".mp4"
        rgb, digest = frames(url, count)
        poses = detect(rgb, box)
        tracked = detect(rgb, box, True)
        windows = {
            "sword": [(0, 15), (15, 23), (23, 35), (35, 109)],
            "shield": [(0, 21), (21, 36), (36, 60), (60, 91)],
        }
        # Keep only broad coverage metrics for each observation window.
        coverage = []
        for start, end in windows[name]:

            def counts(x):
                s = summarize(x[start:end])
                return {k: s[k] for k in ("sampled", "detected", "all_core")}

            coverage.append(
                dict(
                    first=start,
                    last=end - 1,
                    independent=counts(poses),
                    tracked=counts(tracked),
                )
            )
        common = np.isfinite(poses[:, 0, 0]) & np.isfinite(tracked[:, 0, 0])
        consistency = {}
        for k in CORE:
            visible = (
                common
                & (np.min(poses[:, k, 2:], axis=1) >= 0.65)
                & (np.min(tracked[:, k, 2:], axis=1) >= 0.65)
            )
            delta = np.linalg.norm(
                poses[visible, k, :2] - tracked[visible, k, :2], axis=1
            )
            consistency[ALL_NAMES[k]] = dict(
                common=len(delta),
                above_12px=int((delta > 12).sum()),
                median_px=rounded(np.median(delta)) if len(delta) >= 5 else None,
            )
        # Summarize only the diagnostic impact window. No per-frame animation tracks.
        i, j = windows[name][1]
        window = {}
        for mode, p in [("independent", poses[i:j]), ("tracked", tracked[i:j])]:
            data = summarize(p)
            segments = {}
            for key, a, b in [
                ("left_humerus", 11, 13),
                ("right_humerus", 12, 14),
                ("left_forearm", 13, 15),
                ("right_forearm", 14, 16),
                ("left_thigh", 23, 25),
                ("right_thigh", 24, 26),
                ("left_shin", 25, 27),
                ("right_shin", 26, 28),
            ]:
                v = p[:, b, :2] - p[:, a, :2]
                keep = (p[:, [a, b], 2:].min(axis=(1, 2)) >= 0.65) & (
                    np.linalg.norm(v, axis=1) > 5
                )
                selected = v[keep]
                result_dir = None
                if len(selected) >= 4:
                    direction = selected / np.linalg.norm(selected, axis=1)[:, None]
                    mean = direction.mean(axis=0)
                    if np.linalg.norm(mean) > 0.8:
                        result_dir = int(
                            round(np.rad2deg(np.arctan2(-mean[1], mean[0])) / 10) * 10
                        )
                segments[key] = dict(
                    usable=int(keep.sum()), rounded_direction_deg=result_dir
                )
            window[mode] = dict(**data, projected_segments=segments)
        result = dict(
            impact_study=dict(first=i, last=j - 1, results=window),
            page=PAGE,
            tracking=summarize(tracked),
            paired_landmarks=consistency,
            coverage=coverage,
            source=url,
            pixels_sha256=digest,
            attribution="Nintendo",
            fps=30,
            resolution=[566, 318],
            model_sha256=MODEL_HASH,
            mediapipe=mp.__version__,
            crop_xyxy=box,
            use="Mechanics study only. Camera projections and occlusions prevent reliable 3D retargeting.",
            **summarize(poses),
        )
        print(name, coverage, flush=True)
        (OUT / (name + ".json")).write_text(
            json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8"
        )


if __name__ == "__main__":
    main()
