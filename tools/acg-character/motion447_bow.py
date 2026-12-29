"""Existing 428 bow actions only. Report coverage without exporting poses or media."""

import hashlib
import subprocess
import json
import csv
import cv2
import mediapipe as mp
import numpy as np
from motion431_video import CORE, MODEL, MODEL_HASH, ALL_NAMES
from motion439_bow import decode as zelda_decode
from human_deformation import read
import motion429_hands as h

OUT = h.BASE / "motion447"
SOURCES = {
    "fiery_rain": (
        "https://patchwiki.biligame.com/images/ys/a/af/10c4oidgqxyisqt540191nq01ys1ifn.gif",
        320,
        240,
        4,
        42,
        (92, 104, 207, 210),
        20,
        (103, 126, 182, 191),
    ),
    "power_shot": (
        "https://img.gamewith.jp/common_movies/19cf36dac7eee38304fa00d7bd730d13.mp4",
        1024,
        576,
        44,
        83,
        (235, 287, 599, 576),
        60000 / 1001,
        (310, 340, 493, 565),
    ),
    "arc_shot": (
        "https://img.gamewith.jp/common_movies/6f0b5dc14f72811648df38df894f1a00.mp4",
        1024,
        576,
        207,
        271,
        (231, 171, 560, 576),
        60000 / 1001,
        (293, 260, 478, 506),
    ),
}
WINDOWS = {
    "fiery_rain": [
        (4, 9, "plant"),
        (10, 16, "raise and launch"),
        (17, 26, "follow through"),
        (27, 41, "rain"),
    ],
    "power_shot": [
        (44, 53, "reorient"),
        (54, 59, "low draw"),
        (60, 65, "fan"),
        (66, 82, "follow through"),
    ],
    "arc_shot": [
        (207, 226, "elevated hold"),
        (227, 240, "elevate and shift"),
        (241, 248, "launch"),
        (249, 270, "lower"),
    ],
}
KEYS = {
    "chr_wpn_bow_idle": (60, None),
    "chr_atk_bow_line": (26, 12),
    "chr_atk_bow_cone": (28, 13),
    "chr_atk_bow_arc": (30, 15),
}


def decode(k):
    url, w, h, i, j, *_ = SOURCES[k]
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
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    if len(pipe) != (j - i) * w * h * 3:
        raise ValueError("Video size changed")
    return np.frombuffer(pipe, np.uint8).reshape(-1, h, w, 3), hashlib.sha256(
        pipe
    ).hexdigest()


def analyze(k, images, tracking):
    _, _, _, first, last, (x, y, r, b), fps, gate = SOURCES[k]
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
                scale = max(2, round(480 / (r - x)))
                crop = cv2.resize(
                    crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC
                )
            image = mp.Image(
                image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(crop)
            )
            sample = (
                solver.detect_for_video(image, round(i * 1000 / fps))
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
                left, top, right, bottom = gate
                if left <= shoulder[0] <= right and top <= shoulder[1] <= bottom:
                    actors.append(p)
            if len(actors) == 1:
                result[i] = actors[0]
    return result


def summary(k, a, b):
    x, y, r, t = SOURCES[k][:6][-1]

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
    g = visible(a) & visible(b) & (delta <= (4 if k == "fiery_rain" else 12))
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


def catalog():
    raw, d, arr = read(h.SRC / "amemori_sumiha.glb")
    h.check(hashlib.sha256(raw).hexdigest() == h.MODEL, "428 drift")
    with open(h.BASE / "motion429/all-actions.csv", encoding="utf-8-sig") as f:
        source = {a["clip"]: a for a in csv.DictReader(f) if a["clip"] in KEYS}
    clips = {}
    for name, (n, event) in KEYS.items():
        (action,) = [a for a in d["animations"] if a["name"] == name]
        for s in action["samplers"]:
            t = arr(s["input"]).reshape(-1)
            h.check(
                len(t) == n and np.allclose(t, np.arange(n) / 30, atol=1e-6),
                "Sample rate changed",
            )
        row = source[name]
        for a in json.loads(row["event_by_mode"]).values():
            h.check(
                [e["frame"] for e in a if e["name"] == "ev_spawn_fx"]
                == ([] if event is None else [event]),
                "FX mismatch",
            )
        clips[name] = dict(
            task=row["task"],
            keys=n,
            seconds=float(t[-1]),
            channels=len(action["channels"]),
            spawn_fx=event,
            **{
                k: row[k]
                for k in ["source", "original_take", "license", "profile_match_of_22"]
            },
        )
    return clips


def run():
    h.check(
        hashlib.sha256(MODEL.read_bytes()).hexdigest() == MODEL_HASH,
        "Pose model changed",
    )
    result = dict(
        model_sha256=MODEL_HASH,
        actor_sha256=h.MODEL,
        mediapipe=mp.__version__,
        catalog=catalog(),
        events={},
    )
    prev = json.loads((OUT.parent / "motion439/windows.json").read_bytes())
    rgb, meta = zelda_decode("akkala")
    del rgb
    h.check(
        meta["window_rgb_sha256"] == prev["sources"]["akkala"]["window_rgb_sha256"],
        "Akkala playback changed",
    )
    for name, entries in [
        ("chr_wpn_bow_idle", ["chr_bow_aim_idle"]),
        (
            "chr_atk_bow_line",
            ["chr_bow_2h_draw", "chr_bow_aim_idle", "chr_bow_2h_release"],
        ),
    ]:
        windows = [
            s
            for clip in entries
            for s in prev["events"][clip]
            if s["source"] == "akkala"
        ]
        result["events"][name] = [dict(source=meta, revalidated=True, windows=windows)]
    for k, (url, w, height, first, last, crop, fps, gate) in SOURCES.items():
        frames, checksum = decode(k)
        raw = analyze(k, frames, False)
        track = analyze(k, frames, True)
        del frames
        data = dict(
            source=dict(
                name=k,
                source=url,
                fps=fps,
                resolution=[w, height],
                decoded_inclusive=[first, last - 1],
                window_rgb_sha256=checksum,
                crop=crop,
                shoulder_gate=gate,
            ),
            windows=[],
        )
        for i, j, phase in WINDOWS[k]:
            sl = slice(i - first, j + 1 - first)
            v = summary(k, raw[sl], track[sl])
            print(
                k,
                phase,
                v["independent"],
                v["tracking"],
                v["complete_consistent"],
                flush=True,
            )
            data["windows"].append(dict(first=i, last=j, phase=phase, **v))
        name = "chr_atk_bow_cone" if k == "power_shot" else "chr_atk_bow_arc"
        result["events"].setdefault(name, []).append(data)
    h.check(set(result["events"]) == set(KEYS), "Existing four only")
    result["limits"] = (
        "Image and tracker must agree within 12 px, 4 px for 320px GIF, visibility and presence >= .65, segments >6 px. Minimum 4 samples and concentration >.8 for rounded 10 degree screen directions. Zero degrees means screen right. Incomplete views, complex costumes and effects affect detections. Read observations.json before interpretation."
    )
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "windows.json").write_text(
        json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False),
        encoding="utf8",
    )


if __name__ == "__main__":
    run()
