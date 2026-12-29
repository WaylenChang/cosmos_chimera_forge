"""Sparse manual fantasy bowgun animation observations checked against in-memory pose landmarks."""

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

OUT = h.BASE / "motion473"
VIDEO = {
    "now": [
        "https://img.gamewith.jp/common_movies/1549ff18740feddec8868d1b4ba90dde.mp4",
        1080,
        1080,
        30,
    ],
    "near": [
        "https://img.gamewith.jp/common_movies/228df67c6c21aaafb2456b2a25cfe24b.mp4",
        720,
        900,
        30,
    ],
}
REPORT = {
    "scope": "Research only. No pose is copied to a model. Both examples are independent third-person game recordings in the same guide. No real equipment is studied. Timings are visible animation and UI cues, not combat logic.",
    "clip": "chr_reload_2h",
    "usage": "Expansion B2 only. Preserve its 82-key, 2.7 s slot for a potential original upright two-handed fantasy-prop action. No authorized gameplay event or weapon assignment exists yet. The nearest current contract is a hypothesis. No stage, animation or event added.",
    "priority": [
        {
            "game": "Zelda",
            "link": "https://media.nintendo.com/zelda/breath-of-the-wild/assets/ExplorersGuide.pdf",
            "finding": "No directly comparable two-hand heavy launcher refresh found in the relevant bow references.",
        },
        {
            "game": "Genshin Impact",
            "link": "https://gamewith.net/genshin-impact/article/show/41187",
            "inspected": [
                "https://img.gamewith.net/common_movies/23ebae3fd785b4bc84261f1db3b59b50.mp4",
                "https://img.gamewith.net/common_movies/30d5168a6ff04978c8b1bb7a266e8c4a.mp4",
            ],
            "finding": "Chevreuse elemental skill and hold examples show a short raised-game-prop effect followed by disappearance. No sustained hold, reposition and return event comparable to the proposed slot.",
        },
        {
            "game": "Monster Hunter Wilds",
            "link": "https://gamewith.jp/mhwilds/483978",
            "inspected": [
                "https://img.gamewith.jp/common_movies/73baab897f3651e704326199b5d6717e.mp4"
            ],
            "finding": "Heavy Bowgun accelerated reload after a clash. HUD changes near the end but the action is intertwined with a full-body combat displacement and dust. Not a clean standing example.",
        },
        {
            "game": "Monster Hunter Wilds",
            "link": "https://gamewith.jp/mhwilds/461269",
            "inspected": [
                "https://img.gamewith.jp/common_movies/d2b8840fffcfbe38b5899e41d1b603a2.mp4"
            ],
            "finding": "Step variant shows substantial traveling footwork. Excluded for this standing study.",
        },
        {
            "game": "Monster Hunter Now",
            "link": "https://gamewith.jp/monsterhunternow/article/show/484108",
            "inspected": [
                "https://img.gamewith.jp/common_movies/1549ff18740feddec8868d1b4ba90dde.mp4",
                "https://img.gamewith.jp/common_movies/228df67c6c21aaafb2456b2a25cfe24b.mp4",
            ],
            "finding": "Guide labels the sections reload and firing cycle. A two-handed fantasy bowgun remains visible throughout each selected interval, with a changing HUD, upper-body recovery and a visible foot stance in the first clip. Selected as a motion family. The specific model and weight class cannot be resolved from these examples alone.",
        },
        {
            "game": "Diablo IV and other games",
            "finding": "Not needed after two usable observations at Monster Hunter priority.",
        },
    ],
    "events": {
        "chr_reload_2h": {
            "page": "https://gamewith.jp/monsterhunternow/article/show/484108",
            "url": "https://img.gamewith.jp/common_movies/1549ff18740feddec8868d1b4ba90dde.mp4",
            "title": "Monster Hunter Now, GameWith heavy bowgun guide, reload segment",
            "window": [350, 386],
            "fps": 30,
            "orientation": "Avatar viewed from rear right, facing into scene and toward image right. Large moving game opponent in upper right, projected reticle near horizontal center. The character stays oriented to that area while the object swings across the silhouette. Its side profile shortens markedly on return. Screen angle is not the direction to the opponent.",
            "time_seconds": 12.1333,
            "anchor": 364,
            "event": "New HUD icons start to appear as the held form crosses the torso. A visual marker only.",
            "phases": [
                {
                    "frames": [350, 355],
                    "action": "Residual effect and raised posture with upper body slightly back. Treat as context only.",
                },
                {
                    "frames": [359, 364],
                    "action": "Right elbow flares out behind its shoulder in screen space. Head lowers, leading knee stays flexed and the silhouette broadens. The elongated object crosses the lower chest. Camera kicks, so absolute vertical movement is uncertain.",
                },
                {
                    "frames": [365, 371],
                    "action": "HUD changes visibly. Upper body still turned. Elbow returns inward, prop remains oblique and head tracks the opposing figure.",
                },
                {
                    "frames": [374, 386],
                    "action": "Shoulders return toward the distant character. Prop profile shortens until almost end-on. Hips remain between separated feet.",
                },
            ],
            "right": "Visible near shoulder, elbow and wrist outlines support an outward and inward arm excursion. Cuff coordinates are approximations.",
            "left": "Far hand partly obscured against prop and dark armor. Far elbow invisible. Sustained support is plausible but exact contacts are unproven.",
            "legs": "Near knee flexed and feet staggered throughout visible sequence. No large step is evident. Ground contact and weight distribution are unverified.",
            "supplement": {
                "page": "https://gamewith.jp/monsterhunternow/article/show/484108",
                "url": "https://img.gamewith.jp/common_movies/228df67c6c21aaafb2456b2a25cfe24b.mp4",
                "title": "Monster Hunter Now, GameWith heavy bowgun guide, cycling example",
                "window": [93, 133],
                "fps": 30,
                "phases": [
                    {
                        "frames": [93, 97],
                        "action": "Narrow rear posture, shoulder silhouette and foreground elbow distinct.",
                    },
                    {
                        "frames": [101, 110],
                        "action": "Right elbow swings rearward and outward, prop becomes broadside.",
                    },
                    {
                        "frames": [114, 118],
                        "action": "Tight camera loses near elbow. Far-side cuff and prop remain visible. HUD flashes.",
                    },
                    {
                        "frames": [122, 133],
                        "action": "Filled HUD by 122. Near arm returns forward by 129, broadside form becomes end-on. Stop before next visible attack.",
                    },
                ],
                "limits": "Different camera, equipment shape and encounter. Do not synchronize or triangulate.",
            },
            "limits": "No reliable individual finger, forearm roll, hand-part contact, moving-part travel, exact body yaw, far knee or support transfer data. The wide clip may illustrate a different bowgun class from the guide heading. Full-body placement and gestures require new bind-based design and actual AGC prop checks. Adjacent attack FX do not define a refill event.",
        }
    },
}
MARKS = {
    "actor": {
        "clip": "chr_reload_2h",
        "source": "now",
        "crop": [120, 340, 620, 660],
        "scale": 0.5,
        "uncertainty": 24,
        "view": "Rear right oblique game camera. Avatar faces upstage and screen right. Near right arm and leg exposed. Left wrist only an estimate from its cuff at top of the object, left elbow and knee obscured. Distal right foot intersects captions in low frames. Bright HUD in upper third, camera kick and parallax. object_rear and object_front mark recognizable extremes of the visible rigid form, excluding decorative wings. They shorten in projection as the actor turns back.",
        "samples": {
            "350": {
                "head": [119, 58],
                "upper_center": [119, 91],
                "pelvis": [126, 188],
                "right_shoulder": [129, 100],
                "right_elbow": [159, 130],
                "right_wrist": [195, 111],
                "left_wrist": [181, 83],
                "right_knee": [180, 229],
                "right_ankle": [151, 288],
                "left_ankle": [102, 249],
                "object_front": [280, 56],
            },
            "355": {
                "head": [130, 59],
                "upper_center": [127, 91],
                "pelvis": [130, 189],
                "right_shoulder": [122, 101],
                "right_elbow": [152, 121],
                "right_wrist": [189, 106],
                "left_wrist": [180, 85],
                "right_knee": [178, 230],
                "right_ankle": [148, 292],
                "left_ankle": [107, 248],
                "object_front": [278, 53],
            },
            "359": {
                "head": [144, 86],
                "upper_center": [131, 117],
                "pelvis": [132, 209],
                "right_shoulder": [117, 124],
                "right_elbow": [69, 141],
                "right_wrist": [100, 160],
                "left_wrist": [188, 113],
                "right_knee": [183, 248],
                "right_ankle": [149, 307],
                "left_ankle": [104, 260],
                "object_rear": [41, 218],
                "object_front": [288, 102],
            },
            "362": {
                "head": [148, 67],
                "upper_center": [132, 102],
                "pelvis": [127, 190],
                "right_shoulder": [115, 111],
                "right_elbow": [73, 117],
                "right_wrist": [106, 149],
                "left_wrist": [185, 105],
                "right_knee": [181, 228],
                "right_ankle": [145, 290],
                "left_ankle": [108, 244],
                "object_rear": [33, 193],
                "object_front": [288, 102],
            },
            "364": {
                "head": [143, 82],
                "upper_center": [131, 110],
                "pelvis": [128, 202],
                "right_shoulder": [115, 120],
                "right_elbow": [72, 138],
                "right_wrist": [105, 158],
                "left_wrist": [182, 115],
                "right_knee": [184, 241],
                "right_ankle": [146, 299],
                "left_ankle": [104, 257],
                "object_rear": [34, 208],
                "object_front": [284, 115],
            },
            "365": {
                "head": [143, 65],
                "upper_center": [132, 100],
                "pelvis": [128, 190],
                "right_shoulder": [114, 109],
                "right_elbow": [73, 117],
                "right_wrist": [105, 143],
                "left_wrist": [185, 100],
                "right_knee": [179, 225],
                "right_ankle": [145, 289],
                "left_ankle": [104, 242],
                "object_rear": [37, 190],
                "object_front": [282, 96],
            },
            "368": {
                "head": [138, 75],
                "upper_center": [127, 104],
                "pelvis": [126, 200],
                "right_shoulder": [115, 111],
                "right_elbow": [85, 127],
                "right_wrist": [115, 151],
                "left_wrist": [180, 106],
                "right_knee": [181, 235],
                "right_ankle": [145, 295],
                "left_ankle": [101, 250],
                "object_rear": [46, 205],
                "object_front": [284, 101],
            },
            "371": {
                "head": [134, 71],
                "upper_center": [123, 105],
                "pelvis": [120, 193],
                "right_shoulder": [110, 111],
                "right_elbow": [94, 132],
                "right_wrist": [126, 149],
                "left_wrist": [175, 104],
                "right_knee": [178, 235],
                "right_ankle": [144, 295],
                "left_ankle": [94, 251],
                "object_rear": [70, 218],
                "object_front": [277, 79],
            },
            "374": {
                "head": [134, 70],
                "upper_center": [123, 106],
                "pelvis": [123, 195],
                "right_shoulder": [119, 109],
                "right_elbow": [126, 146],
                "right_wrist": [151, 143],
                "left_wrist": [178, 103],
                "right_knee": [178, 236],
                "right_ankle": [144, 294],
                "left_ankle": [96, 251],
                "object_front": [263, 71],
            },
            "378": {
                "head": [123, 63],
                "upper_center": [117, 99],
                "pelvis": [119, 191],
                "right_shoulder": [129, 101],
                "right_elbow": [149, 133],
                "right_wrist": [165, 121],
                "right_knee": [176, 236],
                "right_ankle": [145, 295],
                "left_ankle": [95, 249],
            },
            "382": {
                "head": [122, 60],
                "upper_center": [117, 94],
                "pelvis": [117, 190],
                "right_shoulder": [135, 101],
                "right_elbow": [153, 128],
                "right_wrist": [169, 114],
                "right_knee": [176, 235],
                "right_ankle": [145, 294],
                "left_ankle": [92, 248],
            },
            "386": {
                "head": [121, 59],
                "upper_center": [119, 94],
                "pelvis": [119, 190],
                "right_shoulder": [135, 102],
                "right_elbow": [155, 129],
                "right_wrist": [171, 116],
                "right_knee": [177, 234],
                "right_ankle": [146, 294],
                "left_ankle": [93, 249],
            },
        },
    },
    "close": {
        "clip": "chr_reload_2h",
        "source": "near",
        "crop": [0, 400, 470, 500],
        "scale": 0.8,
        "uncertainty": 25,
        "view": "Separate recording and avatar. Rear right view with bright armor on the near elbow. Helmet used as a head proxy. Wrists approximated only at visible cuff edges. Right elbow leaves frame when the arm flares. Legs mostly cropped. Source frames are unrelated to the wide clip indices.",
        "samples": {
            "93": {
                "head": [96, 175],
                "upper_center": [86, 242],
                "right_shoulder": [111, 280],
                "right_elbow": [156, 339],
                "right_wrist": [184, 380],
            },
            "97": {
                "head": [93, 151],
                "upper_center": [91, 207],
                "right_shoulder": [105, 243],
                "right_elbow": [145, 301],
                "right_wrist": [171, 339],
            },
            "101": {
                "head": [118, 85],
                "upper_center": [86, 130],
                "right_shoulder": [91, 168],
                "right_elbow": [124, 266],
                "right_wrist": [118, 309],
                "left_wrist": [170, 187],
                "object_front": [265, 263],
            },
            "106": {
                "head": [141, 100],
                "upper_center": [108, 145],
                "right_shoulder": [134, 174],
                "right_elbow": [163, 234],
                "right_wrist": [181, 285],
                "left_wrist": [211, 224],
                "object_front": [351, 316],
            },
            "110": {
                "head": [128, 174],
                "upper_center": [89, 214],
                "right_shoulder": [63, 238],
                "right_elbow": [30, 294],
                "right_wrist": [120, 326],
                "left_wrist": [182, 279],
                "object_front": [359, 378],
            },
            "114": {
                "head": [102, 110],
                "upper_center": [68, 148],
                "right_shoulder": [24, 162],
                "left_wrist": [172, 217],
                "object_front": [348, 360],
            },
            "118": {
                "head": [98, 99],
                "upper_center": [64, 130],
                "right_shoulder": [19, 143],
                "left_wrist": [176, 198],
                "object_front": [336, 318],
            },
            "122": {
                "head": [95, 152],
                "upper_center": [87, 187],
                "right_shoulder": [67, 218],
                "right_elbow": [125, 292],
                "right_wrist": [132, 334],
                "left_wrist": [165, 254],
                "object_front": [296, 315],
            },
            "125": {
                "head": [97, 128],
                "upper_center": [93, 175],
                "right_shoulder": [127, 211],
                "right_elbow": [150, 264],
                "right_wrist": [158, 311],
                "left_wrist": [195, 222],
                "object_front": [276, 282],
            },
            "129": {
                "head": [103, 159],
                "upper_center": [89, 211],
                "right_shoulder": [122, 250],
                "right_elbow": [166, 314],
                "right_wrist": [185, 356],
            },
            "133": {
                "head": [106, 134],
                "upper_center": [92, 185],
                "right_shoulder": [124, 225],
                "right_elbow": [158, 287],
                "right_wrist": [182, 327],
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
    ("object_rear", "object_front"),
    ("right_wrist", "left_wrist"),
    ("upper_center", "right_elbow"),
    ("pelvis", "right_knee"),
    ("right_knee", "right_ankle"),
    ("left_ankle", "right_ankle"),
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
    clip = REPORT["clip"]
    src = h.BASE / "motion429"
    root = h.BASE.parents[1]
    with open(src / "expansion/sources/candidates.csv", encoding="utf-8-sig") as f:
        (source,) = [r for r in csv.DictReader(f) if r["clip"] == clip]
    (trial,) = [
        r
        for r in json.loads((src / "expansion/trial.json").read_bytes())
        if r["clip"] == clip
    ]
    h.check(
        source["selected_track_sha256"] == trial["converted_sha256"]
        and trial["keys"] == 82
        and abs(trial["seconds"] - 2.7) < 1e-6,
        "Candidate drift",
    )
    raw, doc, _ = read(h.SRC / "amemori_sumiha.glb")
    h.check(
        hashlib.sha256(raw).hexdigest() == h.MODEL
        and clip not in {a["name"] for a in doc["animations"]},
        "428 changed",
    )
    contract = json.loads(
        (root / "Data/character-anims/character-anims.json").read_bytes()
    )
    group = "staff_cannon_2h"
    (mode,) = [m for m in contract if m["grip_mode"] == "two_handed"]
    actions = [a for a in mode["clips"] if a.get("weapon_anim_group") == group]
    (family,) = [a for a in mode["weapon_anim_groups"] if a["group_id"] == group]
    h.check(
        all(
            a["action_id"] != clip.removeprefix("chr_")
            for m in contract
            for a in m["clips"]
        ),
        "Reload contract now exists",
    )
    h.check(
        "reload_2h" not in (root / "catalog.js").read_text(encoding="utf8"),
        "Catalog updated",
    )
    h.check(
        len(actions) == 4 and family["weapon_types"] == ["heavy_crossbow_cannon"],
        "Nearest group changed",
    )
    return {
        clip: dict(
            source=source,
            trial=trial,
            in_428=False,
            game_modes_checked=[m["grip_mode"] for m in contract],
            game_action_id=None,
            game_event=None,
            analogy_only=dict(family=family, actions=actions),
            source_files=[
                "Data/character-anims/character-anims.json",
                "catalog.js",
                "docs/pipeline/characters/skeleton_actions.md",
                "docs/pipeline/characters/gameplay-motion-plan.md",
                "Art/_incoming/motion429/expansion/sources/candidates.csv",
                "Art/_incoming/motion429/expansion/trial.json",
            ],
        )
    }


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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Estimates describe visible costume boundaries only. No joint depths or finger transforms inferred.",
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
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "landmarks.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf8"
    )
    REPORT["catalog"] = out["catalog"][REPORT["clip"]]
    for branch in out["events"][REPORT["clip"]]:
        keys = [r["frame"] for r in branch["observations"]]
        scores = [
            p
            for r in branch["observations"]
            for p in r["points"].values()
            if "both_in_tolerance" in p
        ]
        item = REPORT["events"][REPORT["clip"]]
        if branch["source"] == "near":
            item = item["supplement"]
        h.check(
            item["url"] == branch["url"] and item["window"] == [keys[0], keys[-1]],
            "Event source drift",
        )
        item.update(
            sample_frames=keys,
            checks=len(scores),
            both_available=sum(
                all(z is not None for z in p["detector_delta_px"]) for p in scores
            ),
            both_close=sum(p["both_in_tolerance"] for p in scores),
        )
    (OUT / "observations.json").write_text(
        json.dumps(REPORT, indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf8",
    )
    print(len(checks), sum(checks))


if __name__ == "__main__":
    run()
