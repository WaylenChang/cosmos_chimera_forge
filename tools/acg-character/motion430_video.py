"""Read a CC BY-SA 3.0 standing-block take. Keep observations separate from any rig."""

from pathlib import Path
import hashlib
import json
import subprocess

import cv2
import mediapipe as mp
import numpy as np

from motion429_pose import MODEL, MODEL_HASH, ALL_NAMES

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion430/video"
SOURCE = OUT / "standing.webm"
DIGEST = "4fa5b01d9027dcc1c6c58f467e1dda1618deee3525ac9603d772fca1d9200c78"
FIRST, LAST = 680, 753
CORE = [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32]


def decode():
    for path, expected in [(SOURCE, DIGEST), (MODEL, MODEL_HASH)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Input changed: {path}")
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
                str(SOURCE),
            ]
        )
    )["frames"]
    capture = cv2.VideoCapture(str(SOURCE))
    views = {}
    try:
        for i in range(LAST + 1):
            ok, frame = capture.read()
            if not ok or frame.shape != (720, 1280, 3):
                raise ValueError(f"Unexpected video at {i}")
            if i >= FIRST:
                t = float(pts[i]["best_effort_timestamp_time"])
                if abs(t - i / 30) > 0.00051:
                    raise ValueError(f"Unexpected presentation time {i} {t}")
                views[i] = (t, frame)
    finally:
        capture.release()
    return views


def screen(views, box, video):
    vision = mp.tasks.vision
    options = vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE,
        min_pose_detection_confidence=0.3,
        min_pose_presence_confidence=0.3,
        num_poses=1,
    )
    x, y, w, h = box
    rows = []
    with vision.PoseLandmarker.create_from_options(options) as solver:
        for i, (t, image) in views.items():
            rgb = cv2.cvtColor(image[y : y + h, x : x + w], cv2.COLOR_BGR2RGB)
            converted = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            result = (
                solver.detect_for_video(converted, round(t * 1000))
                if video
                else solver.detect(converted)
            )
            row = dict(
                frame=i,
                pts=t,
                image_xy_visibility_presence=None,
                world=None,
                unreliable=[ALL_NAMES[k] for k in CORE],
            )
            if result.pose_landmarks:
                p = np.array(
                    [
                        [
                            (x + a.x * w) / 1280,
                            (y + a.y * h) / 720,
                            a.visibility,
                            a.presence,
                        ]
                        for a in result.pose_landmarks[0]
                    ]
                )
                world = np.array(
                    [[a.x, a.y, a.z] for a in result.pose_world_landmarks[0]]
                )
                if not (np.isfinite(p).all() and np.isfinite(world).all()):
                    raise ValueError(f"Nonfinite landmarks at {i}")
                row.update(
                    image_xy_visibility_presence=p.tolist(),
                    world=world.tolist(),
                    unreliable=[
                        ALL_NAMES[k]
                        for k in CORE
                        if min(p[k, 2:]) < 0.65
                        or np.any((p[k, :2] < 0) | (p[k, :2] >= 1))
                    ],
                )
            rows.append(row)
    return rows


def preview(views, rows):
    chips = []
    for row in rows:
        i = row["frame"]
        if not 684 <= i <= 716:
            continue
        chip = views[i][1][180:620, 450:930].copy()
        if row["world"]:
            points = np.array(row["image_xy_visibility_presence"])
            xy = (points[:, :2] * [1280, 720] - [450, 180]).round().astype(int)
            for j, color in enumerate([(70, 230, 250), (220, 150, 40)]):
                for chain in [[11, 13, 15], [11, 23, 25, 27, 29, 31, 27]]:
                    cv2.polylines(chip, [xy[np.array(chain) + j]], False, color, 2)
            for k in CORE:
                cv2.circle(
                    chip,
                    xy[k],
                    4,
                    (0, 255, 0) if min(points[k, 2:]) >= 0.65 else (0, 0, 255),
                    -1,
                )
        cv2.putText(chip, str(i), (12, 408), 0, 1.3, (0, 255, 255), 3)
        chips.append(cv2.resize(chip, (240, 220)))
    while len(chips) % 6:
        chips.append(np.zeros_like(chips[0]))
    sheet = np.vstack([np.hstack(chips[j : j + 6]) for j in range(0, len(chips), 6)])
    axe = [views[i][1][180:460, 450:960].copy() for i in AXE]
    for i, chip in zip(AXE, axe, strict=True):
        cv2.putText(chip, str(i), (12, 266), 0, 0.8, (0, 230, 245), 2)
    details = np.vstack([np.hstack(axe[j : j + 3]) for j in range(0, len(axe), 3)])
    if not cv2.imwrite(str(OUT / "overlay.jpg"), sheet) or not cv2.imwrite(
        str(OUT / "axe.jpg"), details, [cv2.IMWRITE_JPEG_QUALITY, 96]
    ):
        raise OSError("Could not write analysis sheets")


# Manual observations from the full resolution frame sheet. Coordinates below
# use the sheet cell origin. Grip denotes the hand cluster, not two measured palms.
AXE = {
    684: ((276, 234), None, "recovery, axe below crop"),
    690: ((399, 252), None, "back swing, partial occlusion"),
    696: ((409, 177), (488, 201), "carry behind the body, edge overlap"),
    700: ((352, 132), (456, 130), "raised load"),
    702: ((274, 133), (395, 96), "shaft behind head"),
    703: ((250, 142), (333, 92), "crest, overlapping hands"),
    704: ((216, 160), (254, 99), "descending"),
    705: ((194, 191), (175, 128), "descending"),
    706: ((189, 213), (115, 175), "first possible contact"),
    707: ((188, 222), (116, 180), "impact"),
    708: ((188, 222), (116, 180), "loaded"),
    709: ((194, 214), (116, 175), "chip separates"),
    710: ((201, 207), (118, 172), "withdrawal"),
    711: ((208, 205), (117, 170), "withdrawal"),
    712: ((218, 206), (120, 175), "withdrawal"),
    713: ((229, 208), (133, 182), "return"),
    714: ((238, 213), (145, 191), "return"),
    716: ((251, 211), (182, 214), "return"),
}


