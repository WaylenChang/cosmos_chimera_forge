"""535. Component-level motion annotations. Silent sample decoding and paired estimates."""

import json
import hashlib
import motion514_study as study
from motion514_study import h, MODEL, MODEL_HASH, mp, cv2

OUT = h.BASE / "motion535"
URLS = {
    "4": [
        "https://img.gamewith.jp/common_movies/9001cf0de8503332821ee39421b7f346.mp4",
        1024,
        576,
        30,
    ],
    "38": [
        "https://img.gamewith.jp/common_movies/a3aad7e63ea69cb2d38e12fc9d562b70.mp4",
        1280,
        720,
        30,
    ],
    "51": [
        "https://gmedia.playstation.com/is/content/SIEPDC/global_pdc/en/games/pdps/g/go/god-of-war-ragnarok/asset/video-blocks/GOWR-combat-attacks-video-block-01-en-03nov22.mp4",
        1920,
        1080,
        29.97002997002997,
    ],
    "53": [
        "https://gmedia.playstation.com/is/content/SIEPDC/global_pdc/en/games/pdps/g/go/god-of-war-ragnarok/asset/video-blocks/GOWR-combat-runic-attack-video-block-01-en-07nov22.mp4",
        1920,
        1080,
        29.97002997002997,
    ],
}
SONY = "https://www.playstation.com/en-ca/games/god-of-war-ragnarok/god-of-war-combat-refresher-course/"
PAGES = {
    "4": study.PAGES["4"],
    "38": (
        "Zelda Tears of the Kingdom / training",
        "https://gamewith.jp/zelda-totk/article/show/397719",
    ),
    "51": ("God of War Ragnarok / attacks", SONY),
    "53": ("God of War Ragnarok / runic attacks", SONY),
}
ANNOTATIONS = [
    {
        "name": "lift_cut",
        "source": 4,
        "clip": "front",
        "gear": "axe",
        "mode": "one_hand_shield",
        "crop": [294, 206, 488, 306],
        "scale": 0.625,
        "uncertainty": 16,
        "grade": "B component",
        "view": "Rear. Shield forward to screen left and enemy upper left. Right arm lifts the short axe to screen right. Shield drops and overlaps the back. The torso bends into the diagonal attack and the weapon emerges low on the left.",
        "limit": "Rush sequence. No isolated vertical heavy strike. Grass, camera shift and flash hide the legs and wrist in the middle. Compare the more densely sampled lift f257–260 against 514.",
        "samples": {
            "254": "h158,68 u161,84 p162,105 ls151,78 le131,86 rs174,78 re186,87 rw191,107 s136,86 t63,80",
            "256": "h159,59 u161,78 p166,103 ls149,72 le135,86 rs172,74 re188,87 rw199,100 s132,83 t59,76",
            "257": "h168,56 u169,77 p170,103 ls156,74 le143,91 rs181,73 re198,84 rw217,88 k266,64 s138,86 t64,73",
            "258": "h174,56 u177,76 p181,101 ls162,73 le146,92 rs187,73 re200,82 rw221,74 k268,41 s142,90 t64,74",
            "259": "h177,56 u178,76 p179,101 ls165,72 le151,90 rs188,72 re201,82 rw222,68 k253,32 s145,91 t69,76",
            "260": "h178,56 u179,76 p180,100 ls166,72 le151,91 rs189,73 re201,81 rw221,65 k247,26 s147,89 t70,74",
            "261": "h155,56 u162,74 p169,105 k197,56 s128,88 t70,74",
            "262": "h142,65 u149,84 p169,106 s148,90 g101,81 t72,78",
            "263": "s150,91 f133,65 t75,81",
            "267": "u141,92 p166,110 g102,105 k31,125 s158,103 f126,58",
            "268": "u141,93 p166,112 g102,109 k30,129 rk182,133 ra194,146 s157,103",
            "269": "h120,79 u143,101 p167,116 g95,105 k40,124 s162,106 rk181,133 ra194,146",
        },
    },
    {
        "name": "forward_steps",
        "source": 38,
        "clip": "dash",
        "gear": "other",
        "mode": "stride_only",
        "crop": [360, 194, 560, 520],
        "scale": 0.5,
        "uncertainty": 17,
        "grade": "B component",
        "view": "Direct rear. Character runs toward centered enemy in the training chamber. Trailing right ankle advances as the left leg carries weight. Feet spread and the torso turns a little before the enemy winds up.",
        "limit": "Only gait and range closing. Equipment occluded or stowed. Screen size and moving camera preclude calibrated floor displacement. Exclude subsequent hit reaction and evasion.",
        "samples": {
            "0": "h136,114 u133,136 p134,163 rs151,132 re165,146 rw176,160 ls119,132 le110,146 lk128,182 la132,194 rk148,188 ra148,217 t138,59",
            "4": "h132,114 u133,135 p133,165 rs148,131 re160,144 rw174,158 ls118,132 le101,142 lk130,189 la132,208 rk146,181 ra146,208 t138,63",
            "8": "h127,106 u126,131 p132,159 rs143,128 re155,137 rw168,148 ls113,127 le103,140 lk128,184 la139,213 rk140,172 t142,66",
            "12": "h135,103 u137,129 p137,157 rs151,125 re161,140 rw171,158 ls120,126 le109,147 lk122,173 la118,194 rk156,172 ra163,193 t140,67",
            "16": "h141,104 u140,133 p137,162 rs154,131 re163,147 rw172,162 lk129,177 la126,203 rk159,175 ra151,202 t140,68",
            "20": "h139,105 u139,132 p138,161 rs152,132 re162,150 rw174,164 lk131,183 la132,203 rk159,179 ra153,197 t140,69",
        },
    },
    {
        "name": "axe_run",
        "source": 53,
        "clip": "dash",
        "gear": "axe",
        "mode": "forearm_shield",
        "crop": [156, 120, 1320, 960],
        "scale": 0.3,
        "uncertainty": 38,
        "grade": "B component",
        "view": "Rear view. The right hand carries the axe with the butt trailing at first. The left arm sweeps back and returns to the body. The target in the snow moves into the center of the view. The short shaft comes upright as distance closes.",
        "limit": "Folding arm gear, no rigid plate held in the left palm. The camera crops the feet. The sequence transitions into an aimed effect. Use only the run and lift. No subsequent aim or effects transferred.",
        "samples": {
            "0": "h91,145 u105,183 p126,239 ls63,184 le50,214 lw55,238 rs135,168 re156,177 rw172,194 b215,221 t291,82",
            "4": "h109,129 u118,163 p132,216 ls91,168 le72,197 lw69,226 rs150,157 re174,178 b187,200 t260,81",
            "8": "h125,108 u120,153 p131,204 ls93,145 le65,183 lw81,210 rs154,143 re183,167 b201,199 t216,82",
            "12": "h129,99 u130,141 p129,201 ls93,140 le66,181 lw83,196 rs161,142 re183,174 rw177,191 b182,236 t219,103",
            "16": "h119,95 u119,140 p121,202 ls85,145 le60,173 rs154,140 re169,177 rw183,192 k175,99 t219,99",
            "19": "h122,93 u121,135 p118,203 rs155,137 re166,183 rw192,204 k220,181 t219,99",
            "22": "h126,107 u127,148 p122,213 rs149,147 re178,184 rw212,171 b215,228 t216,93",
            "25": "h109,115 u109,166 p104,230 rs106,167 re145,201 rw184,132 b227,217 k176,75 t217,102",
        },
    },
    {
        "name": "upper_drop",
        "source": 53,
        "clip": "front",
        "gear": "axe",
        "mode": "forearm_shield",
        "crop": [308, 16, 900, 960],
        "scale": 0.3,
        "uncertainty": 39,
        "grade": "B component",
        "view": "Three-quarter rear and side view after an edit. The visible grasp rises above the head and the axe passes behind it, then drops rapidly toward a standing enemy on screen right. Opposite arm clear of the lifted haft near the apex.",
        "limit": "Airborne special attack. No grounded stance, full plate, or transferable trajectory. Use high shoulder, elbow and trunk descent sequencing only. Hand side during occlusion unresolved. f138–140 snow conceals the exact impact. f157–168 recovery only.",
        "samples": {
            "118": "h103,141 u120,170 p113,221 g106,235 b44,232 t128,155",
            "120": "h124,123 u125,157 p118,198 g103,119 b87,72 k121,200 t173,175",
            "122": "h145,121 u143,147 p130,190 g145,68 b166,49 k102,66 t190,165",
            "125": "h170,112 u151,121 p140,178 rs145,113 re149,77 rw158,49 b202,63 k112,31 t208,157",
            "128": "h169,106 u151,115 p137,180 rs142,107 re148,73 rw163,47 b206,67 k115,25 t209,157",
            "132": "h180,106 u154,118 p135,179 rs148,110 re150,72 rw171,47 b209,75 k117,20 t212,159",
            "135": "h187,115 u159,125 p136,177 rs154,115 re160,81 rw179,58 b214,79 k122,28 t207,146",
            "137": "h177,131 u160,150 p142,196 g152,98 t216,130",
            "138": "h168,154 u153,177 p125,201 t202,127",
            "157": "h137,141 u132,161 p123,178 t174,119",
            "168": "h139,121 u139,145 p135,180 t184,127",
        },
    },
    {
        "name": "planted_load",
        "source": 51,
        "clip": "dash",
        "gear": "axe",
        "mode": "forearm_shield",
        "crop": [0, 240, 1320, 840],
        "scale": 0.25,
        "uncertainty": 39,
        "grade": "B component",
        "view": "Rear to front as actor turns. An opponent advances from screen left after a parry. Right arm raises the axe from hip level during a wide step. Enemy projects left of the turning torso. The weapon arcs to the left and the rear foot comes through.",
        "limit": "Rotating follow-up after block with a bracer shield. Grounded transfer into a single axe cut is visible. No complete forward dash. The other enemy and effects at screen right are outside this observation.",
        "samples": {
            "36": "h203,73 u205,108 p206,150 rs222,94 re242,105 rw254,122 b284,133 ls179,99 le159,120 lw139,143 lk176,175 rk241,174 t147,106",
            "38": "h203,79 u198,103 p199,150 rs222,96 re244,114 rw258,128 b275,152 lk174,172 rk244,176 t142,117",
            "41": "h218,88 u207,112 p198,153 rs188,110 re197,112 rw216,117 k264,76 lk179,168 rk237,177 t148,113",
            "43": "h228,96 u203,115 p199,153 g227,99 lk176,169 rk237,176 t148,113",
            "46": "h235,107 u208,120 p199,153 g181,102 lk179,172 rk233,176 t149,113",
            "49": "h232,98 u210,114 p193,150 g174,99 lk174,171 rk231,173 t147,109",
            "51": "h198,76 u194,109 p196,149 g240,110 k231,84 lk173,168 rk230,175 t155,108",
            "53": "h194,56 u194,91 p190,139 g198,109 t160,106",
            "54": "h198,59 u183,89 p183,132 rs174,69 re150,57 rw122,49 k81,15 t136,119",
            "55": "h198,59 u184,90 p183,131 rs172,68 re151,58 rw121,55 t136,110",
            "58": "h205,80 u187,109 p175,146 g195,144 k263,149 t148,78",
            "62": "h188,104 u185,133 p170,156 g182,153 k261,145 t141,69",
        },
    },
]


