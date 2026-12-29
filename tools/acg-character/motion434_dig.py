"""New full-body shovel observations for chr_gather_dig. No game motion or rig inputs."""

import csv
import json
from pathlib import Path
from hashlib import sha256
import subprocess

import cv2
import mediapipe as mp
import numpy as np
from motion429_pose import MODEL, MODEL_HASH, ALL_NAMES

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion434"
SOURCE = OUT / "garden.webm"
SHA = "2c4dd32f34e94d943977f06f7c365a4b2b62349b33594c08616dbf98a1b037fc"
FIRST, LAST = 380, 720
CORE = [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32]
# Measured on key.jpg. Each tile shows original crop (360,40,1280,1000) at 35%.
# Upper glove center, lower glove center, blade neck, visible cutting edge.
# Buried edges are missing. A covered tool end is never extrapolated.
MANUAL = {
    380: ((344, 96), (311, 163), (297, 213), (271, 237), "approach"),
    400: ((279, 139), (281, 193), (281, 263), (272, 294), "set edge"),
    420: ((284, 153), (285, 176), (278, 266), (267, 297), "foot approaches"),
    440: ((286, 165), None, (268, 265), None, "step on blade"),
    460: ((302, 177), (285, 212), (271, 261), None, "press"),
    480: ((342, 186), (311, 220), (283, 264), None, "lever"),
    500: ((366, 207), (331, 236), (298, 273), None, "deep flexion"),
    520: ((375, 223), (309, 257), (261, 293), None, "scoop"),
    540: ((360, 220), (297, 249), (249, 273), None, "lift starts"),
    560: ((357, 174), (285, 205), (244, 231), (203, 244), "raise loaded shovel"),
    580: ((333, 148), (266, 172), (222, 198), (180, 204), "step back"),
    600: ((300, 137), (239, 154), (194, 177), (159, 179), "carry"),
    620: ((248, 136), (198, 157), (168, 170), (135, 173), "step toward pile"),
    640: ((228, 136), (183, 154), (158, 170), (126, 178), "reach"),
    660: ((215, 134), (173, 151), (149, 165), (120, 177), "tip"),
    680: ((212, 135), (173, 150), (149, 163), (122, 178), "soil falling"),
    700: ((216, 131), (177, 144), (156, 155), (130, 168), "empty"),
    720: ((234, 127), (191, 141), (164, 150), (135, 166), "recover"),
}


def packets():
    if (
        sha256(SOURCE.read_bytes()).hexdigest() != SHA
        or sha256(MODEL.read_bytes()).hexdigest() != MODEL_HASH
    ):
        raise ValueError("Input changed")
    pts = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts_time",
            "-of",
            "csv=p=0",
            str(SOURCE),
        ]
    )
    t = np.array([float(v) for v in pts.splitlines()][: LAST + 1])
    if len(t) != LAST + 1 or np.any(np.diff(t) <= 0):
        raise ValueError("Unexpected timing")
    return t


def detect(video, frames):
    vision = mp.tasks.vision
    opt = vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE,
        num_poses=1,
        min_pose_detection_confidence=0.3,
        min_pose_presence_confidence=0.3,
    )
    out = []
    with vision.PoseLandmarker.create_from_options(opt) as solver:
        for i, t, img in frames:
            frame = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB),
            )
            result = (
                solver.detect_for_video(frame, round(t * 1000))
                if video
                else solver.detect(frame)
            )
            row = dict(
                frame=i,
                pts=t,
                image_xy_visibility_presence=None,
                world=None,
                unreliable=[ALL_NAMES[j] for j in CORE],
            )
            if result.pose_landmarks:
                p = np.array(
                    [
                        [
                            (x.x * 1280 + 360) / 1920,
                            (x.y * 1000 + 40) / 1080,
                            x.visibility,
                            x.presence,
                        ]
                        for x in result.pose_landmarks[0]
                    ]
                )
                w = np.array([[x.x, x.y, x.z] for x in result.pose_world_landmarks[0]])
                if (
                    p.shape != (33, 4)
                    or w.shape != (33, 3)
                    or not np.isfinite(p).all()
                    or not np.isfinite(w).all()
                ):
                    raise ValueError("Bad landmark")
                row.update(
                    image_xy_visibility_presence=p.tolist(),
                    world=w.tolist(),
                    unreliable=[
                        ALL_NAMES[j]
                        for j in CORE
                        if min(p[j, 2:]) < 0.65
                        or not (
                            360 <= p[j, 0] * 1920 < 1640 and 40 <= p[j, 1] * 1080 < 1040
                        )
                    ],
                )
            out.append(row)
    return out


