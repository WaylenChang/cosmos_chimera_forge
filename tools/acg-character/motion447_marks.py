"""Sparse manual visible-point measurements, checked against two independent observation modes."""

import json
import numpy as np
from hashlib import sha256
import motion439_bow as expansion
import motion447_bow as existing
from motion429_pose import ALL_NAMES, MODEL, MODEL_HASH

# Observed grid coordinates on magnified crops. Missing nodes are deliberately absent.
MARKS = {
    "eldin": {
        "crop": [300, 216, 300, 300],
        "scale": 1.2333333333333334,
        "uncertainty": 7,
        "view": "Front. Anatomical right projects screen left. Boots and both legs visible. Gauntlets and bow cover contact.",
        "samples": {
            "29": {
                "head": [219, 105],
                "right_shoulder": [185, 132],
                "right_elbow": [159, 131],
                "right_wrist": [124, 137],
                "left_shoulder": [249, 141],
                "left_elbow": [260, 169],
                "left_wrist": [266, 210],
                "pelvis": [217, 205],
                "right_knee": [191, 262],
                "left_knee": [239, 262],
                "right_ankle": [193, 305],
                "left_ankle": [247, 316],
            },
            "32": {
                "head": [214, 109],
                "right_shoulder": [185, 139],
                "right_elbow": [168, 150],
                "right_wrist": [141, 156],
                "left_shoulder": [244, 142],
                "left_elbow": [253, 172],
                "left_wrist": [240, 208],
                "pelvis": [212, 205],
                "right_knee": [192, 262],
                "left_knee": [238, 263],
                "right_ankle": [193, 306],
                "left_ankle": [247, 317],
                "arrow_glow": [40, 181],
            },
            "36": {
                "head": [217, 102],
                "right_shoulder": [191, 142],
                "right_elbow": [185, 169],
                "right_wrist": [177, 183],
                "left_shoulder": [239, 143],
                "left_elbow": [230, 175],
                "left_wrist": [209, 208],
                "pelvis": [215, 211],
                "right_knee": [193, 261],
                "left_knee": [238, 263],
                "right_ankle": [192, 307],
                "left_ankle": [247, 317],
                "arrow_glow": [137, 270],
            },
        },
    },
    "akkala": {
        "crop": [100, 236, 400, 320],
        "scale": 1,
        "uncertainty": 12,
        "view": "Rear right quarter. Draw elbow on screen right of shoulder. Lower body cropped, bow arm occluded by head and shield. Shoulder and elbow overlap at anchor. Wrist means cuff center. No wrist torsion is readable.",
        "samples": {
            "745": {
                "head": [267, 94],
                "pelvis": [271, 200],
                "left_knee": [232, 239],
                "right_knee": [316, 239],
                "left_ankle": [219, 282],
                "right_ankle": [324, 294],
                "bow_low": [183, 186],
                "bow_high": [369, 187],
            },
            "751": {
                "head": [266, 96],
                "pelvis": [254, 224],
                "left_knee": [212, 265],
                "right_knee": [305, 275],
                "right_shoulder": [289, 134],
                "right_elbow": [305, 136],
                "bow_low": [166, 133],
                "bow_high": [364, 148],
            },
            "760": {
                "head": [182, 130],
                "right_shoulder": [201, 193],
                "right_elbow": [260, 167],
                "pelvis": [191, 293],
                "bow_low": [92, 179],
                "bow_high": [353, 139],
            },
            "764": {
                "head": [185, 119],
                "right_shoulder": [192, 183],
                "right_elbow": [236, 165],
                "right_wrist": [224, 145],
                "pelvis": [187, 290],
                "bow_high": [340, 87],
                "bow_region": [220, 137],
            },
            "768": {
                "head": [187, 116],
                "right_shoulder": [190, 197],
                "right_elbow": [216, 182],
                "right_wrist": [232, 139],
                "pelvis": [191, 288],
                "bow_region": [224, 137],
                "bow_high": [326, 68],
            },
            "772": {
                "head": [189, 118],
                "right_shoulder": [180, 195],
                "right_elbow": [196, 186],
                "right_wrist": [221, 139],
                "pelvis": [189, 292],
                "bow_region": [223, 131],
                "bow_high": [313, 66],
            },
            "780": {
                "head": [190, 135],
                "right_shoulder": [184, 201],
                "right_elbow": [205, 205],
                "right_wrist": [230, 158],
                "pelvis": [185, 301],
                "bow_region": [237, 149],
                "bow_high": [322, 79],
            },
            "790": {
                "head": [174, 139],
                "right_shoulder": [172, 217],
                "right_elbow": [190, 220],
                "right_wrist": [222, 167],
                "bow_region": [230, 153],
                "bow_high": [318, 81],
                "target": [257, 26],
            },
            "801": {
                "head": [171, 100],
                "right_shoulder": [171, 186],
                "right_elbow": [187, 185],
                "right_wrist": [219, 131],
                "pelvis": [184, 302],
                "bow_region": [228, 119],
                "bow_high": [331, 37],
                "target": [238, 68],
            },
            "806": {
                "head": [162, 136],
                "right_shoulder": [151, 219],
                "right_elbow": [174, 232],
                "right_wrist": [204, 176],
                "bow_region": [223, 159],
                "bow_high": [322, 80],
                "target": [256, 85],
            },
            "809": {
                "head": [160, 115],
                "right_shoulder": [151, 206],
                "right_elbow": [175, 214],
                "right_wrist": [211, 154],
                "bow_region": [218, 141],
                "bow_high": [321, 61],
                "target": [281, 72],
            },
            "810": {
                "head": [137, 111],
                "right_shoulder": [143, 202],
                "right_elbow": [164, 199],
                "right_wrist": [215, 166],
                "right_palm": [236, 162],
                "bow_region": [184, 124],
                "bow_high": [277, 94],
                "target": [287, 72],
            },
            "813": {
                "head": [139, 139],
                "right_shoulder": [141, 227],
                "right_elbow": [152, 248],
                "right_wrist": [180, 219],
                "right_palm": [195, 205],
                "bow_region": [194, 193],
                "bow_high": [310, 141],
                "target": [303, 41],
            },
        },
    },
    "power_shot": {
        "crop": [190, 252, 450, 324],
        "scale": 1,
        "uncertainty": 18,
        "view": "Rear high oblique view. Armor and elemental flashes hide the face and far arm. Screen left is the hand that opens in recovery. Anatomical side unresolved. Lower shins and feet out of frame. Hip centers inferred at belt, upper torso from armor.",
        "samples": {
            "49": {
                "upper_center": [179, 122],
                "pelvis": [197, 190],
                "near_knee": [210, 250],
                "reticle": [323, 35],
            },
            "55": {
                "upper_center": [225, 170],
                "pelvis": [216, 238],
                "near_knee": [216, 278],
                "bow_low": [115, 218],
                "bow_high": [344, 186],
                "reticle": [321, 35],
            },
            "59": {
                "upper_center": [244, 227],
                "pelvis": [222, 285],
                "bow_low": [130, 264],
                "bow_high": [354, 236],
                "reticle": [322, 35],
            },
            "61": {
                "upper_center": [241, 240],
                "pelvis": [215, 287],
                "bow_low": [121, 270],
                "bow_high": [374, 157],
                "reticle": [322, 35],
                "fan_center": [294, 91],
            },
            "65": {
                "draw_shoulder": [211, 267],
                "draw_elbow": [173, 279],
                "draw_wrist": [149, 302],
                "upper_center": [226, 266],
                "pelvis": [207, 302],
                "bow_low": [150, 272],
                "bow_high": [380, 144],
                "reticle": [322, 35],
            },
            "73": {
                "draw_shoulder": [189, 230],
                "draw_elbow": [159, 239],
                "draw_wrist": [131, 248],
                "upper_center": [205, 217],
                "pelvis": [188, 258],
                "near_knee": [240, 283],
                "bow_low": [155, 220],
                "bow_high": [361, 96],
                "reticle": [322, 35],
            },
        },
    },
    "fiery_rain": {
        "crop": [70, 94, 150, 118],
        "scale": 2,
        "uncertainty": 4,
        "view": "High oblique rear. The extended leg projects to the lower right. The folded support leg and draw elbow are on screen left. Named limb roles do not establish anatomical sides. Fingers are subpixel. Bright light precludes localizing the wrist at 14.",
        "samples": {
            "8": {
                "head": [185, 123],
                "upper_center": [186, 144],
                "pelvis": [184, 162],
                "near_knee": [201, 170],
                "near_ankle": [213, 194],
                "bow_high": [233, 106],
            },
            "12": {
                "head": [191, 136],
                "upper_center": [186, 143],
                "pelvis": [189, 167],
                "near_knee": [211, 177],
                "near_ankle": [224, 194],
                "far_knee": [185, 184],
                "bow_shoulder": [192, 139],
                "bow_wrist": [202, 109],
                "draw_elbow": [168, 129],
                "bow_low": [175, 111],
                "bow_high": [231, 122],
            },
            "14": {
                "head": [187, 143],
                "upper_center": [185, 152],
                "pelvis": [179, 176],
                "near_knee": [206, 181],
                "near_ankle": [224, 203],
                "bow_shoulder": [188, 145],
                "draw_elbow": [163, 133],
            },
            "18": {
                "head": [173, 124],
                "upper_center": [159, 144],
                "pelvis": [155, 174],
                "near_knee": [179, 167],
                "near_ankle": [198, 198],
                "far_knee": [163, 192],
                "bow_shoulder": [169, 143],
                "bow_wrist": [181, 111],
                "bow_low": [146, 104],
                "bow_high": [212, 117],
            },
            "25": {
                "head": [144, 100],
                "upper_center": [138, 122],
                "pelvis": [144, 148],
                "near_knee": [162, 159],
                "near_ankle": [150, 184],
                "bow_shoulder": [146, 125],
                "bow_elbow": [165, 125],
                "bow_wrist": [186, 117],
                "bow_low": [189, 133],
                "bow_high": [188, 103],
            },
            "29": {
                "head": [143, 82],
                "upper_center": [140, 101],
                "pelvis": [147, 133],
                "near_knee": [158, 147],
                "near_ankle": [144, 182],
                "bow_shoulder": [149, 111],
                "bow_elbow": [169, 120],
                "bow_wrist": [186, 121],
                "bow_low": [186, 134],
                "bow_high": [190, 112],
            },
        },
    },
    "arc_shot": {
        "crop": [200, 156, 400, 420],
        "scale": 1,
        "uncertainty": 15,
        "view": "Rear quarter. Tall grass occludes the shins, armor covers elbows and overlaps the torso. The arm that recoils moves toward screen left. Its anatomical side cannot be established from this view. The launched package is separate from the bow after 246.",
        "samples": {
            "222": {
                "head": [178, 181],
                "upper_center": [179, 212],
                "pelvis": [170, 296],
                "near_knee": [214, 382],
                "bow_low": [229, 348],
                "bow_high": [216, 102],
            },
            "231": {
                "head": [173, 121],
                "upper_center": [180, 158],
                "pelvis": [182, 225],
                "near_knee": [219, 315],
                "draw_shoulder": [163, 136],
                "draw_elbow": [142, 159],
                "draw_wrist": [120, 177],
                "bow_low": [236, 245],
                "bow_high": [201, 38],
                "reticle": [313, 132],
            },
            "241": {
                "head": [221, 172],
                "upper_center": [221, 201],
                "pelvis": [224, 280],
                "draw_shoulder": [195, 180],
                "draw_elbow": [161, 197],
                "draw_wrist": [134, 209],
                "reticle": [313, 132],
            },
            "244": {
                "upper_center": [216, 274],
                "pelvis": [207, 321],
                "bow_high": [203, 98],
                "reticle": [313, 132],
            },
            "252": {
                "upper_center": [183, 247],
                "pelvis": [202, 293],
                "draw_shoulder": [185, 257],
                "draw_elbow": [159, 271],
                "draw_wrist": [124, 286],
                "bow_high": [112, 158],
                "bundle": [242, 109],
                "reticle": [313, 132],
            },
            "266": {
                "upper_center": [191, 248],
                "pelvis": [209, 295],
                "draw_shoulder": [188, 271],
                "draw_elbow": [174, 294],
                "draw_wrist": [150, 317],
                "bow_high": [140, 113],
                "reticle": [313, 132],
            },
        },
    },
}
BODY = ["head", "upper_center", "pelvis"] + [
    side + "_" + joint
    for side in ["left", "right"]
    for joint in ["shoulder", "elbow", "wrist", "knee", "ankle"]
]
ROLES = [
    "draw_shoulder",
    "draw_elbow",
    "draw_wrist",
    "bow_shoulder",
    "bow_elbow",
    "bow_wrist",
    "near_knee",
    "near_ankle",
    "far_knee",
    "far_ankle",
]
PAIRS = [
    ("pelvis", "upper_center"),
    ("pelvis", "head"),
    ("bow_low", "bow_high"),
    ("bow_region", "bow_high"),
    ("right_wrist", "left_wrist"),
    ("bow_shoulder", "bow_wrist"),
]
for side in ("left", "right", "draw", "bow"):
    PAIRS.extend(
        [(side + "_shoulder", side + "_elbow"), (side + "_elbow", side + "_wrist")]
    )
