"""Sparse manual two-handed great sword observations checked against in-memory pose landmarks."""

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

OUT = h.BASE / "motion588"
VIDEO = {
    "video_218": [
        "https://img.gamewith.jp/common_movies/ec3d5349e2c13b7e96f21d133b931fd7.mp4",
        576,
        324,
        59.99100899100899,
    ],
    "video_36": [
        "https://img.gamewith.jp/common_movies/e5c286d20e09af7104540f995f7ec572.mp4",
        1280,
        720,
        29.97002997002997,
    ],
    "video_115": [
        "https://img.gamewith.jp/common_movies/c7bbe62a7dc4e83298a48041b646b526.mp4",
        1280,
        720,
        30,
    ],
}
MARKS = {
    "shoulder_set": {
        "clip": "chr_wpn_sword_2h_idle",
        "source": "video_218",
        "crop": [114, 0, 436, 324],
        "scale": 0.77,
        "uncertainty": 13,
        "grade": "B",
        "title": "Nioh 3 | odachi starting guard",
        "view": "Rear view. Stationary open base, head into practice space. High grip at right shoulder, exposed blade rises screen right. Red on spine is separate gear.",
        "limit": "Armor obscures knees. Left fingers and far side of grip unresolved. No visible opponent.",
        "page": "https://gamewith.jp/nioh3/542919",
        "interval": [0, 4, 8, 12, 16, 20, 23, 25],
        "samples": {
            "0": {
                "head": [122, 76],
                "upper_center": [127, 106],
                "pelvis": [133, 150],
                "left_shoulder": [99, 109],
                "right_shoulder": [147, 99],
                "right_elbow": [163, 111],
                "grip_area": [139, 85],
                "tool_end": [302, 24],
                "left_ankle": [87, 222],
                "right_ankle": [188, 231],
            },
            "4": {
                "head": [121, 76],
                "upper_center": [127, 107],
                "pelvis": [132, 150],
                "left_shoulder": [99, 109],
                "right_shoulder": [146, 98],
                "right_elbow": [162, 110],
                "grip_area": [139, 85],
                "tool_end": [300, 22],
                "left_ankle": [87, 222],
                "right_ankle": [188, 231],
            },
            "8": {
                "head": [121, 76],
                "upper_center": [126, 106],
                "pelvis": [132, 151],
                "left_shoulder": [99, 109],
                "right_shoulder": [147, 98],
                "right_elbow": [162, 110],
                "grip_area": [139, 85],
                "tool_end": [298, 22],
                "left_ankle": [87, 222],
                "right_ankle": [188, 231],
            },
            "12": {
                "head": [120, 76],
                "upper_center": [126, 106],
                "pelvis": [132, 151],
                "left_shoulder": [99, 109],
                "right_shoulder": [146, 98],
                "right_elbow": [162, 109],
                "grip_area": [139, 85],
                "tool_end": [295, 23],
                "left_ankle": [87, 222],
                "right_ankle": [188, 231],
            },
            "16": {
                "head": [121, 76],
                "upper_center": [127, 106],
                "pelvis": [132, 151],
                "left_shoulder": [99, 109],
                "right_shoulder": [146, 98],
                "right_elbow": [161, 109],
                "grip_area": [139, 85],
                "tool_end": [294, 23],
                "left_ankle": [87, 222],
                "right_ankle": [188, 231],
            },
            "20": {
                "head": [120, 75],
                "upper_center": [126, 106],
                "pelvis": [132, 150],
                "left_shoulder": [98, 107],
                "right_shoulder": [145, 97],
                "right_elbow": [162, 109],
                "grip_area": [138, 84],
                "tool_end": [295, 21],
                "left_ankle": [87, 222],
                "right_ankle": [188, 231],
            },
            "23": {
                "head": [120, 75],
                "upper_center": [126, 106],
                "pelvis": [132, 150],
                "left_shoulder": [98, 107],
                "right_shoulder": [145, 97],
                "right_elbow": [162, 109],
                "grip_area": [138, 84],
                "tool_end": [295, 20],
                "left_ankle": [87, 222],
                "right_ankle": [188, 231],
            },
            "25": {
                "head": [121, 75],
                "upper_center": [126, 106],
                "pelvis": [132, 150],
                "left_shoulder": [98, 108],
                "right_shoulder": [146, 97],
                "right_elbow": [163, 109],
                "grip_area": [139, 84],
                "tool_end": [295, 19],
                "left_ankle": [87, 222],
                "right_ankle": [188, 231],
            },
        },
    },
    "advance_cut": {
        "clip": "chr_atk_sword_2h_dash",
        "source": "video_36",
        "crop": [300, 120, 710, 540],
        "scale": 0.5,
        "uncertainty": 20,
        "grade": "B",
        "title": "Monster Hunter Wilds | great sword approach and vertical interception",
        "view": "Rear. Hunter closes into the monster lane while drawing, arches under a high blade, then folds into a low follow-through. Monster also closes. Face center recorded as target proxy. Dust starts about f32.",
        "limit": "Approach combines draw and footwork, not a named dash. Final root distance indeterminate. Blade base clear but milling effects obscure contact and knees. No source timing transferred.",
        "page": "https://gamewith.jp/mhwilds/461256",
        "interval": [0, 6, 11, 16, 20, 24, 27, 29, 31, 33, 34, 35, 36, 38, 43, 50],
        "samples": {
            "0": {
                "head": [117, 165],
                "upper_center": [129, 188],
                "pelvis": [146, 224],
                "left_shoulder": [115, 180],
                "left_elbow": [116, 211],
                "grip_area": [147, 156],
                "tool_end": [124, 239],
                "target": [38, 141],
            },
            "6": {
                "head": [147, 163],
                "upper_center": [154, 183],
                "pelvis": [153, 214],
                "left_shoulder": [132, 171],
                "left_elbow": [121, 194],
                "right_shoulder": [170, 175],
                "right_elbow": [181, 192],
                "grip_area": [189, 155],
                "tool_end": [88, 229],
                "target": [74, 131],
            },
            "11": {
                "head": [155, 164],
                "upper_center": [155, 181],
                "pelvis": [160, 211],
                "left_shoulder": [139, 171],
                "left_elbow": [124, 191],
                "right_shoulder": [171, 178],
                "right_elbow": [182, 199],
                "grip_area": [191, 158],
                "tool_end": [87, 206],
                "target": [102, 134],
            },
            "16": {
                "head": [157, 161],
                "upper_center": [160, 183],
                "pelvis": [161, 216],
                "left_shoulder": [140, 170],
                "right_shoulder": [179, 170],
                "right_elbow": [192, 187],
                "grip_area": [188, 159],
                "tool_end": [83, 252],
                "target": [153, 104],
            },
            "20": {
                "head": [151, 159],
                "upper_center": [164, 186],
                "pelvis": [171, 215],
                "right_shoulder": [181, 171],
                "right_elbow": [188, 189],
                "grip_area": [186, 149],
                "target": [235, 100],
            },
            "24": {
                "head": [154, 154],
                "upper_center": [166, 179],
                "pelvis": [177, 215],
                "right_shoulder": [182, 164],
                "right_elbow": [192, 180],
                "grip_area": [181, 143],
                "target": [306, 130],
            },
            "27": {
                "head": [159, 163],
                "upper_center": [177, 182],
                "pelvis": [191, 218],
                "left_shoulder": [155, 181],
                "right_shoulder": [182, 161],
                "right_elbow": [192, 177],
                "grip_area": [193, 154],
                "tool_end": [208, 49],
                "target": [338, 167],
            },
            "29": {
                "head": [161, 172],
                "upper_center": [180, 194],
                "pelvis": [190, 223],
                "left_shoulder": [155, 187],
                "right_shoulder": [187, 177],
                "grip_area": [194, 159],
                "tool_end": [217, 28],
                "target": [321, 187],
            },
            "31": {
                "head": [161, 171],
                "upper_center": [176, 193],
                "pelvis": [194, 224],
                "left_shoulder": [153, 189],
                "right_shoulder": [186, 177],
                "grip_area": [192, 161],
                "tool_end": [218, 23],
                "target": [300, 179],
            },
            "33": {
                "head": [158, 188],
                "upper_center": [176, 199],
                "pelvis": [190, 228],
                "left_shoulder": [153, 196],
                "right_shoulder": [182, 186],
                "grip_area": [161, 167],
                "tool_end": [165, 34],
                "target": [304, 178],
            },
            "34": {
                "head": [147, 200],
                "upper_center": [168, 210],
                "pelvis": [192, 233],
                "left_shoulder": [145, 210],
                "right_shoulder": [175, 203],
                "grip_area": [151, 183],
                "tool_end": [142, 63],
                "target": [302, 183],
            },
            "35": {
                "head": [141, 225],
                "upper_center": [162, 226],
                "pelvis": [190, 241],
                "right_shoulder": [164, 221],
                "grip_area": [129, 214],
                "tool_end": [110, 173],
                "target": [295, 180],
            },
            "36": {
                "head": [141, 245],
                "upper_center": [165, 234],
                "pelvis": [196, 250],
                "right_shoulder": [165, 229],
                "target": [281, 173],
            },
            "38": {
                "head": [149, 246],
                "upper_center": [168, 237],
                "pelvis": [196, 249],
                "right_shoulder": [163, 234],
                "target": [287, 143],
            },
            "43": {
                "head": [146, 243],
                "upper_center": [163, 232],
                "pelvis": [198, 242],
                "left_shoulder": [143, 235],
                "right_shoulder": [165, 234],
                "target": [290, 98],
            },
            "50": {
                "head": [160, 221],
                "upper_center": [177, 215],
                "pelvis": [199, 237],
                "left_shoulder": [153, 221],
                "left_elbow": [165, 238],
                "right_shoulder": [193, 215],
                "grip_area": [129, 227],
                "tool_end": [43, 187],
                "target": [315, 141],
            },
        },
    },
    "blade_ready": {
        "clip": "chr_wpn_sword_2h_idle",
        "source": "video_115",
        "crop": [300, 170, 520, 530],
        "scale": 0.52,
        "uncertainty": 15,
        "grade": "C",
        "title": "Monster Hunter Rise | pre-charge guard",
        "view": "Rear oblique. Tall blade in front of the torso leans to screen left near the forward target. At f2 charge starts.",
        "limit": "First two samples only anchor silhouette. Remaining frames mark the transition out. Hidden hand under cape. Not idle duration.",
        "page": "https://gamewith.jp/mhrize/article/show/245689",
        "interval": [0, 1, 2, 3, 4],
        "samples": {
            "0": {
                "head": [169, 143],
                "upper_center": [163, 165],
                "pelvis": [166, 196],
                "near_shoulder": [159, 158],
                "near_elbow": [151, 182],
                "grip_area": [149, 161],
                "tool_end": [114, 56],
                "near_ankle": [175, 233],
                "target": [61, 77],
            },
            "1": {
                "head": [169, 143],
                "upper_center": [163, 165],
                "pelvis": [166, 196],
                "near_shoulder": [159, 158],
                "near_elbow": [151, 182],
                "grip_area": [149, 161],
                "tool_end": [114, 56],
                "near_ankle": [175, 233],
                "target": [61, 77],
            },
            "2": {
                "head": [168, 143],
                "upper_center": [161, 165],
                "pelvis": [165, 196],
                "near_shoulder": [157, 158],
                "near_elbow": [150, 182],
                "grip_area": [147, 161],
                "tool_end": [114, 56],
                "near_ankle": [175, 233],
                "target": [61, 77],
            },
            "3": {
                "head": [164, 143],
                "upper_center": [160, 165],
                "pelvis": [165, 195],
                "near_shoulder": [155, 158],
                "near_elbow": [149, 182],
                "grip_area": [145, 161],
                "tool_end": [129, 58],
                "near_ankle": [172, 233],
                "target": [61, 77],
            },
            "4": {
                "head": [162, 143],
                "upper_center": [159, 165],
                "pelvis": [164, 196],
                "near_shoulder": [154, 158],
                "near_elbow": [148, 182],
                "grip_area": [151, 160],
                "tool_end": [161, 68],
                "near_ankle": [169, 233],
                "target": [61, 77],
            },
        },
    },
    "weight_shift": {
        "clip": "chr_atk_sword_2h_dash",
        "source": "video_115",
        "crop": [300, 170, 520, 530],
        "scale": 0.52,
        "uncertainty": 20,
        "grade": "B",
        "title": "Monster Hunter Rise | advancing first contact of charged combo",
        "view": "Outside view toward training target screen left. Rear extension and leading knee flexion as blade accelerates from overhead. Contact flash f142. No second strike used.",
        "limit": "Weight transfer support only. Different charged skill, no claim it identifies a unique dash. Cape and flash mask elbows and planting.",
        "page": "https://gamewith.jp/mhrize/article/show/245689",
        "interval": [133, 136, 139, 142, 144, 146],
        "samples": {
            "133": {
                "head": [168, 156],
                "upper_center": [167, 179],
                "pelvis": [176, 204],
                "near_shoulder": [158, 171],
                "near_elbow": [157, 189],
                "grip_area": [159, 195],
                "near_knee": [192, 212],
                "near_ankle": [175, 239],
                "target": [143, 75],
            },
            "136": {
                "head": [156, 140],
                "upper_center": [167, 163],
                "pelvis": [178, 198],
                "near_shoulder": [169, 154],
                "grip_area": [180, 137],
                "target": [143, 75],
            },
            "139": {
                "head": [137, 155],
                "upper_center": [157, 166],
                "pelvis": [184, 189],
                "near_shoulder": [149, 165],
                "near_elbow": [130, 175],
                "grip_area": [121, 165],
                "tool_end": [227, 4],
                "far_ankle": [206, 222],
                "target": [143, 75],
            },
            "142": {
                "head": [135, 162],
                "upper_center": [159, 167],
                "pelvis": [180, 183],
                "near_shoulder": [151, 168],
                "near_elbow": [139, 184],
                "grip_area": [126, 186],
                "near_knee": [169, 198],
                "near_ankle": [176, 220],
                "far_ankle": [214, 217],
                "target": [143, 75],
            },
            "144": {
                "head": [130, 163],
                "upper_center": [151, 165],
                "pelvis": [180, 179],
                "near_shoulder": [149, 165],
                "near_elbow": [137, 182],
                "grip_area": [122, 183],
                "near_knee": [167, 198],
                "near_ankle": [181, 222],
                "far_ankle": [221, 208],
                "target": [143, 75],
            },
            "146": {
                "head": [127, 160],
                "upper_center": [151, 153],
                "pelvis": [178, 154],
                "near_shoulder": [141, 160],
                "near_elbow": [145, 177],
                "grip_area": [121, 179],
                "near_knee": [131, 193],
                "near_ankle": [122, 227],
                "far_ankle": [203, 214],
                "target": [143, 75],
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
    groups = ("sword_2h",)
    prefixes = ("chr_wpn_sword_2h_idle", "chr_atk_sword_2h_dash")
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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Near and far are projection groups with uncertain side, reassessed per frame. A grip region does not establish wrist twist, side or finger shape. Tool end marks the visible blade tip. No recovered depth or ground displacement.",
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
