"""Sparse manual two-handed axe guard observations checked against in-memory pose landmarks."""

import json
import re
import csv
import hashlib
import subprocess
import cv2
import numpy as np
import mediapipe as mp
from motion429_pose import ALL_NAMES, MODEL, MODEL_HASH
import motion429_hands as h
from human_deformation import read

OUT = h.BASE / "motion583"
VIDEO = {
    "video_196": [
        "https://img.gamewith.jp/common_movies/a6e94912802fad061781182303a2aa0f.mp4",
        1280,
        720,
        30,
    ],
    "video_191": [
        "https://img.gamewith.jp/common_movies/64d07afc9f84c8c347538e4e8474efcf.mp4",
        1280,
        720,
        30,
    ],
    "video_200": [
        "https://img.gamewith.jp/common_movies/d4f1b95caf37b495e749c957d3a05eb1.mp4",
        1280,
        720,
        30,
    ],
}
MARKS = {
    "intercept": {
        "clip": "chr_wpn_axe_hammer_2h_block",
        "source": "video_196",
        "crop": [234, 68, 824, 646],
        "scale": 0.355,
        "uncertainty": 24,
        "grade": "B",
        "title": "Nioh 3 | Axe, Yasha Arashi interception only",
        "view": "Rear facing the incoming sword at upper left. The grip pair lifts the axe head from screen right as the knees soften. At f27-30 the shaft braces diagonally across the upper body and a contact flash appears at screen left. Counterattack after this interval excluded.",
        "limit": "Visible incoming interception only. This is an active deflection preceding a counter. It does not measure a sustained block. The torso obscures grip centers. Tool end convention uses head outline until cropped. Target shifts from the incoming attacker to attack overlap at f26.",
        "page": "https://gamewith.jp/nioh3/543229",
        "interval": [14, 19, 22, 23, 24, 25, 26, 27, 28, 29, 30],
        "samples": {
            "14": {
                "head": [142, 67],
                "upper_center": [141, 90],
                "pelvis": [140, 140],
                "left_shoulder": [118, 94],
                "left_elbow": [106, 113],
                "right_shoulder": [164, 95],
                "right_elbow": [173, 110],
                "left_knee": [105, 164],
                "left_ankle": [100, 201],
                "right_knee": [174, 167],
                "right_ankle": [194, 216],
                "tool_end": [259, 94],
                "butt": [97, 130],
                "target": [75, 45],
                "shaft_visible": [217, 108],
            },
            "19": {
                "head": [142, 67],
                "upper_center": [141, 90],
                "pelvis": [140, 140],
                "left_shoulder": [118, 94],
                "left_elbow": [106, 113],
                "right_shoulder": [164, 95],
                "right_elbow": [173, 110],
                "left_knee": [105, 164],
                "left_ankle": [100, 201],
                "right_knee": [174, 167],
                "right_ankle": [194, 216],
                "tool_end": [259, 94],
                "butt": [97, 130],
                "target": [80, 48],
                "shaft_visible": [215, 108],
            },
            "22": {
                "head": [142, 67],
                "upper_center": [141, 90],
                "pelvis": [140, 140],
                "left_shoulder": [118, 94],
                "left_elbow": [106, 113],
                "right_shoulder": [164, 95],
                "right_elbow": [173, 110],
                "left_knee": [105, 164],
                "left_ankle": [100, 201],
                "right_knee": [174, 167],
                "right_ankle": [194, 216],
                "tool_end": [259, 92],
                "butt": [97, 130],
                "target": [80, 49],
                "shaft_visible": [216, 106],
            },
            "23": {
                "head": [142, 67],
                "upper_center": [141, 90],
                "pelvis": [140, 140],
                "left_shoulder": [118, 94],
                "left_elbow": [106, 113],
                "right_shoulder": [164, 95],
                "right_elbow": [173, 110],
                "left_knee": [105, 164],
                "left_ankle": [100, 201],
                "right_knee": [174, 167],
                "right_ankle": [194, 216],
                "tool_end": [247, 85],
                "butt": [98, 130],
                "target": [84, 49],
                "shaft_visible": [214, 100],
            },
            "24": {
                "head": [142, 67],
                "upper_center": [141, 90],
                "pelvis": [140, 140],
                "left_shoulder": [118, 94],
                "left_elbow": [106, 114],
                "right_shoulder": [165, 94],
                "right_elbow": [176, 110],
                "left_knee": [105, 164],
                "left_ankle": [100, 201],
                "right_knee": [174, 167],
                "right_ankle": [194, 216],
                "tool_end": [234, 73],
                "butt": [96, 136],
                "target": [87, 53],
                "shaft_visible": [211, 86],
            },
            "25": {
                "head": [139, 66],
                "upper_center": [140, 89],
                "pelvis": [138, 140],
                "left_shoulder": [115, 94],
                "left_elbow": [102, 114],
                "right_shoulder": [162, 92],
                "right_elbow": [177, 107],
                "left_knee": [104, 164],
                "left_ankle": [100, 201],
                "right_knee": [171, 167],
                "right_ankle": [190, 212],
                "tool_end": [228, 58],
                "butt": [96, 141],
                "target": [91, 54],
                "shaft_visible": [201, 75],
            },
            "26": {
                "head": [134, 66],
                "upper_center": [137, 89],
                "pelvis": [135, 140],
                "left_shoulder": [111, 93],
                "left_elbow": [100, 114],
                "right_shoulder": [158, 89],
                "right_elbow": [174, 101],
                "left_knee": [102, 164],
                "left_ankle": [102, 201],
                "right_knee": [168, 167],
                "right_ankle": [186, 211],
                "tool_end": [201, 43],
                "butt": [97, 140],
                "target": [105, 99],
                "shaft_visible": [181, 64],
            },
            "27": {
                "head": [130, 66],
                "upper_center": [133, 90],
                "pelvis": [131, 142],
                "left_shoulder": [108, 94],
                "left_elbow": [98, 117],
                "right_shoulder": [154, 89],
                "right_elbow": [174, 97],
                "left_knee": [102, 167],
                "left_ankle": [101, 201],
                "right_knee": [161, 167],
                "right_ankle": [181, 208],
                "butt": [86, 148],
                "target": [92, 98],
                "shaft_visible": [168, 58],
            },
            "28": {
                "head": [133, 69],
                "upper_center": [132, 92],
                "pelvis": [128, 143],
                "left_shoulder": [107, 99],
                "left_elbow": [99, 120],
                "right_shoulder": [153, 89],
                "right_elbow": [173, 95],
                "left_knee": [101, 170],
                "left_ankle": [100, 201],
                "right_knee": [155, 169],
                "right_ankle": [178, 203],
                "butt": [81, 147],
                "target": [97, 93],
                "shaft_visible": [163, 54],
            },
            "29": {
                "head": [134, 75],
                "upper_center": [132, 96],
                "pelvis": [130, 144],
                "left_shoulder": [107, 104],
                "left_elbow": [97, 118],
                "right_shoulder": [154, 90],
                "right_elbow": [171, 96],
                "left_knee": [104, 172],
                "left_ankle": [100, 200],
                "right_knee": [154, 172],
                "right_ankle": [179, 198],
                "butt": [81, 150],
                "target": [97, 93],
                "shaft_visible": [153, 58],
            },
            "30": {
                "head": [127, 76],
                "upper_center": [128, 100],
                "pelvis": [127, 145],
                "left_shoulder": [107, 103],
                "left_elbow": [91, 121],
                "right_shoulder": [152, 89],
                "right_elbow": [169, 94],
                "left_knee": [103, 171],
                "left_ankle": [102, 200],
                "right_knee": [152, 173],
                "right_ankle": [180, 197],
                "butt": [72, 151],
                "target": [96, 94],
                "shaft_visible": [152, 58],
            },
        },
    },
    "guarded_drive": {
        "clip": "chr_wpn_axe_hammer_2h_block",
        "source": "video_191",
        "crop": [104, 0, 1100, 720],
        "scale": 0.29,
        "uncertainty": 25,
        "grade": "C",
        "title": "Nioh 3 | Axe, guarded charge onset",
        "view": "Rear quarter. Grip rises from belt height to cover the left shoulder. Shaft settles across the front and upper torso inclines forward. The on-screen practice is unopposed.",
        "limit": "Moving guard only. Feet move from f25 and travel cannot transfer to the stationary AGC action. One arm, axe and effects overlap at the front, no hit, no visible opponent.",
        "page": "https://gamewith.jp/nioh3/543229",
        "interval": [20, 22, 24, 25, 26, 27, 28, 30, 32, 35, 39],
        "samples": {
            "20": {
                "head": [164, 74],
                "upper_center": [161, 91],
                "pelvis": [159, 140],
                "left_shoulder": [145, 95],
                "left_elbow": [135, 110],
                "left_knee": [137, 157],
                "left_ankle": [130, 189],
                "right_knee": [189, 158],
                "right_ankle": [206, 198],
                "tool_end": [254, 92],
                "butt": [126, 134],
            },
            "22": {
                "head": [163, 79],
                "upper_center": [160, 92],
                "pelvis": [158, 140],
                "left_shoulder": [143, 94],
                "left_elbow": [130, 114],
                "left_knee": [137, 156],
                "left_ankle": [130, 189],
                "right_knee": [186, 160],
                "right_ankle": [202, 199],
                "tool_end": [252, 104],
                "butt": [124, 135],
            },
            "24": {
                "head": [149, 95],
                "upper_center": [148, 111],
                "pelvis": [148, 141],
                "left_shoulder": [133, 108],
                "left_elbow": [123, 118],
                "left_wrist": [117, 120],
                "left_knee": [137, 163],
                "left_ankle": [130, 189],
                "right_knee": [176, 160],
                "right_ankle": [197, 196],
                "butt": [102, 125],
            },
            "25": {
                "head": [144, 95],
                "upper_center": [142, 110],
                "pelvis": [147, 140],
                "left_shoulder": [127, 106],
                "left_elbow": [117, 115],
                "left_wrist": [111, 115],
                "left_knee": [139, 164],
                "left_ankle": [136, 186],
                "right_knee": [173, 161],
                "right_ankle": [190, 181],
                "butt": [78, 115],
            },
            "26": {
                "head": [139, 96],
                "upper_center": [138, 109],
                "pelvis": [148, 141],
                "left_shoulder": [127, 106],
                "left_elbow": [115, 115],
                "left_wrist": [111, 115],
                "left_knee": [139, 164],
                "left_ankle": [136, 185],
                "right_knee": [170, 161],
                "right_ankle": [190, 181],
                "butt": [77, 115],
            },
            "27": {
                "head": [134, 96],
                "upper_center": [132, 109],
                "pelvis": [143, 141],
                "left_shoulder": [120, 106],
                "left_elbow": [111, 117],
                "left_wrist": [104, 118],
                "left_knee": [142, 162],
                "left_ankle": [140, 185],
                "right_knee": [169, 161],
                "right_ankle": [175, 177],
                "butt": [68, 122],
            },
            "28": {
                "head": [127, 97],
                "upper_center": [124, 110],
                "pelvis": [139, 141],
                "left_shoulder": [112, 107],
                "left_elbow": [102, 118],
                "left_wrist": [95, 119],
                "left_knee": [141, 161],
                "left_ankle": [138, 185],
                "tool_end": [156, 89],
                "butt": [61, 125],
            },
            "30": {
                "head": [114, 101],
                "upper_center": [113, 113],
                "pelvis": [138, 144],
                "left_shoulder": [102, 110],
                "left_elbow": [94, 119],
                "left_wrist": [84, 120],
                "left_knee": [131, 160],
                "left_ankle": [136, 188],
                "right_ankle": [174, 156],
                "tool_end": [136, 83],
                "butt": [48, 131],
            },
            "32": {
                "head": [106, 101],
                "upper_center": [108, 113],
                "pelvis": [136, 143],
                "left_shoulder": [99, 111],
                "left_elbow": [90, 120],
                "left_wrist": [81, 121],
                "left_knee": [131, 160],
                "left_ankle": [144, 188],
                "tool_end": [133, 85],
                "butt": [45, 134],
            },
            "35": {
                "head": [94, 101],
                "upper_center": [100, 114],
                "pelvis": [127, 146],
                "left_shoulder": [91, 112],
                "left_elbow": [81, 120],
                "left_wrist": [74, 122],
                "left_ankle": [146, 176],
                "tool_end": [127, 80],
                "butt": [40, 137],
            },
            "39": {
                "head": [91, 101],
                "upper_center": [96, 114],
                "pelvis": [119, 148],
                "left_shoulder": [86, 113],
                "left_elbow": [81, 119],
                "left_wrist": [75, 123],
                "left_ankle": [128, 175],
                "tool_end": [125, 80],
                "butt": [40, 136],
            },
        },
    },
    "high_catch": {
        "clip": "chr_wpn_axe_hammer_2h_block",
        "source": "video_200",
        "crop": [160, 58, 880, 662],
        "scale": 0.33,
        "uncertainty": 24,
        "grade": "B",
        "title": "Nioh 3 | Axe, Yasha Kaze initial brace",
        "view": "Rear. Watch the incoming blade at upper left. Sink on both legs, fan the elbows and lift the shaft across the upper chest toward screen right. The weapon meets the incoming swing by f24.",
        "limit": "Active parry entry only. Grip hidden by shoulders, target is the incoming attacker. The counter after f24 is excluded. f26-30 confirms two hands on the shaft outside the retained interval and is not a model for the stationary hold.",
        "page": "https://gamewith.jp/nioh3/543229",
        "interval": [12, 16, 18, 20, 22, 24],
        "samples": {
            "12": {
                "head": [173, 67],
                "upper_center": [172, 89],
                "pelvis": [170, 138],
                "left_shoulder": [150, 91],
                "left_elbow": [136, 115],
                "right_shoulder": [191, 90],
                "right_elbow": [198, 111],
                "left_knee": [133, 160],
                "left_ankle": [132, 190],
                "right_knee": [204, 163],
                "right_ankle": [217, 210],
                "butt": [127, 127],
                "target": [98, 42],
                "shaft_visible": [242, 105],
            },
            "16": {
                "head": [166, 66],
                "upper_center": [165, 89],
                "pelvis": [162, 136],
                "left_shoulder": [143, 93],
                "left_elbow": [131, 113],
                "right_shoulder": [184, 91],
                "right_elbow": [197, 111],
                "left_knee": [131, 158],
                "left_ankle": [132, 187],
                "right_knee": [193, 161],
                "right_ankle": [202, 204],
                "target": [100, 43],
                "shaft_visible": [233, 106],
            },
            "18": {
                "head": [159, 64],
                "upper_center": [159, 85],
                "pelvis": [154, 134],
                "left_shoulder": [138, 91],
                "left_elbow": [124, 111],
                "right_shoulder": [178, 86],
                "right_elbow": [192, 101],
                "left_knee": [128, 155],
                "left_ankle": [126, 184],
                "right_knee": [182, 159],
                "right_ankle": [194, 198],
                "butt": [118, 123],
                "target": [107, 45],
                "shaft_visible": [213, 104],
            },
            "20": {
                "head": [151, 65],
                "upper_center": [150, 87],
                "pelvis": [149, 135],
                "left_shoulder": [131, 93],
                "left_elbow": [121, 114],
                "right_shoulder": [168, 85],
                "right_elbow": [183, 103],
                "left_knee": [123, 155],
                "left_ankle": [123, 184],
                "right_knee": [179, 157],
                "right_ankle": [196, 196],
                "butt": [98, 140],
                "target": [111, 50],
                "shaft_visible": [191, 106],
            },
            "22": {
                "head": [141, 71],
                "upper_center": [142, 91],
                "pelvis": [140, 139],
                "left_shoulder": [123, 97],
                "left_elbow": [115, 124],
                "right_shoulder": [161, 91],
                "right_elbow": [181, 101],
                "left_knee": [120, 164],
                "left_ankle": [128, 188],
                "right_knee": [175, 159],
                "right_ankle": [200, 194],
                "butt": [91, 156],
                "target": [115, 60],
                "shaft_visible": [173, 86],
            },
            "24": {
                "head": [145, 84],
                "upper_center": [144, 107],
                "pelvis": [142, 146],
                "left_shoulder": [127, 111],
                "left_elbow": [109, 126],
                "right_shoulder": [162, 102],
                "right_elbow": [180, 98],
                "left_knee": [123, 168],
                "left_ankle": [130, 177],
                "right_knee": [179, 166],
                "right_ankle": [206, 199],
                "butt": [52, 139],
                "target": [108, 62],
                "shaft_visible": [134, 88],
            },
        },
    },
}
BODY = ["head", "upper_center", "pelvis"] + [
    s + "_" + k
    for s in ("left", "right")
    for k in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle")
]
SEGMENTS = [
    ("butt", "shaft_visible"),
    ("shaft_visible", "tool_end"),
    ("grip_area", "projectile"),
    ("grip_area", "target"),
    ("head", "projectile"),
    ("upper_center", "target"),
    ("grip_area", "butt"),
    ("butt", "tool_end"),
    ("head", "target"),
    ("tool_end", "target"),
    ("tool_end", "projectile"),
    ("projectile", "target"),
    ("near_wrist", "far_wrist"),
    ("left_wrist", "right_wrist"),
    ("pelvis", "upper_center"),
    ("upper_center", "head"),
    ("head", "grip_area"),
    ("grip_area", "tool_end"),
    ("upper_center", "grip_area"),
]
for side in ("left", "right", "near", "far"):
    SEGMENTS.extend(
        [
            ("upper_center", side + "_elbow"),
            (side + "_shoulder", side + "_elbow"),
            (side + "_elbow", side + "_wrist"),
            (side + "_elbow", "grip_area"),
            ("pelvis", side + "_knee"),
            (side + "_knee", side + "_ankle"),
        ]
    )


