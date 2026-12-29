"""Sparse manual two-hand melee observations checked against in-memory pose landmarks."""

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

OUT = h.BASE / "motion620"
VIDEO = {
    "normal": [
        "https://img.gamewith.jp/common_movies/7dba846f85d72b9021572312d92f7a8f.mp4",
        1280,
        720,
        60,
    ],
    "long": [
        "https://img.gamewith.jp/common_movies/ab4ad4f7a40da7aacbb77e88965019f2.mp4",
        1920,
        1080,
        59.94005994005994,
    ],
    "weight": [
        "https://img.gamewith.jp/common_movies/3d19549ff2c7cf14468524b54b1485c3.mp4",
        1920,
        1080,
        59.94005994005994,
    ],
}
MARKS = {
    "inner": {
        "clip": "chr_atk_scythe_reap",
        "source": "normal",
        "crop": [280, 180, 720, 480],
        "scale": 0.4166666666666667,
        "uncertainty": 28,
        "grade": "B",
        "title": "Genshin Impact | scythe lift, lateral passage and close",
        "page": "https://gamewith.jp/genshin/article/show/420288",
        "view": "Training view. Weapon below pelvis on image left at 111–117. Torso turns and the shaft leaves a lateral trace on 120–129 then crosses back below the elbows on 141–144.",
        "limit": "The actor leaves the ground and the effect hides one arm. Only the low approach, transverse turn and close are relevant. No dual-hand claim or visible target.",
        "samples": {
            "111": {
                "head": [157, 66],
                "upper_center": [150, 82],
                "pelvis": [154, 108],
                "near_knee": [163, 119],
                "near_ankle": [152, 148],
                "grip_area": [134, 97],
                "tool_end": [137, 143],
                "far_wrist": [170, 88],
            },
            "114": {
                "head": [158, 70],
                "upper_center": [153, 87],
                "pelvis": [151, 109],
                "near_knee": [162, 121],
                "near_ankle": [157, 143],
                "grip_area": [143, 106],
                "tool_end": [166, 135],
                "far_wrist": [168, 104],
            },
            "117": {
                "head": [148, 68],
                "upper_center": [149, 83],
                "pelvis": [150, 105],
                "near_knee": [152, 125],
                "near_ankle": [153, 149],
                "grip_area": [126, 91],
                "tool_end": [120, 121],
                "far_wrist": [180, 94],
            },
            "120": {
                "head": [142, 54],
                "upper_center": [145, 70],
                "pelvis": [151, 94],
                "near_knee": [161, 121],
                "near_ankle": [159, 145],
                "grip_area": [136, 77],
                "tool_end": [97, 92],
            },
            "123": {
                "head": [140, 41],
                "upper_center": [148, 57],
                "pelvis": [154, 84],
                "near_knee": [161, 105],
                "near_ankle": [168, 126],
                "grip_area": [167, 55],
                "tool_end": [220, 52],
                "far_wrist": [130, 73],
            },
            "126": {
                "head": [138, 34],
                "upper_center": [143, 53],
                "pelvis": [153, 78],
                "near_knee": [158, 102],
                "near_ankle": [157, 119],
            },
            "129": {
                "head": [128, 38],
                "upper_center": [137, 53],
                "pelvis": [151, 77],
                "near_knee": [164, 99],
                "near_ankle": [179, 113],
            },
            "132": {
                "head": [127, 34],
                "upper_center": [143, 52],
                "pelvis": [152, 78],
                "near_knee": [164, 104],
                "near_ankle": [171, 119],
                "grip_area": [113, 61],
            },
            "135": {
                "head": [130, 33],
                "upper_center": [142, 53],
                "pelvis": [151, 77],
                "grip_area": [116, 60],
            },
            "141": {
                "head": [131, 46],
                "upper_center": [141, 64],
                "pelvis": [151, 85],
                "grip_area": [130, 75],
                "far_wrist": [171, 47],
            },
            "144": {
                "head": [135, 49],
                "upper_center": [141, 67],
                "pelvis": [149, 89],
                "grip_area": [126, 80],
                "far_wrist": [155, 45],
            },
        },
        "interval": [111, 114, 117, 120, 123, 126, 129, 132, 135, 141, 144],
    },
    "chain": {
        "clip": "chr_atk_sickle_chain_throw",
        "source": "weight",
        "crop": [100, 80, 1600, 1000],
        "scale": 0.22,
        "uncertainty": 55,
        "grade": "B",
        "title": "Nioh 3 | black vines weight cast and recovery",
        "page": "https://gamewith.jp/nioh3/543200",
        "view": "Rear. Actor faces upstage left. Chain whirls on image right at 4–44. The visible weight on 12, 28 and 36, and a faint vertical line on 20 change sides relative to the outer wrist. Body turns to the target, sinks, receives a pull and opens out. Sickle stays with screen left hand at entry. Sides reversed for AGC.",
        "limit": "No reliable weight location in flight or returning. Weight lead established from rotation and the move card. Opponent is pulled in the source, excluded in AGC. Casting fingers and exact landing are occluded. AGC uses a separate retracting grip in the left hand.",
        "samples": {
            "4": {
                "head": [189, 65],
                "upper_center": [187, 91],
                "pelvis": [193, 149],
                "near_knee": [223, 169],
                "near_ankle": [228, 213],
                "right_wrist": [260, 99],
                "right_elbow": [231, 98],
                "left_wrist": [134, 122],
                "tool_end": [103, 87],
                "target": [50, 74],
                "grip_area": [260, 99],
            },
            "12": {
                "head": [189, 65],
                "upper_center": [187, 91],
                "pelvis": [193, 149],
                "near_knee": [223, 169],
                "near_ankle": [228, 213],
                "right_wrist": [262, 102],
                "right_elbow": [232, 99],
                "left_wrist": [134, 122],
                "tool_end": [103, 87],
                "target": [50, 74],
                "projectile": [290, 166],
                "grip_area": [262, 102],
            },
            "20": {
                "head": [189, 65],
                "upper_center": [187, 91],
                "pelvis": [193, 149],
                "near_knee": [223, 169],
                "near_ankle": [228, 213],
                "right_wrist": [256, 108],
                "right_elbow": [230, 101],
                "left_wrist": [134, 122],
                "tool_end": [103, 87],
                "target": [50, 74],
                "grip_area": [256, 108],
            },
            "28": {
                "head": [189, 65],
                "upper_center": [187, 91],
                "pelvis": [193, 149],
                "near_knee": [223, 169],
                "near_ankle": [228, 213],
                "right_wrist": [260, 99],
                "right_elbow": [231, 98],
                "left_wrist": [134, 122],
                "tool_end": [103, 87],
                "target": [50, 74],
                "projectile": [249, 26],
                "grip_area": [260, 99],
            },
            "36": {
                "head": [189, 65],
                "upper_center": [187, 91],
                "pelvis": [193, 149],
                "near_knee": [223, 169],
                "near_ankle": [228, 213],
                "right_wrist": [260, 103],
                "right_elbow": [231, 98],
                "left_wrist": [134, 122],
                "tool_end": [103, 87],
                "target": [50, 74],
                "projectile": [293, 159],
                "grip_area": [260, 103],
            },
            "52": {
                "head": [191, 64],
                "upper_center": [189, 91],
                "pelvis": [194, 148],
                "near_knee": [224, 170],
                "near_ankle": [230, 213],
                "right_wrist": [253, 107],
                "right_elbow": [226, 101],
                "left_wrist": [147, 115],
                "tool_end": [162, 96],
                "target": [50, 74],
                "projectile": [274, 67],
                "grip_area": [253, 107],
            },
            "60": {
                "head": [198, 68],
                "upper_center": [191, 96],
                "pelvis": [187, 144],
                "near_knee": [227, 171],
                "near_ankle": [231, 213],
                "right_wrist": [237, 86],
                "right_elbow": [222, 92],
                "left_wrist": [150, 111],
                "tool_end": [148, 127],
                "target": [50, 74],
                "projectile": [291, 141],
                "grip_area": [237, 86],
            },
            "68": {
                "head": [178, 68],
                "upper_center": [171, 95],
                "pelvis": [177, 151],
                "near_knee": [203, 169],
                "near_ankle": [225, 209],
                "right_wrist": [195, 84],
                "left_wrist": [133, 122],
                "tool_end": [113, 115],
                "target": [50, 74],
                "grip_area": [195, 84],
            },
            "76": {
                "head": [174, 65],
                "upper_center": [171, 95],
                "pelvis": [175, 150],
                "near_knee": [195, 166],
                "near_ankle": [208, 203],
                "left_wrist": [138, 101],
                "tool_end": [111, 85],
                "target": [50, 74],
            },
            "84": {
                "head": [145, 80],
                "upper_center": [153, 103],
                "pelvis": [169, 135],
                "near_knee": [174, 165],
                "near_ankle": [208, 199],
                "left_wrist": [110, 98],
                "target": [50, 74],
            },
            "92": {
                "head": [140, 82],
                "upper_center": [152, 107],
                "pelvis": [166, 134],
                "near_knee": [174, 176],
                "near_ankle": [206, 202],
                "left_wrist": [120, 100],
                "target": [50, 83],
            },
            "100": {
                "head": [137, 85],
                "upper_center": [151, 108],
                "pelvis": [169, 134],
                "near_knee": [172, 179],
                "near_ankle": [207, 205],
                "left_wrist": [116, 98],
                "target": [50, 85],
            },
            "108": {
                "head": [158, 83],
                "upper_center": [164, 105],
                "pelvis": [183, 142],
                "near_knee": [159, 182],
                "near_ankle": [196, 210],
                "left_wrist": [124, 93],
                "tool_end": [123, 65],
                "target": [49, 90],
            },
            "116": {
                "head": [187, 72],
                "upper_center": [190, 104],
                "pelvis": [205, 141],
                "near_knee": [178, 176],
                "near_ankle": [195, 207],
                "left_wrist": [136, 112],
                "tool_end": [130, 80],
                "target": [57, 93],
            },
            "124": {
                "head": [199, 66],
                "upper_center": [197, 94],
                "pelvis": [212, 148],
                "near_knee": [184, 176],
                "near_ankle": [191, 206],
                "right_wrist": [267, 55],
                "right_elbow": [244, 71],
                "left_wrist": [143, 99],
                "tool_end": [162, 66],
                "target": [71, 109],
                "grip_area": [267, 55],
            },
            "140": {
                "head": [242, 92],
                "upper_center": [228, 115],
                "pelvis": [202, 155],
                "near_knee": [251, 158],
                "near_ankle": [246, 201],
                "left_wrist": [262, 161],
                "tool_end": [265, 129],
                "target": [71, 109],
            },
            "156": {
                "head": [227, 85],
                "upper_center": [218, 110],
                "pelvis": [208, 152],
                "near_knee": [249, 163],
                "near_ankle": [244, 202],
                "right_wrist": [263, 100],
                "right_elbow": [244, 119],
                "target": [71, 109],
                "grip_area": [263, 100],
            },
        },
        "interval": [
            4,
            12,
            20,
            28,
            36,
            52,
            60,
            68,
            76,
            84,
            92,
            100,
            108,
            116,
            124,
            140,
            156,
        ],
    },
    "sweep": {
        "clip": "chr_atk_scythe_reap",
        "source": "long",
        "crop": [80, 40, 1600, 1000],
        "scale": 0.2,
        "uncertainty": 43,
        "grade": "B",
        "title": "Nioh 3 | switchglaive two-hand sweep",
        "page": "https://gamewith.jp/nioh3/540505",
        "view": "Rear turns into profile facing screen left. Long shaft winds back high, pelvis settles f120–124, sliding low pass to screen left f126–134 then folds back toward the body. Hands and butt can be separated in profile.",
        "limit": "The switchglaive is in polearm form, not a fixed hook. Only two-hand spacing relative to shoulders, descending sweep and weight transfer. No target visible. Feet clipped by the crop. Adapted to the low scythe path independently.",
        "samples": {
            "116": {
                "head": [145, 69],
                "upper_center": [153, 94],
                "pelvis": [163, 140],
                "near_knee": [142, 173],
                "near_ankle": [155, 186],
                "near_wrist": [175, 68],
                "near_elbow": [189, 86],
                "grip_area": [175, 68],
            },
            "118": {
                "head": [144, 73],
                "upper_center": [154, 101],
                "pelvis": [165, 144],
                "near_knee": [140, 172],
                "near_ankle": [163, 188],
                "near_wrist": [185, 68],
                "near_elbow": [191, 94],
                "grip_area": [185, 68],
            },
            "120": {
                "head": [150, 87],
                "upper_center": [156, 109],
                "pelvis": [162, 148],
                "near_knee": [141, 172],
                "near_ankle": [157, 189],
                "near_wrist": [187, 81],
                "near_elbow": [192, 97],
                "far_wrist": [120, 108],
                "butt": [81, 100],
                "tool_end": [280, 53],
                "grip_area": [187, 81],
            },
            "122": {
                "head": [154, 93],
                "upper_center": [163, 119],
                "pelvis": [163, 151],
                "near_knee": [138, 173],
                "near_ankle": [169, 193],
                "near_wrist": [186, 93],
                "near_elbow": [182, 109],
                "far_wrist": [137, 129],
                "grip_area": [186, 93],
            },
            "124": {
                "head": [151, 89],
                "upper_center": [164, 112],
                "pelvis": [165, 150],
                "near_knee": [146, 167],
                "near_ankle": [172, 197],
                "near_wrist": [121, 118],
                "near_elbow": [146, 131],
                "grip_area": [121, 118],
            },
            "126": {
                "head": [143, 87],
                "upper_center": [159, 111],
                "pelvis": [168, 142],
                "near_knee": [147, 163],
                "near_ankle": [171, 197],
                "near_wrist": [128, 119],
                "near_elbow": [157, 129],
                "far_wrist": [192, 82],
                "butt": [234, 81],
                "tool_end": [8, 159],
                "grip_area": [128, 119],
            },
            "128": {
                "head": [142, 87],
                "upper_center": [157, 108],
                "pelvis": [167, 142],
                "near_knee": [148, 163],
                "near_ankle": [170, 197],
                "near_wrist": [148, 115],
                "near_elbow": [163, 116],
                "far_wrist": [190, 103],
                "butt": [243, 80],
                "grip_area": [148, 115],
            },
            "130": {
                "head": [141, 87],
                "upper_center": [157, 108],
                "pelvis": [167, 142],
                "near_knee": [149, 164],
                "near_ankle": [170, 197],
                "near_wrist": [148, 115],
                "near_elbow": [163, 117],
                "far_wrist": [195, 104],
                "butt": [259, 88],
                "tool_end": [11, 150],
                "grip_area": [148, 115],
            },
            "132": {
                "head": [141, 86],
                "upper_center": [157, 108],
                "pelvis": [166, 142],
                "near_knee": [149, 164],
                "near_ankle": [170, 197],
                "near_wrist": [140, 125],
                "near_elbow": [159, 125],
                "far_wrist": [188, 120],
                "butt": [257, 110],
                "tool_end": [8, 140],
                "grip_area": [140, 125],
            },
            "134": {
                "head": [144, 82],
                "upper_center": [158, 109],
                "pelvis": [168, 143],
                "near_knee": [150, 166],
                "near_ankle": [176, 197],
                "near_wrist": [129, 125],
                "near_elbow": [151, 124],
                "far_wrist": [179, 125],
                "butt": [247, 126],
                "tool_end": [35, 124],
                "grip_area": [129, 125],
            },
            "136": {
                "head": [146, 79],
                "upper_center": [159, 105],
                "pelvis": [167, 143],
                "near_knee": [151, 166],
                "near_ankle": [176, 197],
                "near_wrist": [119, 120],
                "near_elbow": [145, 123],
                "far_wrist": [166, 127],
                "butt": [237, 136],
                "tool_end": [70, 118],
                "grip_area": [119, 120],
            },
            "138": {
                "head": [148, 74],
                "upper_center": [158, 104],
                "pelvis": [165, 142],
                "near_knee": [146, 167],
                "near_ankle": [172, 197],
                "near_wrist": [115, 112],
                "near_elbow": [145, 115],
                "far_wrist": [146, 121],
                "tool_end": [89, 108],
                "grip_area": [115, 112],
            },
        },
        "interval": [116, 118, 120, 122, 124, 126, 128, 130, 132, 134, 136, 138],
    },
}
BODY = ["head", "upper_center", "pelvis"] + [
    s + "_" + k
    for s in ("left", "right")
    for k in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle")
]
SEGMENTS = [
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
                if k in ("tool_end", "grip_area", "target", "butt", "projectile")
                else "silhouette estimate",
                grade="region"
                if k in ("tool_end", "grip_area", "target", "butt", "projectile")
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
    groups = ("sword_2h", "axe_1h")
    prefixes = tuple(sorted({m["clip"] for m in MARKS.values()}))
    spec = json.loads(
        (h.BASE.parents[1] / "Data/character-anims/character-anims.json").read_bytes()
    )
    modes = [m for m in spec if m["grip_mode"] in ("two_handed", "dual_wield")]
    contracts = {
        "chr_" + c["action_id"]: c
        for mode in modes
        for c in mode["clips"]
        if c.get("weapon_anim_group") in groups
        and ("chr_" + c["action_id"]) in prefixes
    }
    with open(h.BASE / "motion429/all-actions.csv", encoding="utf-8-sig") as f:
        rows = {r["clip"]: r for r in csv.DictReader(f) if r["clip"] in prefixes}
    raw, d, arr = read(h.SRC / "amemori_sumiha.glb")
    h.check(hashlib.sha256(raw).hexdigest() == h.MODEL, "428 changed")
    legacy = {a["name"]: a for a in d["animations"] if a["name"] in prefixes}
    h.check(
        set(legacy) == set(rows) == set(contracts) and len(rows) == 2, "Roster mismatch"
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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Near and far are projection groups with uncertain side, reassessed per frame. A grip region does not establish wrist twist, side or finger shape. Tool end marks the visible blade or its closest visible trace. No recovered depth or ground displacement.",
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