def angle(p, k):
    a, b, c = k
    x = p[a] - p[b]
    y = p[c] - p[b]
    if min(np.linalg.norm(x), np.linalg.norm(y)) < 8:
        return None
    return round(
        float(np.degrees(np.arctan2(abs(x[0] * y[1] - x[1] * y[0]), x @ y))), 1
    )


def measurements():
    import csv

    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Source video changed")
    rows = json.loads((OUT / "pose.json").read_bytes())
    tracked = json.loads((OUT / "track.json").read_bytes())
    if [r["frame"] for r in rows] != list(range(FIRST, LAST + 1)):
        raise ValueError("Incomplete frame grid")
    segment = []
    for a, b in zip(rows, tracked, strict=True):
        i = a["frame"]
        if (i, a["pts"]) != (b["frame"], b["pts"]):
            raise ValueError("Unpaired frames")
        if not 684 <= i <= 716:
            continue
        p = np.array(a["image_xy_visibility_presence"])[:, :2] * [1280, 720]
        q = np.array(b["image_xy_visibility_presence"])[:, :2] * [1280, 720]
        if p.shape != (33, 2) or q.shape != (33, 2):
            raise ValueError(f"Missing joints at {i}")
        hips = p[[23, 24]].mean(axis=0)
        trunk = p[[11, 12]].mean(axis=0) - hips
        grip, head, phase = AXE.get(i, (None, None, ""))
        axis = np.subtract(head, grip) if head else None
        info = dict(
            frame=i,
            pts_s=a["pts"],
            phase=phase,
            hip_x=round(hips[0], 1),
            hip_y=round(hips[1], 1),
            trunk_left_of_vertical_deg=round(
                np.degrees(np.arctan2(-trunk[0], -trunk[1])), 1
            ),
            grip_x=grip[0] + 450 if grip else None,
            grip_y=grip[1] + 180 if grip else None,
            axe_x=head[0] + 450 if head else None,
            axe_y=head[1] + 180 if head else None,
            shaft_from_right_ccw_deg=round(np.degrees(np.arctan2(-axis[1], axis[0])), 1)
            if head
            else None,
            unreliable="|".join(a["unreliable"]),
        )
        for j, side in enumerate(["left", "right"]):
            for joint, k in [("elbow", (11, 13, 15)), ("knee", (23, 25, 27))]:
                ids = [u + j for u in k]
                visible = all(ALL_NAMES[u] not in a["unreliable"] for u in ids)
                info[side + "_" + joint + "_included_deg"] = (
                    angle(p, ids) if visible else None
                )
            info[side + "_heel_y"] = round(p[29 + j, 1], 1)
            info[side + "_wrist_mode_delta_px"] = round(
                np.linalg.norm(p[15 + j] - q[15 + j]), 1
            )
        segment.append(info)
    with (OUT / "stroke.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=segment[0])
        writer.writeheader()
        writer.writerows(segment)
    summary = dict(
        source="Wood chopping competition (standing block cut), Kerry Raymond, 2015",
        page="https://commons.wikimedia.org/wiki/File:Wood_chopping_competition_(standing_block_cut).webm",
        license="https://creativecommons.org/licenses/by-sa/3.0/",
        changes="Video-only remux. Poses, pixel annotations, crops and contact sheets.",
        video_sha256=DIGEST,
        model_sha256=MODEL_HASH,
        mediapipe=mp.__version__,
        candidate="chr_gather_chop",
        samples=len(segment),
        core_threshold=0.65,
        full_core=sum(not r["unreliable"] for r in segment),
        visible={
            ALL_NAMES[k]: sum(
                ALL_NAMES[k] not in r["unreliable"].split("|") for r in segment
            )
            for k in CORE
        },
        manual_grip_samples=len(AXE),
        manual_axis_samples=sum(bool(t[1]) for t in AXE.values()),
        names=ALL_NAMES,
        impact_bracket=[706, 707],
        loaded=[707, 708],
        target_face_approx_px=[559, 360],
        review="Observation only. Partial arm occlusion and depth ambiguity. No five-finger grip or 3D contact solved.",
    )
    (OUT / "quality.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf8"
    )
    print(
        json.dumps(
            {
                k: v
                for k, v in summary.items()
                if k in ("samples", "visible", "full_core")
            }
        )
    )


def extraction():
    views = decode()
    for label, box, video in [
        ("pose", (524, 207, 372, 430), False),
        ("track", (524, 207, 372, 430), True),
    ]:
        rows = screen(views, box, video)
        print(
            label,
            "frames",
            len(rows),
            "detected",
            sum(bool(r["world"]) for r in rows),
            "all visible",
            sum(not r["unreliable"] for r in rows),
        )
        (OUT / f"{label}.json").write_text(
            json.dumps(rows, allow_nan=False), encoding="utf8"
        )
        if label == "pose":
            preview(views, rows)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--measure-only", action="store_true", help="Reuse pose and track JSON"
    )
    if not parser.parse_args().measure_only:
        extraction()
    measurements()
