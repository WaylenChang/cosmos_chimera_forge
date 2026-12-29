"""Sparse manual fishing observations checked against in-memory pose landmarks."""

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

OUT = h.BASE / "motion451"
VIDEO = {
    "mh": (
        "https://img.gamewith.jp/common_movies/bfba16277274ab025f64141bd84a7ae1.mp4",
        1024,
        576,
        60000 / 1001,
    ),
    "zelda": (
        "https://zelda.nintendo.com/links-awakening/assets/video/koholintIsland_fishingLoop.mp4",
        1920,
        1080,
        30000 / 1001,
    ),
}
MARKS = {
    "cast_back": {
        "source": "mh",
        "clip": "chr_fish_cast",
        "crop": [0, 36, 560, 540],
        "scale": 0.5857142857142857,
        "uncertainty": 13,
        "view": "Rear. The right arm sweeps up and back. Short dark segment is the butt above the hand in the backswing. A long pale rod extends to lower left. Hood and reel obscure the face. Feet outside the crop.",
        "samples": {
            "10": {
                "head": [149, 145],
                "upper_center": [150, 177],
                "right_shoulder": [172, 180],
                "right_elbow": [206, 182],
                "right_wrist": [250, 190],
                "left_shoulder": [121, 177],
                "left_elbow": [108, 198],
                "pelvis": [157, 244],
                "rod_base": [250, 190],
                "rod_sample": [319, 122],
            },
            "37": {
                "head": [147, 139],
                "upper_center": [151, 174],
                "right_shoulder": [151, 156],
                "right_elbow": [160, 135],
                "right_wrist": [153, 94],
                "pelvis": [154, 220],
                "rod_base": [153, 94],
                "rod_sample": [44, 122],
            },
            "47": {
                "head": [137, 131],
                "upper_center": [146, 168],
                "right_shoulder": [140, 157],
                "right_elbow": [155, 142],
                "right_wrist": [139, 100],
                "pelvis": [150, 221],
                "rod_base": [139, 100],
                "rod_sample": [20, 193],
            },
            "61": {
                "head": [139, 150],
                "upper_center": [143, 170],
                "right_shoulder": [155, 163],
                "right_elbow": [172, 140],
                "right_wrist": [135, 117],
                "left_shoulder": [119, 161],
                "left_elbow": [107, 188],
                "pelvis": [154, 237],
                "rod_base": [135, 117],
                "rod_sample": [88, 288],
            },
        },
    },
    "cast_forward": {
        "source": "mh",
        "clip": "chr_fish_cast",
        "crop": [0, 36, 560, 540],
        "scale": 0.6,
        "uncertainty": 14,
        "view": "Rear. Right arm foreshortens toward the water in front. The free left hand and sleeve remain below the elbow. Rod sample follows the long lever. Its endpoint leaves the upper boundary repeatedly.",
        "samples": {
            "66": {
                "head": [141, 141],
                "upper_center": [145, 177],
                "right_shoulder": [154, 179],
                "right_elbow": [189, 145],
                "right_wrist": [152, 121],
                "left_shoulder": [116, 174],
                "left_elbow": [104, 205],
                "left_wrist": [108, 223],
                "pelvis": [157, 242],
                "rod_base": [152, 121],
                "rod_sample": [110, 291],
            },
            "70": {
                "head": [139, 153],
                "upper_center": [144, 177],
                "right_shoulder": [160, 178],
                "right_elbow": [186, 151],
                "right_wrist": [177, 140],
                "left_shoulder": [113, 182],
                "left_elbow": [105, 207],
                "left_wrist": [109, 226],
                "pelvis": [147, 238],
                "rod_base": [177, 140],
                "rod_sample": [171, 76],
            },
            "72": {
                "head": [137, 153],
                "upper_center": [143, 177],
                "right_shoulder": [162, 177],
                "right_elbow": [184, 154],
                "right_wrist": [179, 140],
                "left_shoulder": [111, 181],
                "left_elbow": [104, 206],
                "left_wrist": [108, 226],
                "pelvis": [146, 237],
                "rod_base": [179, 141],
                "rod_sample": [171, 18],
            },
            "75": {
                "head": [132, 151],
                "upper_center": [142, 174],
                "right_shoulder": [165, 173],
                "right_elbow": [183, 159],
                "right_wrist": [188, 145],
                "left_shoulder": [126, 178],
                "left_elbow": [112, 211],
                "left_wrist": [109, 232],
                "pelvis": [147, 243],
                "rod_base": [188, 145],
                "rod_sample": [219, 77],
            },
            "95": {
                "head": [135, 152],
                "upper_center": [151, 179],
                "right_shoulder": [164, 178],
                "right_elbow": [179, 184],
                "right_wrist": [184, 172],
                "left_shoulder": [129, 172],
                "left_elbow": [126, 211],
                "left_wrist": [118, 252],
                "pelvis": [151, 245],
                "rod_base": [184, 172],
                "rod_sample": [215, 103],
            },
        },
    },
    "wait": {
        "source": "mh",
        "clip": "chr_fish_wait",
        "crop": [0, 116, 400, 460],
        "scale": 0.8,
        "uncertainty": 14,
        "view": "Rear over-shoulder. HUD partly covers the left shoulder. The right hand holds a short distance below the reel. The water is ahead and to screen right. The right forearm and handle partly overlap in projection. Legs cropped.",
        "samples": {
            "165": {
                "head": [180, 139],
                "upper_center": [180, 181],
                "right_shoulder": [220, 177],
                "right_elbow": [241, 207],
                "right_wrist": [245, 183],
                "left_shoulder": [140, 173],
                "left_elbow": [123, 214],
                "left_wrist": [127, 256],
                "pelvis": [179, 251],
                "rod_base": [245, 183],
                "rod_sample": [310, 52],
            },
            "199": {
                "head": [67, 124],
                "upper_center": [77, 188],
                "right_shoulder": [122, 184],
                "right_elbow": [138, 239],
                "right_wrist": [146, 228],
                "pelvis": [78, 301],
                "rod_base": [146, 228],
                "rod_sample": [244, 95],
            },
            "246": {
                "head": [75, 132],
                "upper_center": [81, 194],
                "right_shoulder": [130, 185],
                "right_elbow": [154, 250],
                "right_wrist": [184, 240],
                "pelvis": [75, 293],
                "rod_base": [184, 240],
                "rod_sample": [304, 92],
            },
            "275": {
                "head": [72, 123],
                "upper_center": [75, 188],
                "right_shoulder": [125, 180],
                "right_elbow": [130, 233],
                "pelvis": [73, 300],
                "rod_base": [129, 163],
                "rod_sample": [157, 53],
            },
            "328": {
                "head": [74, 126],
                "upper_center": [77, 186],
                "right_shoulder": [122, 180],
                "right_elbow": [137, 234],
                "right_wrist": [151, 227],
                "pelvis": [72, 304],
                "rod_base": [150, 229],
                "rod_sample": [244, 99],
            },
            "409": {
                "head": [73, 123],
                "upper_center": [74, 186],
                "right_shoulder": [128, 182],
                "right_elbow": [152, 247],
                "right_wrist": [173, 234],
                "pelvis": [75, 301],
                "rod_base": [173, 234],
                "rod_sample": [265, 49],
            },
        },
    },
    "reel": {
        "source": "mh",
        "clip": "chr_fish_reel",
        "crop": [0, 76, 460, 500],
        "scale": 0.8,
        "uncertainty": 16,
        "view": "Rear close-up. Lower body is outside the camera or under HUD. Reel and raised right hand overlap. A separate reel crank or an assisting left hand cannot be confirmed. The line itself is faint.",
        "samples": {
            "457": {
                "head": [99, 167],
                "upper_center": [102, 232],
                "right_shoulder": [130, 233],
                "right_elbow": [166, 283],
                "right_wrist": [172, 220],
                "reel": [164, 188],
                "rod_base": [173, 219],
                "rod_sample": [282, 10],
            },
            "503": {
                "head": [130, 230],
                "upper_center": [132, 272],
                "right_shoulder": [178, 282],
                "right_elbow": [194, 317],
                "pelvis": [136, 365],
                "rod_base": [199, 274],
                "rod_sample": [278, 88],
            },
            "542": {
                "head": [82, 200],
                "upper_center": [105, 234],
                "right_shoulder": [113, 217],
                "right_elbow": [176, 226],
                "right_wrist": [164, 197],
                "pelvis": [127, 304],
                "reel": [149, 188],
                "rod_base": [164, 196],
                "rod_sample": [161, 30],
            },
            "580": {
                "head": [100, 194],
                "upper_center": [111, 233],
                "right_shoulder": [136, 234],
                "right_elbow": [190, 264],
                "right_wrist": [198, 215],
                "reel": [185, 181],
                "rod_base": [198, 215],
                "rod_sample": [211, 4],
            },
            "633": {
                "head": [101, 207],
                "upper_center": [104, 239],
                "right_shoulder": [136, 227],
                "right_elbow": [180, 209],
                "pelvis": [119, 305],
                "rod_base": [66, 134],
                "rod_sample": [4, 10],
            },
            "683": {
                "head": [119, 197],
                "upper_center": [123, 235],
                "right_shoulder": [159, 234],
                "right_elbow": [209, 253],
                "pelvis": [136, 321],
                "rod_base": [171, 203],
                "rod_sample": [208, 9],
            },
        },
    },
    "catch": {
        "source": "mh",
        "clip": "chr_fish_catch",
        "crop": [88, 12, 720, 564],
        "scale": 0.5416666666666666,
        "uncertainty": 17,
        "view": "Camera wraps from rear to front. After the turn, the rod is on screen left in the anatomical right hand. The raised left grip on screen right is at the fish head. Exact line or lip attachment is hidden. Lower legs are cropped.",
        "samples": {
            "712": {
                "head": [104, 172],
                "upper_center": [133, 208],
                "right_shoulder": [150, 211],
                "right_elbow": [122, 258],
                "right_wrist": [119, 206],
                "pelvis": [151, 275],
                "rod_base": [120, 205],
                "rod_sample": [16, 127],
            },
            "742": {
                "head": [131, 168],
                "upper_center": [134, 207],
                "right_shoulder": [100, 207],
                "right_elbow": [96, 248],
                "right_wrist": [131, 250],
                "pelvis": [127, 276],
                "rod_base": [132, 249],
                "rod_sample": [165, 64],
                "fish": [291, 73],
            },
            "763": {
                "head": [157, 119],
                "upper_center": [149, 173],
                "right_shoulder": [128, 166],
                "right_elbow": [127, 206],
                "right_wrist": [181, 234],
                "left_shoulder": [172, 152],
                "left_wrist": [206, 105],
                "pelvis": [153, 262],
                "rod_base": [181, 234],
                "rod_sample": [352, 8],
                "fish": [260, 154],
            },
            "782": {
                "head": [154, 113],
                "upper_center": [151, 159],
                "right_shoulder": [112, 148],
                "right_elbow": [100, 218],
                "right_wrist": [156, 221],
                "left_shoulder": [184, 142],
                "left_elbow": [215, 121],
                "left_wrist": [231, 90],
                "pelvis": [150, 240],
                "rod_base": [157, 221],
                "rod_sample": [179, 14],
                "fish": [243, 172],
            },
            "818": {
                "head": [161, 96],
                "upper_center": [157, 152],
                "right_shoulder": [111, 146],
                "right_elbow": [89, 201],
                "right_wrist": [107, 225],
                "left_shoulder": [195, 127],
                "left_elbow": [234, 100],
                "left_wrist": [250, 49],
                "pelvis": [164, 236],
                "rod_base": [107, 226],
                "rod_sample": [36, 6],
                "fish": [260, 143],
            },
            "836": {
                "head": [164, 96],
                "upper_center": [156, 151],
                "right_shoulder": [109, 149],
                "right_elbow": [88, 199],
                "right_wrist": [102, 228],
                "left_shoulder": [198, 127],
                "left_elbow": [239, 101],
                "left_wrist": [253, 47],
                "pelvis": [163, 235],
                "rod_base": [104, 227],
                "rod_sample": [16, 6],
                "fish": [295, 164],
            },
        },
    },
    "z_reel": {
        "source": "zelda",
        "clip": "chr_fish_reel",
        "crop": [1240, 88, 640, 390],
        "scale": 0.675,
        "uncertainty": 10,
        "view": "Profile looking screen left. Small stylized avatar at right bank. Hands merge into a single grasp region. No side-specific elbow reconstruction. Fish remains in water at 2–30 and rises across the waterline about 41.",
        "samples": {
            "2": {
                "head": [328, 108],
                "upper_center": [310, 124],
                "pelvis": [302, 135],
                "hands": [296, 113],
                "rod_base": [296, 113],
                "rod_tip": [272, 64],
                "fish": [116, 182],
            },
            "30": {
                "head": [330, 110],
                "upper_center": [311, 124],
                "pelvis": [301, 135],
                "hands": [300, 114],
                "rod_base": [300, 114],
                "rod_tip": [270, 63],
                "fish": [153, 207],
            },
            "41": {
                "head": [329, 108],
                "upper_center": [311, 123],
                "pelvis": [302, 136],
                "hands": [299, 112],
                "rod_base": [299, 112],
                "rod_tip": [278, 58],
                "fish": [230, 133],
            },
        },
    },
    "z_catch": {
        "source": "zelda",
        "clip": "chr_fish_catch",
        "crop": [680, 140, 650, 480],
        "scale": 0.6,
        "uncertainty": 13,
        "view": "Front oblique zoom after surfacing, both hands near one riser. Fish suspended to screen left from a near-vertical line. Stylized hands overlap. The left and right wrist ordering is unresolved.",
        "samples": {
            "73": {
                "head": [295, 120],
                "upper_center": [294, 176],
                "pelvis": [297, 210],
                "hands": [282, 189],
                "rod_base": [282, 189],
                "rod_tip": [183, 107],
                "fish": [184, 215],
                "near_ankle": [310, 233],
            },
            "83": {
                "head": [237, 136],
                "upper_center": [239, 195],
                "pelvis": [240, 232],
                "hands": [222, 208],
                "rod_base": [222, 208],
                "rod_tip": [110, 120],
                "fish": [109, 247],
                "near_ankle": [252, 261],
            },
            "97": {
                "head": [237, 136],
                "upper_center": [239, 195],
                "pelvis": [240, 232],
                "hands": [222, 208],
                "rod_base": [222, 208],
                "rod_tip": [108, 120],
                "fish": [105, 247],
                "near_ankle": [252, 261],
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
    ("rod_base", "rod_sample"),
    ("rod_base", "rod_tip"),
    ("rod_tip", "fish"),
    ("left_wrist", "fish"),
    ("right_wrist", "left_wrist"),
    ("upper_center", "hands"),
]
for side in ("left", "right"):
    SEGMENTS.extend(
        [(side + "_shoulder", side + "_elbow"), (side + "_elbow", side + "_wrist")]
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
        direct = detect(solver, crop, np.array([x, y]))
        mirror = detect(solver, crop, np.array([x, y]), True)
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
            r["clip"]: r for r in csv.DictReader(f) if r["clip"].startswith("chr_fish_")
        }
    trials = json.loads((h.BASE / "motion429/expansion/trial.json").read_bytes())
    (catch,) = [r for r in trials if r["clip"] == "chr_fish_catch"]
    raw, d, arr = read(h.SRC / "amemori_sumiha.glb")
    h.check(hashlib.sha256(raw).hexdigest() == h.MODEL, "428 changed")
    legacy = {
        a["name"]: a for a in d["animations"] if a["name"].startswith("chr_fish_")
    }
    h.check(set(legacy) == set(rows) - {"chr_fish_catch"}, "Roster mismatch")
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
            entry.update(layer="L1 expansion candidate", **catch)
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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Rod sample marks a visible shaft segment towards the tip, not the fingertip or actual rod end.",
        check="Direct and mirrored detection with corrected left/right identity. Require one candidate, visible and present >=.65 inside crop. Delta in native pixels. Null means unavailable. No inferred points added for occlusions. Both passes use the same detector and are correlated.",
    )
    with mp.tasks.vision.PoseLandmarker.create_from_options(options) as solver:
        for src in ["zelda", "mh"]:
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
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "landmarks.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf8"
    )
    print(len(checks), sum(checks))


if __name__ == "__main__":
    run()
