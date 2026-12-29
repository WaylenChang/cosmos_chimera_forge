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

OUT = h.BASE / "motion610"
VIDEO = {
    "video_6": [
        "https://img.gamewith.jp/common_movies/0a4b71c79db6ef17f69a9104820b8a34.mp4",
        480,
        270,
        59.94005994005994,
    ],
    "video_25": [
        "https://img.gamewith.jp/common_movies/21b225f4cccd045e411fca0b3de74246.mp4",
        1280,
        720,
        29.97002997002997,
    ],
    "video_31": [
        "https://img.gamewith.jp/common_movies/0f40ee31179c7ce0ed216f15cf31a41f.mp4",
        886,
        856,
        60,
    ],
    "video_18": [
        "https://img.gamewith.jp/common_movies/028bcbb2fc3864b109fb7a676467dedd.mp4",
        1280,
        720,
        60,
    ],
    "video_81": [
        "https://img.gamewith.jp/common_movies/bff1cea11ecd0a77aeaced20e241cd20.mp4",
        1280,
        720,
        30,
    ],
    "video_51": [
        "https://img.gamewith.jp/common_movies/13c5b7aa2cfe20cb1c0db5ccf440fab4.mp4",
        448,
        246,
        60,
    ],
}
MARKS = {
    "closing": {
        "clip": "chr_atk_dash",
        "source": "video_6",
        "crop": [0, 0, 480, 270],
        "scale": 0.6,
        "uncertainty": 15,
        "grade": "B",
        "title": "Tears of the Kingdom | forward flurry entry, long spiked head",
        "view": "Rear. After evasion the actor rotates back toward the target, loads the heavy head toward the camera and advances upstage toward the right of screen. First flash by 277. No repeated strikes used.",
        "limit": "Only the closing action. Exclude prior dodge and later swings. Perspective enlarges the near weapon. Hidden wrists and legs during flash. No root distance estimate.",
        "page": "https://gamewith.jp/zelda-totk/article/show/397719",
        "interval": [170, 185, 200, 214, 224, 233, 247, 258, 268, 277],
        "samples": {
            "170": {
                "head": [140, 106],
                "upper_center": [130, 117],
                "pelvis": [117, 127],
                "near_knee": [108, 143],
                "near_ankle": [113, 159],
                "grip_area": [110, 122],
                "tool_end": [71, 129],
                "target": [164, 100],
            },
            "185": {
                "head": [142, 101],
                "upper_center": [132, 115],
                "pelvis": [119, 127],
                "near_knee": [110, 138],
                "near_ankle": [110, 157],
                "grip_area": [132, 113],
                "tool_end": [181, 69],
                "target": [165, 100],
            },
            "200": {
                "head": [141, 101],
                "upper_center": [132, 116],
                "pelvis": [120, 128],
                "near_knee": [118, 141],
                "near_ankle": [122, 157],
                "grip_area": [133, 110],
                "tool_end": [104, 81],
                "target": [165, 100],
            },
            "214": {
                "head": [138, 100],
                "upper_center": [129, 116],
                "pelvis": [118, 128],
                "near_knee": [119, 141],
                "near_ankle": [123, 153],
                "grip_area": [132, 112],
                "tool_end": [95, 98],
                "target": [168, 101],
            },
            "224": {
                "head": [138, 100],
                "upper_center": [128, 115],
                "pelvis": [119, 127],
                "near_knee": [119, 142],
                "near_ankle": [122, 153],
                "grip_area": [129, 109],
                "tool_end": [89, 101],
                "target": [166, 102],
            },
            "233": {
                "head": [138, 100],
                "upper_center": [128, 115],
                "pelvis": [119, 127],
                "near_knee": [120, 143],
                "near_ankle": [121, 154],
                "grip_area": [129, 109],
                "tool_end": [81, 108],
                "target": [166, 102],
            },
            "247": {
                "head": [137, 101],
                "upper_center": [128, 116],
                "pelvis": [118, 128],
                "near_knee": [124, 142],
                "near_ankle": [127, 153],
                "grip_area": [132, 112],
                "tool_end": [57, 120],
                "target": [165, 102],
            },
            "258": {
                "head": [128, 109],
                "upper_center": [120, 126],
                "pelvis": [110, 137],
                "grip_area": [114, 126],
                "tool_end": [51, 127],
                "target": [162, 92],
            },
            "268": {
                "head": [146, 105],
                "upper_center": [138, 117],
                "pelvis": [129, 132],
                "grip_area": [138, 119],
                "tool_end": [103, 128],
                "target": [152, 91],
            },
            "277": {"tool_end": [193, 61], "target": [149, 102]},
        },
    },
    "descent": {
        "clip": "chr_atk_melee_front",
        "source": "video_25",
        "crop": [395, 100, 700, 620],
        "scale": 0.39,
        "uncertainty": 22,
        "grade": "A",
        "title": "Monster Hunter Wilds | overhead hammer impact",
        "view": "Side toward screen right. Begin with the head far back, lead knee high, extend and then lower the lead leg, drop the hammer toward the rising enemy face, fold down then recover.",
        "limit": "Near and far hand merge behind the gauntlets. Dust occludes impact f61–63. Enemy face an approximate target. Feet out of view.",
        "page": "https://gamewith.jp/mhwilds/461260",
        "interval": [45, 49, 53, 56, 59, 61, 63, 66, 70],
        "samples": {
            "45": {
                "head": [82, 132],
                "upper_center": [91, 153],
                "pelvis": [95, 178],
                "near_shoulder": [86, 148],
                "near_elbow": [81, 111],
                "grip_area": [96, 123],
                "tool_end": [25, 65],
                "near_knee": [121, 185],
                "far_knee": [79, 211],
                "target": [175, 69],
            },
            "49": {
                "head": [81, 136],
                "upper_center": [89, 153],
                "pelvis": [95, 174],
                "near_shoulder": [85, 145],
                "near_elbow": [79, 110],
                "grip_area": [93, 119],
                "tool_end": [14, 85],
                "near_knee": [126, 172],
                "far_knee": [85, 210],
                "target": [169, 70],
            },
            "53": {
                "head": [90, 129],
                "upper_center": [90, 150],
                "pelvis": [95, 172],
                "near_shoulder": [84, 139],
                "near_elbow": [78, 109],
                "grip_area": [102, 111],
                "tool_end": [21, 121],
                "near_knee": [121, 159],
                "far_knee": [87, 211],
                "target": [172, 68],
            },
            "56": {
                "head": [91, 129],
                "upper_center": [93, 150],
                "pelvis": [97, 169],
                "near_shoulder": [81, 140],
                "near_elbow": [83, 101],
                "grip_area": [100, 108],
                "tool_end": [31, 91],
                "near_knee": [124, 155],
                "far_knee": [80, 205],
                "target": [175, 70],
            },
            "59": {
                "head": [94, 124],
                "upper_center": [96, 141],
                "pelvis": [96, 167],
                "near_shoulder": [89, 133],
                "near_elbow": [91, 116],
                "grip_area": [105, 111],
                "tool_end": [98, 46],
                "near_knee": [127, 172],
                "far_knee": [69, 194],
                "target": [170, 68],
            },
            "61": {
                "head": [88, 137],
                "upper_center": [91, 155],
                "pelvis": [95, 180],
                "near_shoulder": [97, 147],
                "near_elbow": [118, 145],
                "grip_area": [132, 122],
                "tool_end": [164, 93],
                "near_knee": [124, 184],
                "far_knee": [64, 192],
                "target": [164, 90],
            },
            "63": {
                "head": [78, 150],
                "upper_center": [88, 165],
                "pelvis": [97, 188],
                "near_shoulder": [95, 161],
                "near_elbow": [112, 160],
                "grip_area": [128, 142],
                "near_knee": [124, 197],
                "far_knee": [59, 200],
                "target": [153, 125],
            },
            "66": {
                "head": [63, 146],
                "upper_center": [79, 172],
                "pelvis": [91, 190],
                "near_shoulder": [77, 167],
                "near_elbow": [91, 151],
                "grip_area": [98, 137],
                "near_knee": [117, 205],
                "target": [135, 128],
            },
            "70": {
                "head": [78, 128],
                "upper_center": [86, 153],
                "pelvis": [92, 180],
                "near_shoulder": [77, 143],
                "near_elbow": [96, 133],
                "grip_area": [103, 117],
                "tool_end": [87, 68],
                "near_knee": [120, 188],
                "far_knee": [75, 209],
                "target": [151, 130],
            },
        },
    },
    "side": {
        "clip": "chr_atk_melee_sweep",
        "source": "video_31",
        "crop": [180, 210, 510, 610],
        "scale": 0.47,
        "uncertainty": 20,
        "grade": "A",
        "title": "Monster Hunter Now | transverse hammer swing",
        "view": "Rear. Step across and re-establish rear support. Head on screen right at f71 travels across the monster face to screen left by f86. The first flare appears in f75.",
        "limit": "Timing relative to effects only. Feet near border. Rotation and loose equipment mask the two grips.",
        "page": "https://gamewith.jp/monsterhunternow/article/show/414417",
        "interval": [46, 52, 59, 65, 71, 75, 78, 83, 86, 90, 98, 109],
        "samples": {
            "46": {
                "head": [126, 178],
                "upper_center": [116, 205],
                "pelvis": [111, 231],
                "near_shoulder": [128, 200],
                "near_elbow": [143, 218],
                "grip_area": [140, 224],
                "tool_end": [184, 222],
                "near_knee": [86, 247],
                "near_ankle": [88, 267],
                "far_ankle": [136, 249],
                "target": [122, 145],
            },
            "52": {
                "head": [122, 176],
                "upper_center": [112, 201],
                "pelvis": [109, 228],
                "near_shoulder": [128, 197],
                "near_elbow": [139, 213],
                "grip_area": [149, 216],
                "tool_end": [192, 224],
                "near_knee": [85, 248],
                "near_ankle": [83, 275],
                "far_ankle": [136, 256],
                "target": [124, 143],
            },
            "59": {
                "head": [104, 166],
                "upper_center": [100, 187],
                "pelvis": [110, 211],
                "near_shoulder": [117, 178],
                "near_elbow": [119, 195],
                "grip_area": [119, 207],
                "tool_end": [119, 234],
                "near_ankle": [90, 275],
                "target": [118, 143],
            },
            "65": {
                "head": [107, 164],
                "upper_center": [101, 189],
                "pelvis": [101, 209],
                "near_shoulder": [120, 179],
                "near_elbow": [125, 192],
                "grip_area": [121, 204],
                "tool_end": [106, 224],
                "near_ankle": [92, 273],
                "target": [116, 141],
            },
            "71": {
                "head": [112, 167],
                "upper_center": [116, 193],
                "pelvis": [117, 218],
                "near_shoulder": [129, 185],
                "near_elbow": [145, 203],
                "grip_area": [153, 208],
                "tool_end": [193, 224],
                "near_knee": [93, 245],
                "near_ankle": [92, 279],
                "far_ankle": [141, 255],
                "target": [115, 161],
            },
            "75": {
                "head": [114, 173],
                "upper_center": [112, 199],
                "pelvis": [112, 225],
                "tool_end": [180, 215],
                "near_knee": [84, 243],
                "near_ankle": [81, 282],
                "far_ankle": [133, 255],
                "target": [125, 159],
            },
            "78": {
                "head": [109, 174],
                "upper_center": [111, 201],
                "pelvis": [109, 227],
                "tool_end": [172, 218],
                "near_knee": [81, 244],
                "near_ankle": [79, 282],
                "far_ankle": [134, 255],
                "target": [125, 159],
            },
            "83": {
                "head": [107, 175],
                "upper_center": [106, 199],
                "pelvis": [109, 224],
                "near_shoulder": [118, 190],
                "tool_end": [129, 211],
                "near_knee": [79, 243],
                "near_ankle": [77, 282],
                "far_ankle": [135, 255],
                "target": [124, 159],
            },
            "86": {
                "head": [107, 174],
                "upper_center": [110, 199],
                "pelvis": [109, 227],
                "near_shoulder": [119, 194],
                "near_elbow": [133, 209],
                "grip_area": [101, 213],
                "tool_end": [68, 210],
                "near_knee": [82, 245],
                "near_ankle": [78, 282],
                "far_ankle": [137, 255],
                "target": [125, 155],
            },
            "90": {
                "head": [105, 173],
                "upper_center": [109, 198],
                "pelvis": [110, 227],
                "near_shoulder": [119, 194],
                "near_elbow": [133, 210],
                "grip_area": [102, 214],
                "tool_end": [64, 212],
                "near_knee": [83, 245],
                "near_ankle": [78, 282],
                "far_ankle": [134, 255],
                "target": [124, 155],
            },
            "98": {
                "head": [102, 169],
                "upper_center": [108, 195],
                "pelvis": [107, 224],
                "near_shoulder": [114, 193],
                "near_elbow": [129, 209],
                "grip_area": [103, 211],
                "tool_end": [59, 212],
                "near_knee": [82, 245],
                "near_ankle": [78, 282],
                "far_ankle": [135, 255],
                "target": [121, 154],
            },
            "109": {
                "head": [98, 169],
                "upper_center": [101, 192],
                "pelvis": [101, 223],
                "near_shoulder": [109, 188],
                "near_elbow": [120, 204],
                "grip_area": [94, 201],
                "tool_end": [72, 199],
                "near_knee": [76, 243],
                "near_ankle": [69, 282],
                "far_ankle": [129, 252],
                "target": [118, 148],
            },
        },
    },
    "ring": {
        "clip": "chr_atk_melee_burst",
        "source": "video_18",
        "crop": [305, 145, 650, 550],
        "scale": 0.42,
        "uncertainty": 22,
        "grade": "B",
        "title": "Genshin Impact | charged axe rotation and radial effect",
        "view": "Rear to profile and front, turning around center. Shaft leaves a circular effect at f79. First full ring lens across surrounding ground plane by f89.",
        "limit": "Study of transfer into radial coverage only. Separation of both hands unresolved. No target or hit timing. AGC uses one planted discharge instead of sustained spins.",
        "page": "https://gamewith.jp/genshin/article/show/407248",
        "interval": [46, 53, 59, 63, 68, 72, 75, 79, 84, 89, 95, 101],
        "samples": {
            "46": {
                "head": [150, 84],
                "upper_center": [139, 105],
                "pelvis": [145, 124],
                "near_shoulder": [136, 99],
                "near_elbow": [123, 98],
                "grip_area": [118, 95],
                "tool_end": [88, 68],
                "near_knee": [140, 143],
                "near_ankle": [138, 159],
                "far_ankle": [152, 171],
            },
            "53": {
                "head": [152, 85],
                "upper_center": [144, 107],
                "pelvis": [148, 124],
                "near_shoulder": [143, 102],
                "near_elbow": [134, 102],
                "grip_area": [127, 103],
                "tool_end": [105, 104],
                "near_knee": [141, 143],
                "near_ankle": [137, 156],
                "far_ankle": [153, 172],
            },
            "59": {
                "head": [152, 85],
                "upper_center": [142, 106],
                "pelvis": [146, 128],
                "near_shoulder": [133, 101],
                "near_elbow": [126, 102],
                "grip_area": [134, 111],
                "tool_end": [151, 124],
                "near_knee": [137, 144],
                "near_ankle": [136, 160],
                "far_ankle": [155, 180],
            },
            "63": {
                "head": [150, 86],
                "upper_center": [145, 109],
                "pelvis": [143, 129],
                "near_shoulder": [135, 103],
                "near_elbow": [124, 103],
                "grip_area": [128, 108],
                "tool_end": [151, 128],
                "near_knee": [135, 146],
                "near_ankle": [136, 162],
                "far_ankle": [154, 183],
            },
            "68": {
                "head": [148, 81],
                "upper_center": [138, 105],
                "pelvis": [139, 126],
                "near_shoulder": [136, 97],
                "near_elbow": [121, 101],
                "grip_area": [117, 104],
                "tool_end": [101, 121],
                "near_knee": [137, 147],
                "near_ankle": [135, 169],
                "far_ankle": [151, 180],
            },
            "72": {
                "head": [132, 76],
                "upper_center": [129, 104],
                "pelvis": [139, 125],
                "near_shoulder": [125, 96],
                "grip_area": [105, 87],
                "tool_end": [54, 88],
                "near_ankle": [135, 168],
                "far_ankle": [151, 171],
            },
            "75": {
                "head": [125, 75],
                "upper_center": [130, 100],
                "pelvis": [139, 123],
                "near_shoulder": [139, 90],
                "near_elbow": [154, 88],
                "grip_area": [164, 78],
                "tool_end": [184, 60],
                "near_ankle": [141, 165],
                "far_ankle": [150, 168],
            },
            "79": {
                "head": [120, 67],
                "upper_center": [124, 92],
                "pelvis": [118, 113],
                "near_shoulder": [127, 83],
                "near_elbow": [147, 81],
                "grip_area": [169, 81],
                "tool_end": [226, 75],
                "far_ankle": [143, 168],
            },
            "84": {
                "head": [140, 60],
                "upper_center": [136, 83],
                "pelvis": [133, 102],
                "near_shoulder": [143, 84],
                "grip_area": [146, 94],
                "tool_end": [159, 103],
            },
            "89": {
                "head": [161, 69],
                "upper_center": [151, 93],
                "pelvis": [152, 111],
                "near_shoulder": [146, 83],
                "near_elbow": [126, 79],
                "grip_area": [108, 78],
                "tool_end": [52, 84],
                "near_knee": [141, 134],
                "near_ankle": [139, 161],
            },
            "95": {
                "head": [142, 75],
                "upper_center": [141, 98],
                "pelvis": [144, 120],
                "near_shoulder": [145, 101],
                "tool_end": [127, 58],
                "near_ankle": [149, 163],
            },
            "101": {
                "head": [124, 68],
                "upper_center": [127, 96],
                "pelvis": [127, 116],
                "near_shoulder": [132, 81],
                "near_elbow": [148, 81],
                "grip_area": [169, 80],
                "tool_end": [218, 70],
                "near_ankle": [136, 160],
            },
        },
    },
    "plant": {
        "clip": "chr_atk_axe_hammer_2h_dash",
        "source": "video_81",
        "crop": [0, 0, 1280, 720],
        "scale": 0.431,
        "uncertainty": 30,
        "grade": "B",
        "title": "Nioh 3 | axe advance and ground contact",
        "view": "Rear three-quarter. Widen lead, wrap grip overhead, tip moves up then folds down into the floor. Second recovery and short advance from 62 to 84 send the blade toward screen left below knee height.",
        "limit": "No isolated long sprint or opponent. Ground strike and weight transfer only. Inverted acrobatics excluded. Stance and target distance are original.",
        "page": "https://gamewith.jp/nioh3/543229",
        "interval": [4, 16, 25, 32, 37, 42, 47, 52, 62, 67, 72, 79, 84],
        "samples": {
            "4": {
                "head": [289, 108],
                "upper_center": [282, 149],
                "pelvis": [283, 197],
                "near_shoulder": [315, 143],
                "near_elbow": [325, 173],
                "tool_end": [448, 136],
                "butt": [225, 201],
                "near_ankle": [355, 301],
                "far_ankle": [233, 290],
            },
            "16": {
                "head": [297, 114],
                "upper_center": [283, 148],
                "pelvis": [280, 191],
                "near_shoulder": [307, 146],
                "near_elbow": [318, 176],
                "near_wrist": [335, 191],
                "grip_area": [335, 191],
                "near_ankle": [354, 301],
                "far_ankle": [231, 288],
            },
            "25": {
                "head": [298, 125],
                "upper_center": [278, 158],
                "pelvis": [274, 204],
                "near_shoulder": [266, 151],
                "near_elbow": [263, 189],
                "near_wrist": [298, 207],
                "grip_area": [307, 201],
                "tool_end": [200, 236],
                "butt": [360, 190],
                "near_ankle": [342, 301],
                "far_ankle": [220, 277],
            },
            "32": {
                "head": [277, 129],
                "upper_center": [286, 170],
                "pelvis": [288, 214],
                "near_shoulder": [305, 152],
                "near_elbow": [324, 140],
                "near_wrist": [338, 104],
                "grip_area": [336, 100],
                "butt": [269, 100],
                "near_ankle": [339, 292],
                "far_ankle": [231, 286],
            },
            "37": {
                "head": [278, 133],
                "upper_center": [279, 168],
                "pelvis": [293, 213],
                "near_shoulder": [303, 148],
                "near_elbow": [325, 135],
                "near_wrist": [328, 92],
                "grip_area": [328, 92],
                "tool_end": [412, 42],
                "butt": [260, 111],
                "near_ankle": [340, 292],
                "far_ankle": [230, 280],
            },
            "42": {
                "head": [209, 196],
                "upper_center": [243, 200],
                "pelvis": [277, 207],
                "near_ankle": [244, 270],
            },
            "47": {
                "head": [186, 173],
                "upper_center": [214, 160],
                "pelvis": [247, 132],
                "near_shoulder": [199, 166],
                "near_elbow": [214, 189],
                "near_wrist": [219, 212],
                "grip_area": [213, 197],
                "butt": [237, 146],
            },
            "52": {
                "head": [184, 181],
                "upper_center": [196, 151],
                "pelvis": [227, 127],
                "near_shoulder": [199, 174],
                "near_elbow": [215, 185],
                "near_wrist": [211, 212],
                "grip_area": [209, 202],
                "butt": [276, 102],
            },
            "62": {
                "head": [252, 155],
                "upper_center": [235, 184],
                "pelvis": [245, 222],
                "near_shoulder": [217, 175],
                "near_elbow": [215, 204],
                "near_wrist": [260, 209],
                "grip_area": [260, 209],
                "near_ankle": [225, 277],
                "far_ankle": [313, 289],
            },
            "67": {
                "head": [237, 127],
                "upper_center": [231, 167],
                "pelvis": [221, 220],
                "near_shoulder": [217, 166],
                "near_wrist": [258, 142],
                "grip_area": [259, 146],
                "tool_end": [292, 167],
                "near_ankle": [248, 293],
            },
            "72": {
                "head": [234, 107],
                "upper_center": [249, 149],
                "pelvis": [255, 212],
                "near_shoulder": [266, 121],
                "near_elbow": [290, 104],
                "near_wrist": [276, 74],
                "grip_area": [277, 74],
                "near_ankle": [275, 285],
            },
            "79": {
                "head": [219, 169],
                "upper_center": [248, 174],
                "pelvis": [279, 203],
                "near_shoulder": [250, 170],
                "near_elbow": [267, 201],
                "near_wrist": [239, 226],
                "grip_area": [242, 223],
                "tool_end": [177, 277],
                "butt": [331, 161],
                "near_ankle": [281, 302],
                "far_ankle": [240, 263],
            },
            "84": {
                "head": [229, 183],
                "upper_center": [254, 193],
                "pelvis": [289, 216],
                "near_shoulder": [250, 179],
                "near_elbow": [272, 196],
                "near_wrist": [285, 205],
                "grip_area": [286, 205],
                "tool_end": [218, 290],
                "butt": [352, 140],
                "near_ankle": [286, 299],
                "far_ankle": [242, 261],
            },
        },
    },
    "surge": {
        "clip": "chr_atk_axe_hammer_2h_dash",
        "source": "video_51",
        "crop": [0, 0, 448, 246],
        "scale": 0.5357142857142857,
        "uncertainty": 14,
        "grade": "C",
        "title": "Monster Hunter Wilds | diving hammer approach",
        "view": "Rush toward a prone target at center. Actor draws near, crosses above the target and lands on its right. Upper body folds down during the flare.",
        "limit": "Approach and low landing silhouette only. Airborne rotation and glare exclude direct use for a planted slam. Hands obscured, only hammer mass at entry visible.",
        "page": "https://gamewith.jp/mhwilds/460833",
        "interval": [12, 18, 43, 47, 50, 68, 71, 79],
        "samples": {
            "12": {
                "head": [92, 87],
                "upper_center": [95, 96],
                "pelvis": [99, 105],
                "tool_end": [124, 93],
                "target": [105, 63],
            },
            "18": {
                "head": [104, 83],
                "upper_center": [104, 98],
                "pelvis": [106, 108],
                "target": [100, 67],
            },
            "43": {
                "head": [93, 67],
                "upper_center": [102, 74],
                "pelvis": [111, 80],
                "target": [92, 69],
            },
            "47": {
                "head": [94, 64],
                "upper_center": [102, 70],
                "pelvis": [111, 76],
                "target": [93, 69],
            },
            "50": {
                "head": [95, 62],
                "upper_center": [103, 70],
                "pelvis": [111, 76],
                "target": [93, 69],
            },
            "68": {
                "head": [109, 94],
                "upper_center": [111, 101],
                "pelvis": [109, 115],
                "target": [89, 74],
            },
            "71": {
                "head": [109, 94],
                "upper_center": [111, 101],
                "pelvis": [109, 115],
                "target": [89, 74],
            },
            "79": {
                "head": [111, 82],
                "upper_center": [110, 94],
                "pelvis": [113, 111],
                "target": [88, 72],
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
    groups = (None, "axe_hammer_2h")
    prefixes = tuple(sorted({m["clip"] for m in MARKS.values()}))
    spec = json.loads(
        (h.BASE.parents[1] / "Data/character-anims/character-anims.json").read_bytes()
    )
    (mode,) = [m for m in spec if m["grip_mode"] == "two_handed"]
    contracts = {
        "chr_" + c["action_id"]: c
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
        set(legacy) == set(rows) == set(contracts) and len(rows) == 5, "Roster mismatch"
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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Near and far are projection groups with uncertain side, reassessed per frame. A grip region does not establish wrist twist, side or finger shape. Tool end marks the visible axe, mace or hammer head center region. No recovered depth or ground displacement.",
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