def decode(source):
    url, w, height, fps = VIDEO[source]
    ids = sorted(
        {
            int(i)
            for meta in MARKS.values()
            if meta["source"] == source
            for i in meta["samples"]
        }
    )
    select = "select=" + "+".join(f"eq(n\\,{i})" for i in ids)
    proc = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "info",
            "-threads",
            "2",
            "-discard:a",
            "all",
            "-i",
            url,
            "-map",
            "0:v:0",
            "-an",
            "-vf",
            select + ",showinfo",
            "-fps_mode",
            "passthrough",
            "-frames:v",
            str(len(ids)),
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        capture_output=True,
        check=True,
        timeout=40,
    )
    data = proc.stdout
    pts = [float(v) for v in re.findall(rb"\bpts_time:([0-9.eE+-]+)", proc.stderr)][
        : len(ids)
    ]
    h.check(
        len(pts) == len(ids) and all(a < b for a, b in zip(pts, pts[1:])), "Frame times"
    )
    frames = np.frombuffer(data, np.uint8).reshape(len(ids), height, w, 3)
    return dict(zip(ids, frames)), dict(
        url=url,
        frames=ids,
        pts=dict(zip(ids, pts)),
        nominal_fps=fps,
        resolution=[w, height],
        sample_rgb_sha256=hashlib.sha256(data).hexdigest(),
    )


