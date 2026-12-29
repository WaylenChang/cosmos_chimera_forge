"""Separate, sparse projection studies of four archery events. Never export pose tracks."""

import hashlib
import subprocess
import json
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from motion431_video import CORE, MODEL, MODEL_HASH, ALL_NAMES

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion439"
SITE = "https://www.nintendo.com/jp/zelda/botw/discovery/"
SOURCES = {
    "eldin": ("warning", 960, 540, 23, 40, (320, 230, 630, 516)),
    "akkala": ("feature2_1", 760, 556, 739, 824, (130, 200, 500, 556)),
    "hebra": ("hebra_news3", 1920, 1080, 189, 225, (480, 490, 1120, 1080)),
}
EVENTS = {
    "chr_bow_notch": [("eldin", 24, 39), ("akkala", 742, 757), ("hebra", 189, 197)],
    "chr_bow_2h_draw": [("akkala", 758, 773), ("hebra", 198, 207)],
    "chr_bow_aim_idle": [("akkala", 774, 803), ("hebra", 208, 211)],
    "chr_bow_2h_release": [("akkala", 804, 823), ("hebra", 212, 224)],
}


def decode(k):
    name, w, h, i, j, _ = SOURCES[k]
    url = SITE + "assets/mov/" + k + "/" + name + ".mp4"
    pipe = subprocess.check_output(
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
            f"trim=start_frame={i}:end_frame={j}",
            "-frames:v",
            str(j - i),
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    if len(pipe) != (j - i) * w * h * 3:
        raise ValueError("Video size changed")
    frame = np.frombuffer(pipe, np.uint8).reshape(-1, h, w, 3)
    return frame, dict(
        page=SITE + k + ".html",
        source=url,
        resolution=[w, h],
        fps=30000 / 1001 if k == "hebra" else 30,
        window_rgb_sha256=hashlib.sha256(pipe).hexdigest(),
        decoded_inclusive=[i, j - 1],
        crop=SOURCES[k][-1],
    )


def analyze(k, images, tracking):
    _, _, _, first, last, (x, y, r, b) = SOURCES[k]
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
    result = np.full((last - first, 33, 4), np.nan)
    with mp.tasks.vision.PoseLandmarker.create_from_options(config) as solver:
        for i, rgb in enumerate(images):
            crop = rgb[y:b, x:r]
            if r - x < 480:
                crop = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
            image = mp.Image(
                image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(crop)
            )
            sample = (
                solver.detect_for_video(image, round(i * 1000 / 30))
                if tracking
                else solver.detect(image)
            )
            actors = []
            for body in sample.pose_landmarks:
                p = np.array(
                    [
                        [x + a.x * (r - x), y + a.y * (b - y), a.visibility, a.presence]
                        for a in body
                    ]
                )
                shoulder = p[11:13, :2].mean(0)
                left, top, right, bottom = {
                    "eldin": (427, 290, 534, 369),
                    "akkala": (190, 304, 425, 495),
                    "hebra": (640, 531, 1040, 854),
                }[k]
                if left <= shoulder[0] <= right and top <= shoulder[1] <= bottom:
                    actors.append(p)
            if len(actors) == 1:
                result[i] = actors[0]
    return result


def summary(k, a, b):
    x, y, r, t = SOURCES[k][-1]

    def visible(p):
        return (
            (p[:, :, 2:].min(2) >= 0.65)
            & (p[:, :, 0] >= x)
            & (p[:, :, 0] < r)
            & (p[:, :, 1] >= y)
            & (p[:, :, 1] < t)
        )

    def coverage(p):
        g = visible(p)
        return dict(
            detected=int(np.isfinite(p[:, 0, 0]).sum()),
            complete=int(g[:, CORE].all(1).sum()),
        )

    delta = np.linalg.norm(a[:, :, :2] - b[:, :, :2], axis=2)
    g = visible(a) & visible(b) & (delta <= 12)
    p = (a[:, :, :2] + b[:, :, :2]) * 0.5
    segments = {}
    for name, u, v in [
        ("shoulder_line", 11, 12),
        ("left_upper_arm", 11, 13),
        ("left_forearm", 13, 15),
        ("right_upper_arm", 12, 14),
        ("right_forearm", 14, 16),
        ("left_thigh", 23, 25),
        ("right_thigh", 24, 26),
        ("left_shin", 25, 27),
        ("right_shin", 26, 28),
    ]:
        d = p[:, v] - p[:, u]
        good = g[:, u] & g[:, v] & (np.linalg.norm(d, axis=1) > 6)
        mean = None
        if good.sum() >= 4:
            uvec = d[good] / np.linalg.norm(d[good], axis=1)[:, None]
            avg = uvec.mean(0)
            if np.linalg.norm(avg) > 0.8:
                mean = int(round(np.rad2deg(np.arctan2(-avg[1], avg[0])) / 10) * 10)
        segments[name] = dict(usable=int(good.sum()), direction_deg=mean)
    return dict(
        sampled=len(a),
        independent=coverage(a),
        tracking=coverage(b),
        consistent_visible_counts={ALL_NAMES[i]: int(g[:, i].sum()) for i in CORE},
        complete_consistent=int(g[:, CORE].all(1).sum()),
        segments=segments,
    )


def run():
    if hashlib.sha256(MODEL.read_bytes()).hexdigest() != MODEL_HASH:
        raise ValueError("Unexpected model")
    OUT.mkdir(parents=True, exist_ok=True)
    metadata = dict(
        media="Nintendo, The Legend of Zelda Breath of the Wild. Public gameplay, visual analysis only.",
        model_sha256=MODEL_HASH,
        mediapipe=mp.__version__,
        sources={},
        limits="Zero-based native frames. Screen projection only. Visibility and presence >= .65 in both independent and tracking passes, within crop and 12 px agreement. Directions rounded to 10 degrees, right is 0 and up +90, minimum four paired samples and .8 concentration. No inferred depth, finger pose, animation curves or audio.",
        events={k: [] for k in EVENTS},
    )
    for k in SOURCES:
        images, source = decode(k)
        metadata["sources"][k] = source
        raw = analyze(k, images, False)
        tracked = analyze(k, images, True)
        del images
        for action, windows in EVENTS.items():
            for region, i, j in windows:
                if region != k:
                    continue
                sl = slice(i - SOURCES[k][3], j + 1 - SOURCES[k][3])
                data = summary(k, raw[sl], tracked[sl])
                print(
                    action,
                    k,
                    data["independent"],
                    data["tracking"],
                    {
                        a: r["direction_deg"]
                        for a, r in data["segments"].items()
                        if r["usable"]
                    },
                    flush=True,
                )
                metadata["events"][action].append(
                    dict(source=k, first=i, last=j, **data)
                )
    (OUT / "windows.json").write_text(
        json.dumps(metadata, indent=2, allow_nan=False), encoding="utf8"
    )


if __name__ == "__main__":
    run()
