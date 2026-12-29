"""Read Nintendo's public video tracks in memory. Store only phase statistics."""

from hashlib import sha256
from pathlib import Path
import csv
import json
import subprocess

import cv2
import mediapipe as mp
import numpy as np

from motion429_pose import MODEL, MODEL_HASH, ALL_NAMES

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion444"
US = "https://zelda.nintendo.com/skyward-sword-hd/"
JP = "https://www.nintendo.com/jp/switch/az89a/"
DEMOS = {
    "post": (US + "gameplay/", US + "assets/videos/gameplay/button-control.mp4"),
    "hanging": (
        JP + "guide/area02.html",
        JP + "assets/video/guide_area02_hint04_detail01.mp4",
    ),
    "duel": (JP + "action/joycon.html", JP + "assets/video/action_seethrough.mp4"),
}
# Inclusive samples of independent performances. All frame indices at 30 fps.
OBS = {
    "chr_atk_sword_1h_front": (
        "post",
        (174, 72, 380, 312),
        [
            ("ready", 4, 22),
            ("lift and step", 23, 27),
            ("split", 28, 32),
            ("finish", 33, 41),
            ("settle", 42, 60),
        ],
    ),
    "chr_atk_sword_1h_sweep": (
        "post",
        (163, 78, 383, 310),
        [
            ("ready", 127, 136),
            ("windup", 137, 142),
            ("sweep through post", 143, 147),
            ("finish", 148, 154),
            ("settle", 155, 166),
        ],
    ),
    "chr_atk_sword_1h_dash": (
        "hanging",
        (175, 66, 401, 308),
        [
            ("ready", 164, 176),
            ("load", 177, 185),
            ("step", 186, 190),
            ("first flash", 191, 195),
            ("withdraw before second stab", 196, 204),
        ],
    ),
    "chr_wpn_sword_1h_idle": (
        "duel",
        (179, 62, 408, 314),
        [("recovery after clash", 136, 151), ("await opening", 152, 167)],
    ),
}
CORE = [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32]
LINKS = {
    "left_upper_arm": (11, 13),
    "right_upper_arm": (12, 14),
    "left_forearm": (13, 15),
    "right_forearm": (14, 16),
    "left_thigh": (23, 25),
    "right_thigh": (24, 26),
    "left_shin": (25, 27),
    "right_shin": (26, 28),
}


def pictures(url, stop):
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
            "fps=30,scale=566:318",
            "-frames:v",
            str(stop + 1),
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        timeout=75,
    )
    return np.frombuffer(data, np.uint8).reshape(stop + 1, 318, 566, 3)


def detector(images, crop, temporal, body_filter=(212, 337, 145, 248, 223)):
    xmin, xmax, ymin, ymax, feet = body_filter
    x, y, r, b = crop
    opt = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=(
            mp.tasks.vision.RunningMode.VIDEO
            if temporal
            else mp.tasks.vision.RunningMode.IMAGE
        ),
        min_pose_detection_confidence=0.30,
        min_pose_presence_confidence=0.30,
        num_poses=1 if temporal else 2,
    )
    out = np.full((len(images), 33, 4), np.nan)
    with mp.tasks.vision.PoseLandmarker.create_from_options(opt) as model:
        for i, rgb in enumerate(images):
            cut = cv2.resize(
                rgb[y:b, x:r], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC
            )
            frame = mp.Image(image_format=mp.ImageFormat.SRGB, data=cut)
            response = (
                model.detect_for_video(frame, round(i * 1000 / 30))
                if temporal
                else model.detect(frame)
            )
            candidates = []
            for body in response.pose_landmarks:
                pts = np.array(
                    [
                        [x + v.x * (r - x), y + v.y * (b - y), v.visibility, v.presence]
                        for v in body
                    ]
                )
                u, v = pts[23:25, :2].mean(0)
                if (
                    xmin <= u <= xmax
                    and ymin <= v <= ymax
                    and pts[27:29, 1].mean() >= feet
                ):
                    candidates.append(pts)
            if len(candidates) == 1:
                out[i] = candidates[0]
    return out