def run():
    cv2.setNumThreads(1)
    h.check(
        hashlib.sha256(MODEL.read_bytes()).hexdigest() == MODEL_HASH, "Wrong detector"
    )
    arch = study.catalog()
    opts = mp.tasks.vision.PoseLandmarkerOptions(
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
        events={},
        sources={},
        catalog={},
        scope="Manual projections, no single continuous match. Source-native top-left origin, x right y down, positive angle above screen right. Body sides refer to the actor, grip_area has no reliable side. Estimates below twice positional uncertainty have no reported orientation. Occluded wrists, fingers, prop normals, root distance, and depth were not inferred. Automatic corroboration requires direct and flipped detection under the 514 thresholds.",
    )
    old = study.VIDEO, study.PAGES, study.ANNOTATIONS, study.MARKS
    try:
        study.VIDEO, study.PAGES, study.ANNOTATIONS = URLS, PAGES, ANNOTATIONS
        study.MARKS = study.unpack_marks()
        with mp.tasks.vision.PoseLandmarker.create_from_options(opts) as solver:
            for src in URLS:
                frames, meta = study.decode(src)
                out["sources"][src] = meta
                for name, branch in study.MARKS.items():
                    if branch["source"] != src:
                        continue
                    d = study.observations(branch, frames, solver, meta["pts"])
                    d.update(
                        phase=name,
                        **{
                            k: branch[k]
                            for k in ["title", "page", "grade", "limit", "gear", "mode"]
                        },
                    )
                    clip = branch["clip"]
                    out["events"].setdefault(clip, []).append(d)
                    out["catalog"][clip] = arch[clip]["game"]["one_hand_shield"]
                    print(name, len(d["observations"]), flush=True)
                del frames
    finally:
        study.VIDEO, study.PAGES, study.ANNOTATIONS, study.MARKS = old
    vals = [
        p["both_in_tolerance"]
        for branches in out["events"].values()
        for d in branches
        for f in d["observations"]
        for p in f["points"].values()
        if "both_in_tolerance" in p
    ]
    out.update(compared=len(vals), paired_close=sum(vals))
    print("paired", len(vals), sum(vals))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "landmarks.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf8"
    )


if __name__ == "__main__":
    run()
