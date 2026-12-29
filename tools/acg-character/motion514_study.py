"""514. Manual one-hand axe and hammer studies. No animation channels or media saved."""

import json
import re
import csv
import hashlib
import subprocess
import cv2
import numpy as np
import mediapipe as mp
from motion429_pose import MODEL, MODEL_HASH
import motion429_hands as h
from human_deformation import read
from motion503_study import detect, BODY, SEGMENTS as COMMON_SEGMENTS

OUT = h.BASE / "motion514"
VIDEO = {
    "1": [
        "https://img.gamewith.jp/common_movies/b90e8a44804df1e2102d5df712112272.mp4",
        1280,
        720,
        30,
    ],
    "4": [
        "https://img.gamewith.jp/common_movies/9001cf0de8503332821ee39421b7f346.mp4",
        1024,
        576,
        30,
    ],
    "25": [
        "https://cmsassets.rgpub.io/sanity/files/dsfx7636/game_data_live/f10ffb568f8f577468f8ca310851c2c9b5d98d1a.mp4",
        1146,
        646,
        60,
    ],
    "26": [
        "https://cmsassets.rgpub.io/sanity/files/dsfx7636/game_data_live/90ee4c7710be5aac278ac9ce169422577a3321ac.mp4",
        1146,
        646,
        60,
    ],
    "29": [
        "https://cmsassets.rgpub.io/sanity/files/dsfx7636/game_data/428777ecc9a585c8fd68df4303c4fac5b6a8e085.mp4",
        1280,
        720,
        30,
    ],
}
PAGES = {
    "1": (
        "Zelda Tears of the Kingdom / campfire",
        "https://gamewith.jp/zelda-totk/article/show/397669",
    ),
    "4": (
        "Zelda Tears of the Kingdom / combat",
        "https://gamewith.jp/zelda-totk/article/show/397677",
    ),
    "25": (
        "Wild Rift / Olaf / closing attacks",
        "https://wildrift.leagueoflegends.com/en-us/champions/olaf/",
    ),
    "26": (
        "Wild Rift / Olaf / aerial strike",
        "https://wildrift.leagueoflegends.com/en-us/champions/olaf/",
    ),
    "29": (
        "Wild Rift / Ornn / aimed spell",
        "https://wildrift.leagueoflegends.com/en-us/champions/ornn/",
    ),
}
ANNOTATIONS = [
    {
        "name": "shield_ready",
        "clip": "block",
        "gear": "axe",
        "mode": "one_hand_shield",
        "source": 4,
        "crop": [294, 206, 416, 306],
        "scale": 0.75,
        "uncertainty": 14,
        "grade": "B",
        "view": "Rear. Blue enemy moves in from screen left. Raised left shield between the opponent and chest. Right arm stays low. Grass hides the feet and much of the haft.",
        "limit": "Ready guard before a dodge and after a hit. No confirmed shield impact or visible fingers. Head of the short fused weapon is clearest at f55 and f75. No inventory identification.",
        "samples": {
            "0": "h202,95 u201,117 p201,148 ls190,117 le173,122 rs219,115 re231,135 rw240,155 lk176,162 la170,196 s181,119 t90,53",
            "28": "h218,105 u216,129 p218,166 ls208,125 le182,128 rs230,124 re239,147 rw252,173 s193,125 t75,25",
            "42": "h199,73 u202,98 p201,133 ls191,94 le166,99 rs214,94 re229,112 rw232,133 s177,98 t114,48",
            "101": "h194,64 u200,92 p202,122 ls187,86 le167,104 rs216,84 re231,98 rw234,115 lk175,142 la167,177 rk223,141 ra231,166 s166,99 t90,98",
            "115": "h201,68 u207,93 p213,125 ls193,91 le172,99 rs225,91 re239,105 rw247,125 lk188,145 la186,173 rk232,146 ra233,176 s178,98 t81,100",
            "133": "h208,75 u215,101 p221,131 ls203,96 le183,104 rs229,97 re246,113 rw253,132 lk203,152 la210,181 rk244,145 ra244,175 s189,106 t57,92",
            "159": "h211,88 u218,114 p221,149 ls202,109 le180,117 rs230,111 re246,129 rw251,150 s187,114 t69,60",
        },
    },
    {
        "name": "right_to_left_cut",
        "clip": "sweep",
        "gear": "axe",
        "mode": "one_hand_shield",
        "source": 4,
        "crop": [294, 206, 488, 306],
        "scale": 0.75,
        "uncertainty": 15,
        "grade": "B",
        "view": "Rear. Screen-left enemy. From a backward evasion and low landing, the right arm rises out to screen right, then cuts across the enemy. Shield turns edge-on then projects over the back. The head of the implement reappears at lower left.",
        "limit": "First hit. Impact is a flash region, contact depth and attack plane are unresolved. f55 evasion excluded from the grounded stroke. Shield attachment during the swing is uncertain.",
        "samples": {
            "55": "h176,65 u190,87 p218,102 ls171,89 le151,106 rs192,77 rw208,65 k237,53 s138,120 t133,152 rk252,118 ra278,149",
            "71": "h197,74 u198,98 p211,130 ls182,95 le166,108 rs217,96 re234,109 rw240,127 s171,105 t87,73",
            "75": "h208,62 u211,86 p217,119 ls200,86 le184,107 rs223,82 re241,95 rw267,86 k319,46 s174,104 t96,73",
            "76": "h211,62 u213,87 p217,119 ls199,86 le188,107 rs226,85 re240,94 rw261,81 k302,34 s173,104 t99,75",
            "78": "h166,76 u171,101 p189,118 s174,109 t98,84",
            "79": "s171,111 f153,76 t83,94",
            "83": "s179,117 f149,66 t90,96",
            "87": "h144,86 u156,114 p176,153 g130,129 k55,176 s191,121 t91,81",
            "90": "h144,87 u157,113 p183,152 g117,139 k50,154 s190,123 t85,82",
        },
    },
    {
        "name": "diagonal_cut",
        "clip": "front",
        "gear": "axe",
        "mode": "one_hand_shield",
        "source": 4,
        "crop": [286, 194, 444, 320],
        "scale": 0.75,
        "uncertainty": 15,
        "grade": "C",
        "view": "Rear. Opponent is ahead and left. Right hand raises a short axe-like head, the shield drops and the body leans into the attack. The weapon crosses in front, then emerges low at the enemy.",
        "limit": "Rush combo first hit only. Diagonal projected strike. No isolated overhead heavy chop or observation of force. Do not infer the striking edge from the flash.",
        "samples": {
            "252": "h198,89 u204,111 p211,137 ls193,110 le173,119 rs221,108 re235,119 s171,119 t90,110",
            "255": "h192,79 u198,104 p206,135 ls183,102 le161,111 rs213,101 re228,113 rw235,131 s168,113 t80,94",
            "258": "h218,78 u218,99 p219,133 ls205,97 le188,118 rs231,96 re246,108 rw269,100 k321,59 s180,116 t92,88",
            "261": "h190,76 u201,99 p215,128 s163,110 k245,73 t90,87",
            "264": "h163,83 s184,117 f163,75 t94,106",
            "268": "u169,124 p200,145 rk219,171 ra238,181 g124,133 k43,153 s195,127 t82,104 f157,85",
            "273": "h161,97 u171,125 p196,148 rk226,171 ra243,192 lk154,172 s219,143 g138,146 t87,104",
        },
    },
    {
        "name": "sidestep_to_attack",
        "clip": "dash",
        "gear": "axe",
        "mode": "one_hand_shield",
        "source": 4,
        "crop": [286, 194, 444, 320],
        "scale": 0.75,
        "uncertainty": 14,
        "grade": "C",
        "view": "Rear. Shield leads a short hop toward screen right past the incoming enemy on the left. Low landing and reset before the diagonal cut.",
        "limit": "A lateral evasion, not an uninterrupted ground charge. For balance and grip only. See diagonal_cut for the separate windup.",
        "samples": {
            "225": "h217,124 u219,152 p222,181 ls203,144 le186,147 rs233,147 re246,167 rw255,189 s194,143 t90,41",
            "229": "h203,109 u206,132 p211,166 ls191,131 le170,137 rs219,129 re232,146 rw240,168 s173,138 t91,93",
            "233": "h192,78 u198,102 p203,137 ls181,97 le161,109 rs210,94 re224,110 rw231,128 s163,108 lk196,146 la210,172 rk230,161 ra252,192 t100,104",
            "239": "h182,76 u184,99 p190,134 ls169,95 le153,105 rs200,92 re216,109 rw221,127 s154,106 lk167,144 la186,172 rk209,148 ra230,173 t163,84",
            "245": "h184,103 u183,126 p192,147 s152,134 t112,92",
        },
    },
    {
        "name": "low_axe_idle",
        "clip": "idle",
        "gear": "axe",
        "mode": "one_hand_shield",
        "source": 1,
        "crop": [450, 282, 320, 246],
        "scale": 1,
        "uncertainty": 12,
        "grade": "B",
        "view": "Rear and above. The character stops facing the flint and logs slightly to screen left. The right hand lowers the short axe and the left arm carries a round shield. Gear obscures the shoulders.",
        "limit": "The settled part begins after approach and draw. Out-of-combat readiness, with a ground prop for a target. No breathing loop duration is implied.",
        "samples": {
            "50": "h191,91 u185,125 p192,158 re218,129 rw243,139 k294,114 s151,128 la175,197 ra205,206 t113,73",
            "59": "h192,91 u187,125 p191,159 re214,144 rw217,162 k253,153 s159,131 ra192,213 t104,81",
            "67": "h187,94 u185,128 p191,161 rw214,159 k252,149 s162,132 la179,200 ra206,205 t93,91",
            "80": "h190,94 u183,126 p189,162 rw213,160 k251,149 s162,129 la171,203 ra207,206 t95,89",
            "88": "h190,94 u183,126 p189,162 rw213,160 k251,149 s162,129 la171,203 ra207,206 t95,89",
        },
    },
    {
        "name": "flint_arc",
        "clip": "sweep",
        "gear": "axe",
        "mode": "one_hand_shield",
        "source": 1,
        "crop": [450, 282, 320, 246],
        "scale": 1,
        "uncertainty": 13,
        "grade": "C",
        "view": "Rear, high. Right arm opens to screen right, then sweeps left across the front. Left shield stays near the torso. Wide stance. Spark appears at f95.",
        "limit": "Ground flint ignition only. Useful for seeing a transverse blade path with a shield. Exclude fire, hit reaction, and target height from melee design.",
        "samples": {
            "90": "h193,108 u191,138 p187,169 rs208,125 re214,151 rw240,164 k283,182 rk220,180 ra215,219 t184,94",
            "92": "h186,94 u186,129 p191,166 rs208,115 re219,115 rw239,97 k300,92 s133,126 rk221,171 ra214,217 t188,95",
            "93": "h171,96 u176,134 p181,164 s135,137 rk206,176 ra213,214 t194,94",
            "94": "h141,102 u156,131 p163,166 g112,116 k72,125 s134,137 rk192,176 ra206,215 t186,94",
            "95": "u153,140 p158,168 g101,125 k65,126 s130,139 rk193,179 ra209,218 f183,83",
            "98": "u149,131 p155,168 g95,134 k23,147 s132,155 rk191,180 ra211,215 f180,101",
            "103": "h137,105 u144,132 p159,167 g94,133 k44,137 s123,153 rk191,179 ra211,216",
        },
    },
    {
        "name": "dual_ready",
        "clip": "idle",
        "gear": "axe",
        "mode": "dual_wield",
        "source": 26,
        "crop": [432, 126, 346, 310],
        "scale": 0.751,
        "uncertainty": 10,
        "grade": "B",
        "view": "High rear, looking toward an enemy at upper right. Two distinct short axe heads above the separated grips. The right hand is lower in projection. Feet apart.",
        "limit": "Only the near-side enemy of the pair is marked. Several idle frames appear identical. No independent wrist rotation or cadence can be read.",
        "samples": {
            "0": "h110,147 u109,155 p102,166 lw96,141 rw138,152 le97,146 re126,160 a116,122 k139,127 la88,182 ra119,181 t217,40",
            "48": "h110,147 u109,155 p103,166 lw95,141 rw138,152 le97,146 re126,160 a116,122 k139,127 la88,182 ra119,181 t217,40",
            "120": "h110,147 u109,155 p103,166 lw95,141 rw138,152 le97,146 re126,160 a116,122 k139,127 la88,182 ra119,181 t217,40",
            "155": "h110,147 u109,155 p103,166 lw95,141 rw138,152 le97,146 re126,160 a116,122 k139,127 la88,182 ra119,181 t217,40",
        },
    },
    {
        "name": "closing_run",
        "clip": "dash",
        "gear": "axe",
        "mode": "dual_wield",
        "source": 25,
        "crop": [432, 126, 346, 310],
        "scale": 0.751,
        "uncertainty": 11,
        "grade": "B",
        "view": "High rear. Two axes alternate with running steps. The opponent in the upper right draws closer as the camera tracks the attacker. Late in the run the near right axe comes up again.",
        "limit": "Ground approach to a normal attack. No special dash or quantified travel. Continue in crossing_strike. Blue aura does not indicate a physical guard.",
        "samples": {
            "170": "h110,147 u109,155 p103,166 lw95,141 rw138,152 le97,146 re126,160 a116,122 k139,127 la88,182 ra119,181 t244,53",
            "184": "h112,136 u111,144 p106,161 lw90,138 rw129,152 le97,134 re121,156 k130,130 la95,179 ra105,187 t224,62",
            "193": "h112,136 u111,144 p105,161 re117,152 rw123,166 k139,154 la85,185 t211,72",
            "206": "h117,141 u111,151 p100,165 re121,158 rw119,177 k139,185 la84,182 t198,94",
            "220": "h116,139 u113,149 p105,167 le99,135 lw91,141 re129,155 rw137,151 k146,136 la94,190 t180,116",
            "230": "h116,139 u113,149 p105,167 le99,135 lw91,141 re129,154 rw135,143 k128,114 la91,190 t167,121",
        },
    },
    {
        "name": "crossing_strike",
        "clip": "sweep",
        "gear": "axe",
        "mode": "dual_wield",
        "source": 25,
        "crop": [488, 202, 224, 210],
        "scale": 1.5,
        "uncertainty": 10,
        "grade": "B",
        "view": "High rear, target to upper right. First high blade moves from the right into a cross-body follow-through. Enemy flashes by f246. Both weapons appear on the left, then separate. Reverse strike from f270.",
        "limit": "The first hit follows the closing run. Two heads overlap the opposing sword and bright effects. Only an unambiguous raised right-hand head is side labelled. Do not infer a second hit in a single-hit game clip.",
        "samples": {
            "230": "h146,160 u139,177 p124,207 le111,151 lw84,162 re170,185 rw184,169 k175,116 t239,119",
            "238": "h137,165 u133,183 p120,211 le106,167 lw91,166 re167,194 rw194,181 k188,121 la91,252 ra153,247 t236,129",
            "242": "h172,165 u151,189 p131,217 g158,209 o106,219 la90,245 ra151,251 t239,133",
            "244": "h173,158 u152,183 p138,213 g117,198 o98,170 la90,244 ra151,251 t232,134",
            "246": "h170,154 u147,181 p138,215 g114,196 o79,178 la90,244 ra151,251 f237,122",
            "250": "h167,156 u145,182 p138,215 g110,193 o62,186 la90,244 ra151,251 f231,118",
            "260": "h133,176 u132,190 p125,216 lw100,187 rw180,192 a110,143 k161,144 la90,244 ra151,251 t232,134",
            "265": "h141,180 u137,192 p125,217 lw113,164 rw192,186 a154,136 k193,138 la90,244 ra151,251 t232,134",
            "270": "h134,185 u137,197 p125,218 g173,171 la95,249 ra150,254 t232,134",
            "274": "h151,175 u151,193 p129,217 g126,211 o193,266 la90,244 ra151,251 f236,128",
        },
    },
    {
        "name": "double_aerial_drop",
        "clip": "front",
        "gear": "axe",
        "mode": "dual_wield",
        "source": 26,
        "crop": [432, 126, 346, 310],
        "scale": 0.751,
        "uncertainty": 11,
        "grade": "C",
        "view": "High rear. A forward step leads to both axes being raised. Character separates from the shadow and drops into the opponent at upper right. Flash and UI obscure the arms.",
        "limit": "Airborne coordinated attack. No unilateral grounded front chop, wrist contact, or rise height established. Use only the sequencing of the upper-body raise and compression.",
        "samples": {
            "203": "h116,141 u111,151 p99,166 lw104,135 re125,161 rw127,173 k140,179 a129,128 la84,182 t169,80",
            "213": "h116,139 u111,146 p104,162 le99,133 lw93,140 re128,155 rw138,146 la94,186 t159,95",
            "216": "h113,116 u113,126 p108,149 le95,114 lw97,108 re132,125 rw133,113 a108,91 k132,96 la102,174 t153,94",
            "220": "h110,95 u111,100 p109,114 g85,82 o78,112 la91,135 ra106,142 t151,104",
            "223": "h113,95 u117,103 p114,113 g87,102 o69,122 t149,110",
            "226": "u128,113 p122,132 la86,147 t147,119",
            "228": "u133,116 p130,142 la103,160 ra115,173 t147,116",
            "230": "u131,137 p121,153 ra113,180 f153,105",
            "240": "h122,146 u119,158 p106,165 g123,172 o146,154 la86,169 t123,118",
        },
    },
    {
        "name": "hammer_carriage",
        "clip": "idle",
        "gear": "hammer",
        "mode": "auxiliary",
        "source": 29,
        "crop": [506, 246, 280, 234],
        "scale": 1.25,
        "uncertainty": 13,
        "grade": "C",
        "view": "High rear. Right hand carries hammer low. A targeting line points to upper right. The left arm is clear of the haft. Armor and horns obscure anatomy.",
        "limit": "Single hammer plus empty left hand, no shield or second hammer. The following attack drives the free side toward the ground. Hammer stays back. Use only to study single-handed carry.",
        "samples": {
            "0": "u163,146 p169,189 rs207,161 re195,196 rw196,218 b156,248 k233,207",
            "16": "u163,146 p169,189 rs207,161 re195,196 rw196,218 b156,248 k233,207",
            "20": "u172,142 p183,183 rs206,156 re213,183 rw202,203 b162,240 k229,184",
            "22": "u132,105 p148,161 rs171,111 re192,139 rw205,143 b209,203 k204,113",
            "24": "u148,115 p155,179 rs207,137 re229,158 rw227,176 b239,215 k219,129",
        },
    },
    {
        "name": "return_cut",
        "clip": "sweep",
        "gear": "axe",
        "mode": "one_hand_shield",
        "source": 4,
        "crop": [294, 206, 488, 306],
        "scale": 0.75,
        "uncertainty": 15,
        "grade": "C",
        "view": "Rear. The attack reverses and ends with a wide stance, right arm and shaft extended almost horizontally to screen right while the enemy remains on the left. The shield comes forward again.",
        "limit": "Second cut in the rush. Large effect near the contact. End extension is visible. No extra hit event should be added to the character.",
        "samples": {
            "273": "h155,89 u165,116 p190,139 rk220,161 ra237,183 lk148,163 s213,134 g132,137 t81,95",
            "278": "s154,136 f116,101 t57,113 rk226,157 ra245,180",
            "282": "h201,92 u202,116 p203,147 rs218,105 re237,110 rw261,111 k293,111 s162,130 lk168,169 la151,190 rk236,154 ra244,179 t54,132 f123,111",
            "286": "h195,100 u195,123 p194,154 rs214,115 re235,119 rw256,124 k309,127 s155,141 lk157,177 la135,201 rk219,168 ra225,190 t77,116",
        },
    },
]
MODES = ("one_hand_shield", "dual_wield")
ALIASES = dict(
    h="head",
    u="upper_center",
    p="pelvis",
    s="shield",
    t="target",
    k="tool_end",
    a="left_tool_end",
    g="grip_area",
    f="flash",
    o="unresolved_tool_end",
    b="butt",
)
for i, side in zip("lr", ("left", "right")):
    for j, joint in zip(
        "sewhka", ("shoulder", "elbow", "wrist", "hip", "knee", "ankle")
    ):
        ALIASES[i + j] = side + "_" + joint
