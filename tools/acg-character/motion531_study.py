"""Sparse manual returning and projectile tool observations checked against in-memory pose landmarks."""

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

OUT = h.BASE / "motion531"
VIDEO = {
    "video_17": [
        "https://img.gamewith.jp/common_movies/82639a6e99eaca76fd92f32a2a113327.mp4",
        720,
        406,
        30,
    ],
    "video_31": [
        "https://media.tenor.com/zSYZMJ8RYZgAAAPo/a-plague-tale-innocence-amicia-de-rune.mp4",
        640,
        314,
        19.916666666666668,
    ],
    "video_76": [
        "https://lol.dyn.riotcdn.net/x/videos/champion-abilities/0017/ability_0017_Q1.mp4",
        1056,
        720,
        30,
    ],
    "video_80": [
        "https://lol.dyn.riotcdn.net/x/videos/champion-abilities/0017/ability_0017_E1.mp4",
        1056,
        720,
        30,
    ],
    "video_66": [
        "https://img.gamewith.jp/common_movies/18ef313a9cab610773309f9d4f5a6291.mp4",
        1280,
        720,
        29.97002997002997,
    ],
    "video_97": [
        "https://lol.dyn.riotcdn.net/x/videos/champion-abilities/0555/ability_0555_Q1.webm",
        1056,
        720,
        30,
    ],
    "video_4": [
        "https://img.gamewith.jp/common_movies/d988be9800a4868748b02cc7526876ff.mp4",
        480,
        270,
        30,
    ],
    "video_9": [
        "https://img.gamewith.jp/common_movies/9c92c4f6fc2f5390024efc5deeb2ee64.mp4",
        480,
        270,
        30,
    ],
}
MARKS = {
    "cast": {
        "clip": "chr_atk_boomerang_throw",
        "source": "video_17",
        "crop": [240, 170, 280, 236],
        "scale": 1,
        "uncertainty": 9,
        "grade": "B",
        "title": "Zelda Ocarina of Time / boomerang sent toward remote pickup",
        "view": "Rear view. The left arm lifts beside the head with the outer edge of the boomerang upright. The torso turns across the image. At 94–95 the bright object separates toward the upper left. The left hand reappears on the opposite side below the shield by 96. A blue pickup ahead is reached by 123.",
        "limit": "Aimed cast toward a pickup. The camera is behind the back and the shield hides the shoulder during follow-through. The image does not establish a horizontal release plane. The item and the reticle are distinct. Feet cropped. Do not copy handedness.",
        "page": "https://gamewith.jp/zelda-tokino-ocarina/587157",
        "interval": [81, 92, 93, 94, 95, 96, 97, 98, 102, 108],
        "samples": {
            "81": {
                "head": [172, 110],
                "upper_center": [166, 148],
                "pelvis": [164, 191],
                "left_shoulder": [155, 141],
                "left_elbow": [145, 150],
                "left_wrist": [139, 125],
                "grip_area": [139, 123],
                "tool_end": [152, 73],
                "target": [110, 27],
            },
            "92": {
                "head": [170, 109],
                "upper_center": [166, 147],
                "pelvis": [164, 191],
                "left_shoulder": [154, 140],
                "left_elbow": [144, 148],
                "left_wrist": [139, 122],
                "grip_area": [140, 121],
                "tool_end": [152, 73],
                "target": [110, 28],
            },
            "93": {
                "head": [169, 108],
                "upper_center": [160, 144],
                "pelvis": [161, 188],
                "left_shoulder": [150, 140],
                "left_elbow": [144, 136],
                "left_wrist": [145, 115],
                "grip_area": [145, 115],
                "target": [110, 28],
            },
            "94": {
                "head": [176, 112],
                "upper_center": [160, 143],
                "pelvis": [161, 189],
                "left_shoulder": [151, 135],
                "left_elbow": [142, 118],
                "left_wrist": [134, 94],
                "grip_area": [134, 94],
                "tool_end": [114, 70],
                "target": [110, 28],
            },
            "95": {
                "head": [178, 114],
                "upper_center": [162, 146],
                "pelvis": [161, 189],
                "projectile": [133, 79],
                "target": [110, 28],
            },
            "96": {
                "head": [176, 119],
                "upper_center": [164, 151],
                "pelvis": [161, 190],
                "left_wrist": [199, 181],
                "projectile": [130, 72],
                "target": [110, 28],
            },
            "97": {
                "head": [172, 118],
                "upper_center": [161, 154],
                "pelvis": [162, 191],
                "left_wrist": [202, 183],
                "projectile": [121, 65],
                "target": [110, 28],
            },
            "98": {
                "upper_center": [161, 154],
                "pelvis": [162, 191],
                "left_wrist": [204, 182],
                "projectile": [118, 62],
                "target": [110, 28],
            },
            "102": {
                "head": [174, 117],
                "upper_center": [162, 153],
                "pelvis": [162, 191],
                "left_shoulder": [147, 152],
                "left_elbow": [139, 166],
                "projectile": [115, 58],
                "target": [106, 30],
            },
            "108": {
                "head": [160, 115],
                "upper_center": [154, 152],
                "pelvis": [164, 192],
                "left_shoulder": [144, 158],
                "left_elbow": [135, 173],
                "left_wrist": [123, 182],
                "target": [106, 31],
            },
        },
    },
    "return": {
        "clip": "chr_atk_boomerang_catch",
        "source": "video_17",
        "crop": [240, 170, 280, 236],
        "scale": 1,
        "uncertainty": 10,
        "grade": "B",
        "title": "Zelda Ocarina of Time / pickup returns with boomerang",
        "view": "Returning pickup travels down toward the actor from the upper center. Catch arm opens toward image left at 141–142. The bright pickup vanishes near the shoulder as the body twists. A red hooked end reappears at lower left at 147–152, followed by a low hold.",
        "limit": "Bright blue mark is the returning pickup/effect, not the wooden boomerang endpoint. It overlaps the head. Wrist contact is obscured by the turn, grass, HUD and glint. Reacquisition is bounded by 142–147. The project event ev_end_lock at 8 is not evidence of exact finger closure.",
        "page": "https://gamewith.jp/zelda-tokino-ocarina/587157",
        "interval": [
            123,
            133,
            138,
            139,
            140,
            141,
            142,
            143,
            144,
            145,
            146,
            147,
            152,
            161,
        ],
        "samples": {
            "123": {
                "head": [163, 114],
                "upper_center": [156, 153],
                "pelvis": [166, 192],
                "left_shoulder": [146, 153],
                "left_elbow": [139, 175],
                "left_wrist": [126, 191],
                "projectile": [115, 32],
            },
            "133": {
                "head": [161, 114],
                "upper_center": [155, 153],
                "pelvis": [166, 192],
                "left_shoulder": [146, 154],
                "left_elbow": [138, 175],
                "left_wrist": [126, 192],
                "projectile": [129, 60],
            },
            "138": {
                "head": [161, 115],
                "upper_center": [154, 154],
                "pelvis": [165, 192],
                "left_shoulder": [146, 154],
                "left_elbow": [139, 174],
                "left_wrist": [126, 191],
                "projectile": [142, 90],
            },
            "139": {
                "head": [161, 115],
                "upper_center": [154, 154],
                "pelvis": [165, 192],
                "left_shoulder": [146, 154],
                "left_elbow": [139, 174],
                "left_wrist": [126, 191],
                "projectile": [141, 94],
            },
            "140": {
                "head": [161, 115],
                "upper_center": [154, 154],
                "pelvis": [165, 192],
                "left_shoulder": [146, 154],
                "left_elbow": [139, 174],
                "left_wrist": [126, 191],
                "projectile": [144, 96],
            },
            "141": {
                "head": [162, 114],
                "upper_center": [155, 153],
                "pelvis": [168, 193],
                "left_shoulder": [144, 150],
                "left_elbow": [131, 165],
                "left_wrist": [112, 177],
                "projectile": [143, 108],
            },
            "142": {
                "head": [173, 119],
                "upper_center": [160, 156],
                "pelvis": [169, 199],
                "left_shoulder": [148, 158],
                "left_elbow": [137, 171],
                "left_wrist": [118, 190],
                "projectile": [146, 107],
            },
            "143": {
                "head": [176, 121],
                "upper_center": [164, 161],
                "pelvis": [170, 200],
                "left_shoulder": [158, 161],
                "left_elbow": [150, 180],
                "left_wrist": [144, 197],
                "projectile": [145, 103],
            },
            "144": {
                "head": [173, 121],
                "upper_center": [162, 162],
                "pelvis": [169, 202],
                "left_shoulder": [161, 160],
                "left_elbow": [160, 182],
                "left_wrist": [152, 195],
                "projectile": [148, 100],
            },
            "145": {
                "head": [171, 121],
                "upper_center": [160, 162],
                "pelvis": [168, 201],
                "left_shoulder": [160, 163],
                "left_elbow": [158, 181],
                "left_wrist": [154, 194],
            },
            "146": {
                "head": [164, 119],
                "upper_center": [155, 160],
                "pelvis": [165, 200],
                "left_shoulder": [160, 161],
                "left_elbow": [159, 180],
                "left_wrist": [155, 194],
            },
            "147": {
                "head": [161, 117],
                "upper_center": [155, 156],
                "pelvis": [166, 197],
                "left_shoulder": [155, 160],
                "left_elbow": [155, 180],
                "left_wrist": [143, 195],
                "grip_area": [142, 195],
                "tool_end": [126, 189],
            },
            "152": {
                "head": [160, 114],
                "upper_center": [155, 154],
                "pelvis": [165, 194],
                "left_shoulder": [147, 155],
                "left_elbow": [140, 175],
                "left_wrist": [124, 191],
                "grip_area": [124, 191],
                "tool_end": [99, 192],
            },
            "161": {
                "head": [161, 115],
                "upper_center": [155, 154],
                "pelvis": [166, 192],
                "left_shoulder": [146, 154],
                "left_elbow": [137, 176],
                "left_wrist": [123, 192],
                "grip_area": [123, 191],
                "tool_end": [117, 176],
            },
        },
    },
    "whirl": {
        "clip": "chr_atk_sling_whirl",
        "source": "video_31",
        "crop": [52, 0, 400, 310],
        "scale": 0.8,
        "uncertainty": 14,
        "grade": "B",
        "title": "A Plague Tale / hand sling revolving in profile",
        "view": "Side view facing right. The hand near the camera draws the sling across the face line, while the opposite hand stretches out for balance. The pouch moves right to above the head and then toward image left in 0–11. The doubled cord changes angle around the near hand.",
        "limit": "Cinematic game material. Rotation only, with no visible projectile separation or target. A child silhouette obscures the pelvis and both legs leave frame. Pouch at 4–7 is partly above crop. Near hand overlaps face or clothing, and anatomical side is uncertain.",
        "page": "https://tenor.com/view/a-plague-tale-innocence-amicia-de-rune-gif-22617459",
        "interval": [0, 2, 4, 5, 7, 9, 11, 13],
        "samples": {
            "0": {
                "head": [171, 44],
                "upper_center": [134, 100],
                "near_shoulder": [114, 84],
                "near_elbow": [55, 96],
                "near_wrist": [136, 69],
                "grip_area": [140, 67],
                "tool_end": [266, 58],
                "far_shoulder": [176, 116],
                "far_elbow": [200, 182],
                "far_wrist": [256, 198],
            },
            "2": {
                "head": [171, 44],
                "upper_center": [133, 100],
                "near_shoulder": [115, 83],
                "near_elbow": [60, 99],
                "near_wrist": [136, 69],
                "grip_area": [143, 66],
                "tool_end": [243, 33],
                "far_shoulder": [176, 116],
                "far_elbow": [198, 183],
                "far_wrist": [254, 197],
            },
            "4": {
                "head": [171, 44],
                "upper_center": [134, 100],
                "near_shoulder": [114, 86],
                "near_elbow": [68, 110],
                "far_shoulder": [175, 116],
                "far_elbow": [194, 181],
                "far_wrist": [250, 194],
            },
            "5": {
                "head": [170, 45],
                "upper_center": [133, 102],
                "near_shoulder": [111, 88],
                "near_elbow": [71, 111],
                "far_shoulder": [174, 117],
                "far_elbow": [190, 180],
                "far_wrist": [245, 191],
            },
            "7": {
                "head": [165, 48],
                "upper_center": [132, 106],
                "near_shoulder": [108, 90],
                "near_elbow": [78, 112],
                "near_wrist": [136, 100],
                "grip_area": [136, 100],
                "tool_end": [88, 5],
                "far_shoulder": [170, 117],
                "far_elbow": [184, 181],
                "far_wrist": [239, 187],
            },
            "9": {
                "head": [164, 47],
                "upper_center": [132, 105],
                "near_shoulder": [108, 93],
                "near_elbow": [87, 111],
                "near_wrist": [145, 106],
                "grip_area": [145, 106],
                "tool_end": [50, 33],
                "far_shoulder": [169, 118],
                "far_elbow": [181, 179],
                "far_wrist": [236, 186],
            },
            "11": {
                "head": [162, 46],
                "upper_center": [130, 103],
                "near_shoulder": [107, 92],
                "near_elbow": [95, 107],
                "near_wrist": [166, 110],
                "grip_area": [172, 110],
                "tool_end": [56, 85],
                "far_shoulder": [167, 117],
                "far_elbow": [179, 176],
                "far_wrist": [233, 183],
            },
            "13": {
                "head": [161, 46],
                "upper_center": [130, 103],
                "near_shoulder": [106, 92],
                "near_elbow": [101, 100],
                "near_wrist": [183, 104],
                "grip_area": [192, 104],
                "far_shoulder": [166, 117],
                "far_elbow": [178, 173],
                "far_wrist": [229, 179],
            },
        },
    },
    "tube_hold": {
        "clip": "chr_wpn_blowgun_idle",
        "source": "video_76",
        "crop": [684, 130, 220, 236],
        "scale": 1.3,
        "uncertainty": 8,
        "grade": "C",
        "title": "League of Legends / Teemo, low tube hold after Blinding Dart",
        "view": "High oblique view. Following the attack the face stays oriented toward screen lower left. The barrel rests across the figure toward lower right at 48–70. At 85–125 it shifts behind the silhouette and settles closer to the body.",
        "limit": "Strongly stylized short character, large head and very small body. Tool and head reliable relative to body scale. Arm silhouette and grip region are approximate. No human shoulder, elbow, finger, ankle or complete loop can be inferred. Only the attitude of the held object transfers.",
        "page": "https://www.leagueoflegends.com/en-us/champions/teemo/",
        "interval": [48, 58, 70, 85, 96, 107, 117, 125],
        "samples": {
            "48": {
                "head": [148, 156],
                "mouth": [134, 177],
                "upper_center": [134, 187],
                "grip_area": [141, 195],
                "tool_end": [204, 220],
                "butt": [108, 183],
            },
            "58": {
                "head": [146, 156],
                "mouth": [133, 178],
                "upper_center": [134, 187],
                "grip_area": [140, 196],
                "tool_end": [200, 226],
                "butt": [107, 186],
            },
            "70": {
                "head": [146, 157],
                "mouth": [133, 179],
                "upper_center": [134, 188],
                "grip_area": [141, 198],
                "tool_end": [205, 223],
                "butt": [104, 190],
            },
            "85": {
                "head": [141, 146],
                "mouth": [130, 168],
                "upper_center": [136, 184],
                "grip_area": [155, 183],
                "tool_end": [202, 155],
                "butt": [136, 201],
            },
            "96": {
                "head": [151, 156],
                "mouth": [130, 175],
                "upper_center": [135, 184],
                "grip_area": [156, 186],
                "butt": [139, 223],
            },
            "107": {
                "head": [150, 156],
                "mouth": [129, 175],
                "upper_center": [135, 184],
                "grip_area": [155, 185],
                "butt": [139, 221],
            },
            "117": {
                "head": [149, 156],
                "mouth": [129, 175],
                "upper_center": [135, 184],
                "grip_area": [155, 185],
                "butt": [139, 221],
            },
            "125": {
                "head": [149, 156],
                "mouth": [129, 175],
                "upper_center": [135, 184],
                "grip_area": [155, 185],
                "butt": [139, 221],
            },
        },
    },
    "tube_fire": {
        "clip": "chr_atk_blowgun_shot",
        "source": "video_80",
        "crop": [620, 150, 300, 220],
        "scale": 1,
        "uncertainty": 8,
        "grade": "C",
        "title": "League of Legends / Teemo, first dart attack in Toxic Shot demonstration",
        "view": "High oblique view. The held tube changes from low to a line toward screen lower left. The end is enlarged by the attack effect at 8, then a green trail separates by 10 and exits at lower left. Body and tube recoil back to the right before setting up again. The target is visible to the lower left in full view.",
        "limit": "Nonhuman proportions. The face and barrel cover the hand and elbow. The muzzle effect exaggerates apparent tube length. No usable shoulder, finger, lower limb or exact lip contact. Use the head/tube/flight relationship and timing only.",
        "page": "https://www.leagueoflegends.com/en-us/champions/teemo/",
        "interval": [0, 4, 8, 10, 12, 14, 16, 19, 22, 24, 26, 29],
        "samples": {
            "0": {
                "head": [155, 98],
                "mouth": [144, 114],
                "upper_center": [147, 119],
                "grip_area": [163, 120],
                "butt": [150, 150],
            },
            "4": {
                "head": [153, 92],
                "mouth": [139, 110],
                "upper_center": [141, 119],
                "grip_area": [145, 128],
                "tool_end": [179, 169],
                "butt": [124, 114],
            },
            "8": {
                "head": [127, 121],
                "mouth": [109, 140],
                "grip_area": [106, 142],
                "tool_end": [51, 180],
            },
            "10": {
                "head": [177, 76],
                "mouth": [165, 92],
                "upper_center": [161, 103],
                "grip_area": [156, 101],
                "tool_end": [139, 109],
                "projectile": [72, 166],
            },
            "12": {
                "head": [175, 83],
                "mouth": [158, 99],
                "upper_center": [160, 108],
                "grip_area": [154, 101],
                "tool_end": [137, 99],
                "projectile": [29, 188],
            },
            "14": {
                "head": [174, 84],
                "mouth": [155, 101],
                "upper_center": [157, 109],
                "grip_area": [148, 105],
                "tool_end": [136, 103],
            },
            "16": {
                "head": [165, 95],
                "mouth": [150, 113],
                "upper_center": [147, 120],
                "grip_area": [141, 115],
                "tool_end": [120, 115],
            },
            "19": {
                "head": [148, 108],
                "mouth": [140, 123],
                "grip_area": [125, 128],
                "tool_end": [97, 143],
            },
            "22": {
                "head": [145, 113],
                "mouth": [133, 128],
                "grip_area": [126, 131],
                "tool_end": [90, 155],
            },
            "24": {
                "head": [142, 112],
                "mouth": [133, 127],
                "grip_area": [126, 133],
                "tool_end": [92, 157],
            },
            "26": {
                "head": [142, 112],
                "mouth": [132, 127],
                "grip_area": [126, 132],
                "tool_end": [92, 157],
            },
            "29": {
                "head": [142, 111],
                "mouth": [132, 126],
                "grip_area": [125, 130],
                "tool_end": [94, 154],
            },
        },
    },
    "hook": {
        "clip": "chr_atk_harpoon_reel",
        "source": "video_66",
        "crop": [0, 0, 920, 720],
        "scale": 0.35,
        "uncertainty": 23,
        "grade": "C",
        "title": "Monster Hunter Wilds / Hook Slinger pulls down loose rock",
        "view": "Three-quarter front view facing the cliff on screen right. Crouch with the line arm extended toward a high right target, then bend the arm upward across the face by 308 as the rock loosens. The opposite hand stays low and away from the line.",
        "limit": "Wrist-mounted device with a distinct action. No two-handed harpoon grip or enemy transport. The long item on the back is unrelated. Use leaning, directional attention and elbow recovery only. Dust and the rock edge obscure the exact hook point.",
        "page": "https://gamewith.jp/mhwilds/452216",
        "interval": [238, 255, 274, 280, 285, 292, 302, 308, 317, 325],
        "samples": {
            "238": {
                "head": [125, 147],
                "upper_center": [105, 171],
                "pelvis": [100, 221],
                "right_shoulder": [84, 172],
                "right_elbow": [75, 195],
                "right_wrist": [82, 211],
                "left_shoulder": [125, 168],
                "left_elbow": [130, 188],
                "left_wrist": [151, 173],
                "grip_area": [153, 172],
                "target": [239, 113],
            },
            "255": {
                "head": [119, 146],
                "upper_center": [100, 169],
                "pelvis": [98, 220],
                "right_shoulder": [82, 171],
                "right_elbow": [74, 195],
                "right_wrist": [81, 209],
                "left_shoulder": [122, 168],
                "left_elbow": [129, 187],
                "left_wrist": [151, 173],
                "grip_area": [155, 171],
                "target": [238, 112],
            },
            "274": {
                "head": [120, 144],
                "upper_center": [99, 168],
                "pelvis": [94, 218],
                "right_shoulder": [82, 170],
                "right_elbow": [70, 192],
                "right_wrist": [79, 209],
                "left_shoulder": [121, 167],
                "left_elbow": [128, 188],
                "left_wrist": [152, 172],
                "grip_area": [156, 170],
                "target": [235, 113],
            },
            "280": {
                "head": [121, 152],
                "upper_center": [105, 174],
                "pelvis": [96, 219],
                "right_shoulder": [87, 175],
                "right_elbow": [77, 198],
                "right_wrist": [85, 217],
                "left_shoulder": [125, 174],
                "left_wrist": [151, 171],
                "grip_area": [155, 170],
                "target": [232, 112],
            },
            "285": {
                "head": [123, 162],
                "upper_center": [101, 184],
                "pelvis": [96, 229],
                "right_shoulder": [81, 180],
                "right_elbow": [66, 207],
                "right_wrist": [69, 227],
                "left_shoulder": [129, 177],
                "left_wrist": [152, 180],
                "grip_area": [156, 181],
                "target": [233, 113],
            },
            "292": {
                "head": [132, 168],
                "upper_center": [106, 186],
                "pelvis": [94, 234],
                "right_shoulder": [92, 183],
                "right_elbow": [81, 200],
                "right_wrist": [98, 218],
                "target": [231, 112],
            },
            "302": {
                "head": [127, 168],
                "upper_center": [104, 190],
                "pelvis": [87, 234],
                "right_shoulder": [85, 183],
                "right_elbow": [72, 206],
                "right_wrist": [89, 223],
                "left_shoulder": [128, 181],
                "left_wrist": [152, 180],
                "grip_area": [159, 181],
                "target": [234, 113],
            },
            "308": {
                "head": [113, 165],
                "upper_center": [99, 187],
                "pelvis": [92, 230],
                "right_shoulder": [84, 180],
                "right_elbow": [66, 199],
                "right_wrist": [73, 212],
                "left_shoulder": [126, 179],
                "left_elbow": [146, 182],
                "left_wrist": [146, 155],
                "grip_area": [145, 151],
                "target": [230, 113],
            },
            "317": {
                "head": [108, 161],
                "upper_center": [97, 184],
                "pelvis": [94, 229],
                "right_shoulder": [79, 180],
                "right_elbow": [58, 200],
                "right_wrist": [45, 223],
                "left_shoulder": [124, 176],
                "left_elbow": [151, 174],
                "left_wrist": [149, 145],
                "grip_area": [148, 136],
                "target": [227, 110],
            },
            "325": {
                "head": [112, 161],
                "upper_center": [98, 184],
                "pelvis": [95, 227],
                "right_shoulder": [78, 186],
                "right_elbow": [61, 207],
                "right_wrist": [55, 229],
                "left_shoulder": [125, 178],
                "left_elbow": [154, 175],
                "left_wrist": [148, 149],
                "grip_area": [146, 141],
                "target": [226, 111],
            },
        },
    },
    "haul": {
        "clip": "chr_atk_harpoon_reel",
        "source": "video_97",
        "crop": [480, 160, 460, 400],
        "scale": 0.8,
        "uncertainty": 13,
        "grade": "C",
        "title": "League of Legends / Pyke, Bone Skewer pull",
        "view": "Top-down oblique. Actor stands upper right. Enemy occupies lower left at 52–61. Blue hook crosses to lower left, then direction reverses. Bracing leg and heel stay at screen center-right as the shoulder pulls up. The target slides rapidly up-right at 65–70.",
        "limit": "One-hand harpoon activation rather than a two-hand gun. Only target displacement, line angle, raised arm and stance transition. The trail is an effect, not a measured cable. Both figures overlap by 71.",
        "page": "https://www.leagueoflegends.com/en-us/champions/pyke/",
        "interval": [52, 57, 61, 65, 67, 68, 69, 70, 71, 74],
        "samples": {
            "52": {
                "head": [299, 36],
                "upper_center": [286, 52],
                "pelvis": [275, 68],
                "near_elbow": [303, 51],
                "near_wrist": [313, 50],
                "grip_area": [313, 49],
                "tool_end": [315, 73],
                "near_knee": [265, 91],
                "near_ankle": [258, 111],
                "target": [84, 244],
            },
            "57": {
                "head": [258, 66],
                "upper_center": [273, 70],
                "pelvis": [270, 82],
                "near_elbow": [269, 82],
                "near_knee": [259, 97],
                "near_ankle": [254, 112],
                "target": [84, 244],
            },
            "61": {
                "head": [253, 74],
                "upper_center": [266, 79],
                "pelvis": [272, 89],
                "near_elbow": [276, 68],
                "projectile": [161, 173],
                "near_knee": [262, 100],
                "near_ankle": [257, 110],
                "target": [84, 244],
            },
            "65": {
                "head": [276, 34],
                "upper_center": [272, 46],
                "pelvis": [263, 68],
                "near_elbow": [284, 24],
                "near_wrist": [295, 9],
                "grip_area": [295, 9],
                "tool_end": [252, 14],
                "projectile": [126, 200],
                "near_knee": [254, 86],
                "near_ankle": [248, 103],
                "target": [122, 213],
            },
            "67": {
                "head": [286, 38],
                "upper_center": [275, 54],
                "pelvis": [263, 71],
                "near_elbow": [263, 48],
                "near_wrist": [260, 26],
                "grip_area": [260, 26],
                "tool_end": [270, 10],
                "near_knee": [253, 91],
                "near_ankle": [245, 113],
                "target": [181, 133],
            },
            "68": {
                "head": [282, 39],
                "upper_center": [274, 55],
                "pelvis": [263, 72],
                "near_elbow": [263, 52],
                "near_wrist": [259, 30],
                "grip_area": [259, 30],
                "tool_end": [274, 18],
                "near_knee": [254, 91],
                "near_ankle": [245, 114],
                "target": [194, 132],
            },
            "69": {
                "head": [281, 39],
                "upper_center": [274, 55],
                "pelvis": [263, 72],
                "near_elbow": [263, 52],
                "near_wrist": [259, 31],
                "grip_area": [259, 31],
                "near_knee": [254, 91],
                "near_ankle": [245, 114],
                "target": [213, 112],
            },
            "70": {
                "head": [282, 39],
                "upper_center": [274, 55],
                "pelvis": [263, 72],
                "near_elbow": [263, 52],
                "near_wrist": [259, 31],
                "grip_area": [259, 31],
                "target": [232, 88],
            },
            "71": {
                "head": [277, 38],
                "upper_center": [273, 55],
                "near_elbow": [261, 54],
                "near_wrist": [256, 34],
                "grip_area": [256, 34],
                "target": [234, 75],
            },
            "74": {"head": [276, 38], "upper_center": [272, 52], "target": [268, 65]},
        },
    },
    "boss_return": {
        "clip": "chr_atk_boomerang_catch",
        "source": "video_4",
        "crop": [140, 90, 238, 180],
        "scale": 1.25,
        "uncertainty": 8,
        "grade": "B",
        "title": "Zelda Ocarina of Time / boomerang flies back after shocking Barinade",
        "view": "Actor faces the luminous boss in the upper center. The dark angular object approaches from screen right at 101, reaching the silhouette by 103–104. As the actor steps forward the left arm appears down at screen left with a projecting dark end at 105–108.",
        "limit": "Boss light overwhelms the tool and the shield hides exact contact. Head and torso are silhouette estimates. The descending dark end is consistent with a return, but a weapon swap cannot be excluded. The later melee sequence is excluded.",
        "page": "https://gamewith.jp/zelda-tokino-ocarina/563404",
        "interval": [97, 99, 101, 102, 103, 104, 105, 106, 107, 108],
        "samples": {
            "97": {
                "head": [77, 144],
                "upper_center": [73, 166],
                "pelvis": [75, 193],
                "target": [138, 30],
            },
            "99": {
                "head": [78, 141],
                "upper_center": [78, 165],
                "pelvis": [77, 193],
                "target": [130, 37],
            },
            "101": {
                "head": [79, 133],
                "upper_center": [78, 159],
                "pelvis": [79, 185],
                "projectile": [153, 148],
                "target": [133, 46],
            },
            "102": {
                "head": [83, 132],
                "upper_center": [81, 154],
                "pelvis": [83, 182],
                "projectile": [131, 147],
                "target": [132, 52],
            },
            "103": {
                "head": [88, 125],
                "upper_center": [88, 149],
                "pelvis": [88, 177],
                "projectile": [117, 145],
                "target": [134, 56],
            },
            "104": {
                "head": [91, 113],
                "upper_center": [93, 135],
                "pelvis": [94, 160],
                "target": [140, 58],
            },
            "105": {
                "head": [95, 102],
                "upper_center": [97, 129],
                "pelvis": [98, 147],
                "left_wrist": [71, 137],
                "tool_end": [55, 151],
                "left_knee": [88, 162],
                "left_ankle": [88, 186],
                "right_knee": [108, 159],
                "right_ankle": [110, 173],
                "target": [144, 56],
            },
            "106": {
                "head": [99, 102],
                "upper_center": [96, 129],
                "pelvis": [97, 145],
                "left_wrist": [76, 137],
                "tool_end": [49, 171],
                "left_knee": [88, 163],
                "left_ankle": [83, 185],
                "right_knee": [112, 154],
                "right_ankle": [121, 172],
                "target": [144, 57],
            },
            "107": {
                "head": [100, 100],
                "upper_center": [100, 128],
                "pelvis": [100, 145],
                "left_wrist": [78, 139],
                "tool_end": [49, 174],
                "left_knee": [88, 163],
                "left_ankle": [81, 184],
                "right_knee": [111, 154],
                "right_ankle": [120, 172],
                "target": [148, 57],
            },
            "108": {
                "head": [98, 100],
                "upper_center": [100, 127],
                "pelvis": [99, 145],
                "left_wrist": [82, 139],
                "tool_end": [46, 173],
                "left_knee": [87, 161],
                "left_ankle": [82, 183],
                "right_knee": [109, 153],
                "right_ankle": [120, 171],
                "target": [153, 58],
            },
        },
    },
    "boss_cast": {
        "clip": "chr_atk_boomerang_throw",
        "source": "video_9",
        "crop": [140, 90, 238, 180],
        "scale": 1.25,
        "uncertainty": 8,
        "grade": "B",
        "title": "Zelda Ocarina of Time / point the throw at the active boss barrier",
        "view": "Rear view, left arm cocks beside the head. Weapon tip moves up left as shoulders separate. The actor rotates and the opposite shield sweeps across the back. The throwing arm extends across to screen right by 62. The feet reappear during the sidestep.",
        "limit": "The outgoing streak is too dim to track past 64. The luminous object at right is the barrier, not the returning tool. The shield changes screen side across the turn. Independent target and foot context, no exact finger or wrist angle.",
        "page": "https://gamewith.jp/zelda-tokino-ocarina/563404",
        "interval": [52, 57, 60, 62, 64, 66, 68, 70, 72],
        "samples": {
            "52": {
                "head": [164, 120],
                "upper_center": [156, 150],
                "pelvis": [162, 185],
                "left_shoulder": [143, 143],
                "left_elbow": [135, 150],
                "left_wrist": [130, 129],
                "tool_end": [139, 80],
                "target": [212, 82],
            },
            "57": {
                "head": [172, 125],
                "upper_center": [161, 147],
                "pelvis": [165, 177],
                "left_shoulder": [149, 137],
                "left_elbow": [143, 133],
                "left_wrist": [134, 108],
                "tool_end": [116, 79],
                "target": [236, 88],
            },
            "60": {
                "upper_center": [169, 149],
                "pelvis": [161, 181],
                "projectile": [128, 85],
                "target": [273, 93],
            },
            "62": {
                "head": [135, 135],
                "upper_center": [143, 153],
                "pelvis": [137, 183],
                "left_elbow": [168, 166],
                "left_wrist": [193, 168],
                "projectile": [127, 84],
                "target": [278, 85],
            },
            "64": {
                "head": [149, 127],
                "upper_center": [147, 158],
                "pelvis": [149, 186],
                "left_shoulder": [165, 148],
                "left_elbow": [177, 166],
                "left_wrist": [179, 194],
                "target": [211, 89],
            },
            "66": {
                "head": [140, 109],
                "upper_center": [139, 142],
                "pelvis": [139, 174],
                "left_shoulder": [157, 138],
                "left_elbow": [167, 151],
                "left_wrist": [167, 166],
                "near_knee": [154, 187],
                "near_ankle": [166, 211],
                "far_knee": [125, 185],
                "far_ankle": [123, 211],
                "target": [204, 78],
            },
            "68": {
                "head": [140, 103],
                "upper_center": [132, 131],
                "pelvis": [134, 163],
                "left_shoulder": [150, 128],
                "left_elbow": [162, 141],
                "left_wrist": [165, 154],
                "near_knee": [149, 176],
                "near_ankle": [158, 201],
                "far_knee": [120, 185],
                "far_ankle": [118, 206],
                "target": [199, 62],
            },
            "70": {
                "head": [130, 105],
                "upper_center": [120, 137],
                "pelvis": [115, 172],
                "left_shoulder": [144, 131],
                "left_elbow": [151, 144],
                "left_wrist": [155, 152],
                "near_knee": [128, 181],
                "near_ankle": [134, 201],
                "far_knee": [110, 183],
                "far_ankle": [101, 210],
                "target": [188, 64],
            },
            "72": {
                "head": [131, 101],
                "upper_center": [119, 132],
                "pelvis": [112, 160],
                "near_knee": [127, 171],
                "near_ankle": [139, 187],
                "far_knee": [96, 165],
                "far_ankle": [100, 189],
                "target": [168, 53],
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
    ("mouth", "grip_area"),
    ("mouth", "tool_end"),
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
    payload = None
    address = url
    if "riotcdn.net/" in url:
        # These public ability previews require a simple sequential HTTP read.
        import requests

        with requests.get(url, timeout=26) as response:
            response.raise_for_status()
            payload = response.content
        address = "pipe:0"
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
            address,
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
        input=payload,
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
                in ("mouth", "tool_end", "grip_area", "target", "butt", "projectile")
                else "silhouette estimate",
                grade="region"
                if k
                in ("mouth", "tool_end", "grip_area", "target", "butt", "projectile")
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
    prefixes = tuple(sorted({m["clip"] for m in MARKS.values()}))
    spec = json.loads(
        (h.BASE.parents[1] / "Data/character-anims/character-anims.json").read_bytes()
    )
    contracts = {}
    for mode in spec:
        for c in mode["clips"]:
            name = "chr_" + c["action_id"]
            if name not in prefixes:
                continue
            selected = contracts.setdefault(name, c)
            h.check(
                all(
                    c[k] == selected[k]
                    for k in ["frames", "hand", "loop", "root_motion", "events"]
                ),
                "Variant disagreement",
            )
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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Near and far are projection groups with uncertain side, reassessed per frame. A grip region does not establish wrist twist, side or finger shape. Tool end marks the observed tube, sling pouch or boomerang endpoint. Projectile may mark the returning pickup in the dedicated return branch. Mouth is a low-confidence face-region proxy only. No recovered depth or ground displacement.",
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
