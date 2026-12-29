"""Sparse manual polearm observations checked against in-memory pose landmarks."""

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

OUT = h.BASE / "motion503"
VIDEO = {
    "video_6": [
        "https://img.gamewith.jp/common_movies/818e5f8ff8ab4c5df6fcf9df75813362.mp4",
        1280,
        720,
        30,
    ],
    "video_0": [
        "https://img.gamewith.jp/common_movies/e10a522e9fe710c1665939da1da77572.mp4",
        1280,
        720,
        30,
    ],
    "video_90": [
        "https://img.gamewith.net/common_movies/135d12eba4257fef796396bc2168e27d.mp4",
        1024,
        576,
        30,
    ],
    "video_83": [
        "https://img.gamewith.net/common_movies/5a1b84a9525ee4e6f20e24e4ed40fc75.mp4",
        720,
        404,
        30,
    ],
    "video_169": [
        "https://img.gamewith.jp/common_movies/5177d21916bfc5b6de60868f932993ce.mp4",
        1920,
        1080,
        59.94005994005994,
    ],
    "video_178": [
        "https://img.gamewith.jp/common_movies/c9a2061c7845672019ec2a21f315a8b6.mp4",
        1280,
        720,
        60,
    ],
    "video_24": [
        "https://img.gamewith.jp/common_movies/1972672951dc72ca977ea8d7ac4f1f4b.mp4",
        480,
        270,
        59.94005994005994,
    ],
    "video_34": [
        "https://img.gamewith.net/common_movies/eb5dc238193ae1c26f20e068c03b63f3.mp4",
        1024,
        576,
        30,
    ],
    "video_81": [
        "https://img.gamewith.net/common_movies/b9d434264c936cafcf7b4a4a76e25252.mp4",
        720,
        404,
        30,
    ],
    "video_153": [
        "https://img.gamewith.jp/common_movies/49b15b6a4f704a329c9f6a05a4a33b55.mp4",
        1920,
        1080,
        59.94005994005994,
    ],
}
MARKS = {
    "project": {
        "clip": "chr_atk_spear_2h_ranged",
        "source": "video_6",
        "crop": [250, 316, 580, 380],
        "scale": 0.5,
        "uncertainty": 19,
        "grade": "A",
        "interval": [7, 10, 12, 14, 16, 18, 27],
        "title": "Tears of the Kingdom / spear-mounted energy projection against a Stone Talus",
        "view": "Rear. Target ahead toward screen left. Right hand draws butt across screen right as feet plant apart. Actor lowers into a forward step, device points to upper left. Energy builds at 14, a separated sphere is visible at 16 and target flare by 18. Weapon retained and lifted at 27.",
        "limit": "Energy variant only. The pack, shield, HUD and flare hide the chest, knees, front hand and projectile release threshold. tool_end locates the nozzle. The matching ev_spawn_fx is a project event independent of video time.",
        "page": "https://gamewith.jp/zelda-totk/article/show/397707",
        "url": "https://img.gamewith.jp/common_movies/818e5f8ff8ab4c5df6fcf9df75813362.mp4",
        "samples": {
            "7": {
                "head": [177, 45],
                "upper_center": [181, 65],
                "pelvis": [187, 103],
                "right_elbow": [211, 80],
                "right_wrist": [209, 88],
                "left_knee": [175, 120],
                "right_knee": [194, 122],
                "left_ankle": [179, 144],
                "right_ankle": [199, 146],
                "grip_area": [208, 89],
                "tool_end": [87, 74],
                "butt": [255, 99],
            },
            "10": {
                "head": [192, 43],
                "upper_center": [188, 61],
                "pelvis": [185, 101],
                "right_elbow": [212, 69],
                "right_wrist": [228, 82],
                "left_knee": [171, 121],
                "right_knee": [209, 118],
                "left_ankle": [161, 142],
                "right_ankle": [218, 146],
                "grip_area": [228, 82],
                "tool_end": [107, 63],
                "butt": [272, 92],
            },
            "12": {
                "head": [193, 44],
                "upper_center": [189, 62],
                "pelvis": [185, 102],
                "right_elbow": [215, 67],
                "right_wrist": [232, 75],
                "left_knee": [168, 120],
                "right_knee": [211, 118],
                "left_ankle": [161, 142],
                "right_ankle": [218, 147],
                "grip_area": [232, 75],
                "tool_end": [139, 64],
                "butt": [270, 82],
            },
            "14": {
                "upper_center": [165, 71],
                "pelvis": [169, 107],
                "left_knee": [151, 123],
                "right_knee": [205, 121],
                "left_ankle": [159, 137],
                "right_ankle": [216, 141],
                "grip_area": [165, 77],
                "tool_end": [89, 63],
            },
            "15": {
                "upper_center": [165, 72],
                "pelvis": [168, 107],
                "left_knee": [151, 123],
                "right_knee": [204, 122],
                "left_ankle": [159, 136],
                "right_ankle": [216, 141],
                "grip_area": [165, 78],
                "tool_end": [98, 65],
            },
            "16": {
                "upper_center": [165, 71],
                "pelvis": [166, 108],
                "left_knee": [151, 124],
                "right_knee": [201, 122],
                "left_ankle": [159, 137],
                "right_ankle": [216, 141],
                "grip_area": [165, 79],
                "tool_end": [102, 68],
                "projectile": [54, 51],
            },
            "18": {
                "upper_center": [164, 72],
                "pelvis": [167, 110],
                "left_knee": [151, 126],
                "right_knee": [201, 124],
                "left_ankle": [158, 139],
                "right_ankle": [216, 145],
                "grip_area": [162, 82],
                "tool_end": [113, 74],
            },
            "27": {
                "head": [190, 52],
                "upper_center": [187, 75],
                "pelvis": [190, 115],
                "right_elbow": [214, 90],
                "right_wrist": [210, 101],
                "left_knee": [180, 134],
                "right_knee": [198, 128],
                "left_ankle": [180, 155],
                "right_ankle": [198, 146],
                "grip_area": [210, 101],
                "tool_end": [119, 7],
                "butt": [254, 145],
            },
        },
    },
    "wait": {
        "clip": "chr_wpn_spear_2h_idle",
        "source": "video_6",
        "crop": [228, 310, 600, 390],
        "scale": 0.5,
        "uncertainty": 15,
        "grade": "B",
        "interval": [80, 89, 97, 105, 111],
        "title": "Tears of the Kingdom / retained polearm after the projectile",
        "view": "Rear facing the giant. At 80–111 the feet stay spread, with raised end on screen left and the tail low to screen right. The enemy settles separately.",
        "limit": "Short ready interval only. No proof of a complete idle loop. The center and front palm are hidden behind equipment and the energy meter. Weapon is weighted by a device. End before the follow-up movement.",
        "page": "https://gamewith.jp/zelda-totk/article/show/397707",
        "url": "https://img.gamewith.jp/common_movies/818e5f8ff8ab4c5df6fcf9df75813362.mp4",
        "samples": {
            "80": {
                "head": [193, 53],
                "upper_center": [196, 73],
                "pelvis": [197, 112],
                "right_elbow": [227, 92],
                "right_wrist": [226, 104],
                "left_knee": [177, 125],
                "right_knee": [224, 124],
                "left_ankle": [167, 154],
                "right_ankle": [229, 154],
                "grip_area": [225, 102],
                "tool_end": [79, 44],
                "butt": [271, 121],
            },
            "89": {
                "head": [192, 52],
                "upper_center": [195, 73],
                "pelvis": [197, 112],
                "right_elbow": [226, 91],
                "right_wrist": [225, 103],
                "left_knee": [177, 125],
                "right_knee": [224, 124],
                "left_ankle": [167, 154],
                "right_ankle": [229, 154],
                "grip_area": [225, 102],
                "tool_end": [83, 47],
                "butt": [272, 121],
            },
            "97": {
                "head": [192, 52],
                "upper_center": [195, 73],
                "pelvis": [197, 112],
                "right_elbow": [227, 92],
                "right_wrist": [225, 103],
                "left_knee": [176, 125],
                "right_knee": [224, 124],
                "left_ankle": [167, 154],
                "right_ankle": [229, 154],
                "grip_area": [225, 103],
                "tool_end": [83, 47],
                "butt": [274, 121],
            },
            "105": {
                "head": [192, 52],
                "upper_center": [195, 73],
                "pelvis": [197, 112],
                "right_elbow": [226, 92],
                "right_wrist": [225, 103],
                "left_knee": [176, 125],
                "right_knee": [224, 124],
                "left_ankle": [167, 154],
                "right_ankle": [229, 154],
                "grip_area": [225, 103],
                "tool_end": [78, 46],
                "butt": [273, 121],
            },
            "111": {
                "head": [192, 51],
                "upper_center": [195, 72],
                "pelvis": [197, 112],
                "right_elbow": [226, 92],
                "right_wrist": [225, 103],
                "left_knee": [176, 125],
                "right_knee": [224, 124],
                "left_ankle": [167, 154],
                "right_ankle": [229, 154],
                "grip_area": [225, 103],
                "tool_end": [80, 47],
                "butt": [275, 121],
            },
        },
    },
    "throw": {
        "clip": "chr_atk_spear_2h_ranged",
        "source": "video_0",
        "crop": [186, 224, 680, 486],
        "scale": 0.42058823529411765,
        "uncertainty": 24,
        "grade": "B",
        "interval": [19, 25, 29, 49, 84, 85, 86, 87, 88],
        "title": "Tears of the Kingdom / Legend of the Soaring Spear shrine puzzle",
        "view": "The approach ends on a platform. Torso angles to screen right under a camera zoom. Arm draws back and reaches forward. Release lies between 86 and 87 toward a glowing circle, with the projectile crossing it around 88.",
        "limit": "Alternate throw variant. Stationary aim separates run from throw. Legs leave the picture and depth foreshortens the wing-tipped implement. Frames 86–88 show release and follow-through only. Do not infer sustained two-handed release or a continuous running throw.",
        "page": "https://gamewith.jp/zelda-totk/article/show/399284",
        "url": "https://img.gamewith.jp/common_movies/e10a522e9fe710c1665939da1da77572.mp4",
        "samples": {
            "19": {
                "head": [188, 71],
                "upper_center": [190, 88],
                "pelvis": [189, 113],
                "left_knee": [180, 137],
                "right_knee": [198, 137],
                "left_ankle": [180, 154],
                "right_ankle": [199, 154],
                "grip_area": [169, 84],
                "tool_end": [132, 57],
                "target": [197, 16],
            },
            "25": {
                "head": [190, 70],
                "upper_center": [190, 88],
                "pelvis": [191, 115],
                "right_elbow": [210, 95],
                "left_knee": [179, 137],
                "right_knee": [201, 137],
                "left_ankle": [178, 156],
                "right_ankle": [201, 156],
                "grip_area": [170, 97],
                "tool_end": [111, 110],
                "target": [198, 14],
            },
            "29": {
                "head": [170, 83],
                "upper_center": [173, 106],
                "pelvis": [174, 146],
                "right_elbow": [205, 110],
                "right_wrist": [222, 98],
                "left_knee": [163, 163],
                "right_knee": [199, 166],
                "left_ankle": [154, 189],
                "right_ankle": [198, 188],
                "grip_area": [222, 98],
                "tool_end": [122, 146],
            },
            "35": {
                "head": [124, 106],
                "upper_center": [143, 133],
                "pelvis": [151, 175],
                "right_elbow": [170, 133],
                "right_wrist": [195, 112],
                "grip_area": [195, 112],
            },
            "49": {
                "head": [136, 107],
                "upper_center": [139, 143],
                "right_elbow": [141, 164],
                "right_wrist": [157, 153],
                "grip_area": [157, 153],
                "tool_end": [190, 127],
                "target": [201, 60],
            },
            "81": {
                "head": [131, 106],
                "upper_center": [139, 145],
                "right_elbow": [135, 165],
                "right_wrist": [153, 153],
                "grip_area": [153, 153],
                "tool_end": [189, 131],
                "target": [186, 90],
            },
            "85": {
                "head": [131, 105],
                "upper_center": [140, 144],
                "right_elbow": [142, 158],
                "right_wrist": [164, 144],
                "grip_area": [164, 144],
                "tool_end": [173, 124],
                "target": [186, 90],
            },
            "86": {
                "head": [126, 108],
                "upper_center": [141, 143],
                "right_elbow": [160, 137],
                "right_wrist": [182, 118],
                "grip_area": [182, 118],
                "tool_end": [187, 110],
                "target": [186, 87],
            },
            "87": {
                "head": [127, 132],
                "upper_center": [137, 157],
                "target": [184, 88],
                "projectile": [210, 66],
            },
            "88": {
                "head": [125, 160],
                "upper_center": [134, 185],
                "target": [186, 85],
                "projectile": [200, 75],
            },
        },
    },
    "sweep": {
        "clip": "chr_atk_spear_2h_sweep",
        "source": "video_90",
        "crop": [260, 166, 440, 330],
        "scale": 0.7,
        "uncertainty": 17,
        "grade": "B",
        "interval": [1, 3, 5, 7, 10, 12, 14],
        "title": "Genshin Impact / Thoma initial turning polearm sweep",
        "view": "Turning body from rear through frontal view while stepping. High point starts right, drops to the right then crosses waist level to the left. Separated hands are clearest at 7–10. One foot rises as the other supports the pivot.",
        "limit": "Untargeted demonstration. A luminous arc hides midturn hand travel. Crossing legs and changing yaw preclude a consistent side label except when facing the camera. No direct hit time.",
        "page": "https://gamewith.net/genshin-impact/article/show/24526",
        "url": "https://img.gamewith.net/common_movies/135d12eba4257fef796396bc2168e27d.mp4",
        "samples": {
            "1": {
                "head": [183, 66],
                "upper_center": [177, 87],
                "pelvis": [169, 126],
                "near_elbow": [197, 107],
                "near_wrist": [215, 111],
                "far_elbow": [161, 93],
                "grip_area": [215, 111],
                "tool_end": [267, 37],
                "butt": [162, 194],
                "near_knee": [157, 155],
                "near_ankle": [166, 188],
            },
            "3": {
                "head": [187, 80],
                "upper_center": [181, 104],
                "pelvis": [177, 139],
                "near_elbow": [199, 116],
                "near_wrist": [212, 125],
                "far_elbow": [165, 117],
                "far_wrist": [167, 128],
                "grip_area": [212, 125],
                "tool_end": [259, 165],
                "near_knee": [157, 161],
                "near_ankle": [163, 193],
            },
            "5": {
                "head": [170, 74],
                "upper_center": [177, 98],
                "pelvis": [169, 137],
                "near_knee": [163, 159],
                "near_ankle": [168, 191],
                "far_knee": [173, 161],
            },
            "7": {
                "head": [168, 69],
                "upper_center": [170, 89],
                "pelvis": [170, 133],
                "near_elbow": [192, 99],
                "near_wrist": [192, 113],
                "far_elbow": [150, 94],
                "far_wrist": [142, 105],
                "grip_area": [165, 109],
                "tool_end": [48, 77],
                "butt": [225, 125],
                "near_knee": [175, 161],
                "near_ankle": [171, 203],
                "far_knee": [157, 152],
            },
            "8": {
                "head": [168, 69],
                "upper_center": [170, 89],
                "pelvis": [170, 133],
                "near_elbow": [195, 100],
                "near_wrist": [197, 115],
                "far_elbow": [155, 99],
                "far_wrist": [151, 109],
                "grip_area": [174, 112],
                "tool_end": [64, 90],
                "butt": [224, 124],
                "near_knee": [175, 161],
                "near_ankle": [173, 203],
                "far_knee": [157, 158],
            },
            "10": {
                "head": [169, 72],
                "upper_center": [171, 94],
                "pelvis": [172, 135],
                "near_elbow": [198, 100],
                "near_wrist": [199, 117],
                "far_elbow": [154, 103],
                "far_wrist": [154, 110],
                "grip_area": [176, 113],
                "tool_end": [70, 98],
                "butt": [228, 124],
                "near_knee": [176, 161],
                "near_ankle": [173, 205],
                "far_knee": [160, 159],
            },
            "12": {
                "head": [163, 84],
                "upper_center": [170, 106],
                "pelvis": [171, 134],
                "near_elbow": [153, 117],
                "near_wrist": [147, 121],
                "grip_area": [150, 119],
                "tool_end": [12, 130],
                "butt": [202, 112],
                "near_knee": [163, 152],
                "near_ankle": [163, 173],
                "far_knee": [188, 155],
                "far_ankle": [191, 179],
            },
            "14": {
                "head": [174, 82],
                "upper_center": [168, 107],
                "pelvis": [172, 133],
                "near_elbow": [186, 108],
                "near_wrist": [211, 117],
                "grip_area": [198, 115],
                "near_knee": [201, 149],
                "near_ankle": [211, 198],
                "far_knee": [158, 158],
                "far_ankle": [155, 174],
            },
        },
    },
    "rush": {
        "clip": "chr_atk_spear_2h_dash",
        "source": "video_83",
        "crop": [212, 148, 282, 176],
        "scale": 1,
        "uncertainty": 13,
        "grade": "B",
        "interval": [13, 16, 18, 21, 24, 27, 30, 32, 35],
        "title": "Genshin Impact / Yun Jin charged polearm rush",
        "view": "Actor opens stance then projects the point to upper left while the torso inclines forward. Body translates as a unit along the shaft. By 30–35 the feet return under the mass.",
        "limit": "The rush is airborne and the scene has no enemy. Glow covers the palm pair. Study the lead and recovery only. No measured contact or grounded locomotion. Supplemented by grounded travel below.",
        "page": "https://gamewith.net/genshin-impact/article/show/24116",
        "url": "https://img.gamewith.net/common_movies/5a1b84a9525ee4e6f20e24e4ed40fc75.mp4",
        "samples": {
            "13": {
                "head": [171, 55],
                "upper_center": [172, 78],
                "pelvis": [165, 111],
                "butt": [258, 129],
                "near_knee": [149, 128],
                "near_ankle": [122, 152],
                "far_knee": [190, 124],
                "far_ankle": [210, 163],
            },
            "16": {
                "head": [164, 58],
                "upper_center": [164, 78],
                "pelvis": [158, 112],
                "near_elbow": [187, 81],
                "grip_area": [190, 88],
                "near_knee": [148, 131],
                "near_ankle": [118, 151],
                "far_knee": [183, 123],
                "far_ankle": [205, 157],
            },
            "18": {
                "head": [121, 57],
                "upper_center": [131, 73],
                "pelvis": [137, 101],
                "near_elbow": [153, 71],
                "grip_area": [132, 83],
                "tool_end": [99, 59],
                "butt": [194, 103],
                "near_knee": [122, 116],
                "near_ankle": [118, 140],
                "far_knee": [157, 120],
                "far_ankle": [183, 143],
            },
            "21": {
                "upper_center": [118, 64],
                "pelvis": [139, 80],
                "tool_end": [48, 37],
                "near_ankle": [172, 107],
            },
            "24": {
                "head": [121, 62],
                "upper_center": [129, 73],
                "pelvis": [147, 87],
                "grip_area": [117, 71],
                "tool_end": [68, 47],
                "near_knee": [166, 91],
                "near_ankle": [197, 106],
            },
            "27": {
                "head": [114, 60],
                "upper_center": [128, 72],
                "pelvis": [149, 89],
                "tool_end": [71, 49],
                "near_knee": [167, 94],
                "near_ankle": [192, 103],
            },
            "30": {
                "head": [119, 60],
                "upper_center": [130, 79],
                "pelvis": [148, 94],
                "tool_end": [69, 48],
                "near_knee": [166, 99],
                "near_ankle": [188, 105],
                "far_knee": [169, 110],
                "far_ankle": [182, 123],
            },
            "32": {
                "head": [144, 61],
                "upper_center": [149, 84],
                "pelvis": [167, 108],
                "near_elbow": [148, 113],
                "grip_area": [150, 117],
                "butt": [125, 74],
                "near_knee": [184, 116],
                "near_ankle": [181, 129],
                "far_knee": [155, 121],
                "far_ankle": [151, 138],
            },
            "35": {
                "head": [148, 53],
                "upper_center": [143, 80],
                "pelvis": [139, 107],
                "near_elbow": [162, 89],
                "grip_area": [173, 99],
                "tool_end": [234, 117],
                "butt": [101, 86],
                "near_knee": [125, 116],
                "near_ankle": [122, 128],
                "far_knee": [151, 118],
                "far_ankle": [155, 136],
            },
        },
    },
    "ground": {
        "clip": "chr_atk_spear_2h_dash",
        "source": "video_169",
        "crop": [330, 272, 1200, 750],
        "scale": 0.27,
        "uncertainty": 43,
        "grade": "C",
        "interval": [10, 21, 30, 35, 40, 45, 55, 65, 77],
        "title": "Nioh 3 / advancing spear demonstration",
        "view": "Training hall, rear view toward bright left window. Actor loads rear hip, drives off the rear foot and crosses floorboards. Long low strides and forward trunk are visible before recovery.",
        "limit": "Grounded travel supplement only. No opponent. Shaft nearly end-on and low contrast against the window. Cannot time the point contact or either hand.",
        "page": "https://gamewith.jp/nioh3/543228",
        "url": "https://img.gamewith.jp/common_movies/5177d21916bfc5b6de60868f932993ce.mp4",
        "samples": {
            "10": {
                "head": [181, 61],
                "upper_center": [185, 86],
                "pelvis": [174, 133],
                "near_elbow": [223, 98],
                "grip_area": [236, 105],
                "near_knee": [152, 161],
                "near_ankle": [128, 195],
                "far_knee": [235, 155],
                "far_ankle": [240, 196],
            },
            "21": {
                "head": [192, 85],
                "upper_center": [200, 110],
                "pelvis": [197, 152],
                "near_elbow": [221, 121],
                "grip_area": [226, 109],
                "near_knee": [176, 165],
                "near_ankle": [165, 192],
                "far_knee": [221, 173],
                "far_ankle": [246, 196],
            },
            "30": {
                "head": [163, 80],
                "upper_center": [162, 100],
                "pelvis": [170, 136],
                "near_elbow": [185, 94],
                "grip_area": [207, 101],
                "near_knee": [145, 154],
                "near_ankle": [143, 183],
                "far_knee": [212, 161],
                "far_ankle": [232, 194],
            },
            "35": {
                "head": [126, 70],
                "upper_center": [132, 93],
                "pelvis": [136, 134],
                "near_elbow": [153, 90],
                "grip_area": [163, 95],
                "near_knee": [109, 139],
                "near_ankle": [100, 148],
                "far_knee": [149, 151],
                "far_ankle": [145, 172],
            },
            "40": {
                "head": [103, 62],
                "upper_center": [110, 85],
                "pelvis": [116, 123],
                "near_elbow": [136, 93],
                "near_knee": [107, 146],
            },
            "45": {
                "head": [99, 65],
                "upper_center": [110, 89],
                "pelvis": [120, 124],
                "near_elbow": [138, 102],
                "near_knee": [129, 144],
                "near_ankle": [127, 162],
            },
            "55": {
                "head": [86, 69],
                "upper_center": [94, 91],
                "pelvis": [105, 118],
                "near_knee": [108, 140],
                "near_ankle": [104, 162],
                "far_knee": [139, 132],
                "far_ankle": [154, 160],
            },
            "65": {
                "head": [84, 57],
                "upper_center": [95, 75],
                "pelvis": [107, 111],
                "near_knee": [114, 135],
                "near_ankle": [132, 160],
            },
            "77": {
                "head": [100, 69],
                "upper_center": [101, 87],
                "pelvis": [99, 120],
                "near_elbow": [126, 93],
                "grip_area": [130, 95],
                "near_knee": [133, 134],
                "near_ankle": [138, 159],
            },
        },
    },
    "thrust": {
        "clip": "chr_atk_spear_2h_front",
        "source": "video_178",
        "crop": [362, 140, 480, 480],
        "scale": 0.6,
        "uncertainty": 20,
        "grade": "B",
        "interval": [103, 110, 116, 124, 130, 136, 145],
        "title": "Nioh 3 / mid stance thrust example",
        "view": "Actor faces the selected opponent in the upper center from a rear oblique angle. Low preparation moves toward the central target while the long shaft projects along the line of sight. Effect at the enemy visible by 116. Torso eases back toward center afterward.",
        "limit": "Target alignment and body timing only. Foreshortening, cloak, luminous effects and frame edges hide most of the weapon, hands and lower legs. Target refers to reticle center or occupied torso. Impact visuals cannot certify the exact tip position.",
        "page": "https://gamewith.jp/nioh3/541878",
        "url": "https://img.gamewith.jp/common_movies/c9a2061c7845672019ec2a21f315a8b6.mp4",
        "samples": {
            "103": {
                "head": [182, 154],
                "upper_center": [170, 183],
                "pelvis": [154, 236],
                "near_elbow": [185, 204],
                "grip_area": [207, 189],
                "near_knee": [206, 257],
                "butt": [91, 260],
                "target": [160, 60],
            },
            "110": {
                "head": [161, 125],
                "upper_center": [154, 151],
                "pelvis": [147, 200],
                "near_elbow": [174, 172],
                "near_knee": [176, 228],
                "butt": [101, 238],
                "target": [161, 65],
            },
            "116": {
                "head": [180, 126],
                "upper_center": [161, 155],
                "pelvis": [158, 211],
                "near_elbow": [181, 180],
                "near_knee": [194, 233],
                "butt": [99, 240],
                "target": [166, 66],
            },
            "124": {
                "head": [179, 126],
                "upper_center": [162, 151],
                "pelvis": [163, 211],
                "near_elbow": [187, 188],
                "near_knee": [192, 244],
                "butt": [99, 248],
                "target": [163, 62],
            },
            "130": {
                "head": [171, 123],
                "upper_center": [158, 153],
                "pelvis": [162, 219],
                "near_elbow": [185, 188],
                "butt": [99, 261],
                "target": [165, 62],
            },
            "136": {
                "head": [164, 151],
                "upper_center": [160, 184],
                "pelvis": [162, 239],
                "near_elbow": [192, 222],
                "butt": [112, 277],
                "target": [156, 66],
            },
            "145": {
                "head": [158, 148],
                "upper_center": [158, 184],
                "pelvis": [159, 241],
                "near_elbow": [188, 223],
                "target": [156, 61],
            },
        },
    },
    "flurry": {
        "clip": "chr_atk_spear_2h_front",
        "source": "video_24",
        "crop": [98, 90, 246, 178],
        "scale": 1.1991869918699187,
        "uncertainty": 12,
        "grade": "C",
        "interval": [150, 155, 161, 165, 174],
        "title": "Tears of the Kingdom / spear flurry after evasion",
        "view": "Rear view toward the armored target closing from upper right. Head of fused spear appears to screen right and retracts before the body drives into the target. Sparks by 174.",
        "limit": "Part of a slow-time combo. Enemy occupies the strike and covers the contact and both grips. Use only facing and phase order. Do not identify the enemy black spear as the player tool.",
        "page": "https://gamewith.jp/zelda-totk/article/show/397719",
        "url": "https://img.gamewith.jp/common_movies/1972672951dc72ca977ea8d7ac4f1f4b.mp4",
        "samples": {
            "150": {
                "head": [143, 84],
                "upper_center": [146, 107],
                "pelvis": [141, 141],
                "right_elbow": [160, 113],
                "right_wrist": [174, 115],
                "grip_area": [174, 115],
                "tool_end": [216, 90],
                "left_knee": [126, 159],
                "right_knee": [155, 164],
                "left_ankle": [112, 193],
                "right_ankle": [153, 190],
                "target": [204, 70],
            },
            "155": {
                "head": [133, 89],
                "upper_center": [137, 113],
                "pelvis": [133, 145],
                "right_elbow": [157, 115],
                "right_wrist": [166, 114],
                "grip_area": [166, 114],
                "tool_end": [216, 86],
                "left_knee": [123, 163],
                "right_knee": [151, 167],
                "left_ankle": [121, 191],
                "right_ankle": [149, 190],
                "target": [204, 66],
            },
            "161": {
                "head": [163, 118],
                "upper_center": [151, 137],
                "pelvis": [143, 166],
                "tool_end": [211, 148],
                "left_knee": [134, 182],
                "left_ankle": [137, 206],
                "target": [202, 51],
            },
            "165": {
                "upper_center": [166, 129],
                "pelvis": [152, 158],
                "left_knee": [144, 167],
                "left_ankle": [139, 182],
                "target": [186, 56],
            },
            "174": {
                "upper_center": [152, 130],
                "left_ankle": [142, 196],
                "target": [161, 91],
            },
        },
    },
    "point": {
        "clip": "chr_atk_spear_2h_front",
        "source": "video_34",
        "crop": [274, 168, 460, 310],
        "scale": 0.7,
        "uncertainty": 16,
        "grade": "C",
        "interval": [48, 49, 50, 51, 52, 53],
        "title": "Genshin Impact / Xiangling rapid point extension",
        "view": "Side profile with no enemy. Front knee loads while rear foot extends right. At 50–51 the point projects to screen left almost level. By 52 the shaft withdraws.",
        "limit": "One-hand flourish in a combo. This supplements the visible blade line and stance only. Do not transfer the grasp.",
        "page": "https://gamewith.net/genshin-impact/article/show/22339",
        "url": "https://img.gamewith.net/common_movies/eb5dc238193ae1c26f20e068c03b63f3.mp4",
        "samples": {
            "48": {
                "head": [163, 75],
                "upper_center": [165, 96],
                "pelvis": [165, 115],
                "near_elbow": [183, 101],
                "grip_area": [186, 110],
                "butt": [220, 133],
                "near_knee": [144, 130],
                "near_ankle": [142, 158],
                "far_knee": [180, 137],
                "far_ankle": [192, 158],
            },
            "49": {
                "head": [165, 76],
                "upper_center": [168, 97],
                "pelvis": [166, 115],
                "near_elbow": [181, 100],
                "grip_area": [187, 111],
                "butt": [218, 134],
                "near_knee": [144, 130],
                "near_ankle": [143, 159],
                "far_knee": [183, 137],
                "far_ankle": [196, 158],
            },
            "50": {
                "head": [161, 87],
                "upper_center": [164, 105],
                "pelvis": [178, 126],
                "near_elbow": [172, 109],
                "grip_area": [153, 100],
                "tool_end": [86, 89],
                "near_knee": [151, 136],
                "near_ankle": [145, 157],
                "far_knee": [195, 143],
                "far_ankle": [218, 173],
            },
            "51": {
                "head": [164, 88],
                "upper_center": [165, 105],
                "pelvis": [179, 126],
                "near_elbow": [175, 112],
                "grip_area": [154, 100],
                "tool_end": [86, 90],
                "near_knee": [151, 136],
                "near_ankle": [146, 160],
                "far_knee": [196, 143],
                "far_ankle": [218, 174],
            },
            "52": {
                "head": [169, 77],
                "upper_center": [170, 96],
                "pelvis": [171, 116],
                "near_elbow": [184, 102],
                "grip_area": [185, 112],
                "butt": [213, 126],
                "near_knee": [150, 135],
                "near_ankle": [145, 160],
                "far_knee": [190, 143],
                "far_ankle": [206, 170],
            },
            "53": {
                "head": [169, 76],
                "upper_center": [170, 96],
                "pelvis": [172, 116],
                "near_elbow": [184, 102],
                "grip_area": [185, 112],
                "butt": [219, 132],
                "near_knee": [150, 135],
                "near_ankle": [145, 160],
                "far_knee": [190, 143],
                "far_ankle": [207, 170],
            },
        },
    },
    "counter": {
        "clip": "chr_wpn_spear_2h_block",
        "source": "video_81",
        "crop": [208, 110, 260, 192],
        "scale": 1.2,
        "uncertainty": 11,
        "grade": "C",
        "interval": [11, 13, 15, 16, 17, 20],
        "title": "Genshin Impact / Yun Jin Opening Flourish winding motion",
        "view": "Actor turns within an energy shield. Shaft rotates past a near horizontal across the torso at 16, then tilts down to screen right. Feet remain close.",
        "limit": "Transient horizontal crossing during magical counter windup. No incoming opponent or sustained brace. Excluded as evidence of a dedicated horizontal block. The bright end marks a projected shaft endpoint only.",
        "page": "https://gamewith.net/genshin-impact/article/show/24116",
        "url": "https://img.gamewith.net/common_movies/b9d434264c936cafcf7b4a4a76e25252.mp4",
        "samples": {
            "11": {
                "head": [182, 84],
                "upper_center": [181, 109],
                "pelvis": [180, 144],
                "near_elbow": [158, 103],
                "grip_area": [139, 93],
                "tool_end": [78, 49],
                "butt": [219, 143],
                "near_knee": [171, 175],
                "near_ankle": [171, 212],
                "far_knee": [196, 174],
                "far_ankle": [205, 215],
            },
            "13": {
                "head": [181, 85],
                "upper_center": [181, 111],
                "pelvis": [180, 144],
                "near_elbow": [164, 102],
                "grip_area": [168, 97],
                "tool_end": [199, 47],
                "butt": [122, 139],
                "near_knee": [169, 175],
                "near_ankle": [168, 211],
                "far_knee": [196, 173],
                "far_ankle": [205, 214],
            },
            "15": {
                "head": [178, 83],
                "upper_center": [178, 108],
                "pelvis": [177, 143],
                "near_elbow": [166, 108],
                "grip_area": [160, 110],
                "tool_end": [225, 90],
                "butt": [103, 126],
                "near_knee": [174, 178],
                "near_ankle": [170, 211],
                "far_knee": [192, 179],
                "far_ankle": [202, 214],
            },
            "16": {
                "head": [178, 84],
                "upper_center": [179, 108],
                "pelvis": [177, 143],
                "near_elbow": [164, 111],
                "grip_area": [159, 115],
                "tool_end": [231, 111],
                "butt": [104, 121],
                "near_knee": [175, 173],
                "near_ankle": [173, 211],
                "far_knee": [186, 180],
                "far_ankle": [195, 215],
            },
            "17": {
                "head": [178, 84],
                "upper_center": [179, 108],
                "pelvis": [177, 142],
                "near_elbow": [164, 110],
                "grip_area": [158, 117],
                "tool_end": [222, 132],
                "butt": [105, 114],
                "near_knee": [175, 174],
                "near_ankle": [173, 211],
                "far_knee": [186, 180],
                "far_ankle": [191, 215],
            },
            "20": {
                "head": [174, 85],
                "upper_center": [173, 109],
                "pelvis": [175, 141],
                "near_elbow": [164, 115],
                "grip_area": [151, 122],
                "tool_end": [212, 165],
                "butt": [106, 101],
                "near_knee": [172, 174],
                "near_ankle": [174, 211],
                "far_knee": [184, 180],
                "far_ankle": [186, 215],
            },
        },
    },
    "intercept": {
        "clip": "chr_wpn_spear_2h_block",
        "source": "video_153",
        "crop": [350, 288, 1060, 740],
        "scale": 0.4,
        "uncertainty": 34,
        "grade": "C",
        "interval": [49, 52, 54, 56, 58, 60],
        "title": "Nioh 3 / spear catch entry",
        "view": "Rear view facing the approaching swordsman at screen left. Arms open apart in front of the chest. Left knee and foot widen, the right elbow lifts. The next camera cut leads to a takedown.",
        "limit": "Brief interception, not a planted block. The trunk occludes the shaft midpoint. Two hand silhouettes only, exact contact and weapon angle cannot be isolated. Exclude the throw and the other actor.",
        "page": "https://gamewith.jp/nioh3/543228",
        "url": "https://img.gamewith.jp/common_movies/49b15b6a4f704a329c9f6a05a4a33b55.mp4",
        "samples": {
            "49": {
                "head": [236, 42],
                "upper_center": [237, 93],
                "pelvis": [239, 167],
                "left_elbow": [193, 128],
                "right_elbow": [304, 115],
                "right_wrist": [315, 149],
                "left_knee": [167, 205],
                "right_knee": [305, 203],
                "left_ankle": [210, 290],
                "right_ankle": [330, 266],
                "target": [135, 69],
            },
            "52": {
                "head": [236, 42],
                "upper_center": [237, 93],
                "pelvis": [239, 167],
                "left_elbow": [199, 114],
                "right_elbow": [298, 112],
                "right_wrist": [309, 130],
                "left_knee": [168, 205],
                "right_knee": [307, 203],
                "left_ankle": [209, 291],
                "right_ankle": [330, 267],
                "target": [136, 65],
            },
            "54": {
                "head": [236, 42],
                "upper_center": [237, 93],
                "pelvis": [239, 167],
                "left_elbow": [177, 109],
                "right_elbow": [294, 114],
                "right_wrist": [291, 125],
                "left_knee": [164, 202],
                "right_knee": [309, 204],
                "left_ankle": [181, 251],
                "right_ankle": [330, 267],
                "target": [146, 65],
            },
            "56": {
                "head": [230, 47],
                "upper_center": [231, 96],
                "pelvis": [238, 168],
                "left_elbow": [174, 111],
                "right_elbow": [298, 116],
                "left_wrist": [166, 92],
                "right_wrist": [283, 121],
                "left_knee": [162, 198],
                "right_knee": [308, 202],
                "left_ankle": [171, 253],
                "right_ankle": [319, 266],
                "target": [139, 76],
            },
            "58": {
                "head": [230, 47],
                "upper_center": [232, 96],
                "pelvis": [239, 168],
                "left_elbow": [169, 106],
                "right_elbow": [309, 114],
                "left_wrist": [156, 92],
                "right_wrist": [290, 120],
                "left_knee": [158, 196],
                "right_knee": [309, 202],
                "left_ankle": [166, 251],
                "right_ankle": [320, 265],
                "target": [160, 77],
            },
            "60": {
                "head": [230, 48],
                "upper_center": [232, 96],
                "pelvis": [240, 168],
                "left_elbow": [165, 105],
                "right_elbow": [312, 116],
                "left_wrist": [150, 88],
                "right_wrist": [294, 116],
                "left_knee": [161, 198],
                "right_knee": [307, 201],
                "left_ankle": [166, 251],
                "right_ankle": [320, 265],
                "target": [161, 82],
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
    groups = ("spear_2h",)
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
        set(legacy) == set(rows) == set(contracts) and len(rows) == 6, "Roster mismatch"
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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Near and far are projection groups with uncertain side, reassessed per frame. A grip region does not establish wrist twist, side or finger shape. Tool end marks the visible spearhead, nozzle, or shaft endpoint as described in each phase. No recovered depth or ground displacement.",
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
