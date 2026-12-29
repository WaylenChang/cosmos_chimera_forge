"""Sparse manual two-handed melee observations checked against in-memory pose landmarks."""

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

OUT = h.BASE / "motion486"
VIDEO = {
    "video_38": [
        "https://img.gamewith.jp/common_movies/c4491167260395039bea37f9dba08b9a.mp4",
        1280,
        720,
        29.97002997002997,
    ],
    "video_53": [
        "https://img.gamewith.jp/common_movies/21b225f4cccd045e411fca0b3de74246.mp4",
        1280,
        720,
        29.97002997002997,
    ],
    "video_104": [
        "https://img.gamewith.jp/common_movies/f3f550c0f73b0fa1ebcbd48ef398369e.mp4",
        886,
        812,
        60,
    ],
    "video_93": [
        "https://img.gamewith.jp/common_movies/bcef9740175fb752d58c924d042b57c4.mp4",
        1080,
        1080,
        30,
    ],
    "video_92": [
        "https://img.gamewith.jp/common_movies/6d6a248453aa7b65b737b7149e9c565b.mp4",
        886,
        910,
        60,
    ],
    "video_33": [
        "https://img.gamewith.jp/common_movies/5bec0d3845a90810c36d4e5138ca23e2.mp4",
        1024,
        576,
        30,
    ],
    "video_105": [
        "https://img.gamewith.jp/common_movies/0f40ee31179c7ce0ed216f15cf31a41f.mp4",
        886,
        856,
        60,
    ],
    "video_123": [
        "https://img.gamewith.jp/common_movies/a7b679044839b336726794a59b5c9052.mp4",
        1280,
        720,
        30,
    ],
    "video_134": [
        "https://img.gamewith.jp/common_movies/13c5b7aa2cfe20cb1c0db5ccf440fab4.mp4",
        448,
        246,
        60,
    ],
}
MARKS = {
    "brace": {
        "clip": "chr_wpn_sword_2h_block",
        "source": "video_38",
        "crop": [380, 330, 520, 370],
        "scale": 0.6192307692307693,
        "uncertainty": 22,
        "grade": "B",
        "interval": [15, 34, 42, 52],
        "title": "Monster Hunter Wilds / great sword guard",
        "view": "Rear view facing the oncoming central creature. Weapon crosses the upper chest on an upward screen-right diagonal. Broad end projects to the lower left. Screen-left forearm supports the flat. Brace settled by 22, incoming overlap 34 to 42, withdrawal 52.",
        "limit": "A visible block, not a counter or an idle. Blade diagonal rather than fully horizontal. Back obscures handle contact, grass and captions obscure ankles, dust obscures impact. Tool end is broad point, not target.",
        "page": "https://gamewith.jp/mhwilds/461256",
        "url": "https://img.gamewith.jp/common_movies/c4491167260395039bea37f9dba08b9a.mp4",
        "samples": {
            "5": {
                "head": [167, 79],
                "upper_center": [163, 97],
                "pelvis": [164, 137],
                "left_shoulder": [147, 91],
                "right_shoulder": [179, 92],
                "left_knee": [141, 159],
                "right_knee": [180, 160],
            },
            "15": {
                "head": [152, 78],
                "upper_center": [159, 100],
                "pelvis": [166, 138],
                "left_shoulder": [143, 94],
                "left_elbow": [131, 116],
                "right_shoulder": [182, 93],
                "right_elbow": [190, 105],
                "grip_area": [182, 86],
                "tool_end": [67, 170],
                "left_knee": [140, 159],
                "right_knee": [194, 160],
            },
            "22": {
                "head": [159, 69],
                "upper_center": [158, 94],
                "pelvis": [162, 139],
                "left_shoulder": [140, 90],
                "left_elbow": [121, 106],
                "right_shoulder": [184, 83],
                "right_elbow": [207, 79],
                "grip_area": [201, 65],
                "tool_end": [110, 170],
                "left_knee": [134, 153],
                "right_knee": [197, 153],
            },
            "29": {
                "head": [170, 58],
                "upper_center": [166, 88],
                "pelvis": [163, 138],
                "left_shoulder": [143, 84],
                "left_elbow": [120, 103],
                "left_wrist": [99, 108],
                "right_shoulder": [185, 79],
                "right_elbow": [210, 68],
                "grip_area": [192, 54],
                "tool_end": [57, 167],
                "left_knee": [139, 157],
                "right_knee": [191, 162],
            },
            "34": {
                "head": [155, 52],
                "upper_center": [164, 83],
                "pelvis": [163, 135],
                "left_shoulder": [139, 78],
                "left_elbow": [121, 103],
                "left_wrist": [101, 106],
                "right_shoulder": [186, 78],
                "right_elbow": [211, 67],
                "grip_area": [190, 52],
                "tool_end": [54, 176],
                "left_knee": [135, 162],
                "right_knee": [189, 164],
            },
            "42": {
                "head": [177, 22],
                "upper_center": [173, 50],
                "pelvis": [167, 108],
                "left_shoulder": [149, 48],
                "left_elbow": [136, 72],
                "left_wrist": [117, 86],
                "right_shoulder": [200, 39],
                "right_elbow": [229, 30],
                "tool_end": [78, 120],
                "left_knee": [139, 142],
            },
            "52": {
                "head": [157, 62],
                "upper_center": [155, 91],
                "pelvis": [160, 139],
                "left_shoulder": [138, 83],
                "left_elbow": [123, 115],
                "left_wrist": [106, 126],
                "right_shoulder": [180, 86],
                "right_elbow": [193, 90],
                "grip_area": [184, 80],
                "tool_end": [65, 173],
                "left_knee": [135, 164],
                "right_knee": [188, 160],
            },
            "64": {
                "head": [161, 60],
                "upper_center": [156, 87],
                "pelvis": [155, 135],
                "left_shoulder": [136, 84],
                "left_elbow": [114, 83],
                "left_wrist": [106, 72],
                "right_shoulder": [174, 80],
                "right_elbow": [182, 63],
                "grip_area": [160, 32],
                "tool_end": [48, 95],
                "left_knee": [121, 156],
                "right_knee": [181, 153],
            },
        },
    },
    "slam": {
        "clip": "chr_atk_axe_hammer_2h_front",
        "source": "video_53",
        "crop": [290, 200, 620, 490],
        "scale": 0.5,
        "uncertainty": 24,
        "grade": "A",
        "interval": [43, 52, 61, 65, 70],
        "title": "Monster Hunter Wilds / hammer slam",
        "view": "Side view facing right. Hammer head moves behind and above head before a forward descending arc to the creature at screen right. Rear foot lifts in the windup. Both knees flex on contact at 61 to 65. Recovery begins by 70.",
        "limit": "Armor merges forearms near grip, so cuffs are approximate and sides unnamed. Dust obscures actual contact. Lower legs cropped. The follow-up cycle is excluded.",
        "page": "https://gamewith.jp/mhwilds/461260",
        "url": "https://img.gamewith.jp/common_movies/21b225f4cccd045e411fca0b3de74246.mp4",
        "samples": {
            "43": {
                "head": [155, 124],
                "upper_center": [165, 139],
                "pelvis": [174, 179],
                "grip_area": [160, 84],
                "tool_end": [120, 31],
                "near_elbow": [172, 121],
                "near_wrist": [167, 98],
                "near_knee": [151, 213],
                "far_knee": [205, 198],
            },
            "47": {
                "head": [154, 122],
                "upper_center": [165, 138],
                "pelvis": [175, 176],
                "grip_area": [136, 76],
                "tool_end": [70, 52],
                "near_elbow": [168, 116],
                "near_wrist": [154, 86],
                "near_knee": [153, 214],
                "far_knee": [206, 188],
            },
            "52": {
                "head": [155, 113],
                "upper_center": [164, 133],
                "pelvis": [176, 165],
                "grip_area": [147, 86],
                "tool_end": [68, 95],
                "near_elbow": [161, 118],
                "near_wrist": [155, 95],
                "near_knee": [164, 208],
                "far_knee": [187, 170],
            },
            "57": {
                "head": [159, 116],
                "upper_center": [165, 135],
                "pelvis": [173, 163],
                "grip_area": [151, 71],
                "tool_end": [97, 53],
                "near_elbow": [178, 102],
                "near_wrist": [165, 82],
                "near_knee": [147, 206],
                "far_knee": [177, 174],
            },
            "61": {
                "head": [161, 129],
                "upper_center": [167, 151],
                "pelvis": [169, 179],
                "grip_area": [215, 110],
                "tool_end": [254, 86],
                "near_elbow": [187, 140],
                "near_wrist": [206, 121],
                "near_knee": [137, 198],
                "far_knee": [218, 191],
            },
            "65": {
                "head": [132, 149],
                "upper_center": [150, 169],
                "pelvis": [165, 203],
                "grip_area": [180, 136],
                "near_elbow": [165, 153],
                "near_wrist": [177, 138],
                "near_knee": [129, 220],
                "far_knee": [208, 211],
            },
            "67": {
                "head": [129, 138],
                "upper_center": [148, 159],
                "pelvis": [169, 201],
                "grip_area": [176, 131],
                "tool_end": [190, 100],
                "near_elbow": [167, 150],
                "near_wrist": [176, 137],
                "near_knee": [134, 219],
                "far_knee": [199, 210],
            },
            "70": {
                "head": [144, 120],
                "upper_center": [158, 140],
                "pelvis": [167, 185],
                "grip_area": [174, 102],
                "tool_end": [153, 39],
                "near_elbow": [176, 130],
                "near_wrist": [181, 111],
                "near_knee": [149, 213],
                "far_knee": [209, 201],
            },
        },
    },
    "ready_hammer": {
        "clip": "chr_wpn_axe_hammer_2h_idle",
        "source": "video_104",
        "crop": [180, 392, 480, 390],
        "scale": 0.6145833333333334,
        "uncertainty": 14,
        "grade": "B",
        "interval": [0, 29],
        "title": "Monster Hunter Now / hammer wait preceding an evade",
        "view": "From behind, facing the upright opponent at screen center. Feet staggered. Hammer head held low and to screen right. Enemy changes pose while the actor retains the same two-hand silhouette.",
        "limit": "Sample ends before evasive movement. Near-static interval only. Not an observed loop. Left arm partly hidden and hands blend with handle.",
        "page": "https://gamewith.jp/monsterhunternow/article/show/414417",
        "url": "https://img.gamewith.jp/common_movies/f3f550c0f73b0fa1ebcbd48ef398369e.mp4",
        "samples": {
            "0": {
                "head": [134, 70],
                "upper_center": [131, 101],
                "pelvis": [135, 140],
                "left_elbow": [99, 105],
                "right_elbow": [155, 108],
                "right_wrist": [166, 136],
                "left_knee": [106, 178],
                "right_knee": [159, 175],
                "left_ankle": [105, 215],
                "right_ankle": [166, 199],
                "grip_area": [149, 137],
                "tool_end": [224, 161],
            },
            "9": {
                "head": [134, 70],
                "upper_center": [131, 101],
                "pelvis": [135, 140],
                "left_elbow": [99, 105],
                "right_elbow": [155, 108],
                "right_wrist": [166, 136],
                "left_knee": [106, 178],
                "right_knee": [159, 175],
                "left_ankle": [105, 215],
                "right_ankle": [166, 199],
                "grip_area": [149, 137],
                "tool_end": [224, 161],
            },
            "18": {
                "head": [133, 70],
                "upper_center": [130, 101],
                "pelvis": [135, 140],
                "left_elbow": [99, 105],
                "right_elbow": [155, 108],
                "right_wrist": [166, 136],
                "left_knee": [106, 178],
                "right_knee": [159, 175],
                "left_ankle": [105, 215],
                "right_ankle": [166, 199],
                "grip_area": [149, 137],
                "tool_end": [223, 161],
            },
            "29": {
                "head": [133, 70],
                "upper_center": [130, 101],
                "pelvis": [135, 140],
                "left_elbow": [99, 105],
                "right_elbow": [155, 108],
                "right_wrist": [166, 136],
                "left_knee": [106, 178],
                "right_knee": [159, 175],
                "left_ankle": [105, 215],
                "right_ankle": [166, 199],
                "grip_area": [149, 137],
                "tool_end": [223, 161],
            },
        },
    },
    "ready_sword": {
        "clip": "chr_wpn_sword_2h_idle",
        "source": "video_93",
        "crop": [230, 160, 520, 660],
        "scale": 0.5,
        "uncertainty": 17,
        "grade": "C",
        "interval": [0, 4],
        "title": "Monster Hunter Now / initial sword-ready silhouette",
        "view": "From behind facing distant central opponent. Feet spread. Tall edge appears above right shoulder. No strike during these frames.",
        "limit": "Very short still lead-in. Free or supporting hand not distinguishable. Cannot verify active two-hand hold, weight shift or loop. No charge frame used as idle.",
        "page": "https://gamewith.jp/monsterhunternow/article/show/414328",
        "url": "https://img.gamewith.jp/common_movies/bcef9740175fb752d58c924d042b57c4.mp4",
        "samples": {
            "0": {
                "head": [105, 146],
                "upper_center": [104, 170],
                "pelvis": [105, 220],
                "left_shoulder": [92, 172],
                "right_shoulder": [121, 171],
                "left_knee": [71, 255],
                "right_knee": [132, 246],
                "left_ankle": [73, 293],
                "right_ankle": [142, 266],
                "tool_end": [147, 25],
            },
            "2": {
                "head": [105, 146],
                "upper_center": [104, 170],
                "pelvis": [105, 220],
                "left_shoulder": [92, 172],
                "right_shoulder": [121, 171],
                "left_knee": [71, 255],
                "right_knee": [132, 246],
                "left_ankle": [73, 293],
                "right_ankle": [142, 266],
                "tool_end": [147, 25],
            },
            "4": {
                "head": [105, 146],
                "upper_center": [104, 170],
                "pelvis": [105, 220],
                "left_shoulder": [92, 172],
                "right_shoulder": [121, 171],
                "left_knee": [71, 255],
                "right_knee": [132, 246],
                "left_ankle": [73, 293],
                "right_ankle": [142, 266],
                "tool_end": [147, 25],
            },
        },
    },
    "vertical": {
        "clip": "chr_atk_sword_2h_front",
        "source": "video_92",
        "crop": [80, 300, 600, 610],
        "scale": 0.5,
        "uncertainty": 21,
        "grade": "A",
        "interval": [6, 42, 71, 81, 96],
        "title": "Monster Hunter Now / first vertical sword strike",
        "view": "Rear oblique. Actor under the large target in center field. Blade travels low and to the left in projection, rises above the head at 58–71, then drops sharply. Near foot and torso descend into a low recovery at 96–106.",
        "limit": "Opponent overlaps grip and blade. Impact effect at 81 is evidence of timing only. The farther knee and blade tip disappear at peak. Screen-side foot identity changes as hips rotate.",
        "page": "https://gamewith.jp/monsterhunternow/article/show/414328",
        "url": "https://img.gamewith.jp/common_movies/6d6a248453aa7b65b737b7149e9c565b.mp4",
        "samples": {
            "6": {
                "head": [175, 172],
                "upper_center": [167, 193],
                "pelvis": [165, 225],
                "near_elbow": [189, 209],
                "grip_area": [196, 219],
                "near_knee": [182, 246],
                "far_knee": [147, 236],
                "near_ankle": [184, 276],
                "far_ankle": [143, 264],
            },
            "25": {
                "head": [170, 169],
                "upper_center": [173, 192],
                "pelvis": [171, 218],
                "near_elbow": [188, 181],
                "grip_area": [166, 192],
                "tool_end": [8, 286],
                "near_knee": [194, 251],
                "near_ankle": [191, 279],
                "far_ankle": [145, 250],
            },
            "42": {
                "head": [171, 169],
                "upper_center": [166, 194],
                "pelvis": [165, 225],
                "near_elbow": [165, 202],
                "grip_area": [185, 169],
                "tool_end": [5, 290],
                "near_knee": [194, 247],
                "near_ankle": [189, 276],
                "far_ankle": [142, 255],
            },
            "58": {
                "head": [145, 141],
                "upper_center": [151, 160],
                "pelvis": [155, 196],
                "near_elbow": [156, 166],
                "grip_area": [145, 133],
                "tool_end": [17, 235],
                "near_knee": [202, 187],
                "far_knee": [156, 221],
                "near_ankle": [211, 222],
                "far_ankle": [151, 261],
            },
            "71": {
                "head": [175, 137],
                "upper_center": [160, 157],
                "pelvis": [172, 199],
                "grip_area": [158, 137],
                "tool_end": [130, 5],
                "far_knee": [165, 230],
                "near_ankle": [209, 210],
                "far_ankle": [155, 267],
            },
            "81": {
                "head": [152, 169],
                "upper_center": [157, 186],
                "pelvis": [170, 225],
                "near_elbow": [146, 182],
                "grip_area": [150, 153],
                "near_knee": [150, 242],
                "near_ankle": [149, 278],
                "far_ankle": [194, 255],
            },
            "96": {
                "head": [140, 229],
                "upper_center": [152, 230],
                "pelvis": [171, 237],
                "near_knee": [141, 249],
                "near_ankle": [142, 274],
                "far_ankle": [192, 255],
            },
            "106": {
                "head": [144, 224],
                "upper_center": [154, 227],
                "pelvis": [169, 235],
                "near_knee": [139, 243],
                "near_ankle": [140, 268],
                "far_ankle": [193, 246],
            },
        },
    },
    "cleave": {
        "clip": "chr_atk_sword_2h_sweep",
        "source": "video_33",
        "crop": [240, 100, 540, 440],
        "scale": 0.5,
        "uncertainty": 15,
        "grade": "B",
        "interval": [14, 23, 28, 31, 35],
        "title": "Genshin Impact / Diluc charged claymore sweep",
        "view": "Open field practice, no enemy. Oblique turning view. Point projects high left, then low left and rapidly across the horizontal plane to screen right as the torso turns. Luminous arc brackets the sweep. Trailing leg lengthens stance.",
        "limit": "A motion study only. No target hit frame. Hands converge but grip order unavailable. Review of the later free-arm flourish is excluded.",
        "page": "https://gamewith.net/genshin-impact/article/show/22351",
        "url": "https://img.gamewith.jp/common_movies/5bec0d3845a90810c36d4e5138ca23e2.mp4",
        "samples": {
            "14": {
                "head": [140, 80],
                "upper_center": [139, 96],
                "pelvis": [139, 119],
                "near_elbow": [126, 96],
                "grip_area": [128, 79],
                "tool_end": [83, 10],
                "near_knee": [149, 140],
                "far_knee": [129, 136],
                "near_ankle": [148, 171],
                "far_ankle": [129, 156],
            },
            "18": {
                "head": [146, 83],
                "upper_center": [143, 98],
                "pelvis": [140, 121],
                "near_elbow": [136, 101],
                "grip_area": [123, 104],
                "tool_end": [45, 63],
                "near_knee": [147, 143],
                "far_knee": [129, 137],
                "near_ankle": [148, 172],
                "far_ankle": [129, 156],
            },
            "23": {
                "head": [142, 83],
                "upper_center": [141, 98],
                "pelvis": [139, 124],
                "near_elbow": [129, 107],
                "grip_area": [119, 109],
                "near_knee": [147, 147],
                "far_knee": [130, 139],
                "near_ankle": [150, 178],
                "far_ankle": [129, 157],
            },
            "28": {
                "head": [130, 81],
                "upper_center": [135, 99],
                "pelvis": [140, 127],
                "near_elbow": [121, 107],
                "grip_area": [108, 107],
                "tool_end": [8, 119],
                "near_knee": [151, 150],
                "far_knee": [127, 144],
                "near_ankle": [151, 190],
                "far_ankle": [124, 160],
            },
            "31": {
                "head": [109, 92],
                "upper_center": [112, 112],
                "pelvis": [119, 140],
                "near_elbow": [128, 120],
                "grip_area": [142, 125],
                "tool_end": [250, 167],
                "near_knee": [141, 166],
                "far_knee": [111, 156],
                "near_ankle": [148, 203],
                "far_ankle": [113, 173],
            },
            "35": {
                "head": [121, 92],
                "upper_center": [122, 111],
                "pelvis": [125, 139],
                "near_elbow": [105, 129],
                "grip_area": [104, 144],
                "near_knee": [145, 170],
                "far_knee": [113, 164],
                "near_ankle": [146, 207],
                "far_ankle": [113, 178],
            },
        },
    },
    "spin": {
        "clip": "chr_atk_axe_hammer_2h_sweep",
        "source": "video_105",
        "crop": [190, 375, 480, 460],
        "scale": 0.5,
        "uncertainty": 16,
        "grade": "A",
        "interval": [46, 70, 77, 88, 101, 113],
        "title": "Monster Hunter Now / hammer side sweep",
        "view": "Rear three-quarter view of a frontal encounter. Broad hammer head starts on screen right and crosses the opponent's front toward screen left. Hips rise and shift while feet replant during the turn. Effect visible by 77.",
        "limit": "A single transverse turn rather than repeated full spins. Near toes leave the crop momentarily. Glare covers the hand pair. Distinct effect onset does not measure exact contact.",
        "page": "https://gamewith.jp/monsterhunternow/article/show/414417",
        "url": "https://img.gamewith.jp/common_movies/0f40ee31179c7ce0ed216f15cf31a41f.mp4",
        "samples": {
            "46": {
                "head": [119, 115],
                "upper_center": [114, 132],
                "pelvis": [111, 160],
                "grip_area": [150, 157],
                "tool_end": [192, 152],
                "near_elbow": [141, 143],
                "near_knee": [89, 180],
                "near_ankle": [92, 198],
                "far_ankle": [142, 182],
            },
            "55": {
                "head": [117, 97],
                "upper_center": [108, 122],
                "pelvis": [107, 155],
                "grip_area": [141, 135],
                "tool_end": [186, 145],
                "near_elbow": [127, 133],
                "near_knee": [86, 181],
                "far_knee": [132, 168],
                "near_ankle": [86, 209],
                "far_ankle": [136, 181],
            },
            "70": {
                "head": [116, 97],
                "upper_center": [117, 118],
                "pelvis": [117, 151],
                "grip_area": [134, 147],
                "tool_end": [161, 160],
                "near_knee": [97, 172],
                "near_ankle": [91, 206],
            },
            "77": {
                "head": [112, 98],
                "upper_center": [115, 120],
                "pelvis": [114, 150],
                "grip_area": [143, 137],
                "tool_end": [189, 147],
                "near_elbow": [138, 130],
                "near_knee": [82, 180],
                "far_knee": [118, 168],
                "near_ankle": [82, 214],
                "far_ankle": [139, 187],
            },
            "83": {
                "head": [109, 110],
                "upper_center": [110, 131],
                "pelvis": [109, 163],
                "grip_area": [113, 145],
                "tool_end": [132, 144],
                "near_knee": [81, 184],
                "far_knee": [129, 177],
                "near_ankle": [81, 214],
                "far_ankle": [139, 191],
            },
            "88": {
                "head": [107, 99],
                "upper_center": [111, 126],
                "pelvis": [111, 161],
                "grip_area": [107, 143],
                "tool_end": [64, 146],
                "near_elbow": [120, 135],
                "near_knee": [79, 184],
                "far_knee": [128, 181],
                "near_ankle": [80, 217],
                "far_ankle": [139, 191],
            },
            "101": {
                "head": [105, 105],
                "upper_center": [110, 127],
                "pelvis": [110, 158],
                "grip_area": [105, 143],
                "tool_end": [58, 142],
                "near_elbow": [126, 134],
                "near_knee": [78, 182],
                "far_knee": [128, 176],
                "near_ankle": [79, 216],
                "far_ankle": [131, 190],
            },
            "113": {
                "head": [104, 99],
                "upper_center": [109, 124],
                "pelvis": [108, 155],
                "grip_area": [101, 142],
                "tool_end": [110, 128],
                "near_elbow": [122, 137],
                "near_knee": [76, 178],
                "far_knee": [125, 173],
                "near_ankle": [78, 216],
                "far_ankle": [131, 187],
            },
        },
    },
    "rush": {
        "clip": "chr_atk_sword_2h_dash",
        "source": "video_123",
        "crop": [370, 236, 600, 470],
        "scale": 0.66,
        "uncertainty": 25,
        "grade": "C",
        "interval": [3, 17, 52, 68, 100, 129, 136, 154],
        "title": "Monster Hunter Rise / Adamant Charged Slash",
        "view": "Rear view. The character advances through water to the training dummy at upper right, plants low with blade almost vertical to screen left, waits in a charge, then steps toward the target and follows through at its base.",
        "limit": "Long pause for the charge between travel and swing. Environmental splash hides travel. The cloak, effects and target hide most arms and contact. Neither cadence nor continuous dash is supported.",
        "page": "https://gamewith.jp/mhrize/article/show/268008",
        "url": "https://img.gamewith.jp/common_movies/a7b679044839b336726794a59b5c9052.mp4",
        "samples": {
            "3": {
                "head": [174, 122],
                "upper_center": [175, 146],
                "pelvis": [177, 191],
                "grip_area": [166, 151],
                "tool_end": [183, 50],
                "near_knee": [152, 219],
            },
            "17": {
                "head": [129, 122],
                "upper_center": [140, 146],
                "pelvis": [142, 177],
                "near_elbow": [126, 154],
                "near_knee": [120, 202],
                "near_ankle": [108, 225],
            },
            "28": {
                "head": [170, 100],
                "upper_center": [165, 125],
                "pelvis": [153, 173],
                "near_knee": [135, 198],
                "near_ankle": [121, 223],
            },
            "52": {
                "head": [163, 120],
                "upper_center": [175, 149],
                "pelvis": [197, 175],
                "near_elbow": [178, 166],
                "near_knee": [157, 181],
                "near_ankle": [145, 212],
            },
            "68": {
                "head": [167, 165],
                "upper_center": [180, 181],
                "pelvis": [203, 206],
                "near_elbow": [157, 202],
                "grip_area": [148, 204],
                "tool_end": [163, 40],
                "near_knee": [163, 218],
                "near_ankle": [152, 237],
            },
            "100": {
                "head": [170, 156],
                "upper_center": [182, 182],
                "pelvis": [201, 206],
                "near_elbow": [161, 204],
                "grip_area": [142, 210],
                "tool_end": [171, 38],
                "near_knee": [162, 217],
                "near_ankle": [149, 240],
            },
            "129": {
                "head": [165, 145],
                "upper_center": [174, 169],
                "pelvis": [184, 195],
                "near_elbow": [155, 184],
                "grip_area": [162, 164],
                "tool_end": [25, 239],
                "near_knee": [174, 229],
                "near_ankle": [148, 245],
            },
            "136": {
                "head": [183, 130],
                "upper_center": [176, 149],
                "pelvis": [181, 180],
                "near_knee": [196, 201],
                "near_ankle": [173, 235],
            },
            "154": {
                "head": [158, 181],
                "upper_center": [169, 188],
                "pelvis": [186, 200],
                "near_knee": [157, 220],
                "near_ankle": [150, 255],
            },
        },
    },
    "dive": {
        "clip": "chr_atk_axe_hammer_2h_dash",
        "source": "video_134",
        "crop": [56, 32, 290, 210],
        "scale": 1.5,
        "uncertainty": 15,
        "grade": "C",
        "interval": [10, 15, 37, 48, 71, 85],
        "title": "Monster Hunter Wilds / diving hammer smash",
        "view": "Rear view, low target ahead. The actor loads to the left with head of hammer initially low to the right, closes distance rapidly and crosses the downed target before landing on its right in projection.",
        "limit": "Only an analogy for the rush. Airborne spin, sparks, grass and an overlapping body hide the feet, wrists, landing and exact target contact. No isolated grounded dash slam or individually resolved hands.",
        "page": "https://gamewith.jp/mhwilds/460833",
        "url": "https://img.gamewith.jp/common_movies/13c5b7aa2cfe20cb1c0db5ccf440fab4.mp4",
        "samples": {
            "10": {
                "head": [186, 171],
                "upper_center": [192, 191],
                "pelvis": [201, 231],
                "near_elbow": [155, 201],
                "tool_end": [246, 212],
            },
            "15": {
                "head": [177, 194],
                "upper_center": [187, 211],
                "pelvis": [207, 236],
                "near_elbow": [157, 219],
                "tool_end": [233, 210],
            },
            "42": {
                "upper_center": [191, 123],
                "pelvis": [209, 137],
                "tool_end": [136, 159],
            },
            "48": {
                "upper_center": [196, 125],
                "pelvis": [215, 143],
                "tool_end": [132, 154],
            },
            "77": {
                "head": [252, 181],
                "upper_center": [228, 193],
                "pelvis": [214, 222],
            },
            "85": {
                "head": [218, 175],
                "upper_center": [224, 190],
                "pelvis": [228, 222],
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
                if k in ("tool_end", "grip_area")
                else "silhouette estimate",
                grade="region"
                if k in ("tool_end", "grip_area")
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
    groups = ("sword_2h", "axe_hammer_2h")
    prefixes = tuple(f"chr_{s}_{g}_" for s in ["wpn", "atk"] for g in groups)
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
        set(legacy) == set(rows) == set(contracts) and len(rows) == 10,
        "Roster mismatch",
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
        if name not in out["events"]:
            row.update(
                grade="GAP",
                samples=0,
                title="",
                page="",
                url="",
                frames_observed="",
                window_seconds="",
                view="",
                limit="No direct two-hand heavy hammer or axe brace. Exclude the evade, counter, shield and uncertain weapon type.",
            )
        else:
            (phase,) = out["events"][name]
            seen = phase["observations"]
            row.update(
                grade=phase["grade"],
                samples=len(seen),
                title=phase["title"],
                page=phase["page"],
                url=phase["url"],
                frames_observed=" ".join(str(r["frame"]) for r in seen),
                window_seconds=f"{seen[0]['seconds']} to {seen[-1]['seconds']}",
                view=phase["occlusion_and_side"],
                limit=phase["limit"],
            )
        rows.append(row)
    with open(OUT / "matrix.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (OUT / "observations.json").write_text(
        json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf8"
    )
    slam = MARKS["slam"].copy()
    del slam["scale"]
    (phase,) = out["events"][slam["clip"]]
    slam["samples"] = {
        v["frame"]: {k: p["xy"] for k, p in v["points"].items()}
        for v in phase["observations"]
    }
    slam["coordinates"] = (
        "Native pixels from top left. +Y down. Near / far labels describe projection only. Grip and hammer centers approximate. No wrist twist is established."
    )
    (OUT / "slam.json").write_text(json.dumps(slam, indent=1), encoding="utf8")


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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Near and far are projection groups with uncertain side, reassessed per frame. A grip region does not establish wrist twist, side or finger shape. Tool end means approximate head or blade tip. No recovered depth or ground displacement.",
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
    h.check(
        set(out["catalog"]) - set(out["events"]) == {"chr_wpn_axe_hammer_2h_block"},
        "Coverage drift",
    )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "landmarks.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf8"
    )
    summarize(out)
    print(len(checks), sum(checks))


if __name__ == "__main__":
    run()