def run():
    t = packets()
    cap = cv2.VideoCapture(str(SOURCE))
    keys = []

    def frames():
        for i in range(LAST + 1):
            ok, img = cap.read()
            if not ok or img.shape != (1080, 1920, 3):
                raise ValueError(f"Cannot decode frame {i}")
            if i < FIRST:
                continue
            patch = np.ascontiguousarray(img[40:1040, 360:1640])
            if i in MANUAL:
                keys.append((i, t[i], patch.copy()))
            yield i, t[i], patch

    try:
        rows = detect(True, frames())
    finally:
        cap.release()
    (OUT / "pose.json").write_text(json.dumps(rows, allow_nan=False), encoding="utf8")
    sheet = np.vstack(
        [
            np.hstack(
                [
                    cv2.resize(img, (448, 350), interpolation=cv2.INTER_AREA)
                    for _, _, img in keys[j : j + 3]
                ]
            )
            for j in range(0, len(keys), 3)
        ]
    )
    if not cv2.imwrite(str(OUT / "key.jpg"), sheet):
        raise OSError("Key sheet write failed")
    independent = detect(False, keys)
    (OUT / "independent.json").write_text(
        json.dumps(independent, allow_nan=False), encoding="utf8"
    )
    print(len(rows), sum(r["world"] is not None for r in rows), flush=True)
    return rows, independent, keys


def angle(a, b, c):
    u, v = a - b, c - b
    return round(
        float(
            np.degrees(
                np.arccos((u @ v / np.linalg.norm(u) / np.linalg.norm(v)).clip(-1, 1))
            )
        ),
        2,
    )


