"""Review 444 and Nintendo shield projections. Numeric marks only, no audio/video output."""

from pathlib import Path
from hashlib import sha256
import json
import subprocess
from motion543_prop import h, OUT

DASH = "chr_atk_sword_1h_dash"
IDLE = "chr_wpn_sword_1h_idle"
BLOCK = "chr_wpn_sword_1h_block"
KEYS = "head waist left_knee left_ankle right_knee right_ankle shield right_elbow right_wrist sword_end target".split()
# Crop-relative marks from 566x318 screens. None denotes an obscured or clipped landmark.
MARKS = {
    IDLE: {
        136: [
            (169, 91),
            (160, 176),
            (126, 205),
            (132, 247),
            (177, 202),
            (196, 237),
            None,
            (210, 135),
            (220, 131),
            None,
            (119, 104),
        ],
        139: [
            (171, 91),
            (159, 176),
            (128, 207),
            (130, 248),
            (176, 206),
            (195, 235),
            None,
            (205, 140),
            (216, 131),
            (296, 89),
            (119, 104),
        ],
        145: [
            (152, 90),
            (148, 176),
            (124, 204),
            (131, 249),
            (165, 202),
            (176, 229),
            (105, 162),
            None,
            None,
            None,
            (113, 97),
        ],
        149: [
            (151, 90),
            (148, 176),
            (125, 204),
            (131, 249),
            (164, 200),
            (175, 229),
            (113, 162),
            None,
            None,
            (97, 100),
            (111, 97),
        ],
        153: [
            (149, 89),
            (146, 175),
            (127, 204),
            (134, 247),
            (164, 200),
            (174, 229),
            (117, 162),
            None,
            None,
            (93, 103),
            (111, 97),
        ],
        157: [
            (151, 90),
            (147, 176),
            (131, 207),
            (134, 248),
            (164, 200),
            (175, 229),
            (119, 162),
            None,
            None,
            (102, 102),
            (111, 97),
        ],
        165: [
            (151, 90),
            (147, 176),
            (130, 206),
            (134, 248),
            (164, 201),
            (176, 229),
            (110, 161),
            None,
            None,
            None,
            (111, 97),
        ],
    },
    DASH: {
        164: [
            (126, 110),
            (125, 173),
            (98, 197),
            (91, 232),
            (146, 195),
            (156, 222),
            (100, 153),
            (164, 162),
            (175, 166),
            (255, 149),
            (196, 94),
        ],
        174: [
            (114, 106),
            (118, 171),
            (90, 198),
            (79, 237),
            (137, 198),
            (143, 230),
            (90, 153),
            (150, 157),
            (171, 157),
            (250, 123),
            (198, 94),
        ],
        181: [
            (136, 105),
            (137, 178),
            (105, 205),
            (92, 242),
            (157, 199),
            (164, 232),
            (68, 146),
            None,
            None,
            None,
            (151, 99),
        ],
        185: [
            (146, 107),
            (145, 179),
            (119, 202),
            (104, 241),
            (165, 201),
            (176, 230),
            (84, 129),
            None,
            None,
            None,
            (124, 99),
        ],
        187: [
            (148, 106),
            (153, 174),
            (126, 196),
            (124, 230),
            (166, 191),
            (182, 219),
            (96, 131),
            None,
            None,
            None,
            (102, 97),
        ],
        189: [
            (146, 108),
            (161, 174),
            (148, 219),
            (163, 246),
            None,
            (174, 229),
            (118, 183),
            None,
            None,
            None,
            (79, 97),
        ],
        190: [
            (139, 110),
            (163, 174),
            (145, 222),
            (170, 249),
            None,
            None,
            (144, 184),
            None,
            None,
            None,
            (73, 94),
        ],
        191: [
            (144, 113),
            (162, 175),
            None,
            (169, 249),
            None,
            None,
            (157, 187),
            None,
            None,
            None,
            (74, 95),
        ],
        192: [
            (145, 114),
            (166, 177),
            None,
            (176, 247),
            None,
            None,
            (158, 186),
            None,
            None,
            None,
            (82, 91),
        ],
        195: [
            (154, 111),
            (165, 177),
            None,
            (175, 246),
            None,
            None,
            (137, 186),
            None,
            None,
            None,
            (100, 87),
        ],
        198: [
            (153, 112),
            (165, 176),
            None,
            (178, 247),
            None,
            None,
            (134, 185),
            None,
            None,
            None,
            (91, 87),
        ],
        203: [
            (149, 108),
            (156, 170),
            (132, 205),
            (144, 248),
            (169, 197),
            (181, 222),
            (113, 159),
            None,
            (193, 162),
            None,
            (106, 93),
        ],
    },
    BLOCK: {
        0: [
            (158, 148),
            (144, 226),
            (130, 245),
            (121, 265),
            (165, 263),
            (158, 303),
            (169, 176),
            (179, 197),
            (208, 204),
            (244, 162),
            (292, 62),
        ],
        14: [
            (158, 148),
            (144, 226),
            (130, 245),
            (121, 265),
            (165, 263),
            (158, 303),
            (169, 176),
            (179, 202),
            (213, 208),
            (250, 159),
            (249, 106),
        ],
        19: [
            (163, 151),
            (146, 227),
            (127, 244),
            (120, 265),
            (168, 260),
            (160, 304),
            (172, 181),
            (181, 206),
            (211, 210),
            (246, 165),
            (225, 131),
        ],
        21: [
            (159, 154),
            (148, 227),
            (128, 244),
            (119, 265),
            (167, 261),
            (160, 304),
            (168, 183),
            (180, 206),
            (208, 210),
            (234, 171),
            (207, 145),
        ],
        23: [
            (157, 156),
            (146, 229),
            (128, 245),
            (119, 265),
            (166, 265),
            (159, 303),
            (139, 180),
            (180, 214),
            (205, 231),
            (241, 213),
            (190, 168),
        ],
        25: [
            (158, 155),
            (148, 225),
            (125, 245),
            (120, 264),
            (174, 264),
            (161, 304),
            (179, 174),
            (133, 217),
            (148, 249),
            (226, 308),
            None,
        ],
        27: [
            (162, 163),
            (145, 227),
            (127, 245),
            (120, 264),
            (173, 262),
            (161, 304),
            (178, 176),
            (129, 215),
            (148, 255),
            (226, 305),
            (215, 107),
        ],
        29: [
            (162, 163),
            (146, 226),
            (127, 245),
            (120, 264),
            (173, 262),
            (161, 304),
            (176, 176),
            (127, 215),
            (147, 254),
            (231, 297),
            (244, 69),
        ],
        32: [
            (163, 162),
            (145, 225),
            (127, 245),
            (120, 264),
            (173, 262),
            (161, 304),
            (174, 175),
            (129, 214),
            (148, 249),
            (235, 287),
            None,
        ],
        36: [
            (175, 153),
            (155, 236),
            (136, 251),
            (134, 274),
            (168, 280),
            (174, 315),
            (181, 176),
            (178, 216),
            (214, 232),
            (295, 212),
            None,
        ],
    },
}


def run():
    prior = json.loads((OUT.parent / "motion444/observations.json").read_bytes())[
        "studies"
    ]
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
        method="Manual joint centres and tool endpoints. +X right +Y down, 566x318 30Hz. Estimated +/-10px, +/-16px for clustered joints. No inferred depth, twist, digit tracking or root travel. Targets are opponent, impact flash, or incoming and rebound projectile. Missing keys hidden, clipped or ambiguous.",
    )
    for name, marks in MARKS.items():
        record = dict(
            page="https://zelda.nintendo.com/skyward-sword-hd/gameplay/",
            video="https://zelda.nintendo.com/skyward-sword-hd/assets/videos/gameplay/motion-shield.mp4",
            author="Nintendo",
        )
        if name in prior:
            record = {
                k: prior[name][k]
                for k in [
                    "page",
                    "video",
                    "author",
                    "source_frame_range",
                    "pixel_sha256",
                    "summary",
                ]
            }
            record["paired_source"] = "../motion444/observations.json"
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
        x, y, scale = (152, 74, 1.5) if name == BLOCK else (138, 30, 1.0)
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