def detect(solver, crop, origin, mirror=False):
    if mirror:
        crop = crop[:, ::-1]
    height, w = crop.shape[:2]
    if w > 600:
        crop = cv2.resize(crop, (w // 2, height // 2), interpolation=cv2.INTER_AREA)
    img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(crop))
    res = solver.detect(img)
    if len(res.pose_landmarks) != 1:
        return {}
    result = {}
    for i, p in enumerate(res.pose_landmarks[0]):
        if min(p.visibility, p.presence) < 0.65 or not (0 <= p.x < 1 and 0 <= p.y < 1):
            continue
        key = ALL_NAMES[i]
        if mirror:
            key = (
                key.replace("left_", "opposite_")
                .replace("right_", "left_")
                .replace("opposite_", "right_")
            )
        result[key] = origin + np.array(
            [(1 - p.x if mirror else p.x) * w, p.y * height]
        )
    return result


def observations(meta, frames, solver, pts):
    src = meta["source"]
    url, width, _, fps = VIDEO[src]
    x, y, w, height = meta["crop"]
    tol = meta["uncertainty"]
    result = dict(
        source=src,
        url=url,
        native_crop_xywh=meta["crop"],
        uncertainty_px=tol,
        occlusion_and_side=meta["view"],
        observations=[],
    )
    for key, marks in meta["samples"].items():
        i = int(key)
        crop = frames[i][y : y + height, x : x + w]
        direct = detect(solver, crop, np.array([x, y]))
        mirror = detect(solver, crop, np.array([x, y]), True)
        coords = {
            k: np.rint(np.array(v) / meta["scale"] + [x, y]).astype(int)
            for k, v in marks.items()
        }
        row = dict(
            frame=i,
            seconds=pts[i],
            points={},
            segments={},
            occluded_out_of_frame_or_unresolved=[k for k in BODY if k not in marks],
        )
        for k, p in coords.items():
            h.check(x <= p[0] <= x + w and y <= p[1] <= y + height, "Check annotation")
            entry = dict(
                xy=p.tolist(),
                screen="left" if p[0] < width / 2 else "right",
                visibility="region estimate"
                if k
                in (
                    "shaft_visible",
                    "tool_end",
                    "grip_area",
                    "target",
                    "butt",
                    "projectile",
                )
                else "silhouette estimate",
                grade="region"
                if k
                in (
                    "shaft_visible",
                    "tool_end",
                    "grip_area",
                    "target",
                    "butt",
                    "projectile",
                )
                else (
                    "side unresolved" if k.startswith(("near_", "far_")) else "manual"
                ),
            )
            if k in BODY and "_" in k and k != "upper_center":
                diff = [
                    round(float(np.linalg.norm(q[k] - p)), 1) if k in q else None
                    for q in [direct, mirror]
                ]
                entry["detector_delta_px"] = diff
                entry["both_in_tolerance"] = all(
                    v is not None and v <= tol for v in diff
                )
                if entry["both_in_tolerance"]:
                    entry["grade"] = "manual + two close detector estimates"
                elif any(v is not None and v > tol for v in diff):
                    entry["grade"] = "manual, detector disagreement"
            row["points"][k] = entry
        for a, b in SEGMENTS:
            if a not in marks or b not in marks:
                continue
            d = coords[b] - coords[a]
            length = np.linalg.norm(d)
            row["segments"][a + " to " + b] = dict(
                delta_px=d.tolist(),
                length_px=round(float(length), 1),
                screen_deg=int(round(np.rad2deg(np.arctan2(-d[1], d[0])) / 5) * 5)
                if length > 2 * tol
                else None,
            )
        result["observations"].append(row)
    return result


def catalog():
    groups = ("axe_hammer_2h",)
    prefixes = ("chr_wpn_axe_hammer_2h_block",)
    spec = json.loads(
        (h.BASE.parents[1] / "Data/character-anims/character-anims.json").read_bytes()
    )
    (mode,) = [m for m in spec if m["grip_mode"] == "two_handed"]
    contracts = {
        "chr_" + c["action_id"]: c
        for c in mode["clips"]
        if c.get("weapon_anim_group") in groups
        and ("chr_" + c["action_id"]).startswith(prefixes)
    }
    with open(h.BASE / "motion429/all-actions.csv", encoding="utf-8-sig") as f:
        rows = {
            r["clip"]: r for r in csv.DictReader(f) if r["clip"].startswith(prefixes)
        }
    raw, d, arr = read(h.SRC / "amemori_sumiha.glb")
    h.check(hashlib.sha256(raw).hexdigest() == h.MODEL, "428 changed")
    legacy = {a["name"]: a for a in d["animations"] if a["name"].startswith(prefixes)}
    h.check(
        set(legacy) == set(rows) == set(contracts) and len(rows) == 1, "Roster mismatch"
    )
    output = {}
    for name, r in rows.items():
        entry = {
            k: r[k]
            for k in ["task", "source", "original_take", "license", "hand_by_mode"]
        }
        t = arr(legacy[name]["samplers"][0]["input"]).reshape(-1)
        entry.update(
            keys=len(t),
            seconds=float(t[-1]),
            modes=json.loads(r["event_by_mode"]),
            layer="428",
            game=contracts[name],
        )
        output[name] = entry
    return output


def summarize(out):
    rows = []
    for name, e in out["catalog"].items():
        game = e["game"]
        row = dict(
            clip=name,
            description=game["description"],
            frames=game["frames"],
            loop=game["loop"],
            root_motion=game["root_motion"],
            event="|".join(f"{x['name']}@{x['frame']}" for x in game["events"]),
        )
        phases = out["events"][name]
        phase = min(phases, key=lambda x: x["grade"])
        seen = phase["observations"]
        row.update(
            grade=phase["grade"],
            primary=phase["phase"],
            samples=len(seen),
            title=phase["title"],
            page=phase["page"],
            url=phase["url"],
            frames_observed=" ".join(str(r["frame"]) for r in seen),
            window_seconds=f"{seen[0]['seconds']} to {seen[-1]['seconds']}",
            view=phase["occlusion_and_side"],
            limit=phase["limit"],
            others=" | ".join(
                s["phase"] + " " + s["grade"] for s in phases if s is not phase
            ),
            all_samples=sum(len(s["observations"]) for s in phases),
        )
        rows.append(row)
    with open(OUT / "matrix.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with open(OUT / "branches.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["clip", "phase", "grade", "samples", "url", "title", "view", "limit"]
        )
        for name, phases in out["events"].items():
            for p in phases:
                writer.writerow(
                    [
                        name,
                        p["phase"],
                        p["grade"],
                        len(p["observations"]),
                        p["url"],
                        p["title"],
                        p["occlusion_and_side"],
                        p["limit"],
                    ]
                )
    (OUT / "observations.json").write_text(
        json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf8"
    )


def run():
    cv2.setNumThreads(1)
    h.check(hashlib.sha256(MODEL.read_bytes()).hexdigest() == MODEL_HASH, "Model drift")
    options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=mp.tasks.vision.RunningMode.IMAGE,
        min_pose_detection_confidence=0.30,
        min_pose_presence_confidence=0.30,
        num_poses=2,
    )
    out = dict(
        actor_sha256=h.MODEL,
        model_sha256=MODEL_HASH,
        mediapipe=mp.__version__,
        sources={},
        catalog=catalog(),
        events={},
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Near and far are projection groups with uncertain side, reassessed per frame. A grip region does not establish wrist twist, side or finger shape. Tool end marks the axe head. Shaft visible marks the far end of the unobscured grip section only. No recovered depth or ground displacement.",
        check="Direct and mirrored detection with corrected left/right identity. Require one candidate, visible and present >=.65 inside crop. Delta in native pixels. Null means unavailable. No inferred points added for occlusions. Both passes use the same detector and are correlated.",
    )
    with mp.tasks.vision.PoseLandmarker.create_from_options(options) as solver:
        for src in VIDEO:
            frames, source = decode(src)
            out["sources"][src] = source
            for name, meta in MARKS.items():
                if meta["source"] != src:
                    continue
                data = observations(meta, frames, solver, source["pts"])
                data.update(
                    {
                        k: meta[k]
                        for k in ["grade", "interval", "title", "page", "limit"]
                    }
                )
                data["phase"] = name
                out["events"].setdefault(meta["clip"], []).append(data)
                print(name, len(data["observations"]), flush=True)
            del frames
    checks = [
        p["both_in_tolerance"]
        for phases in out["events"].values()
        for branch in phases
        for frame in branch["observations"]
        for p in frame["points"].values()
        if "both_in_tolerance" in p
    ]
    out.update(compared=len(checks), paired_close=sum(checks))
    h.check(set(out["catalog"]) == set(out["events"]), "Coverage drift")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "landmarks.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf8"
    )
    summarize(out)
    print(len(checks), sum(checks))


if __name__ == "__main__":
    run()