for side in ("left", "right", "near", "far"):
    PAIRS.extend([("pelvis", side + "_knee"), (side + "_knee", side + "_ankle")])


def check_point(pos, key, a, b, threshold):
    if key not in BODY + ROLES or key in ["pelvis", "head", "upper_center"]:
        return "no homologous detector key"
    options = (
        [key]
        if key in BODY
        else [side + "_" + key.split("_", 1)[1] for side in ("left", "right")]
    )
    modes = []
    for points in (a, b):
        values = []
        for k in options:
            j = list(ALL_NAMES).index(k)
            if min(points[j, 2:]) >= 0.65:
                values.append((int(round(np.linalg.norm(points[j, :2] - pos))), k))
        modes.append(min(values) if values else None)
    return dict(
        image=modes[0],
        tracked=modes[1],
        both_in_tolerance=bool(
            all(modes)
            and modes[0][1] == modes[1][1]
            and max(m[0] for m in modes) <= threshold
        ),
    )


def describe(k, entry, i, marks, a, b):
    crop = entry["crop"]
    tol = entry["uncertainty"]
    coords = {
        key: np.rint(np.asarray(v) / entry["scale"] + crop[:2]).astype(int)
        for key, v in marks.items()
    }
    visible = {}
    for key, q in coords.items():
        assert np.min(q - crop[:2]) >= 0 and np.max(q - np.add(crop[:2], crop[2:])) <= 0
        visible[key] = dict(
            xy=q.tolist(),
            screen="left"
            if q[0]
            < (expansion if k in expansion.SOURCES else existing).SOURCES[k][1] * 0.5
            else "right",
            relative_to_head_px=(q - coords["head"]).tolist()
            if "head" in coords
            else None,
            visibility="approximate through silhouette"
            if key in ROLES
            or key in ("pelvis", "upper_center")
            or (k == "akkala" and key in ("right_shoulder", "right_elbow"))
            else "visible region",
            detector=check_point(q, key, a, b, tol),
        )
    vectors = {}
    for start, end in PAIRS:
        if start not in coords or end not in coords:
            continue
        diff = coords[end] - coords[start]
        length = np.linalg.norm(diff)
        vectors[start + " to " + end] = dict(
            delta_px=diff.tolist(),
            length_px=round(float(length), 1),
            screen_deg=int(round(np.rad2deg(np.arctan2(-diff[1], diff[0])) / 5) * 5)
            if length > 2 * tol
            else None,
        )
    return dict(
        frame=i,
        points=visible,
        occluded_out_of_frame_or_unresolved=[k for k in BODY if k not in visible],
        segments=vectors,
    )