SEGMENTS = COMMON_SEGMENTS + [
    ("left_wrist", "left_tool_end"),
    ("right_wrist", "tool_end"),
    ("right_wrist", "butt"),
    ("left_elbow", "shield"),
    ("shield", "target"),
    ("upper_center", "shield"),
    ("upper_center", "target"),
    ("upper_center", "flash"),
    ("grip_area", "unresolved_tool_end"),
]


def unpack_marks():
    marks = {}
    for record in ANNOTATIONS:
        meta = record.copy()
        suffix = meta["clip"]
        meta["clip"] = (
            "chr_wpn_axe_1h_" if suffix in ("idle", "block") else "chr_atk_axe_1h_"
        ) + suffix
        meta["source"] = str(meta["source"])
        meta["title"], meta["page"] = PAGES[meta["source"]]
        meta["samples"] = {}
        for frame, points in record["samples"].items():
            row = {}
            for token in points.split():
                key, x, y = re.fullmatch(r"([a-z]+)([0-9]+),([0-9]+)", token).groups()
                h.check(ALIASES[key] not in row, "Duplicate mark")
                row[ALIASES[key]] = [int(x), int(y)]
            meta["samples"][int(frame)] = row
        name = meta.pop("name")
        h.check(name not in marks, "Duplicate phase")
        marks[name] = meta
    return marks


