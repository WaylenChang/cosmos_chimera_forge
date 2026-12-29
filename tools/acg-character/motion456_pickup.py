"""Sparse manual pickup and exchange observations checked against in-memory pose landmarks."""

import json
import csv
import hashlib
import subprocess
import cv2
import numpy as np
import mediapipe as mp
from motion429_pose import ALL_NAMES, MODEL, MODEL_HASH
import motion429_hands as h
from human_deformation import read

OUT = h.BASE / "motion456"
VIDEO = {
    "hoh": ["https://tars-home.github.io/hohdataset/assets/03.mp4", 846, 200, 30],
    "cor": ["https://corsmal.github.io/resources/output_4.mp4", 640, 360, 30],
    "xrf": ["https://aiotgroup.github.io/XRF55/images/09.mp4", 360, 360, 25],
    "beach": [
        "https://www.rovid.nl/def/dco/2019/def-dco-20190105-idjssgli3-web-hd.mp4",
        1280,
        720,
        25,
    ],
}
MARKS = {
    "present": {
        "source": "hoh",
        "clip": "chr_coop_pass_drink_a",
        "crop": [290, 0, 172, 200],
        "scale": 1,
        "uncertainty": 9,
        "view": "Synchronized center side point-cloud inset, blue left actor facing screen right. Right-hand identity checked against RGB obliques. Far arm and lap overlap. Legs are cut or missing. Elbows and hips approximate. No digital joints resolved. Frozen and dark edit during transfer.",
        "samples": {
            "8": {
                "head": [66, 61],
                "upper_center": [51, 88],
                "pelvis": [54, 141],
                "right_shoulder": [50, 90],
                "right_elbow": [75, 132],
                "right_wrist": [109, 130],
                "object_center": [132, 122],
            },
            "52": {
                "head": [66, 61],
                "upper_center": [51, 88],
                "pelvis": [54, 141],
                "right_shoulder": [50, 90],
                "right_elbow": [75, 132],
                "right_wrist": [110, 128],
                "object_center": [130, 116],
            },
            "70": {
                "head": [61, 60],
                "upper_center": [49, 85],
                "pelvis": [54, 141],
                "right_shoulder": [52, 88],
                "right_elbow": [92, 121],
                "right_wrist": [120, 116],
                "object_center": [138, 102],
            },
            "76": {
                "head": [62, 60],
                "upper_center": [49, 86],
                "pelvis": [54, 141],
                "right_shoulder": [52, 89],
                "right_elbow": [91, 122],
                "right_wrist": [119, 116],
                "object_center": [137, 103],
            },
            "87": {
                "head": [62, 60],
                "upper_center": [49, 86],
                "pelvis": [54, 141],
                "right_shoulder": [52, 89],
                "right_elbow": [91, 122],
                "right_wrist": [117, 115],
                "object_center": [137, 103],
            },
            "128": {
                "head": [62, 60],
                "upper_center": [49, 86],
                "pelvis": [54, 141],
                "right_shoulder": [52, 89],
                "right_elbow": [91, 122],
                "right_wrist": [117, 114],
                "object_center": [139, 102],
            },
            "132": {
                "head": [62, 60],
                "upper_center": [49, 86],
                "pelvis": [54, 141],
                "right_shoulder": [52, 89],
                "right_elbow": [91, 123],
                "right_wrist": [115, 115],
                "object_center": [141, 101],
            },
            "136": {
                "head": [62, 60],
                "upper_center": [49, 86],
                "pelvis": [54, 141],
                "right_shoulder": [52, 89],
                "right_elbow": [84, 131],
                "right_wrist": [107, 124],
                "object_center": [146, 101],
            },
            "143": {
                "head": [62, 60],
                "upper_center": [49, 86],
                "pelvis": [54, 141],
                "right_shoulder": [52, 89],
                "right_elbow": [77, 142],
                "right_wrist": [91, 144],
                "object_center": [159, 106],
            },
            "160": {
                "head": [65, 62],
                "upper_center": [51, 87],
                "pelvis": [54, 141],
                "right_shoulder": [51, 90],
                "object_center": [153, 113],
            },
        },
    },
    "receive": {
        "source": "hoh",
        "clip": "chr_coop_pass_drink_b",
        "crop": [390, 0, 164, 200],
        "scale": 1,
        "uncertainty": 9,
        "view": "Synchronized center side point-cloud inset, green right actor facing screen left. Right-hand identity checked against RGB obliques. Far arm and lap overlap. Legs are cut or missing. Elbows and hips approximate. No digital joints resolved. Frozen and dark edit during transfer.",
        "samples": {
            "8": {
                "head": [115, 74],
                "upper_center": [113, 97],
                "pelvis": [91, 143],
                "right_shoulder": [108, 100],
                "object_center": [32, 122],
            },
            "52": {
                "head": [115, 74],
                "upper_center": [113, 97],
                "pelvis": [91, 143],
                "right_shoulder": [108, 100],
                "object_center": [30, 116],
            },
            "70": {
                "head": [118, 74],
                "upper_center": [114, 98],
                "pelvis": [91, 143],
                "right_shoulder": [110, 100],
                "right_elbow": [93, 119],
                "right_wrist": [79, 112],
                "object_center": [38, 102],
            },
            "76": {
                "head": [118, 74],
                "upper_center": [114, 98],
                "pelvis": [91, 143],
                "right_shoulder": [110, 100],
                "right_elbow": [89, 112],
                "right_wrist": [71, 99],
                "object_center": [37, 103],
            },
            "87": {
                "head": [118, 74],
                "upper_center": [114, 98],
                "pelvis": [91, 143],
                "right_shoulder": [110, 100],
                "right_elbow": [82, 110],
                "right_wrist": [60, 101],
                "object_center": [37, 103],
            },
            "128": {
                "head": [118, 74],
                "upper_center": [114, 98],
                "pelvis": [91, 143],
                "right_shoulder": [110, 100],
                "right_elbow": [82, 110],
                "right_wrist": [60, 101],
                "object_center": [39, 102],
            },
            "132": {
                "head": [118, 74],
                "upper_center": [114, 98],
                "pelvis": [91, 143],
                "right_shoulder": [110, 100],
                "right_elbow": [84, 110],
                "right_wrist": [64, 101],
                "object_center": [41, 101],
            },
            "136": {
                "head": [118, 74],
                "upper_center": [114, 98],
                "pelvis": [91, 143],
                "right_shoulder": [110, 100],
                "right_elbow": [87, 112],
                "right_wrist": [68, 103],
                "object_center": [46, 101],
            },
            "143": {
                "head": [118, 74],
                "upper_center": [114, 98],
                "pelvis": [91, 143],
                "right_shoulder": [110, 100],
                "right_elbow": [94, 117],
                "right_wrist": [80, 108],
                "object_center": [59, 106],
            },
            "160": {
                "head": [118, 74],
                "upper_center": [114, 98],
                "pelvis": [91, 143],
                "right_shoulder": [110, 100],
                "right_elbow": [98, 120],
                "right_wrist": [74, 116],
                "object_center": [53, 113],
            },
        },
    },
    "return_pitcher": {
        "clip": "chr_putdown",
        "source": "cor",
        "crop": [0, 180, 320, 180],
        "scale": 1,
        "uncertainty": 9,
        "view": "Lower-left RGB panel facing seated participant. Actor right is image left. Elbows partly occluded by a foreshortened forearm, body partly cropped by table. Screen y includes motion toward viewer. Supporting fingertips hidden by handle.",
        "samples": {
            "123": {
                "head": [169, 26],
                "right_shoulder": [128, 63],
                "right_elbow": [81, 91],
                "right_wrist": [116, 52],
                "left_shoulder": [198, 66],
                "left_elbow": [212, 123],
                "left_wrist": [190, 125],
                "object_center": [136, 84],
                "object_base": [107, 89],
            },
            "130": {
                "head": [163, 25],
                "right_shoulder": [122, 61],
                "right_elbow": [96, 122],
                "right_wrist": [83, 116],
                "left_shoulder": [199, 64],
                "left_elbow": [212, 123],
                "left_wrist": [190, 125],
                "object_center": [108, 119],
                "object_base": [102, 147],
            },
            "134": {
                "head": [161, 23],
                "right_shoulder": [121, 61],
                "right_elbow": [95, 123],
                "right_wrist": [81, 126],
                "left_shoulder": [199, 64],
                "left_elbow": [212, 123],
                "left_wrist": [190, 125],
                "object_center": [109, 133],
                "object_base": [108, 163],
            },
            "137": {
                "head": [161, 23],
                "right_shoulder": [121, 61],
                "right_elbow": [95, 123],
                "right_wrist": [81, 127],
                "left_shoulder": [199, 64],
                "left_elbow": [212, 123],
                "left_wrist": [190, 125],
                "object_center": [109, 136],
                "object_base": [108, 165],
            },
            "141": {
                "head": [161, 23],
                "right_shoulder": [121, 61],
                "right_elbow": [95, 123],
                "right_wrist": [81, 127],
                "left_shoulder": [199, 64],
                "left_elbow": [212, 123],
                "left_wrist": [190, 125],
                "object_center": [109, 136],
                "object_base": [108, 165],
            },
            "145": {
                "head": [161, 23],
                "right_shoulder": [121, 61],
                "right_elbow": [98, 124],
                "right_wrist": [94, 105],
                "left_shoulder": [199, 64],
                "left_elbow": [212, 123],
                "left_wrist": [190, 125],
                "object_center": [109, 136],
                "object_base": [108, 165],
            },
            "150": {
                "head": [155, 22],
                "right_shoulder": [114, 61],
                "right_elbow": [99, 121],
                "right_wrist": [130, 117],
                "left_shoulder": [198, 64],
                "left_elbow": [210, 124],
                "left_wrist": [189, 125],
                "object_center": [109, 136],
                "object_base": [108, 165],
            },
        },
    },
    "lift_glass": {
        "clip": "chr_pickup_table",
        "source": "cor",
        "crop": [0, 180, 320, 180],
        "scale": 1,
        "uncertainty": 9,
        "view": "Lower-left RGB panel facing seated participant. Actor right is image left. Elbows partly occluded by a foreshortened forearm, body partly cropped by table. Screen y includes motion toward viewer. Supporting fingertips hidden by glass.",
        "samples": {
            "145": {
                "head": [161, 23],
                "right_shoulder": [121, 61],
                "right_elbow": [98, 124],
                "right_wrist": [94, 105],
                "left_shoulder": [199, 64],
                "left_elbow": [212, 123],
                "left_wrist": [190, 125],
                "object_center": [168, 120],
                "object_base": [168, 152],
            },
            "150": {
                "head": [155, 22],
                "right_shoulder": [114, 61],
                "right_elbow": [99, 121],
                "right_wrist": [130, 117],
                "left_shoulder": [198, 64],
                "left_elbow": [210, 124],
                "left_wrist": [189, 125],
                "object_center": [164, 120],
                "object_base": [164, 152],
            },
            "156": {
                "head": [155, 22],
                "right_shoulder": [114, 61],
                "right_elbow": [105, 116],
                "right_wrist": [132, 118],
                "left_shoulder": [198, 64],
                "left_elbow": [208, 124],
                "left_wrist": [187, 125],
                "object_center": [163, 120],
                "object_base": [163, 152],
            },
            "161": {
                "head": [154, 22],
                "right_shoulder": [114, 61],
                "right_elbow": [107, 116],
                "right_wrist": [136, 116],
                "left_shoulder": [197, 62],
                "left_elbow": [204, 120],
                "left_wrist": [181, 119],
                "object_center": [158, 118],
                "object_base": [158, 146],
            },
            "166": {
                "head": [153, 22],
                "right_shoulder": [114, 61],
                "right_elbow": [113, 111],
                "right_wrist": [135, 114],
                "left_shoulder": [196, 62],
                "left_elbow": [197, 113],
                "left_wrist": [177, 113],
                "object_center": [158, 111],
                "object_base": [158, 141],
            },
        },
    },
    "table_single": {
        "clip": "chr_pickup_table",
        "source": "hoh",
        "crop": [746, 0, 100, 100],
        "scale": 2,
        "uncertainty": 5,
        "view": "Upper-right RGB oblique. Giver is on the right facing left. Receiver partially cropped. Black tabletop visible below the cup. Hand mostly hidden behind the vessel.",
        "samples": {
            "44": {
                "head": [83, 48],
                "right_shoulder": [66, 74],
                "right_elbow": [54, 100],
                "right_wrist": [38, 117],
                "left_shoulder": [95, 80],
                "left_elbow": [89, 111],
                "left_wrist": [63, 129],
                "object_center": [28, 112],
                "object_base": [28, 128],
                "tabletop": [26, 128],
            },
            "48": {
                "head": [83, 48],
                "right_shoulder": [66, 74],
                "right_elbow": [54, 100],
                "right_wrist": [38, 115],
                "left_shoulder": [95, 80],
                "left_elbow": [89, 111],
                "left_wrist": [63, 129],
                "object_center": [28, 109],
                "object_base": [28, 125],
                "tabletop": [26, 128],
            },
            "52": {
                "head": [83, 48],
                "right_shoulder": [66, 74],
                "right_elbow": [54, 100],
                "right_wrist": [38, 107],
                "left_shoulder": [95, 80],
                "left_elbow": [89, 111],
                "left_wrist": [63, 129],
                "object_center": [29, 103],
                "object_base": [29, 119],
                "tabletop": [26, 128],
            },
            "56": {
                "head": [83, 48],
                "right_shoulder": [66, 74],
                "right_elbow": [53, 99],
                "right_wrist": [37, 100],
                "left_shoulder": [95, 80],
                "left_elbow": [89, 111],
                "left_wrist": [63, 129],
                "object_center": [28, 97],
                "object_base": [28, 113],
                "tabletop": [26, 128],
            },
            "60": {
                "head": [83, 48],
                "right_shoulder": [66, 74],
                "right_elbow": [51, 98],
                "right_wrist": [35, 98],
                "left_shoulder": [95, 80],
                "left_elbow": [89, 111],
                "left_wrist": [63, 129],
                "object_center": [26, 94],
                "object_base": [26, 110],
                "tabletop": [26, 128],
            },
        },
    },
    "floor_hinge": {
        "clip": "chr_interact_pickup",
        "source": "xrf",
        "crop": [60, 32, 240, 320],
        "scale": 1,
        "uncertainty": 11,
        "view": "Three-quarter view facing down and screen right. Right arm nearest camera. Far arm hidden at bottom. Right foot leads. Shoulder and pelvis are garment silhouette estimates, object_center on soft black cap.",
        "samples": {
            "0": {
                "head": [132, 62],
                "upper_center": [125, 94],
                "pelvis": [125, 162],
                "right_shoulder": [112, 94],
                "right_elbow": [108, 131],
                "right_wrist": [113, 157],
                "right_knee": [115, 201],
                "right_ankle": [108, 238],
                "left_knee": [133, 198],
                "left_ankle": [127, 236],
                "object_center": [151, 284],
            },
            "35": {
                "head": [150, 73],
                "upper_center": [131, 97],
                "pelvis": [125, 164],
                "right_shoulder": [119, 101],
                "right_elbow": [110, 134],
                "right_wrist": [114, 169],
                "right_knee": [124, 206],
                "right_ankle": [119, 247],
                "left_knee": [134, 201],
                "left_ankle": [131, 235],
                "object_center": [151, 284],
            },
            "42": {
                "head": [165, 110],
                "upper_center": [144, 117],
                "pelvis": [118, 164],
                "right_shoulder": [138, 125],
                "right_elbow": [124, 167],
                "right_wrist": [124, 201],
                "right_knee": [124, 208],
                "right_ankle": [119, 247],
                "object_center": [151, 284],
            },
            "49": {
                "head": [171, 145],
                "upper_center": [145, 141],
                "pelvis": [112, 163],
                "right_shoulder": [143, 151],
                "right_elbow": [131, 191],
                "right_wrist": [135, 233],
                "right_knee": [127, 209],
                "right_ankle": [119, 247],
                "object_center": [151, 284],
            },
            "54": {
                "head": [173, 156],
                "upper_center": [146, 146],
                "pelvis": [111, 163],
                "right_shoulder": [142, 156],
                "right_elbow": [134, 201],
                "right_wrist": [139, 246],
                "right_knee": [127, 209],
                "right_ankle": [119, 247],
                "object_center": [151, 284],
            },
            "61": {
                "head": [173, 156],
                "upper_center": [146, 146],
                "pelvis": [111, 163],
                "right_shoulder": [142, 156],
                "right_elbow": [134, 201],
                "right_wrist": [139, 249],
                "right_knee": [127, 209],
                "right_ankle": [119, 247],
                "object_center": [151, 284],
            },
            "64": {
                "head": [172, 151],
                "upper_center": [146, 141],
                "pelvis": [111, 163],
                "right_shoulder": [142, 151],
                "right_elbow": [134, 198],
                "right_wrist": [141, 243],
                "right_knee": [127, 209],
                "right_ankle": [119, 247],
                "object_center": [147, 278],
            },
            "67": {
                "head": [170, 135],
                "upper_center": [144, 132],
                "pelvis": [112, 163],
                "right_shoulder": [141, 145],
                "right_elbow": [135, 191],
                "right_wrist": [139, 230],
                "right_knee": [127, 209],
                "right_ankle": [119, 247],
                "object_center": [141, 265],
            },
            "71": {
                "head": [166, 111],
                "upper_center": [142, 116],
                "pelvis": [114, 163],
                "right_shoulder": [135, 123],
                "right_elbow": [125, 168],
                "right_wrist": [134, 208],
                "right_knee": [126, 209],
                "right_ankle": [119, 247],
                "object_center": [139, 239],
            },
            "78": {
                "head": [150, 72],
                "upper_center": [134, 98],
                "pelvis": [122, 162],
                "right_shoulder": [123, 104],
                "right_elbow": [111, 146],
                "right_wrist": [130, 172],
                "right_knee": [125, 207],
                "right_ankle": [119, 247],
                "left_knee": [133, 202],
                "left_ankle": [131, 234],
                "object_center": [141, 196],
            },
            "86": {
                "head": [139, 63],
                "upper_center": [128, 95],
                "pelvis": [125, 161],
                "right_shoulder": [115, 95],
                "right_elbow": [109, 131],
                "right_wrist": [132, 147],
                "right_knee": [119, 202],
                "right_ankle": [112, 244],
                "left_knee": [134, 200],
                "left_ankle": [132, 234],
                "object_center": [149, 155],
            },
            "112": {
                "head": [123, 62],
                "upper_center": [118, 94],
                "pelvis": [119, 161],
                "right_shoulder": [106, 95],
                "right_elbow": [104, 131],
                "right_wrist": [103, 157],
                "right_knee": [104, 201],
                "right_ankle": [103, 236],
                "left_knee": [127, 198],
                "left_ankle": [123, 231],
                "object_center": [107, 184],
            },
        },
    },
    "low_reach": {
        "clip": "chr_pickup_kneeling",
        "source": "beach",
        "crop": [700, 160, 400, 480],
        "scale": 0.84,
        "uncertainty": 22,
        "view": "Frontal outdoor view. Right knee low, boot partly visible below. Sand contact of that knee uncertain. Left knee high and open. White litter at inner edge of left foot disappears behind right glove. Blue bag obscures pelvis and hand. Cuff positions approximate wrist centers. Visible item annotated until occluded. Bag edge annotated at grasp.",
        "samples": {
            "589": {
                "head": [177, 74],
                "upper_center": [181, 115],
                "right_shoulder": [121, 122],
                "right_elbow": [96, 162],
                "right_wrist": [92, 174],
                "left_shoulder": [229, 112],
                "left_elbow": [253, 163],
                "left_wrist": [231, 174],
                "right_knee": [176, 266],
                "right_ankle": [165, 304],
                "left_knee": [282, 207],
                "left_ankle": [248, 305],
                "object_center": [228, 349],
                "bag_edge": [202, 160],
            },
            "595": {
                "head": [176, 86],
                "upper_center": [183, 126],
                "right_shoulder": [131, 130],
                "right_wrist": [174, 259],
                "left_shoulder": [233, 126],
                "left_elbow": [251, 172],
                "left_wrist": [230, 185],
                "right_knee": [190, 270],
                "right_ankle": [171, 304],
                "left_knee": [286, 209],
                "left_ankle": [248, 305],
                "object_center": [228, 349],
                "bag_edge": [195, 175],
            },
            "599": {
                "head": [172, 99],
                "upper_center": [181, 132],
                "right_shoulder": [146, 135],
                "right_wrist": [206, 320],
                "left_shoulder": [240, 130],
                "left_elbow": [265, 180],
                "left_wrist": [225, 201],
                "right_knee": [214, 274],
                "right_ankle": [171, 304],
                "left_knee": [297, 212],
                "left_ankle": [248, 305],
                "bag_edge": [195, 184],
            },
            "601": {
                "head": [172, 99],
                "upper_center": [181, 132],
                "right_shoulder": [154, 142],
                "right_wrist": [210, 324],
                "left_shoulder": [240, 130],
                "left_elbow": [265, 180],
                "left_wrist": [225, 201],
                "right_knee": [218, 277],
                "right_ankle": [171, 304],
                "left_knee": [297, 212],
                "left_ankle": [248, 305],
                "bag_edge": [195, 190],
            },
            "603": {
                "head": [172, 99],
                "upper_center": [181, 132],
                "right_shoulder": [154, 142],
                "right_wrist": [201, 320],
                "left_shoulder": [240, 130],
                "left_elbow": [265, 180],
                "left_wrist": [225, 201],
                "right_knee": [218, 277],
                "right_ankle": [171, 304],
                "left_knee": [297, 212],
                "left_ankle": [248, 305],
                "bag_edge": [195, 190],
            },
            "605": {
                "head": [172, 99],
                "upper_center": [181, 132],
                "right_shoulder": [151, 142],
                "right_wrist": [183, 313],
                "left_shoulder": [240, 130],
                "left_elbow": [265, 180],
                "left_wrist": [225, 201],
                "right_knee": [218, 277],
                "right_ankle": [171, 304],
                "left_knee": [297, 212],
                "left_ankle": [248, 305],
                "bag_edge": [195, 190],
            },
            "607": {
                "head": [169, 92],
                "upper_center": [181, 129],
                "right_shoulder": [134, 131],
                "right_wrist": [165, 292],
                "left_shoulder": [238, 126],
                "left_elbow": [256, 176],
                "left_wrist": [225, 201],
                "right_knee": [210, 274],
                "right_ankle": [171, 304],
                "left_knee": [296, 210],
                "left_ankle": [248, 305],
                "bag_edge": [191, 191],
            },
            "609": {
                "head": [172, 88],
                "upper_center": [180, 121],
                "right_shoulder": [136, 126],
                "left_shoulder": [235, 119],
                "left_elbow": [255, 175],
                "left_wrist": [220, 201],
                "right_knee": [206, 272],
                "right_ankle": [171, 304],
                "left_knee": [290, 209],
                "left_ankle": [248, 305],
                "bag_edge": [189, 184],
            },
            "615": {
                "head": [173, 78],
                "upper_center": [179, 114],
                "right_shoulder": [123, 121],
                "left_shoulder": [228, 116],
                "left_elbow": [241, 168],
                "left_wrist": [192, 183],
                "right_knee": [182, 266],
                "right_ankle": [165, 304],
                "left_knee": [277, 208],
                "left_ankle": [248, 305],
                "bag_edge": [168, 154],
            },
        },
    },
    "present_rgb": {
        "source": "hoh",
        "clip": "chr_coop_pass_drink_a",
        "crop": [746, 0, 100, 100],
        "scale": 2,
        "uncertainty": 6,
        "view": "Same time as side inset. Top right oblique RGB, reversed screen order. Giver faces left. Receiver reaches toward screen right. Occluded wrists approximated at visible sleeve edge. Chairs and table block legs.",
        "samples": {
            "44": {
                "head": [83, 48],
                "right_shoulder": [66, 74],
                "right_elbow": [54, 100],
                "right_wrist": [38, 117],
                "left_shoulder": [95, 80],
                "left_elbow": [89, 111],
                "left_wrist": [63, 129],
                "object_center": [28, 113],
            },
            "70": {
                "head": [87, 46],
                "right_shoulder": [61, 73],
                "right_elbow": [48, 88],
                "right_wrist": [37, 94],
                "left_shoulder": [97, 78],
                "left_elbow": [88, 111],
                "left_wrist": [63, 129],
                "object_center": [22, 92],
            },
            "87": {
                "head": [87, 46],
                "right_shoulder": [61, 73],
                "right_elbow": [48, 88],
                "right_wrist": [37, 94],
                "left_shoulder": [97, 78],
                "left_elbow": [88, 111],
                "left_wrist": [63, 129],
                "object_center": [22, 92],
            },
            "128": {
                "head": [87, 46],
                "right_shoulder": [61, 73],
                "right_elbow": [48, 88],
                "right_wrist": [37, 94],
                "left_shoulder": [97, 78],
                "left_elbow": [88, 111],
                "left_wrist": [63, 129],
                "object_center": [22, 92],
            },
            "136": {
                "head": [87, 46],
                "right_shoulder": [61, 73],
                "right_elbow": [48, 95],
                "right_wrist": [37, 101],
                "left_shoulder": [97, 78],
                "left_elbow": [88, 111],
                "left_wrist": [63, 129],
                "object_center": [17, 94],
            },
            "160": {
                "head": [71, 48],
                "right_shoulder": [57, 75],
                "right_elbow": [49, 104],
                "right_wrist": [43, 119],
                "left_shoulder": [93, 79],
                "left_elbow": [88, 111],
                "left_wrist": [63, 129],
                "object_center": [16, 109],
            },
        },
    },
    "receive_rgb": {
        "source": "hoh",
        "clip": "chr_coop_pass_drink_b",
        "crop": [670, 0, 96, 100],
        "scale": 2,
        "uncertainty": 6,
        "view": "Same time as side inset. Top right oblique RGB, reversed screen order. Giver faces left. Receiver reaches toward screen right. Occluded wrists approximated at visible sleeve edge. Chairs and table block legs.",
        "samples": {
            "44": {
                "head": [77, 75],
                "right_shoulder": [93, 127],
                "right_elbow": [127, 185],
                "right_wrist": [158, 164],
                "object_center": [180, 113],
            },
            "70": {
                "head": [77, 75],
                "right_shoulder": [93, 127],
                "right_elbow": [134, 172],
                "right_wrist": [153, 125],
                "object_center": [174, 92],
            },
            "87": {
                "head": [77, 75],
                "right_shoulder": [93, 127],
                "right_elbow": [134, 146],
                "right_wrist": [157, 96],
                "object_center": [174, 92],
            },
            "128": {
                "head": [77, 75],
                "right_shoulder": [93, 127],
                "right_elbow": [134, 146],
                "right_wrist": [157, 96],
                "object_center": [174, 92],
            },
            "136": {
                "head": [77, 75],
                "right_shoulder": [93, 127],
                "right_elbow": [134, 149],
                "right_wrist": [153, 104],
                "object_center": [169, 94],
            },
            "160": {
                "head": [77, 75],
                "right_shoulder": [93, 127],
                "right_elbow": [135, 156],
                "right_wrist": [155, 120],
                "object_center": [168, 109],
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
    ("right_wrist", "left_wrist"),
    ("right_wrist", "object_center"),
    ("left_wrist", "object_center"),
    ("object_center", "object_base"),
    ("object_base", "tabletop"),
    ("left_wrist", "bag_edge"),
    ("right_knee", "left_knee"),
]
for side in ("left", "right"):
    SEGMENTS.extend(
        [
            (side + "_shoulder", side + "_elbow"),
            (side + "_elbow", side + "_wrist"),
            (side + "_shoulder", side + "_wrist"),
            (side + "_knee", side + "_ankle"),
            ("pelvis", side + "_knee"),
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
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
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
            select,
            "-fps_mode",
            "passthrough",
            "-frames:v",
            str(len(ids)),
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    frames = np.frombuffer(data, np.uint8).reshape(len(ids), height, w, 3)
    return dict(zip(ids, frames)), dict(
        url=url,
        frames=ids,
        fps=fps,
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


def observations(meta, frames, solver):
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
        if w < 220:
            crop = cv2.resize(crop, (w * 2, height * 2), interpolation=cv2.INTER_LINEAR)
        scale = 2 if w < 220 else 1

        def check_pose(flipped):
            return {
                k: np.array([x, y]) + p / scale
                for k, p in detect(solver, crop, np.zeros(2), flipped).items()
            }

        direct = check_pose(False)
        mirror = check_pose(True)
        coords = {
            k: np.rint(np.array(v) / meta["scale"] + [x, y]).astype(int)
            for k, v in marks.items()
        }
        row = dict(
            frame=i,
            seconds=round(i / fps, 4),
            points={},
            segments={},
            occluded_out_of_frame_or_unresolved=[k for k in BODY if k not in marks],
        )
        for k, p in coords.items():
            h.check(x <= p[0] <= x + w and y <= p[1] <= y + height, "Check annotation")
            entry = dict(
                xy=p.tolist(),
                screen="left" if p[0] < width / 2 else "right",
                visibility="silhouette estimate" if k in BODY else "visible region",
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
    with open(h.BASE / "motion429/all-actions.csv", encoding="utf-8-sig") as f:
        rows = {
            r["clip"]: r
            for r in csv.DictReader(f)
            if r["clip"] in {m["clip"] for m in MARKS.values()}
        }
    trials = json.loads((h.BASE / "motion429/expansion/trial.json").read_bytes())
    expansion = {r["clip"]: r for r in trials if r["clip"] in rows}
    raw, d, arr = read(h.SRC / "amemori_sumiha.glb")
    h.check(hashlib.sha256(raw).hexdigest() == h.MODEL, "428 changed")
    legacy = {a["name"]: a for a in d["animations"] if a["name"] in rows}
    h.check(
        set(legacy) == set(rows) - set(expansion) == {"chr_interact_pickup"},
        "Roster mismatch",
    )
    output = {}
    for name, r in rows.items():
        entry = {
            k: r[k]
            for k in ["task", "source", "original_take", "license", "hand_by_mode"]
        }
        if name in legacy:
            c = legacy[name]
            t = arr(c["samplers"][0]["input"]).reshape(-1)
            entry.update(
                keys=len(t),
                seconds=float(t[-1]),
                modes=json.loads(r["event_by_mode"]),
                layer="428",
            )
        else:
            entry.update(layer="expansion candidate", **expansion[name])
        output[name] = entry
    return output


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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. HOH uses a multi-panel recording. Screen refers to the full frame. Per-view screen directions are specified separately.",
        check="Direct and mirrored detection with corrected left/right identity. Require one candidate, visible and present >=.65 inside crop. Delta in native pixels. Null means unavailable. No inferred points added for occlusions. Both passes use the same detector and are correlated.",
    )
    with mp.tasks.vision.PoseLandmarker.create_from_options(options) as solver:
        for src in VIDEO:
            frames, source = decode(src)
            out["sources"][src] = source
            for name, meta in MARKS.items():
                if meta["source"] != src:
                    continue
                data = observations(meta, frames, solver)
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
    h.check(set(out["catalog"]) == set(out["events"]), "Missing event")

    def pair(clip, index=0):
        return {
            r["frame"]: r["points"]["object_center"]["xy"]
            for r in out["events"]["chr_coop_pass_drink_" + clip][index]["observations"]
        }

    h.check(pair("a") == pair("b"), "Shared container shifted")
    h.check(pair("a", 1) == pair("b", 1), "Shared RGB container shifted")
    out["paired_container"] = {"side": pair("a"), "upper_right_rgb": pair("a", 1)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "landmarks.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf8"
    )
    print(len(checks), sum(checks))


if __name__ == "__main__":
    run()
