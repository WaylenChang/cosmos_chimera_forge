"""Sparse manual staff spell observations checked against in-memory pose landmarks."""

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

OUT = h.BASE / "motion550"
VIDEO = {
    "video_1": [
        "https://img.gamewith.jp/common_movies/f8a8315addf17da1f8cc84b39777af8c.mp4",
        1280,
        720,
        30,
    ],
    "video_102": [
        "https://img.gamewith.jp/common_movies/72690446291227ff418e49069e31e41c.mp4",
        720,
        398,
        29.97002997002997,
    ],
    "video_93": [
        "https://img.gamewith.jp/common_movies/bbfb71284fe775d93c7f60019c5db73a.mp4",
        1024,
        576,
        59.94005994005994,
    ],
    "video_40": [
        "https://img.gamewith.jp/common_movies/773461bc22a68c83407d1c276a6b888d.mp4",
        720,
        404,
        30,
    ],
    "video_126": [
        "https://img.gamewith.jp/common_movies/2b356fc0797b882ffcdeae89ea0b8cc3.mp4",
        1400,
        786,
        59.94005994005994,
    ],
    "video_86": [
        "https://img.gamewith.jp/common_movies/a20eaea637b186bd1c71e928a7ab35bf.mp4",
        720,
        404,
        30,
    ],
    "video_109": [
        "https://img.gamewith.jp/common_movies/df51313ad4a35b62b1d257118d37a244.mp4",
        720,
        398,
        29.97002997002997,
    ],
    "video_6": [
        "https://img.gamewith.jp/common_movies/1bbce104aa986ad837807b42878fd5ac.mp4",
        1280,
        720,
        30,
    ],
}
MARKS = {
    "freeze": {
        "clip": "chr_atk_staff_2h_cone",
        "source": "video_1",
        "crop": [340, 204, 660, 516],
        "scale": 0.6,
        "uncertainty": 20,
        "grade": "B",
        "title": "Zelda Tears of the Kingdom / sapphire staff freezes a spread of enemies",
        "view": "Rear close view. Turn toward enemy pack in upper center. Gem moves from high right down across lower center, then rapidly out toward screen right and across left. First widespread ice cloud by 33. Multiple enemies within a horizontal band are frozen by 62.",
        "limit": "A rear camera zoom hides legs in the main pass. The second hand visibly separates from the staff during recovery. No proof of a two-hand grasp or of a precise sector angle. The gold item on the back is a different prop. Target refers to center of enemy group.",
        "page": "https://gamewith.jp/zelda-totk/article/show/400020",
        "interval": [0, 10, 26, 27, 28, 29, 31, 33, 52, 62, 70, 96],
        "samples": {
            "0": {
                "head": [159, 112],
                "upper_center": [164, 151],
                "pelvis": [170, 192],
                "tool_end": [253, 91],
                "left_elbow": [142, 133],
                "left_knee": [158, 224],
                "left_ankle": [159, 252],
                "right_knee": [196, 216],
                "right_ankle": [206, 250],
                "target": [168, 100],
            },
            "10": {
                "head": [68, 161],
                "upper_center": [97, 198],
                "pelvis": [111, 255],
                "right_shoulder": [113, 197],
                "right_elbow": [146, 200],
                "right_wrist": [137, 159],
                "grip_area": [137, 159],
                "tool_end": [149, 88],
                "target": [164, 109],
            },
            "26": {
                "head": [106, 170],
                "upper_center": [131, 204],
                "pelvis": [142, 270],
                "right_shoulder": [153, 199],
                "right_elbow": [170, 180],
                "right_wrist": [169, 183],
                "grip_area": [168, 183],
                "tool_end": [53, 299],
                "target": [164, 104],
            },
            "27": {
                "head": [130, 172],
                "upper_center": [140, 205],
                "pelvis": [141, 267],
                "right_shoulder": [161, 188],
                "right_elbow": [193, 193],
                "right_wrist": [192, 201],
                "grip_area": [192, 201],
                "tool_end": [184, 269],
                "target": [170, 103],
            },
            "28": {
                "head": [122, 171],
                "upper_center": [139, 204],
                "pelvis": [138, 267],
                "right_shoulder": [159, 203],
                "right_elbow": [190, 225],
                "right_wrist": [207, 203],
                "grip_area": [207, 203],
                "tool_end": [356, 197],
                "left_elbow": [96, 227],
                "target": [163, 102],
            },
            "29": {
                "head": [105, 189],
                "upper_center": [124, 216],
                "pelvis": [127, 272],
                "tool_end": [285, 177],
                "left_elbow": [72, 218],
                "target": [168, 102],
            },
            "31": {
                "head": [66, 194],
                "upper_center": [82, 221],
                "pelvis": [86, 275],
                "left_elbow": [43, 234],
                "left_wrist": [20, 244],
                "target": [164, 101],
            },
            "33": {
                "head": [60, 191],
                "upper_center": [77, 221],
                "pelvis": [82, 273],
                "target": [162, 106],
            },
            "52": {
                "head": [57, 194],
                "upper_center": [80, 226],
                "pelvis": [89, 274],
                "left_elbow": [54, 259],
                "left_wrist": [29, 245],
                "target": [171, 106],
            },
            "62": {
                "head": [110, 212],
                "upper_center": [129, 243],
                "pelvis": [127, 294],
                "tool_end": [226, 284],
                "left_elbow": [68, 254],
                "target": [161, 106],
            },
            "70": {
                "head": [135, 179],
                "upper_center": [146, 212],
                "pelvis": [148, 271],
                "right_shoulder": [166, 202],
                "right_elbow": [181, 242],
                "right_wrist": [212, 259],
                "grip_area": [212, 259],
                "tool_end": [303, 305],
                "target": [165, 98],
            },
            "96": {
                "head": [178, 138],
                "upper_center": [183, 169],
                "pelvis": [181, 207],
                "right_shoulder": [198, 168],
                "right_elbow": [211, 187],
                "right_wrist": [223, 202],
                "grip_area": [223, 202],
                "tool_end": [260, 246],
                "left_knee": [161, 227],
                "left_ankle": [150, 251],
                "right_knee": [203, 242],
                "right_ankle": [209, 268],
                "target": [164, 81],
            },
        },
    },
    "cannon": {
        "clip": "chr_atk_staff_2h_arc",
        "source": "video_102",
        "crop": [184, 0, 380, 398],
        "scale": 0.78,
        "uncertainty": 15,
        "grade": "B",
        "title": "Elden Ring | Cannon of Haima",
        "view": "Rear camera. Charge at waist, take the glowing tip from screen right across center, lift the rod over the brim and release upward toward the giant above center. Orb clears the caster and bursts, then caster returns upright.",
        "limit": "Cloak and brim mask most arm centers. Head marks the base of the hat. Grip is the visible rod/sleeve junction. Tool end uses the center of the light. Projectile from f76 is separate from the rod. Upward travel is visible but depth and ballistic curvature cannot be solved from this view. No proof of a second hand.",
        "page": "https://gamewith.jp/eldenring/320724",
        "interval": [45, 60, 68, 72, 76, 80, 84, 88, 96, 106, 114, 124],
        "samples": {
            "45": {
                "head": [151, 208],
                "upper_center": [150, 230],
                "pelvis": [149, 256],
                "grip_area": [162, 236],
                "tool_end": [171, 184],
                "butt": [151, 294],
                "target": [146, 108],
            },
            "60": {
                "head": [145, 211],
                "upper_center": [144, 231],
                "pelvis": [144, 256],
                "grip_area": [141, 235],
                "tool_end": [147, 191],
                "butt": [139, 283],
                "target": [146, 108],
            },
            "68": {
                "head": [119, 192],
                "upper_center": [132, 208],
                "pelvis": [143, 239],
                "grip_area": [137, 202],
                "tool_end": [123, 165],
                "butt": [152, 231],
                "target": [145, 107],
            },
            "72": {
                "head": [116, 192],
                "upper_center": [130, 205],
                "pelvis": [144, 230],
                "grip_area": [145, 185],
                "tool_end": [124, 144],
                "butt": [174, 232],
                "target": [145, 107],
            },
            "76": {
                "head": [138, 196],
                "upper_center": [148, 210],
                "pelvis": [151, 234],
                "projectile": [136, 127],
                "target": [146, 105],
            },
            "80": {
                "head": [134, 197],
                "upper_center": [146, 210],
                "pelvis": [148, 236],
                "projectile": [142, 96],
                "target": [146, 104],
            },
            "84": {
                "head": [134, 196],
                "upper_center": [145, 210],
                "pelvis": [149, 236],
                "projectile": [145, 86],
                "target": [146, 105],
            },
            "88": {
                "head": [136, 195],
                "upper_center": [145, 209],
                "pelvis": [150, 235],
            },
            "96": {
                "head": [136, 195],
                "upper_center": [145, 209],
                "pelvis": [150, 235],
            },
            "106": {
                "head": [137, 191],
                "upper_center": [143, 207],
                "pelvis": [148, 239],
                "target": [140, 85],
            },
            "114": {
                "head": [143, 193],
                "upper_center": [149, 212],
                "pelvis": [152, 249],
                "target": [145, 99],
            },
            "124": {
                "head": [145, 192],
                "upper_center": [148, 210],
                "pelvis": [150, 243],
                "target": [147, 101],
            },
        },
    },
    "beam": {
        "clip": "chr_atk_staff_2h_line",
        "source": "video_93",
        "crop": [268, 0, 520, 576],
        "scale": 0.5,
        "uncertainty": 23,
        "grade": "B",
        "title": "Elden Ring | Comet Azur",
        "view": "Rear. Lower body loads, staff moves screen left then pivots up and forward as the stance opens. A straight beam connects caster and selected giant at upper center.",
        "limit": "Effects hide the hands on launch. Grip and tool end follow the visible section of shaft through the light, then drop out. Cloak and back equipment hide the second arm. Target after launch is the hit region. Beam sustain is reference only.",
        "page": "https://gamewith.jp/eldenring/322706",
        "interval": [0, 38, 64, 77, 98, 109, 121, 133, 151, 187, 203, 238],
        "samples": {
            "0": {
                "head": [133, 188],
                "upper_center": [129, 205],
                "pelvis": [127, 234],
                "left_knee": [111, 233],
                "grip_area": [122, 216],
                "tool_end": [94, 164],
                "butt": [150, 279],
                "target": [140, 108],
            },
            "38": {
                "head": [130, 189],
                "upper_center": [126, 203],
                "pelvis": [118, 234],
                "left_shoulder": [110, 199],
                "left_elbow": [93, 191],
                "left_wrist": [84, 174],
                "left_knee": [88, 247],
                "left_ankle": [87, 277],
                "grip_area": [85, 174],
                "tool_end": [72, 153],
                "butt": [147, 287],
                "target": [145, 103],
            },
            "64": {
                "head": [126, 180],
                "upper_center": [120, 199],
                "pelvis": [116, 237],
                "left_shoulder": [111, 199],
                "left_elbow": [97, 195],
                "left_wrist": [88, 181],
                "left_knee": [88, 247],
                "left_ankle": [87, 278],
                "grip_area": [87, 182],
                "tool_end": [74, 158],
                "butt": [147, 287],
                "target": [150, 100],
            },
            "77": {
                "head": [128, 181],
                "upper_center": [120, 199],
                "pelvis": [116, 237],
                "left_shoulder": [111, 199],
                "left_elbow": [96, 197],
                "left_wrist": [84, 185],
                "left_knee": [89, 247],
                "left_ankle": [87, 278],
                "grip_area": [84, 184],
                "tool_end": [75, 168],
                "butt": [145, 285],
                "target": [151, 100],
            },
            "98": {
                "head": [129, 189],
                "upper_center": [120, 202],
                "pelvis": [115, 237],
                "left_knee": [88, 247],
                "left_ankle": [87, 278],
                "grip_area": [98, 198],
                "tool_end": [84, 175],
                "butt": [142, 282],
                "target": [151, 100],
            },
            "109": {
                "head": [130, 189],
                "upper_center": [121, 202],
                "pelvis": [116, 237],
                "left_knee": [89, 247],
                "left_ankle": [87, 277],
                "grip_area": [101, 195],
                "tool_end": [86, 169],
                "butt": [142, 282],
                "target": [151, 100],
            },
            "121": {
                "head": [132, 189],
                "upper_center": [122, 202],
                "pelvis": [117, 237],
                "left_knee": [89, 246],
                "left_ankle": [88, 277],
                "grip_area": [99, 197],
                "tool_end": [88, 177],
                "butt": [142, 282],
                "target": [151, 100],
            },
            "133": {
                "head": [136, 195],
                "upper_center": [124, 209],
                "pelvis": [113, 239],
                "left_shoulder": [112, 203],
                "left_wrist": [110, 182],
                "left_ankle": [97, 270],
                "grip_area": [110, 182],
                "tool_end": [111, 159],
                "target": [151, 100],
            },
            "151": {
                "pelvis": [121, 232],
                "left_ankle": [98, 273],
                "butt": [63, 271],
                "target": [154, 100],
            },
            "187": {
                "head": [132, 180],
                "upper_center": [126, 199],
                "pelvis": [118, 231],
                "left_ankle": [103, 274],
                "butt": [74, 283],
                "target": [148, 102],
            },
            "203": {
                "head": [132, 180],
                "upper_center": [126, 198],
                "pelvis": [118, 231],
                "left_ankle": [104, 274],
                "butt": [75, 283],
                "target": [148, 102],
            },
            "238": {
                "head": [131, 179],
                "upper_center": [125, 198],
                "pelvis": [117, 231],
                "left_ankle": [104, 274],
                "butt": [75, 283],
                "target": [149, 101],
            },
        },
    },
    "flame": {
        "clip": "chr_atk_staff_2h_line",
        "source": "video_40",
        "crop": [0, 0, 720, 404],
        "scale": 0.45,
        "uncertainty": 16,
        "grade": "C",
        "title": "Dragon's Dogma 2 | Mage fire stream",
        "view": "Side. Caster faces screen right. Staff pivots from upright to a low oblique. Visible forearm drives the grip forward. Broad, sustained horizontal stream projects into opponents.",
        "limit": "Supports forward posture and rod inclination only. Wide flame is not a narrow ray. Near wrist only, far hand is unclear. Lower body leaves crop in places. Marker on tool head is a glowing crystal center.",
        "page": "https://gamewith.jp/dragonsdogma2/441510",
        "interval": [0, 24, 48, 60, 72, 96, 121, 145, 169],
        "samples": {
            "0": {
                "head": [124, 75],
                "upper_center": [124, 91],
                "pelvis": [119, 127],
                "near_shoulder": [129, 88],
                "near_elbow": [141, 104],
                "near_wrist": [154, 93],
                "grip_area": [155, 92],
                "tool_end": [148, 57],
                "butt": [168, 142],
            },
            "24": {
                "head": [92, 76],
                "upper_center": [87, 90],
                "pelvis": [85, 125],
                "near_shoulder": [94, 87],
                "near_elbow": [105, 104],
                "near_wrist": [118, 98],
                "grip_area": [118, 97],
                "tool_end": [114, 53],
                "butt": [127, 180],
            },
            "48": {
                "head": [97, 80],
                "upper_center": [94, 96],
                "pelvis": [90, 129],
                "near_shoulder": [99, 92],
                "near_elbow": [109, 114],
                "near_wrist": [122, 119],
                "grip_area": [122, 119],
                "tool_end": [148, 109],
                "butt": [78, 140],
                "target": [179, 105],
            },
            "60": {
                "head": [101, 79],
                "upper_center": [97, 95],
                "pelvis": [95, 125],
                "near_shoulder": [102, 91],
                "near_elbow": [111, 113],
                "near_wrist": [124, 117],
                "grip_area": [125, 117],
                "tool_end": [152, 99],
                "butt": [72, 153],
                "target": [173, 101],
            },
            "72": {
                "head": [102, 80],
                "upper_center": [98, 94],
                "pelvis": [95, 124],
                "near_shoulder": [102, 92],
                "near_elbow": [114, 113],
                "near_wrist": [126, 118],
                "grip_area": [127, 117],
                "tool_end": [153, 102],
                "butt": [74, 153],
                "target": [175, 96],
            },
            "96": {
                "head": [106, 84],
                "upper_center": [102, 97],
                "pelvis": [100, 131],
                "near_shoulder": [109, 98],
                "near_elbow": [116, 119],
                "near_wrist": [130, 124],
                "grip_area": [130, 124],
                "tool_end": [156, 106],
                "butt": [75, 158],
                "target": [188, 96],
            },
            "121": {
                "head": [102, 81],
                "upper_center": [97, 96],
                "pelvis": [98, 127],
                "near_shoulder": [106, 95],
                "near_elbow": [115, 115],
                "near_wrist": [126, 120],
                "grip_area": [126, 120],
                "tool_end": [152, 103],
                "butt": [69, 160],
                "target": [289, 100],
            },
            "145": {
                "head": [101, 81],
                "upper_center": [98, 98],
                "pelvis": [96, 128],
                "near_shoulder": [106, 95],
                "near_elbow": [115, 116],
                "near_wrist": [126, 122],
                "grip_area": [127, 122],
                "tool_end": [151, 104],
                "butt": [68, 162],
            },
            "169": {
                "head": [106, 79],
                "upper_center": [101, 94],
                "pelvis": [100, 126],
                "near_shoulder": [109, 96],
                "near_elbow": [122, 111],
                "near_wrist": [136, 108],
                "grip_area": [136, 108],
                "tool_end": [139, 68],
                "butt": [130, 179],
            },
        },
    },
    "ready": {
        "clip": "chr_wpn_staff_2h_idle",
        "source": "video_126",
        "crop": [716, 318, 272, 280],
        "scale": 1,
        "uncertainty": 10,
        "grade": "B",
        "title": "Final Fantasy VII Rebirth | Titan encounter, rear ready stance",
        "view": "Rear view facing the locked opponent toward screen left in the wider frame. Both elbows rest close to the waist. The staff is diagonally across the front, high on screen left, low on screen right. Ankles barely move.",
        "limit": "Command selection slows time. Do not extrapolate this to breathing rate. Both hand centers are in front of the torso. Visible elbow and staff edge intersections constrain the hold but exact grip and which end is the emitter are unclear. The upper end is labelled tool end by convention.",
        "page": "https://gamewith.jp/ff7rebirth/438292",
        "interval": [0, 7, 18, 32, 45, 54, 61, 67, 74, 79],
        "samples": {
            "0": {
                "head": [131, 84],
                "upper_center": [133, 104],
                "pelvis": [134, 152],
                "left_shoulder": [117, 109],
                "right_shoulder": [151, 108],
                "left_ankle": [131, 265],
                "right_ankle": [147, 267],
                "tool_end": [49, 80],
                "butt": [218, 174],
            },
            "7": {
                "head": [131, 84],
                "upper_center": [133, 104],
                "pelvis": [134, 152],
                "left_shoulder": [117, 109],
                "right_shoulder": [151, 108],
                "left_ankle": [131, 265],
                "right_ankle": [147, 267],
                "tool_end": [49, 80],
                "butt": [218, 174],
            },
            "18": {
                "head": [131, 84],
                "upper_center": [133, 104],
                "pelvis": [134, 152],
                "left_shoulder": [117, 109],
                "left_elbow": [109, 136],
                "right_shoulder": [151, 108],
                "right_elbow": [157, 133],
                "left_ankle": [131, 265],
                "right_ankle": [147, 267],
                "tool_end": [49, 80],
                "butt": [218, 173],
            },
            "32": {
                "head": [131, 84],
                "upper_center": [133, 104],
                "pelvis": [134, 152],
                "left_shoulder": [117, 109],
                "left_elbow": [109, 136],
                "right_shoulder": [151, 108],
                "right_elbow": [157, 133],
                "left_ankle": [131, 265],
                "right_ankle": [147, 267],
                "tool_end": [49, 81],
                "butt": [218, 171],
            },
            "45": {
                "head": [131, 84],
                "upper_center": [133, 104],
                "pelvis": [134, 152],
                "left_shoulder": [117, 109],
                "left_elbow": [109, 136],
                "right_shoulder": [151, 108],
                "right_elbow": [157, 133],
                "left_ankle": [131, 265],
                "right_ankle": [147, 267],
                "tool_end": [49, 82],
                "butt": [218, 170],
            },
            "54": {
                "head": [131, 84],
                "upper_center": [133, 104],
                "pelvis": [134, 152],
                "left_shoulder": [117, 109],
                "left_elbow": [109, 136],
                "right_shoulder": [151, 108],
                "right_elbow": [157, 133],
                "left_ankle": [131, 265],
                "right_ankle": [147, 267],
                "tool_end": [49, 82],
                "butt": [218, 169],
            },
            "61": {
                "head": [131, 84],
                "upper_center": [133, 104],
                "pelvis": [134, 152],
                "left_shoulder": [117, 109],
                "left_elbow": [109, 136],
                "right_shoulder": [151, 108],
                "right_elbow": [157, 133],
                "left_ankle": [131, 265],
                "right_ankle": [147, 267],
                "tool_end": [49, 82],
                "butt": [218, 169],
            },
            "67": {
                "head": [131, 84],
                "upper_center": [133, 104],
                "pelvis": [134, 152],
                "left_shoulder": [117, 109],
                "left_elbow": [109, 136],
                "right_shoulder": [151, 108],
                "right_elbow": [157, 133],
                "left_ankle": [131, 265],
                "right_ankle": [147, 267],
                "tool_end": [49, 82],
                "butt": [218, 169],
            },
            "74": {
                "head": [131, 84],
                "upper_center": [133, 104],
                "pelvis": [134, 152],
                "left_shoulder": [117, 109],
                "left_elbow": [109, 136],
                "right_shoulder": [151, 108],
                "right_elbow": [157, 133],
                "left_ankle": [131, 265],
                "right_ankle": [147, 267],
                "tool_end": [49, 82],
                "butt": [218, 168],
            },
            "79": {
                "head": [131, 84],
                "upper_center": [133, 104],
                "pelvis": [134, 152],
                "left_shoulder": [117, 109],
                "left_elbow": [109, 136],
                "right_shoulder": [151, 108],
                "right_elbow": [157, 133],
                "left_ankle": [131, 265],
                "right_ankle": [147, 267],
                "tool_end": [49, 82],
                "butt": [218, 168],
            },
        },
    },
    "ready_turn": {
        "clip": "chr_wpn_staff_2h_idle",
        "source": "video_126",
        "crop": [686, 260, 328, 336],
        "scale": 0.9,
        "uncertainty": 11,
        "grade": "C",
        "title": "Final Fantasy VII Rebirth | Titan encounter, ready to pivot",
        "view": "Turn from rear to near profile during the move out of the diagonal hold. Hands move together to screen left, near wrist ahead of waist, before staff rolls away to initiate a different spell.",
        "limit": "Only an exit from idle. Frontal overlap and foreshortening preclude true grip span. Hand junction at belt height is regional and far wrist becomes unresolved as the shaft turns out.",
        "page": "https://gamewith.jp/ff7rebirth/438292",
        "interval": [84, 94, 99, 102, 109, 112, 118],
        "samples": {
            "84": {
                "head": [144, 129],
                "upper_center": [146, 149],
                "pelvis": [148, 186],
                "tool_end": [69, 127],
                "butt": [223, 201],
                "left_ankle": [144, 288],
                "right_ankle": [159, 289],
            },
            "94": {
                "head": [148, 130],
                "upper_center": [147, 152],
                "pelvis": [148, 186],
                "near_shoulder": [147, 158],
                "near_elbow": [143, 181],
                "near_wrist": [126, 171],
                "grip_area": [125, 170],
                "tool_end": [103, 119],
                "butt": [131, 199],
                "left_ankle": [146, 288],
                "right_ankle": [165, 279],
            },
            "99": {
                "head": [143, 133],
                "upper_center": [147, 153],
                "pelvis": [148, 187],
                "near_shoulder": [149, 160],
                "near_elbow": [144, 183],
                "near_wrist": [126, 171],
                "grip_area": [124, 170],
                "tool_end": [105, 119],
                "butt": [129, 200],
                "left_ankle": [148, 289],
                "right_ankle": [173, 274],
            },
            "102": {
                "head": [143, 135],
                "upper_center": [147, 154],
                "pelvis": [148, 187],
                "near_shoulder": [149, 162],
                "near_elbow": [144, 184],
                "near_wrist": [126, 173],
                "grip_area": [123, 173],
                "tool_end": [107, 117],
                "butt": [127, 200],
                "left_ankle": [148, 289],
            },
            "109": {
                "head": [142, 138],
                "upper_center": [147, 158],
                "pelvis": [148, 189],
                "near_shoulder": [151, 161],
                "near_elbow": [149, 186],
                "near_wrist": [129, 176],
                "grip_area": [124, 176],
                "butt": [121, 198],
                "left_ankle": [147, 288],
                "right_ankle": [161, 280],
            },
            "112": {
                "head": [141, 139],
                "upper_center": [146, 160],
                "pelvis": [147, 190],
                "near_shoulder": [152, 164],
                "near_elbow": [151, 187],
                "near_wrist": [134, 180],
                "grip_area": [129, 178],
                "butt": [112, 198],
                "left_ankle": [147, 288],
                "right_ankle": [161, 280],
            },
            "118": {
                "head": [140, 137],
                "upper_center": [143, 160],
                "pelvis": [145, 190],
                "near_shoulder": [151, 161],
                "near_elbow": [152, 179],
                "near_wrist": [131, 181],
                "grip_area": [126, 180],
                "butt": [101, 192],
                "left_ankle": [148, 288],
                "right_ankle": [161, 288],
            },
        },
    },
    "lift": {
        "clip": "chr_atk_staff_2h_arc",
        "source": "video_86",
        "crop": [60, 0, 564, 404],
        "scale": 0.58,
        "uncertainty": 16,
        "grade": "C",
        "title": "Dragon's Dogma 2 | Overhead staff lift",
        "view": "Rear quarter then side. Facing the airborne target at screen left, shaft rotates from low oblique through vertical to above the hat. Elbows bend as the arms converge above the head and reopen into follow-through.",
        "limit": "Camera cut between 97 and 100. Relative body and shaft aim only, never compare absolute movement across this cut. The effect here falls from above and does not show a launched ballistic trajectory. Overlapping sleeves and dark clothes hide exact grips. Tool end at crystal center.",
        "page": "https://gamewith.jp/dragonsdogma2/441513",
        "interval": [86, 94, 97, 100, 103, 106, 108, 111, 115, 120, 126, 131],
        "samples": {
            "86": {
                "head": [79, 93],
                "upper_center": [75, 117],
                "pelvis": [78, 166],
                "near_shoulder": [88, 108],
                "near_elbow": [111, 116],
                "near_wrist": [130, 99],
                "grip_area": [130, 99],
                "tool_end": [141, 52],
                "butt": [118, 202],
                "target": [153, 112],
            },
            "94": {
                "head": [71, 93],
                "upper_center": [71, 116],
                "pelvis": [73, 165],
                "near_shoulder": [88, 107],
                "near_elbow": [111, 111],
                "near_wrist": [133, 96],
                "grip_area": [133, 96],
                "tool_end": [139, 40],
                "butt": [118, 193],
                "target": [127, 113],
            },
            "97": {
                "head": [66, 94],
                "upper_center": [64, 118],
                "pelvis": [66, 166],
                "near_shoulder": [82, 107],
                "near_elbow": [106, 114],
                "near_wrist": [124, 103],
                "grip_area": [124, 103],
                "tool_end": [120, 44],
                "target": [136, 128],
            },
            "100": {
                "head": [183, 114],
                "upper_center": [185, 133],
                "pelvis": [190, 175],
                "near_shoulder": [173, 130],
                "near_elbow": [150, 159],
                "near_wrist": [133, 172],
                "grip_area": [133, 172],
                "butt": [111, 218],
            },
            "103": {
                "head": [191, 107],
                "upper_center": [191, 128],
                "pelvis": [192, 177],
                "near_shoulder": [175, 129],
                "near_elbow": [157, 151],
                "near_wrist": [144, 165],
                "grip_area": [144, 165],
                "tool_end": [169, 91],
                "butt": [117, 230],
            },
            "106": {
                "head": [207, 106],
                "upper_center": [204, 123],
                "pelvis": [198, 169],
                "near_shoulder": [187, 124],
                "near_elbow": [168, 142],
                "near_wrist": [153, 147],
                "grip_area": [153, 147],
                "tool_end": [158, 74],
                "butt": [148, 213],
            },
            "108": {
                "head": [207, 105],
                "upper_center": [204, 121],
                "pelvis": [197, 168],
                "near_shoulder": [186, 118],
                "near_elbow": [162, 114],
                "near_wrist": [162, 83],
                "grip_area": [162, 83],
                "tool_end": [161, 18],
            },
            "111": {
                "head": [214, 105],
                "upper_center": [209, 120],
                "pelvis": [206, 168],
                "near_shoulder": [191, 120],
                "near_elbow": [180, 99],
                "near_wrist": [207, 59],
                "far_shoulder": [226, 119],
                "far_elbow": [242, 114],
                "grip_area": [211, 53],
            },
            "115": {
                "head": [222, 99],
                "upper_center": [216, 117],
                "pelvis": [210, 167],
                "near_shoulder": [195, 113],
                "near_elbow": [190, 91],
                "near_wrist": [212, 59],
                "far_shoulder": [237, 106],
                "far_elbow": [253, 97],
                "far_wrist": [221, 62],
                "grip_area": [215, 57],
                "tool_end": [228, 18],
            },
            "120": {
                "head": [225, 101],
                "upper_center": [220, 118],
                "pelvis": [216, 166],
                "near_shoulder": [202, 112],
                "near_elbow": [194, 91],
                "near_wrist": [213, 58],
                "far_shoulder": [238, 107],
                "far_elbow": [251, 90],
                "far_wrist": [220, 56],
                "grip_area": [218, 53],
                "tool_end": [224, 26],
            },
            "126": {
                "head": [226, 103],
                "upper_center": [220, 120],
                "pelvis": [218, 168],
                "near_shoulder": [201, 113],
                "near_elbow": [184, 94],
                "near_wrist": [196, 54],
                "far_shoulder": [238, 115],
                "far_elbow": [258, 128],
                "grip_area": [200, 47],
                "tool_end": [207, 18],
                "butt": [181, 145],
            },
            "131": {
                "head": [184, 111],
                "upper_center": [185, 125],
                "pelvis": [201, 171],
                "near_shoulder": [163, 121],
                "near_elbow": [142, 154],
                "near_wrist": [119, 139],
                "far_shoulder": [205, 118],
                "far_elbow": [234, 130],
                "grip_area": [119, 139],
                "tool_end": [126, 81],
                "butt": [107, 233],
            },
        },
    },
    "crescent": {
        "clip": "chr_atk_staff_2h_cone",
        "source": "video_109",
        "crop": [170, 36, 432, 356],
        "scale": 0.7,
        "uncertainty": 14,
        "grade": "C",
        "title": "Elden Ring | Glintstone Arc",
        "view": "Rear. Target is up and screen left. The rod focus moves left to right over the hat, whips back left and lowers. A widening horizontal crest moves forward and spans the target.",
        "limit": "Supports horizontal spread and tip sweep. Not evidence for a specified angular sector. Upper torso and pelvis centers estimated from coat outline. Separate wrist locations are unavailable. Projectile marks visible crest center.",
        "page": "https://gamewith.jp/eldenring/485173",
        "interval": [75, 82, 86, 89, 92, 95, 98, 101, 104, 108, 111, 115],
        "samples": {
            "75": {
                "head": [201, 120],
                "upper_center": [199, 134],
                "pelvis": [191, 171],
                "tool_end": [168, 87],
                "target": [107, 58],
            },
            "82": {
                "head": [180, 123],
                "upper_center": [181, 139],
                "pelvis": [178, 176],
                "tool_end": [156, 75],
                "target": [109, 59],
            },
            "86": {
                "head": [171, 124],
                "upper_center": [176, 142],
                "pelvis": [172, 177],
                "tool_end": [145, 79],
                "target": [110, 58],
            },
            "89": {
                "head": [170, 125],
                "upper_center": [172, 140],
                "pelvis": [168, 176],
                "right_shoulder": [190, 129],
                "right_elbow": [210, 111],
                "tool_end": [159, 80],
                "target": [112, 58],
            },
            "92": {
                "head": [164, 119],
                "upper_center": [164, 134],
                "pelvis": [166, 174],
                "right_shoulder": [183, 122],
                "right_elbow": [205, 108],
                "right_wrist": [220, 100],
                "grip_area": [220, 99],
                "tool_end": [206, 71],
                "target": [113, 58],
            },
            "95": {
                "head": [157, 118],
                "upper_center": [160, 134],
                "pelvis": [166, 175],
                "right_shoulder": [182, 119],
                "right_elbow": [205, 101],
                "right_wrist": [222, 95],
                "grip_area": [222, 95],
                "tool_end": [255, 71],
                "projectile": [209, 72],
                "target": [113, 58],
            },
            "98": {
                "head": [154, 118],
                "upper_center": [160, 137],
                "pelvis": [164, 174],
                "projectile": [207, 77],
                "target": [114, 58],
            },
            "101": {
                "head": [164, 116],
                "upper_center": [162, 136],
                "pelvis": [168, 174],
                "grip_area": [142, 143],
                "tool_end": [84, 107],
                "butt": [210, 204],
                "projectile": [180, 78],
                "target": [114, 58],
            },
            "104": {
                "head": [162, 116],
                "upper_center": [157, 137],
                "pelvis": [168, 174],
                "grip_area": [139, 145],
                "tool_end": [106, 91],
                "butt": [203, 205],
                "projectile": [141, 73],
                "target": [114, 58],
            },
            "108": {
                "head": [159, 118],
                "upper_center": [156, 136],
                "pelvis": [165, 175],
                "tool_end": [143, 97],
                "projectile": [121, 65],
                "target": [115, 58],
            },
            "111": {
                "head": [160, 117],
                "upper_center": [157, 136],
                "pelvis": [165, 175],
                "tool_end": [143, 107],
                "projectile": [116, 62],
                "target": [115, 58],
            },
            "115": {
                "head": [160, 117],
                "upper_center": [156, 137],
                "pelvis": [163, 176],
                "projectile": [115, 57],
                "target": [115, 58],
            },
        },
    },
    "spark": {
        "clip": "chr_atk_staff_2h_cone",
        "source": "video_6",
        "crop": [392, 250, 436, 316],
        "scale": 0.6,
        "uncertainty": 14,
        "grade": "C",
        "title": "Zelda Tears of the Kingdom | Electrical sweep into enemy group",
        "view": "Rear quarter. Feet spread then weight transfers to screen left. Bright tool end travels above head from screen right across the torso and down to the left. An electrical orb separates on the right. Enemy group above and left in the uncropped video.",
        "limit": "Glow and motion blur prevent tracking wrists through the sweep. Two hands on the rod are not established. Flash looks round and is not a sector boundary. The item on the back is unrelated.",
        "page": "https://gamewith.jp/zelda-totk/article/show/400020",
        "interval": [0, 1, 2, 3, 4, 5, 6, 7],
        "samples": {
            "0": {
                "head": [148, 83],
                "upper_center": [143, 101],
                "pelvis": [139, 121],
                "left_knee": [120, 126],
                "left_ankle": [115, 146],
                "right_knee": [160, 130],
                "right_ankle": [160, 152],
                "grip_area": [160, 107],
                "tool_end": [182, 98],
            },
            "1": {
                "head": [131, 81],
                "upper_center": [132, 96],
                "pelvis": [136, 117],
                "left_shoulder": [123, 95],
                "left_elbow": [115, 103],
                "left_wrist": [99, 107],
                "left_knee": [121, 126],
                "left_ankle": [116, 147],
                "right_knee": [155, 127],
                "right_ankle": [159, 154],
                "tool_end": [178, 48],
            },
            "2": {
                "head": [120, 81],
                "upper_center": [125, 96],
                "pelvis": [134, 118],
                "left_shoulder": [119, 94],
                "left_elbow": [115, 108],
                "left_wrist": [101, 116],
                "left_knee": [115, 127],
                "left_ankle": [112, 148],
                "right_knee": [153, 133],
                "right_ankle": [164, 154],
                "tool_end": [137, 47],
            },
            "3": {
                "head": [101, 94],
                "upper_center": [112, 103],
                "pelvis": [127, 123],
                "left_shoulder": [110, 106],
                "left_elbow": [105, 117],
                "left_wrist": [100, 119],
                "left_knee": [106, 127],
                "left_ankle": [105, 149],
                "right_knee": [146, 135],
                "right_ankle": [163, 155],
                "tool_end": [97, 80],
                "projectile": [179, 102],
            },
            "4": {
                "head": [95, 94],
                "upper_center": [110, 106],
                "pelvis": [127, 124],
                "left_knee": [102, 127],
                "left_ankle": [102, 149],
                "right_knee": [143, 135],
                "right_ankle": [163, 156],
                "grip_area": [99, 119],
                "tool_end": [82, 108],
                "projectile": [179, 101],
            },
            "5": {
                "head": [94, 94],
                "upper_center": [109, 106],
                "pelvis": [127, 123],
                "left_knee": [102, 127],
                "left_ankle": [102, 149],
                "right_knee": [143, 135],
                "right_ankle": [163, 156],
                "grip_area": [99, 118],
                "tool_end": [79, 106],
                "projectile": [178, 96],
            },
            "6": {
                "head": [94, 94],
                "upper_center": [109, 106],
                "pelvis": [127, 123],
                "left_knee": [102, 127],
                "left_ankle": [102, 149],
                "right_knee": [143, 135],
                "right_ankle": [163, 156],
                "grip_area": [99, 118],
                "tool_end": [74, 96],
                "projectile": [170, 88],
            },
            "7": {
                "head": [94, 94],
                "upper_center": [109, 106],
                "pelvis": [127, 123],
                "left_knee": [102, 127],
                "left_ankle": [102, 149],
                "right_knee": [143, 135],
                "right_ankle": [163, 156],
                "grip_area": [99, 118],
                "tool_end": [74, 96],
                "projectile": [163, 84],
            },
        },
    },
    "settle": {
        "clip": "chr_wpn_staff_2h_idle",
        "source": "video_6",
        "crop": [392, 250, 436, 316],
        "scale": 0.6,
        "uncertainty": 14,
        "grade": "C",
        "title": "Zelda Tears of the Kingdom | Electrical rod, settle after sweep",
        "view": "Side. Actor turns toward screen left after the cast, halts and lowers into a small knee bend. Focus moves from a low oblique to approximately waist high. The enemies remain behind the actor.",
        "limit": "Held pause is short and side-on. No proof of a two-handed stance or sustained idle. Back gear hides the far arm. Grip is a bright shaft/torso intersection. Feet overlap.",
        "page": "https://gamewith.jp/zelda-totk/article/show/400020",
        "interval": [62, 65, 68, 70, 73, 77, 80, 82],
        "samples": {
            "62": {
                "head": [139, 86],
                "upper_center": [146, 105],
                "pelvis": [152, 128],
                "near_knee": [149, 148],
                "near_ankle": [148, 166],
                "grip_area": [138, 115],
                "tool_end": [95, 132],
            },
            "65": {
                "head": [139, 93],
                "upper_center": [145, 110],
                "pelvis": [152, 133],
                "near_knee": [144, 150],
                "near_ankle": [150, 169],
                "grip_area": [138, 116],
                "tool_end": [90, 121],
            },
            "68": {
                "head": [139, 94],
                "upper_center": [145, 109],
                "pelvis": [151, 133],
                "near_knee": [143, 150],
                "near_ankle": [150, 168],
                "grip_area": [138, 114],
                "tool_end": [92, 119],
            },
            "70": {
                "head": [139, 93],
                "upper_center": [145, 107],
                "pelvis": [151, 131],
                "near_knee": [143, 148],
                "near_ankle": [150, 166],
                "grip_area": [138, 110],
                "tool_end": [95, 116],
            },
            "73": {
                "head": [139, 90],
                "upper_center": [145, 105],
                "pelvis": [151, 128],
                "near_knee": [143, 146],
                "near_ankle": [150, 165],
                "grip_area": [138, 105],
                "tool_end": [96, 112],
            },
            "77": {
                "head": [139, 89],
                "upper_center": [145, 105],
                "pelvis": [151, 128],
                "near_knee": [143, 146],
                "near_ankle": [150, 165],
                "grip_area": [138, 103],
                "tool_end": [96, 109],
            },
            "80": {
                "head": [139, 88],
                "upper_center": [145, 105],
                "pelvis": [151, 128],
                "near_knee": [143, 146],
                "near_ankle": [150, 165],
                "grip_area": [138, 103],
                "tool_end": [96, 108],
            },
            "82": {
                "head": [139, 88],
                "upper_center": [145, 105],
                "pelvis": [151, 128],
                "near_knee": [143, 146],
                "near_ankle": [150, 165],
                "grip_area": [138, 103],
                "tool_end": [96, 108],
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
    groups = ("staff_2h",)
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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Near and far are projection groups with uncertain side, reassessed per frame. A grip region does not establish wrist twist, side or finger shape. Tool end marks the visible gem, luminous focus or far shaft endpoint as described in each phase. No recovered depth or ground displacement.",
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
