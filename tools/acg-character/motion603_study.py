"""Sparse manual two-handed fantasy launcher observations checked against in-memory pose landmarks."""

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

OUT = h.BASE / "motion603"
VIDEO = {
    "video_45": [
        "https://img.gamewith.jp/common_movies/d5c0d9d94a0370c229b55a33595564fc.mp4",
        800,
        1000,
        30,
    ],
    "video_33": [
        "https://img.gamewith.jp/common_movies/e1769fcc880bc5f0844f93efb324cc68.mp4",
        1600,
        900,
        59.94005994005994,
    ],
    "video_10": [
        "https://img.gamewith.jp/common_movies/355fe5984c88f4dc291c505c25a52998.mp4",
        1280,
        720,
        60,
    ],
    "video_20": [
        "https://img.gamewith.jp/common_movies/1bd0296a55c7d253899fbdc5b58d7b95.mp4",
        1024,
        576,
        29.97002997002997,
    ],
    "video_11": [
        "https://img.gamewith.jp/common_movies/8c176e726d31509ce8da0892fc5ebb55.mp4",
        1280,
        720,
        60,
    ],
}
MARKS = {
    "piercing": {
        "clip": "chr_atk_cannon_2h_line",
        "source": "video_45",
        "crop": [0, 40, 700, 780],
        "scale": 0.4,
        "uncertainty": 25,
        "grade": "B",
        "title": "Monster Hunter Now | pierce ammo",
        "view": "Rear oblique. Sight stays on the forward body, muzzle flashes frame 134. Visible rear elbow drops, grip and front rise, repeated damage indications along target.",
        "limit": "Near arm only. Wrist hidden at entry. Front endpoint approximate. Lower body, far grip and true depth not resolved. Second discharge excluded.",
        "page": "https://gamewith.jp/monsterhunternow/article/show/484108",
        "interval": [127, 131, 134, 136, 138, 140, 143, 148, 155, 160],
        "samples": {
            "127": {
                "head": [98, 202],
                "upper_center": [85, 237],
                "right_shoulder": [111, 235],
                "right_elbow": [136, 265],
                "grip_area": [130, 242],
                "tool_end": [131, 193],
                "target": [159, 104],
            },
            "131": {
                "head": [98, 202],
                "upper_center": [85, 237],
                "right_shoulder": [111, 235],
                "right_elbow": [136, 265],
                "grip_area": [130, 242],
                "tool_end": [131, 193],
                "target": [160, 104],
            },
            "134": {
                "head": [90, 216],
                "upper_center": [80, 254],
                "right_shoulder": [112, 250],
                "right_elbow": [130, 282],
                "target": [160, 104],
            },
            "136": {
                "head": [78, 241],
                "upper_center": [63, 275],
                "right_shoulder": [103, 264],
                "right_elbow": [113, 302],
                "right_wrist": [119, 257],
                "grip_area": [119, 256],
                "tool_end": [147, 177],
                "target": [160, 104],
            },
            "138": {
                "head": [78, 201],
                "upper_center": [69, 242],
                "right_shoulder": [96, 252],
                "right_elbow": [117, 263],
                "right_wrist": [119, 210],
                "grip_area": [119, 210],
                "tool_end": [150, 142],
                "target": [160, 104],
            },
            "140": {
                "head": [78, 210],
                "upper_center": [69, 250],
                "right_shoulder": [95, 268],
                "right_elbow": [119, 275],
                "right_wrist": [115, 217],
                "grip_area": [115, 217],
                "tool_end": [146, 151],
                "target": [160, 104],
            },
            "143": {
                "head": [80, 192],
                "upper_center": [74, 229],
                "right_shoulder": [96, 248],
                "right_elbow": [113, 251],
                "right_wrist": [117, 205],
                "grip_area": [117, 205],
                "tool_end": [150, 141],
                "target": [160, 104],
            },
            "148": {
                "head": [80, 192],
                "upper_center": [74, 229],
                "right_shoulder": [96, 244],
                "right_elbow": [115, 240],
                "right_wrist": [117, 199],
                "grip_area": [117, 199],
                "tool_end": [155, 136],
                "target": [160, 104],
            },
            "155": {
                "head": [84, 209],
                "upper_center": [76, 237],
                "right_shoulder": [98, 236],
                "right_elbow": [120, 254],
                "right_wrist": [126, 241],
                "grip_area": [126, 241],
                "tool_end": [131, 188],
                "target": [160, 104],
            },
            "160": {
                "head": [96, 203],
                "upper_center": [87, 230],
                "right_shoulder": [108, 231],
                "right_elbow": [130, 254],
                "grip_area": [128, 235],
                "tool_end": [129, 196],
                "target": [160, 104],
            },
        },
    },
    "spread": {
        "clip": "chr_atk_cannon_2h_cone",
        "source": "video_33",
        "crop": [370, 249, 558, 483],
        "scale": 0.48,
        "uncertainty": 20,
        "grade": "B",
        "title": "Monster Hunter Wilds | spread and kickback",
        "view": "Rear oblique, near arm on screen right. Heavy implement low to raised, first flash f94. Distinct simultaneous impacts on front of practice target.",
        "limit": "Banner occludes hips. Grip above the banner partly masked, muzzle only at f94. Severe source kick is qualitative. Feet unresolved.",
        "page": "https://gamewith.jp/mhwilds/507220",
        "interval": [75, 81, 87, 90, 94, 97, 100, 105, 109, 112, 120, 132],
        "samples": {
            "75": {
                "head": [104, 131],
                "upper_center": [103, 170],
                "right_shoulder": [119, 172],
                "right_elbow": [139, 211],
                "left_wrist": [142, 168],
                "grip_area": [147, 179],
                "tool_end": [185, 152],
                "target": [203, 99],
            },
            "81": {
                "head": [104, 131],
                "upper_center": [103, 170],
                "right_shoulder": [119, 172],
                "right_elbow": [139, 211],
                "left_wrist": [142, 168],
                "grip_area": [147, 179],
                "tool_end": [185, 152],
                "target": [203, 99],
            },
            "87": {
                "head": [104, 131],
                "upper_center": [103, 170],
                "right_shoulder": [119, 172],
                "right_elbow": [139, 211],
                "left_wrist": [142, 168],
                "grip_area": [147, 179],
                "tool_end": [185, 152],
                "target": [203, 99],
            },
            "90": {
                "head": [104, 131],
                "upper_center": [103, 170],
                "right_shoulder": [119, 172],
                "right_elbow": [139, 211],
                "left_wrist": [142, 168],
                "grip_area": [147, 179],
                "tool_end": [185, 152],
                "target": [203, 99],
            },
            "94": {
                "head": [104, 138],
                "upper_center": [99, 174],
                "right_shoulder": [106, 182],
                "right_elbow": [111, 214],
                "left_wrist": [125, 169],
                "grip_area": [141, 185],
                "tool_end": [177, 155],
                "target": [203, 99],
            },
            "97": {
                "head": [91, 155],
                "upper_center": [87, 184],
                "right_shoulder": [99, 196],
                "right_elbow": [105, 216],
                "left_wrist": [119, 177],
                "grip_area": [137, 194],
                "target": [203, 99],
            },
            "100": {
                "head": [80, 173],
                "upper_center": [87, 201],
                "left_elbow": [122, 185],
                "left_wrist": [127, 161],
                "grip_area": [129, 161],
                "tool_end": [168, 36],
                "target": [203, 99],
            },
            "105": {
                "head": [67, 180],
                "upper_center": [76, 204],
                "left_elbow": [90, 151],
                "left_wrist": [105, 133],
                "grip_area": [106, 134],
                "target": [203, 98],
            },
            "109": {
                "head": [62, 155],
                "upper_center": [72, 192],
                "left_elbow": [83, 133],
                "left_wrist": [109, 123],
                "grip_area": [110, 123],
                "target": [203, 98],
            },
            "112": {
                "head": [67, 153],
                "upper_center": [81, 190],
                "right_shoulder": [88, 190],
                "right_elbow": [118, 209],
                "left_elbow": [81, 129],
                "left_wrist": [110, 119],
                "grip_area": [112, 122],
                "target": [203, 98],
            },
            "120": {
                "head": [83, 125],
                "upper_center": [84, 168],
                "right_shoulder": [106, 172],
                "right_elbow": [118, 193],
                "left_elbow": [79, 107],
                "left_wrist": [115, 106],
                "grip_area": [114, 104],
                "target": [203, 98],
            },
            "132": {
                "head": [107, 137],
                "upper_center": [102, 173],
                "right_shoulder": [108, 183],
                "right_elbow": [125, 209],
                "left_elbow": [129, 161],
                "left_wrist": [151, 176],
                "grip_area": [158, 180],
                "tool_end": [253, 158],
                "target": [203, 98],
            },
        },
    },
    "shoulder": {
        "clip": "chr_wpn_cannon_2h_idle",
        "source": "video_10",
        "crop": [300, 155, 600, 545],
        "scale": 0.45,
        "uncertainty": 15,
        "grade": "B",
        "title": "Genshin Impact | aimed hold before release",
        "view": "Side rear view. Actor aligned with open ground diagonally screen right. Weapon sits at shoulder height for a sustained hold. Right upper arm forward with opposite support hand around the front.",
        "limit": "Lighter tool and a held skill. No projectile here. Lower legs leave the zoomed view. Both hands merge. Empty target lane.",
        "page": "https://gamewith.jp/genshin/article/show/424395",
        "interval": [38, 52, 61, 68, 75, 81],
        "samples": {
            "38": {
                "head": [95, 65],
                "upper_center": [94, 104],
                "pelvis": [96, 144],
                "right_shoulder": [99, 103],
                "right_elbow": [115, 109],
                "right_wrist": [118, 90],
                "grip_area": [117, 90],
                "tool_end": [140, 86],
                "right_knee": [105, 175],
                "right_ankle": [103, 235],
            },
            "52": {
                "head": [40, 57],
                "upper_center": [44, 109],
                "pelvis": [44, 158],
                "right_shoulder": [48, 110],
                "right_elbow": [65, 114],
                "right_wrist": [77, 94],
                "grip_area": [76, 94],
                "tool_end": [113, 91],
                "right_knee": [55, 199],
            },
            "61": {
                "head": [40, 57],
                "upper_center": [44, 109],
                "pelvis": [44, 158],
                "right_shoulder": [48, 110],
                "right_elbow": [65, 114],
                "right_wrist": [77, 94],
                "grip_area": [76, 94],
                "tool_end": [113, 91],
                "right_knee": [55, 199],
            },
            "68": {
                "head": [40, 57],
                "upper_center": [44, 109],
                "pelvis": [44, 158],
                "right_shoulder": [48, 110],
                "right_elbow": [65, 114],
                "right_wrist": [77, 94],
                "grip_area": [76, 94],
                "tool_end": [113, 91],
                "right_knee": [55, 199],
            },
            "75": {
                "head": [40, 57],
                "upper_center": [44, 109],
                "pelvis": [44, 158],
                "right_shoulder": [48, 110],
                "right_elbow": [65, 114],
                "right_wrist": [77, 94],
                "grip_area": [76, 94],
                "tool_end": [113, 91],
                "right_knee": [55, 199],
            },
            "81": {
                "head": [40, 57],
                "upper_center": [44, 109],
                "pelvis": [44, 158],
                "right_shoulder": [48, 110],
                "right_elbow": [65, 114],
                "right_wrist": [77, 94],
                "grip_area": [76, 94],
                "tool_end": [113, 91],
                "right_knee": [55, 199],
            },
        },
    },
    "heavy_rest": {
        "clip": "chr_wpn_cannon_2h_idle",
        "source": "video_20",
        "crop": [220, 193, 410, 364],
        "scale": 0.72,
        "uncertainty": 20,
        "grade": "C",
        "title": "Monster Hunter Wilds | pre-shot heavy carry",
        "view": "Rear. Heavy bowgun beside shoulder. Sights facing monster head. Shoulder and elbow triangulate the occupied side.",
        "limit": "Short pre-release comparison only. Body armor and rear pack occlude left arm and both grips. No loop timing.",
        "page": "https://gamewith.jp/mhwilds/461270",
        "interval": [0, 3, 6, 8],
        "samples": {
            "0": {
                "head": [121, 85],
                "upper_center": [116, 136],
                "pelvis": [108, 186],
                "right_shoulder": [141, 119],
                "right_elbow": [153, 161],
                "target": [186, 83],
            },
            "3": {
                "head": [121, 76],
                "upper_center": [115, 128],
                "pelvis": [109, 177],
                "right_shoulder": [142, 109],
                "right_elbow": [150, 152],
                "target": [187, 82],
            },
            "6": {
                "head": [121, 81],
                "upper_center": [116, 131],
                "pelvis": [108, 182],
                "right_shoulder": [141, 113],
                "right_elbow": [151, 155],
                "target": [187, 82],
            },
            "8": {
                "head": [121, 86],
                "upper_center": [116, 136],
                "pelvis": [108, 187],
                "right_shoulder": [141, 119],
                "right_elbow": [153, 161],
                "target": [188, 83],
            },
        },
    },
    "lob": {
        "clip": "chr_atk_cannon_2h_arc",
        "source": "video_11",
        "crop": [495, 90, 350, 500],
        "scale": 0.6,
        "uncertainty": 17,
        "grade": "B",
        "title": "Genshin Impact | kneeling bombardment",
        "view": "Rear. Drop onto one knee, barrel elevated above head level. Glow at f32 precedes main burst. Fireball leaves smoke ring and launches upstage.",
        "limit": "Musket-like magical tool. Cape blocks arms, flare hides release and the face does not reveal a specific enemy. Use vertical preparation only, not the kneeling stance.",
        "page": "https://gamewith.jp/genshin/article/show/424395",
        "interval": [24, 26, 29, 31, 32, 36, 40, 43, 46, 49, 52, 64, 69],
        "samples": {
            "24": {
                "head": [85, 131],
                "upper_center": [87, 155],
                "pelvis": [89, 195],
                "right_knee": [93, 225],
                "right_ankle": [95, 260],
            },
            "26": {
                "head": [85, 132],
                "upper_center": [87, 156],
                "pelvis": [88, 194],
                "right_knee": [89, 226],
                "right_ankle": [86, 266],
            },
            "29": {"head": [88, 140], "upper_center": [89, 165], "pelvis": [93, 203]},
            "31": {
                "head": [90, 150],
                "upper_center": [91, 178],
                "pelvis": [98, 215],
                "right_knee": [100, 233],
                "right_ankle": [80, 269],
            },
            "32": {
                "head": [90, 154],
                "upper_center": [92, 185],
                "pelvis": [88, 221],
                "right_knee": [103, 241],
                "right_ankle": [80, 267],
            },
            "36": {
                "head": [92, 178],
                "upper_center": [92, 201],
                "pelvis": [91, 233],
                "right_knee": [113, 249],
                "right_ankle": [78, 264],
            },
            "40": {
                "head": [94, 178],
                "upper_center": [93, 204],
                "pelvis": [93, 239],
                "right_knee": [114, 250],
                "right_ankle": [78, 264],
            },
            "43": {
                "head": [97, 182],
                "upper_center": [91, 212],
                "pelvis": [87, 245],
                "right_knee": [110, 256],
                "right_ankle": [80, 261],
                "grip_area": [107, 212],
                "tool_end": [109, 159],
            },
            "46": {
                "head": [97, 182],
                "upper_center": [91, 212],
                "pelvis": [87, 245],
                "right_knee": [110, 256],
                "right_ankle": [80, 261],
                "grip_area": [107, 212],
                "tool_end": [109, 159],
            },
            "49": {
                "head": [97, 182],
                "upper_center": [91, 212],
                "pelvis": [87, 245],
                "right_knee": [110, 256],
                "right_ankle": [80, 261],
                "grip_area": [107, 212],
                "tool_end": [109, 159],
            },
            "52": {
                "head": [99, 187],
                "upper_center": [94, 216],
                "pelvis": [88, 249],
                "right_knee": [111, 262],
                "right_ankle": [81, 267],
                "grip_area": [108, 221],
                "tool_end": [111, 168],
            },
            "64": {
                "head": [84, 187],
                "upper_center": [88, 219],
                "pelvis": [83, 244],
                "right_knee": [114, 262],
                "grip_area": [104, 213],
                "tool_end": [110, 140],
            },
            "69": {
                "head": [84, 187],
                "upper_center": [88, 219],
                "pelvis": [83, 244],
                "right_knee": [114, 262],
                "grip_area": [104, 213],
                "tool_end": [110, 140],
            },
        },
    },
    "arc_flight": {
        "clip": "chr_atk_cannon_2h_arc",
        "source": "video_11",
        "crop": [495, 90, 350, 500],
        "scale": 0.55,
        "uncertainty": 18,
        "grade": "B",
        "title": "Genshin Impact | lob crest and descent",
        "view": "Rear view. A single luminous streak rises then falls in the open lane before the impact fills the frame. Endpoint is the impact region.",
        "limit": "No physical range or angle from a dynamic camera. Projectile samples are image positions. Bloom masks body at impact.",
        "page": "https://gamewith.jp/genshin/article/show/424395",
        "interval": [61, 65, 68, 72, 76, 80, 84, 89, 97],
        "samples": {
            "61": {
                "head": [79, 167],
                "upper_center": [78, 194],
                "pelvis": [76, 226],
                "grip_area": [91, 193],
                "projectile": [102, 74],
            },
            "65": {
                "head": [79, 167],
                "upper_center": [78, 194],
                "pelvis": [76, 226],
                "grip_area": [91, 193],
                "projectile": [104, 68],
            },
            "68": {
                "head": [79, 167],
                "upper_center": [78, 194],
                "pelvis": [76, 226],
                "grip_area": [91, 193],
                "projectile": [104, 68],
            },
            "72": {
                "head": [79, 167],
                "upper_center": [78, 194],
                "pelvis": [76, 226],
                "grip_area": [91, 193],
                "tool_end": [94, 136],
                "projectile": [105, 76],
            },
            "76": {
                "head": [79, 167],
                "upper_center": [78, 194],
                "pelvis": [76, 226],
                "grip_area": [91, 193],
                "tool_end": [94, 136],
                "projectile": [110, 94],
            },
            "80": {
                "head": [79, 167],
                "upper_center": [78, 194],
                "pelvis": [76, 226],
                "grip_area": [91, 193],
                "tool_end": [94, 136],
                "projectile": [111, 114],
            },
            "84": {
                "head": [79, 167],
                "upper_center": [78, 194],
                "pelvis": [76, 226],
                "grip_area": [91, 193],
                "tool_end": [94, 136],
                "projectile": [113, 135],
            },
            "89": {
                "head": [82, 168],
                "upper_center": [80, 196],
                "pelvis": [74, 228],
                "grip_area": [93, 195],
                "target": [108, 121],
            },
            "97": {
                "head": [82, 168],
                "upper_center": [80, 196],
                "pelvis": [74, 228],
                "grip_area": [93, 195],
                "target": [108, 121],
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
    groups = ("staff_cannon_2h",)
    prefixes = ("chr_wpn_cannon_2h_", "chr_atk_cannon_2h_")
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
        set(legacy) == set(rows) == set(contracts) and len(rows) == 4, "Roster mismatch"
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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Near and far are projection groups with uncertain side, reassessed per frame. A grip region does not establish wrist twist, side or finger shape. Tool end marks the visible launcher front or luminous muzzle. No recovered depth or ground displacement.",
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
