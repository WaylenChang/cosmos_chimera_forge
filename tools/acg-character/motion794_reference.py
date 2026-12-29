"""Offline-safe, sparse 2D observations only. No soundtrack, rig or commercial animation data in the player."""

import hashlib
import json
import subprocess
from pathlib import Path
import cv2
import numpy as np
import mediapipe as mp
from motion429_pose import MODEL, MODEL_HASH, ALL_NAMES

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion794/references"
OUT.mkdir(parents=True, exist_ok=True)
mh = "https://img.gamewith.jp/common_movies/"
refs = {
    "shield": (
        mh + "8d0b3f4669462589076b98fdd59c4de0.mp4",
        640,
        360,
        (110, 55, 460, 360),
        90,
    ),
    "dual": (
        mh + "d615e473f57226034fa4f931a785033a.mp4",
        1132,
        636,
        (380, 300, 742, 630),
        72,
    ),
    "hammer": (
        mh + "21b225f4cccd045e411fca0b3de74246.mp4",
        640,
        360,
        (179, 113, 413, 359),
        80,
    ),
    "zelda": (
        "https://zelda.nintendo.com/skyward-sword-hd/assets/videos/gameplay/button-control.mp4",
        566,
        318,
        (163, 72, 383, 311),
        167,
    ),
    "rush": (
        mh + "041ca4fb745bab6e555b63fc03c0660b.mp4",
        640,
        360,
        (106, 65, 446, 360),
        112,
    ),
}


def collect(k, model):
    url, w, h, (x, y, r, b), n = refs[k]
    frames = subprocess.check_output(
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
            f"fps=30,scale={w}:{h}",
            "-frames:v",
            str(n),
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "pipe:1",
        ],
        timeout=35,
    )
    frames = np.frombuffer(frames, np.uint8).reshape(-1, h, w, 3)
    result = dict(url=url, clock=30, size=[w, h], model=MODEL_HASH, observations={})
    for i in range(0, len(frames), 2):
        roi = cv2.resize(frames[i, y:b, x:r], None, fx=2, fy=2)
        scan = model.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=roi))
        joints = {}
        if scan.pose_landmarks:
            for j in [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28, 31, 32]:
                p = scan.pose_landmarks[0][j]
                joints[ALL_NAMES[j]] = [
                    round(x + (r - x) * p.x, 2),
                    round(y + (b - y) * p.y, 2),
                    round(p.visibility, 3),
                ]
        result["observations"][i] = dict(
            rgb=hashlib.sha256(frames[i]).hexdigest(), raw=joints
        )
    if k == "zelda":
        assert (
            hashlib.sha256(frames).hexdigest()
            == json.loads(
                (OUT.parent.parent / "motion771/reference.json").read_bytes()
            )["rgb_sha256"]
        )
    (OUT / (k + ".json")).write_text(json.dumps(result, indent=1))
    print(
        k,
        len(result["observations"]),
        sum(bool(v["raw"]) for v in result["observations"].values()),
        flush=True,
    )


if __name__ == "__main__":
    assert hashlib.sha256(MODEL.read_bytes()).hexdigest() == MODEL_HASH
    opt = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        min_pose_detection_confidence=0.14,
        min_pose_presence_confidence=0.20,
    )
    failures = []
    with mp.tasks.vision.PoseLandmarker.create_from_options(opt) as model:
        for k in refs:
            try:
                collect(k, model)
            except Exception as exc:
                failures.append((k, str(exc)))
    assert not failures, failures
