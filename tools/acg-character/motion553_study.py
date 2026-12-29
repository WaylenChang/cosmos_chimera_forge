"""Anonymous 2-D posture landmarks for shield-led attacks. No frame/audio retention."""

from pathlib import Path
from hashlib import sha256
import json
import subprocess
from motion553_prop import h, OUT

FRONT = "chr_atk_sword_shield_guard_front"
DASH = "chr_atk_sword_shield_guard_dash"
SWEEP = "chr_atk_sword_shield_guard_sweep"
KEYS = "head shield_upper right_elbow right_wrist weapon_visible_end right_foot target".split()
# Crop-relative observations of actual 30 Hz samples. The cape often hides both legs.
MARKS = {
    FRONT: {
        187: [
            (128, 73),
            (129, 60),
            (141, 111),
            (155, 139),
            (177, 106),
            None,
            (122, 29),
        ],
        192: [
            (130, 80),
            (130, 59),
            (138, 118),
            (154, 145),
            (183, 103),
            None,
            (124, 34),
        ],
        199: [
            (130, 85),
            (131, 65),
            (139, 130),
            (154, 154),
            (190, 124),
            (149, 197),
            (128, 35),
        ],
        205: [
            (130, 95),
            (131, 72),
            (139, 136),
            (154, 160),
            (191, 129),
            (154, 211),
            (125, 36),
        ],
        211: [
            (132, 108),
            (128, 78),
            (139, 150),
            (155, 168),
            (186, 98),
            (161, 221),
            (123, 37),
        ],
        217: [
            (130, 119),
            (119, 85),
            (141, 155),
            (167, 176),
            (160, 117),
            (166, 231),
            (120, 41),
        ],
        223: [(124, 128), (105, 91), None, None, None, (163, 232), (121, 56)],
        230: [(138, 106), (110, 82), (154, 141), (162, 172), None, None, (150, 62)],
        239: [
            (119, 120),
            (134, 85),
            (117, 159),
            (154, 176),
            (176, 104),
            (158, 203),
            (144, 26),
        ],
        243: [
            (127, 119),
            (121, 93),
            (159, 134),
            (187, 102),
            (163, 29),
            (163, 218),
            (127, 33),
        ],
        247: [
            (135, 118),
            (119, 95),
            (154, 116),
            (153, 77),
            (142, 31),
            (167, 224),
            (140, 33),
        ],
        250: [
            (147, 113),
            (117, 85),
            (162, 133),
            (160, 111),
            None,
            (166, 206),
            (134, 52),
        ],
    },
    DASH: {
        345: [
            (125, 148),
            (118, 108),
            (145, 185),
            (154, 210),
            (179, 160),
            None,
            (123, 89),
        ],
        348: [
            (123, 135),
            (120, 95),
            (129, 172),
            (158, 202),
            (178, 156),
            None,
            (123, 76),
        ],
        351: [
            (125, 116),
            (128, 80),
            (124, 163),
            (156, 183),
            (168, 122),
            None,
            (141, 64),
        ],
        354: [
            (126, 106),
            (125, 73),
            (125, 146),
            (157, 163),
            (162, 103),
            None,
            (142, 49),
        ],
        357: [(123, 108), (114, 81), (146, 122), (145, 84), (139, 36), None, (146, 76)],
        360: [
            (128, 110),
            (114, 83),
            (151, 115),
            (148, 79),
            (144, 37),
            (159, 219),
            (145, 79),
        ],
        363: [
            (135, 114),
            (119, 87),
            (153, 148),
            (163, 150),
            (159, 88),
            (158, 204),
            (144, 71),
        ],
        366: [
            (134, 115),
            (126, 79),
            (153, 152),
            (162, 167),
            (163, 93),
            (153, 216),
            (145, 67),
        ],
        369: [
            (130, 108),
            (125, 77),
            (145, 148),
            (161, 165),
            (170, 106),
            (160, 204),
            (136, 53),
        ],
        372: [
            (139, 117),
            (123, 78),
            (145, 149),
            (164, 162),
            (178, 114),
            (155, 203),
            (128, 49),
        ],
    },
}
GAPS = [
    (
        "Zelda",
        "https://www.nintendo.com/jp/switch/az89a/guide/area02.html",
        "https://www.nintendo.com/jp/switch/az89a/assets/video/guide_area02_hint04_detail01.mp4",
        "444 f187-195 shield drops on attack",
    ),
    (
        "Zelda",
        "https://zelda.nintendo.com/skyward-sword-hd/gameplay/",
        "https://zelda.nintendo.com/skyward-sword-hd/assets/videos/gameplay/button-control.mp4",
        "444 f143-147 left shield trails the lateral stroke",
    ),
    (
        "Genshin",
        "https://gamewith.jp/genshin/article/show/236537",
        None,
        "No verifiable sword plus rigid shield guard attack identified in search",
    ),
    (
        "Monster Hunter Rise",
        "https://gamewith.jp/mhrize/article/show/246168",
        "https://img.gamewith.jp/common_movies/952fd39ff5d39d7e74be0bbcac1d5e43.mp4",
        "Guard cut, f16-18 rises, f19-24 bright effect obscures the contact, opposite hands",
    ),
    (
        "Monster Hunter Rise",
        "https://gamewith.jp/mhrize/article/show/246168",
        "https://img.gamewith.jp/common_movies/2751bbe921da4579b89c6ad21e883470.mp4",
        "Two-cut combo, f18-27 lateral stroke, left sword and right shield. Shield tilts sideways. Frontal protection unverified",
    ),
    (
        "Monster Hunter Rise",
        "https://gamewith.jp/mhrize/article/show/246168",
        "https://img.gamewith.jp/common_movies/ed6981dbb9f8b05806ad6a9008564dd7.mp4",
        "Shield bump, f18-35 shield-led rush, blade held back",
    ),
    (
        "Monster Hunter Wilds",
        "https://gamewith.jp/mhwilds/461258",
        "https://img.gamewith.jp/common_movies/2a192eb2d45f258dd4dad1987b3d8096.mp4",
        "Perfect guard into cut, f52-68 opens the shield",
    ),
    (
        "Diablo IV",
        "https://diablo4.blizzard.com/en-us/lord-of-hatred/",
        None,
        "No isolated shielded sword demonstration identified on the public page",
    ),
]