def report(rows, independent):
    imgs = cv2.imread(str(OUT / "key.jpg"))
    ref = {r["frame"]: r for r in independent}
    keys = []
    values = []
    for r in rows:
        i = r["frame"]
        upper, lower, neck, tip, phase = MANUAL.get(i, (None, None, None, None, ""))
        data = dict(
            frame=i, pts_s=r["pts"], phase=phase, unreliable="|".join(r["unreliable"])
        )
        p = None
        if r["world"]:
            p = np.array(r["image_xy_visibility_presence"])[:, :2] * [1920, 1080]
            for key, dims in [
                ("left_elbow", (11, 13, 15)),
                ("right_elbow", (12, 14, 16)),
                ("left_knee", (23, 25, 27)),
                ("right_knee", (24, 26, 28)),
            ]:
                data[key + "_included_deg"] = (
                    angle(*p[list(dims)])
                    if all(ALL_NAMES[k] not in r["unreliable"] for k in dims)
                    else None
                )
            if all(ALL_NAMES[k] not in r["unreliable"] for k in (11, 12, 23, 24)):
                hip = p[[23, 24]].mean(0)
                dx, dy = p[[11, 12]].mean(0) - hip
                data["hip_x"], data["hip_y"] = hip.round(2)
                data["trunk_left_of_vertical_deg"] = round(
                    float(np.degrees(np.arctan2(-dx, -dy))), 2
                )
        if upper:
            idx = len(keys)
            j, k = divmod(idx, 3)
            chip = imgs[j * 350 : (j + 1) * 350, k * 448 : (k + 1) * 448].copy()
            if p is not None:
                xy = ((p - [360, 40]) * 0.35).round().astype(np.int32)
                for offset, color in [(0, (0, 220, 255)), (1, (255, 190, 50))]:
                    for chain in [[11, 13, 15], [11, 23, 25, 27, 29, 31, 27]]:
                        cv2.polylines(
                            chip, [xy[np.array(chain) + offset]], False, color, 2
                        )
                for m in CORE:
                    cv2.circle(
                        chip,
                        xy[m],
                        4,
                        (0, 0, 255)
                        if ALL_NAMES[m] in r["unreliable"]
                        else (20, 245, 70),
                        -1,
                    )
                if ref[i]["world"]:
                    alt = np.array(ref[i]["image_xy_visibility_presence"])[:, :2] * [
                        1920,
                        1080,
                    ]
                    for n, m in [("left", 15), ("right", 16)]:
                        data[n + "_wrist_mode_delta_px"] = round(
                            float(np.linalg.norm(p[m] - alt[m])), 1
                        )
            for key, point in zip(
                ("upper", "lower", "neck", "tip"), (upper, lower, neck, tip)
            ):
                if point:
                    data[key + "_x"], data[key + "_y"] = (
                        np.array(point) / 0.35 + [360, 40]
                    ).round(1)
                    cv2.circle(chip, point, 6, (255, 80, 225), 2)
            dx, dy = np.subtract(neck, upper)
            data["shaft_from_down_toward_left_deg"] = round(
                float(np.degrees(np.arctan2(-dx, dy))), 2
            )
            cv2.line(chip, upper, neck, (245, 50, 255), 1)
            cv2.putText(chip, str(i), (14, 28), 0, 0.8, (0, 255, 255), 2)
            keys.append(chip)
        # Keep raw pose evidence. Do not offer occluded observations as solved angles.
        rejected = set()
        notes = []
        if 480 <= i <= 560:
            rejected.update(range(11, 17))
            rejected.update(range(23, 33))
            notes.append("deep bend / torso foreshortening / crossed arm tracks")
        if 561 <= i <= 600:
            rejected.update(range(25, 33))
            notes.append("legs overlap during transfer")
        if 410 <= i <= 464:
            rejected.update([15, 16])
            notes.append("gloves overlap near shaft")
        for side, j in (("left", 15), ("right", 16)):
            if data.get(side + "_wrist_mode_delta_px", 0) > 40:
                rejected.add(j)
                notes.append(side + " wrist estimators diverge")
        data["manual_review"] = " | ".join(notes)
        data["excluded"] = "|".join(
            sorted(set(r["unreliable"]) | {ALL_NAMES[k] for k in rejected})
        )
        for part, ids in [
            ("left_elbow", [11, 13, 15]),
            ("right_elbow", [12, 14, 16]),
            ("left_knee", [23, 25, 27]),
            ("right_knee", [24, 26, 28]),
        ]:
            if rejected.intersection(ids):
                data[part + "_included_deg"] = None
        if rejected.intersection([11, 12, 23, 24]):
            for field in ["hip_x", "hip_y", "trunk_left_of_vertical_deg"]:
                data[field] = None
        values.append(data)
    if not cv2.imwrite(
        str(OUT / "overlay.jpg"),
        np.vstack([np.hstack(keys[i : i + 3]) for i in range(0, len(keys), 3)]),
    ):
        raise OSError("Overlay write failed")
    with (OUT / "stroke.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for row in values for k in row))
        )
        writer.writeheader()
        writer.writerows(values)
    stats = dict(
        clip="chr_gather_dig",
        sha256=SHA,
        model_sha256=MODEL_HASH,
        mediapipe=mp.__version__,
        frames=len(rows),
        detected=sum(bool(r["world"]) for r in rows),
        keys=len(keys),
        manual_edge_count=sum(bool(r.get("tip_x")) for r in values),
        time_s=[rows[0]["pts"], rows[-1]["pts"]],
        count={},
    )
    for key, ids in [
        ("left_arm", [11, 13, 15]),
        ("right_arm", [12, 14, 16]),
        ("both_arms", [11, 12, 13, 14, 15, 16]),
        ("legs", list(range(23, 29))),
        ("legs_with_feet", list(range(23, 33))),
        ("core", CORE),
    ]:
        stats["count"][key] = sum(
            all(ALL_NAMES[k] not in r["unreliable"] for k in ids) for r in rows
        )
    stats["core_after_review"] = sum(not r["excluded"] for r in values)
    stats["apply"] = False
    (OUT / "quality.json").write_text(json.dumps(stats, indent=2), encoding="utf8")
    print(stats)


if __name__ == "__main__":
    rows, independent, _ = run()
    report(rows, independent)