def run():
    assert sha256(MODEL.read_bytes()).hexdigest() == MODEL_HASH
    result = {}
    for k, entry in MARKS.items():
        study = expansion if k in expansion.SOURCES else existing
        imgs, meta = study.decode(k)
        digest = meta["window_rgb_sha256"] if isinstance(meta, dict) else meta
        raw = study.analyze(k, imgs, False)
        tr = study.analyze(k, imgs, True)
        del imgs
        offset = study.SOURCES[k][3]
        stats = {}
        for label, marks in entry["samples"].items():
            i = int(label)
            stats[i] = describe(k, entry, i, marks, raw[i - offset], tr[i - offset])
        print(k, len(stats), flush=True)
        result[k] = (digest, stats)
    for study in (existing, expansion):
        data = json.loads((study.OUT / "windows.json").read_bytes())
        out = dict(
            scope="Sparse independent screen samples only. Partial, manually localized anatomical centers and role-based landmarks. No complete poses or interpolated animation. Confidence errors include foreshortening, side ambiguity and armor.",
            coordinates="Native image pixels from top left, y down. Relative screen angle right 0 up 90. Omit angles of segments shorter than twice the estimated positioning uncertainty. Screen side uses image midpoint. Explicit left/right labels use anatomical sides. Draw and bow labels denote apparent functions only. Near and far refer to visible leg roles. Head is a silhouette center.",
            check="Detector arrays contain [distance_px, landmark_name] for the nearest anatomically eligible key with visibility and presence >=0.65. Null means no usable detector point. Proxies such as helmet or pelvis centers have no direct match. Both modes must agree with manual location and label within the stated uncertainty to count. A mismatch never overrides visual occlusion.",
            events={},
        )
        for name, branches in data["events"].items():
            targets = []
            for phase in branches:
                if study == expansion:
                    k = phase["source"]
                    if k not in ("eldin", "akkala"):
                        continue
                    source = data["sources"][k]
                    first, last = phase["first"], phase["last"]
                else:
                    source = phase["source"]
                    k = source.get("name", "akkala")
                    first, last = (
                        phase["windows"][0]["first"],
                        phase["windows"][-1]["last"],
                    )
                digest, stats = result[k]
                assert digest == source["window_rgb_sha256"]
                seq = [entry for i, entry in stats.items() if first <= i <= last]
                assert len(seq) >= 2
                meta = MARKS[k]
                targets.append(
                    dict(
                        source=k,
                        url=source["source"],
                        native_crop_xywh=meta["crop"],
                        uncertainty_px=meta["uncertainty"],
                        occlusion_and_side=meta["view"],
                        observations=seq,
                    )
                )
            out["events"][name] = targets
        checks = [
            v["detector"]
            for branches in out["events"].values()
            for phase in branches
            for entry in phase["observations"]
            for v in entry["points"].values()
            if isinstance(v["detector"], dict)
        ]
        out["paired_close"] = sum(x["both_in_tolerance"] for x in checks)
        out["compared"] = len(checks)
        (study.OUT / "landmarks.json").write_text(
            json.dumps(out, indent=1, allow_nan=False), encoding="utf8"
        )
        print(study.OUT.name, out["paired_close"], out["compared"], flush=True)


if __name__ == "__main__":
    run()