MARKS = unpack_marks()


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
            k: np.rint(
                np.array(v)
                * [w, height]
                / np.rint(np.array([w, height]) * meta["scale"])
                + [x, y]
            ).astype(int)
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
                if k not in BODY
                else "silhouette estimate",
                grade="region"
                if k not in BODY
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
    groups = ("axe_1h",)
    prefixes = tuple(f"chr_{s}_{g}_" for s in ["wpn", "atk"] for g in groups)
    spec = json.loads(
        (h.BASE.parents[1] / "Data/character-anims/character-anims.json").read_bytes()
    )
    contracts = {
        m["grip_mode"]: {
            "chr_" + c["action_id"]: c
            for c in m["clips"]
            if c.get("weapon_anim_group") in groups
            and ("chr_" + c["action_id"]).startswith(prefixes)
        }
        for m in spec
        if m["grip_mode"] in MODES
    }
    with open(h.BASE / "motion429/all-actions.csv", encoding="utf-8-sig") as f:
        rows = {
            r["clip"]: r for r in csv.DictReader(f) if r["clip"].startswith(prefixes)
        }
    raw, d, arr = read(h.SRC / "amemori_sumiha.glb")
    h.check(hashlib.sha256(raw).hexdigest() == h.MODEL, "428 changed")
    legacy = {a["name"]: a for a in d["animations"] if a["name"].startswith(prefixes)}
    h.check(
        set(contracts) == set(MODES)
        and all(set(legacy) == set(rows) == set(contracts[m]) for m in MODES)
        and len(rows) == 5,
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
            game={m: contracts[m][name] for m in MODES},
        )
        output[name] = entry
    return output