def run():
    specs = json.loads(
        (
            Path(__file__).resolve().parents[2]
            / "Data/character-anims/character-anims.json"
        ).read_bytes()
    )
    catalog = {
        "chr_" + row["action_id"]: row
        for spec in specs
        if spec["grip_mode"] == "one_hand_shield"
        for row in spec["clips"]
        if "chr_" + row["action_id"] in MARKS
    }
    study = dict(
        actor_sha256=h.MODEL,
        catalog=catalog,
        events={},
        method="Manual projections into 566x318 at 30Hz. +X right, +Y down. About 10px uncertainty on each visible landmark, 18px for clustered arms. Hidden left hand and legs omitted. Visible end may be truncated by occlusion. No metric depth. No exact weapon subtype, hand twist, stride length or digit solve from pixels.",
        open=[SWEEP],
        screened=GAPS,
    )
    for name, marks in MARKS.items():
        record = dict(
            page="https://gamewith.jp/eldenring/455470",
            video="https://img.gamewith.jp/common_movies/601a433b0774d8d878cb0b126bd07d89.mp4"
            if name == FRONT
            else "https://img.gamewith.jp/common_movies/6205c2d4555467f50bf8f95c696b31d6.mp4",
            author="GameWith",
            title="Elden Ring",
            confidence="B+ stationary blade and bright shield"
            if name == FRONT
            else "B short approach and thrust. Foreshortening and camera motion. Distance and speed are designed.",
        )
        vf = "fps=30,scale=566:318,select=" + "+".join("eq(n\\,%d)" % n for n in marks)
        z = subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-threads",
                "1",
                "-filter_threads",
                "1",
                "-discard:a",
                "all",
                "-i",
                record["video"],
                "-map",
                "0:v:0",
                "-an",
                "-vf",
                vf,
                "-fps_mode",
                "passthrough",
                "-frames:v",
                str(len(marks)),
                "-pix_fmt",
                "rgb24",
                "-f",
                "rawvideo",
                "-",
            ],
            stdout=subprocess.PIPE,
            timeout=40,
            check=True,
        )
        size = 566 * 318 * 3
        h.check(len(z.stdout) == len(marks) * size, "Frame count")
        record["samples"] = []
        x, y, scale = 160, 66, 1.0
        for i, (frame, row) in enumerate(marks.items()):
            xy = {
                k: [round(x + v[0] / scale, 1), round(y + v[1] / scale, 1)]
                for k, v in zip(KEYS, row, strict=True)
                if v
            }
            record["samples"].append(
                dict(
                    frame=frame,
                    sec=frame / 30,
                    points=xy,
                    rgb_sha256=sha256(z.stdout[i * size : (i + 1) * size]).hexdigest(),
                )
            )
        study["events"][name] = record
    OUT.mkdir(exist_ok=True)
    (OUT / "landmarks.json").write_text(json.dumps(study, indent=1), encoding="utf8")


if __name__ == "__main__":
    run()