def summary(a, b):
    def visible(p):
        return (
            (p[:, :, 2:].min(2) >= 0.65)
            & (p[:, :, 0] >= 0)
            & (p[:, :, 0] < 566)
            & (p[:, :, 1] >= 0)
            & (p[:, :, 1] < 318)
        )

    u, v = visible(a), visible(b)
    good = u & v & (np.linalg.norm(a[:, :, :2] - b[:, :, :2], axis=2) <= 12)
    pos = (a[:, :, :2] + b[:, :, :2]) / 2
    coverage = {ALL_NAMES[k]: [int(m[:, k].sum()) for m in (u, v, good)] for k in CORE}
    links = {}
    for name, (start, end) in LINKS.items():
        d = pos[:, end] - pos[:, start]
        length = np.linalg.norm(d, axis=1)
        use = good[:, start] & good[:, end] & (length >= 8)
        n = int(use.sum())
        angle = None
        if n >= 3:
            unit = (d[use] / length[use, None]).mean(0)
            if np.linalg.norm(unit) >= 0.8:
                angle = int(round(np.degrees(np.arctan2(-unit[1], unit[0])) / 10) * 10)
        links[name] = [n, angle]
    bends = {}
    for side, offset in [("left", 0), ("right", 1)]:
        for what, j in [("elbow", 13), ("knee", 25)]:
            joint = j + offset
            d = pos[:, joint - 2] - pos[:, joint]
            e = pos[:, joint + 2] - pos[:, joint]
            use = (
                good[:, [joint - 2, joint, joint + 2]].all(1)
                & (np.linalg.norm(d, axis=1) >= 8)
                & (np.linalg.norm(e, axis=1) >= 8)
            )
            theta = np.degrees(
                np.arctan2(abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]), (d * e).sum(1))
            )[use]
            bends[side + "_" + what] = [
                len(theta),
                int(round(np.median(theta) / 5) * 5) if len(theta) >= 3 else None,
            ]
    return dict(
        samples=len(a),
        detected=[int(np.isfinite(p[:, 0, 0]).sum()) for p in (a, b)],
        all_core=int(good[:, CORE].all(1).sum()),
        coverage=coverage,
        direction_deg=links,
        included_deg=bends,
    )


def main():
    if sha256(MODEL.read_bytes()).hexdigest() != MODEL_HASH:
        raise ValueError("Unexpected pose model")
    cv2.setNumThreads(1)
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT.parent / "motion429/all-actions.csv").open(encoding="utf-8-sig") as f:
        catalog = {row["clip"]: row for row in csv.DictReader(f)}
    measured = {}
    for demo, (page, url) in DEMOS.items():
        rows = {k: v for k, v in OBS.items() if v[0] == demo}
        frames = pictures(url, max(x[2][-1][2] for x in rows.values()))
        for clip, (_, crop, phases) in rows.items():
            lo, hi = phases[0][1], phases[-1][2]
            sample = frames[lo : hi + 1]
            a, b = (detector(sample, crop, temporal) for temporal in (False, True))
            windows = [
                dict(
                    label=label,
                    first=i,
                    last=j,
                    **summary(a[i - lo : j - lo + 1], b[i - lo : j - lo + 1]),
                )
                for label, i, j in phases
            ]
            measured[clip] = dict(
                page=page,
                video=url,
                author="Nintendo",
                fps=30,
                source_frame_range=[lo, hi],
                scaled_dimensions=[566, 318],
                crop=crop,
                pixel_sha256=sha256(sample.tobytes()).hexdigest(),
                target_events=json.loads(catalog[clip]["event_by_mode"])[
                    "one_hand_shield"
                ],
                summary=summary(a, b),
                phases=windows,
            )
            print(clip, measured[clip]["summary"]["detected"], flush=True)
    payload = dict(model=MODEL_HASH, mediapipe=mp.__version__, studies=measured)
    (OUT / "observations.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