def summarize(out):
    rows = []
    branches = []
    for name, e in out["catalog"].items():
        for p in out["events"][name]:
            frames = p["observations"]
            branches.append(
                dict(
                    clip=name,
                    gear=p["gear"],
                    mode=p["mode"],
                    phase=p["phase"],
                    grade=p["grade"],
                    samples=len(frames),
                    frames_observed=" ".join(str(s["frame"]) for s in frames),
                    window_seconds=f"{frames[0]['seconds']} to {frames[-1]['seconds']}",
                    title=p["title"],
                    page=p["page"],
                    url=p["url"],
                    view=p["occlusion_and_side"],
                    limit=p["limit"],
                )
            )
        for gear in ("axe", "hammer"):
            for mode in MODES:
                contract = e["game"][mode]
                candidates = [
                    p
                    for p in branches
                    if p["clip"] == name and p["gear"] == gear and p["mode"] == mode
                ]
                primary = (
                    min(candidates, key=lambda p: p["grade"]) if candidates else {}
                )
                rows.append(
                    dict(
                        clip=name,
                        gear=gear,
                        mode=mode,
                        description=contract["description"],
                        frames=contract["frames"],
                        loop=contract["loop"],
                        root_motion=contract["root_motion"],
                        hand=contract["hand"],
                        sockets="|".join(contract["active_sockets"]),
                        event="|".join(
                            f"{x['name']}@{x['frame']}" for x in contract["events"]
                        ),
                        grade=primary.get("grade", "GAP"),
                        primary=primary.get("phase", ""),
                        samples=primary.get("samples", 0),
                        title=primary.get("title", ""),
                        page=primary.get("page", ""),
                        url=primary.get("url", ""),
                        frames_observed=primary.get("frames_observed", ""),
                        window_seconds=primary.get("window_seconds", ""),
                        view=primary.get("view", ""),
                        limit=primary.get(
                            "limit",
                            "No matching equipment and action identified in reviewed footage.",
                        ),
                        others=" | ".join(
                            p["phase"] + " " + p["grade"]
                            for p in candidates
                            if p is not primary
                        ),
                        all_samples=sum(p["samples"] for p in candidates),
                    )
                )
    for filename, table in [("matrix.csv", rows), ("branches.csv", branches)]:
        with open(OUT / filename, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(table[0]))
            writer.writeheader()
            writer.writerows(table)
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
        scope="Sparse manual landmarks measured on grid-aligned views. Native image pixels from top left, y down. Angles above screen right positive. Skip directions below two uncertainty radii. Anatomy uses actor sides. Screen refers to image midpoint. Near and far are projection groups with uncertain side, reassessed per frame. A grip region does not establish wrist twist, side or finger shape. Tool end marks the visible head of the right-hand implement. Left tool end labels the left weapon. Unresolved tool end marks one visible head without reliable side. Shield and flash are separate region estimates. No digit, palm roll, blade normal or impact depth observation. No recovered depth or ground displacement.",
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
                        for k in ["grade", "title", "page", "limit", "gear", "mode"]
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
