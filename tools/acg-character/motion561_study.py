"""Sparse, visible 2-D observations. Guard posture, recoil and lost balance stay distinct."""

from hashlib import sha256
from pathlib import Path
import csv
import json
import subprocess
import motion429_hands as h

OUT = h.BASE / "motion561"
DATA = Path(__file__).resolve().parents[2] / "Data/character-anims/character-anims.json"
B, H, C, G = "chr_block", "chr_block_hit", "chr_crouch_block", "chr_guard_break"
S, T, D = "one_hand_shield", "two_handed", "dual_wield"
# Original hand readings on magnified crops. Convert to a common 566 by 318 raster.
# Unknown joints, including hidden fingers, are deliberately absent.
STUDIES = [
    (
        B,
        S,
        "B",
        "Zelda BotW",
        "https://gamewith.jp/zeldabotw/article/show/268380",
        "https://img.gamewith.jp/common_movies/86de252d8275c64b0d55fd7fbd5a9580.mp4",
        [172, 116, 216, 202, 216, 202],
        "Rear view, large enemy above left. Shield on actor left, right hand remains low. f1-34 raise/brace and f78-90 settling are disjoint. Exclude the counter and flash between them.",
        "The camera follows the monster upward. Use relative positions. Return follows a parry and does not establish an unopposed release.",
        "head shield_arm shield_center right_wrist left_knee right_knee left_ankle right_ankle",
        {
            1: (
                "ready",
                (112, 70),
                (95, 96),
                None,
                (133, 109),
                (92, 127),
                (129, 127),
                (89, 147),
                (136, 150),
            ),
            10: (
                "ready",
                (111, 70),
                (95, 96),
                None,
                (133, 109),
                (92, 127),
                (129, 127),
                (89, 147),
                (136, 150),
            ),
            17: (
                "start_raise",
                (112, 70),
                (94, 96),
                None,
                (133, 109),
                (92, 127),
                (129, 127),
                (89, 147),
                (136, 150),
            ),
            20: (
                "raise",
                (113, 72),
                (92, 94),
                (89, 104),
                (136, 110),
                (96, 129),
                (129, 129),
                (89, 148),
                (137, 153),
            ),
            23: (
                "brace",
                (136, 77),
                (111, 94),
                (105, 91),
                (155, 118),
                (109, 143),
                (151, 142),
                (104, 166),
                (158, 174),
            ),
            26: (
                "brace",
                (147, 81),
                (120, 97),
                (117, 90),
                (168, 128),
                (117, 151),
                (164, 151),
                (113, 178),
                (174, 186),
            ),
            34: (
                "brace",
                (146, 82),
                (119, 97),
                (115, 91),
                (168, 128),
                (117, 151),
                (164, 151),
                (113, 178),
                (174, 186),
            ),
            78: (
                "settle",
                (137, 81),
                (117, 95),
                (111, 92),
                (158, 121),
                (111, 141),
                (154, 143),
                (107, 166),
                (167, 170),
            ),
            81: (
                "settle",
                (137, 81),
                (115, 95),
                (111, 92),
                (158, 121),
                (111, 141),
                (154, 143),
                (107, 166),
                (167, 170),
            ),
            83: (
                "lower",
                (134, 77),
                (116, 101),
                (104, 104),
                (154, 125),
                (111, 143),
                (154, 143),
                (108, 165),
                (160, 169),
            ),
            85: (
                "rest",
                (117, 74),
                (107, 99),
                None,
                (144, 122),
                (101, 138),
                (140, 137),
                (96, 159),
                (151, 164),
            ),
            90: (
                "rest",
                (108, 71),
                (98, 95),
                None,
                (136, 118),
                (95, 134),
                (134, 134),
                (91, 151),
                (145, 157),
            ),
        },
    ),
    (
        B,
        T,
        "B-",
        "Genshin Impact",
        "https://gamewith.jp/genshin/article/show/230375",
        "https://img.gamewith.jp/common_movies/bdbc46069a5ec760d8f1b2785786b5c0.mp4",
        [172, 90, 208, 208, 224, 224],
        "Open field without an opponent, camera behind. A large blade comes from the side into a diagonal cross-body guard as both feet spread. f8-36 only.",
        "Hilt area instead of individual palms. Camera zoom near f13. The following release is an attack, not a quiet lowering.",
        "head waist left_ankle right_ankle grip blade_end",
        {
            0: ("ready", (119, 54), (119, 103), (112, 152), (129, 151), None, None),
            8: (
                "draw",
                (120, 57),
                (120, 104),
                (99, 154),
                (136, 154),
                (143, 85),
                (219, 54),
            ),
            10: (
                "raise",
                (114, 64),
                (113, 106),
                (87, 136),
                (152, 157),
                (130, 77),
                (188, 132),
            ),
            13: (
                "raise",
                (114, 91),
                (109, 150),
                None,
                (165, 198),
                (133, 116),
                (206, 181),
            ),
            17: (
                "brace",
                (119, 92),
                (113, 162),
                (76, 206),
                (183, 219),
                (139, 115),
                (222, 165),
            ),
            21: (
                "brace",
                (118, 93),
                (113, 161),
                (74, 206),
                (181, 219),
                (138, 115),
                (219, 169),
            ),
            27: (
                "brace",
                (118, 94),
                (113, 162),
                (75, 206),
                (182, 218),
                (138, 115),
                (219, 169),
            ),
            33: (
                "brace",
                (118, 94),
                (112, 161),
                (75, 206),
                (182, 218),
                (138, 115),
                (219, 169),
            ),
            36: (
                "brace",
                (118, 94),
                (112, 161),
                (75, 206),
                (182, 218),
                (138, 115),
                (219, 169),
            ),
        },
    ),
    (
        C,
        S,
        "B",
        "Genshin Impact",
        "https://gamewith.jp/genshin/article/show/360000",
        "https://img.gamewith.jp/common_movies/e87e97ad473fdc5f4a30d22247819690.mp4",
        [186, 108, 192, 200, 240, 250],
        "Incoming attacker at the upper centre. Rear oblique view. Shield close to cheek, shaft across waist, forward leg deeply bent and feet staggered. Low hold f8-26 before the charged action. Adjacent bright attack is excluded.",
        "The glowing field is not the physical shield. The hand is hidden under the round plate. The flank and trailing knee are approximate. A combat lunge informs low bracing only, not a fully measured crouch transition.",
        "head waist shield_center shaft_left shaft_right near_knee far_ankle near_ankle",
        {
            1: (
                "ready",
                (120, 47),
                (118, 86),
                (119, 45),
                None,
                None,
                (132, 117),
                (104, 138),
                (137, 146),
            ),
            4: (
                "prepare",
                (121, 60),
                (115, 99),
                (123, 54),
                None,
                None,
                (131, 121),
                (102, 136),
                (138, 158),
            ),
            8: (
                "low",
                (116, 92),
                (115, 136),
                (133, 88),
                (27, 102),
                (207, 120),
                (147, 165),
                (90, 177),
                (149, 215),
            ),
            11: (
                "low",
                (114, 96),
                (114, 144),
                (138, 75),
                (25, 89),
                (212, 113),
                (144, 173),
                (91, 177),
                (148, 220),
            ),
            14: (
                "low",
                (114, 94),
                (114, 145),
                (135, 74),
                (29, 82),
                (211, 107),
                (144, 172),
                (91, 178),
                (149, 226),
            ),
            18: (
                "low",
                (114, 92),
                (113, 143),
                (136, 72),
                (34, 91),
                (213, 96),
                (144, 171),
                (90, 173),
                (150, 224),
            ),
            22: (
                "low",
                (114, 91),
                (113, 141),
                (137, 69),
                (43, 98),
                (214, 94),
                (144, 170),
                (89, 172),
                (150, 224),
            ),
            26: (
                "low",
                (114, 91),
                (113, 141),
                (136, 69),
                (43, 98),
                (214, 94),
                (144, 170),
                (89, 172),
                (150, 224),
            ),
        },
    ),
    (
        H,
        T,
        "B",
        "Monster Hunter Wilds",
        "https://gamewith.jp/mhwilds/461256",
        "https://img.gamewith.jp/common_movies/c4491167260395039bea37f9dba08b9a.mp4",
        [188, 110, 192, 192, 225, 225],
        "Forward monster above centre. Large sword set diagonally across the head and shoulder. Impact around f34-35 drives it down. Dust and recoil f40-54 while guard remains. This is separate from the rejected 444 estimate.",
        "Heavy gear obscures wrist axes. Boots obscured by grass and caption. The subsequent attack is excluded. Contact is a visual window.",
        "head waist grip blade_low handle_high",
        {
            16: ("lift", (112, 102), (110, 166), (123, 123), (48, 179), (157, 77)),
            22: ("set", (111, 115), (103, 166), (147, 98), (65, 178), (200, 38)),
            28: ("brace", (116, 121), (111, 180), (144, 99), (27, 199), (202, 40)),
            30: ("brace", (116, 119), (111, 180), (144, 98), (28, 194), (203, 39)),
            32: ("brace", (115, 120), (110, 181), (145, 99), (28, 194), (202, 40)),
            35: ("impact", (123, 127), (113, 185), (146, 130), (28, 205), None),
            40: ("recoil", (131, 102), (129, 169), (161, 108), (48, 210), (205, 48)),
            45: ("recoil", (127, 101), (131, 164), (159, 104), (57, 204), (208, 49)),
            54: ("return", (120, 126), (127, 182), (149, 124), (68, 215), (196, 75)),
            63: ("return", (122, 137), (115, 183), (119, 126), (12, 178), (194, 49)),
        },
    ),
    (
        H,
        S,
        "B",
        "Elden Ring",
        "https://gamewith.jp/eldenring/455470",
        "https://img.gamewith.jp/common_movies/601a433b0774d8d878cb0b126bd07d89.mp4",
        [160, 66, 242, 252, 224, 234],
        "Above and behind. Attack comes from high centre, first contact at f219-220, shield retained while the body yields, recovers and redirects. Exclude the second impact by f229 and unrelated sword thrust f243-247.",
        "Plate and shoulder are much clearer than hands. A bright hit hides the head. Cloak conceals lower legs. Same source as 553 but this records the earlier guarded reaction separately.",
        "head shield_upper right_elbow right_wrist right_foot",
        {
            211: ("ready", (122, 99), (114, 68), (128, 131), (142, 151), (151, 204)),
            215: ("ready", (118, 102), (117, 72), (121, 140), (146, 161), (153, 209)),
            218: ("brace", (120, 106), (107, 80), (141, 144), (160, 156), (151, 212)),
            219: ("contact_window", None, (99, 82), None, None, None),
            220: ("impact", None, (95, 88), None, None, None),
            221: ("recoil", None, (94, 90), None, None, (149, 225)),
            223: ("recoil", (133, 120), (99, 81), None, None, (153, 220)),
            225: ("redirect", (129, 109), (99, 77), None, None, (150, 205)),
            228: ("redirect", (128, 109), (103, 76), None, None, None),
        },
    ),
    (
        G,
        S,
        "B-",
        "Dark Souls II",
        "https://www.youtube.com/watch?v=_AL9WuPfkH0&t=219s",
        "https://www.youtube.com/watch?v=_AL9WuPfkH0",
        [180, 20, 280, 196, 280, 196],
        "Observe the FAR defender facing camera, shield on screen right and sword on screen left. f6591-6603 covers the chest. Front strike at f6607, defender recedes, arms spread f6615-6627 and shield is retained at the side. No equipment shatter.",
        "Off-axis incoming attack from below-left. Camera follows attacker. Chest lock is a HUD proxy. Foreground weapon occludes return and a later attack interrupts. No measured full 1.5 s recovery or posture meter.",
        "head chest_lock right_wrist left_shield sword_end right_foot left_foot",
        {
            6591: (
                "brace",
                (137, 78),
                (130, 91),
                None,
                (148, 115),
                None,
                None,
                (151, 157),
            ),
            6595: (
                "brace",
                (164, 78),
                (158, 91),
                None,
                (170, 122),
                None,
                (144, 156),
                (169, 161),
            ),
            6599: (
                "brace",
                (187, 85),
                (183, 93),
                None,
                (185, 122),
                None,
                None,
                (181, 171),
            ),
            6603: (
                "brace",
                (210, 84),
                (202, 93),
                None,
                (199, 119),
                None,
                None,
                (215, 161),
            ),
            6607: (
                "contact",
                None,
                (216, 76),
                None,
                (228, 111),
                None,
                (194, 142),
                (231, 157),
            ),
            6611: (
                "yield",
                (216, 41),
                (217, 65),
                None,
                (242, 87),
                None,
                (186, 118),
                (226, 126),
            ),
            6615: (
                "yield",
                (204, 32),
                (199, 45),
                (167, 43),
                (221, 58),
                None,
                (164, 117),
                (192, 112),
            ),
            6619: (
                "open",
                (168, 29),
                (164, 42),
                (125, 24),
                (199, 44),
                None,
                None,
                (169, 107),
            ),
            6623: (
                "open",
                (140, 28),
                (140, 44),
                (106, 34),
                (173, 52),
                None,
                None,
                None,
            ),
            6627: (
                "open",
                (131, 40),
                (128, 54),
                (98, 48),
                (157, 72),
                (107, 20),
                None,
                (139, 111),
            ),
            6631: (
                "lower",
                (123, 58),
                (122, 69),
                (86, 71),
                (153, 86),
                (99, 38),
                None,
                None,
            ),
            6635: (
                "occluded",
                (116, 64),
                (119, 78),
                None,
                (148, 103),
                None,
                None,
                None,
            ),
        },
    ),
]


def decode(url, frames):
    start = 6570 if "_AL9" in url else 0
    if "youtube.com" in url:
        r = subprocess.run(
            [
                "yt-dlp",
                "--no-cache-dir",
                "--no-playlist",
                "--no-warnings",
                "--socket-timeout",
                "8",
                "--retries",
                "0",
                "-f",
                "bestvideo[height<=360][acodec=none]",
                "-g",
                url,
            ],
            timeout=25,
            capture_output=True,
        )
        url = r.stdout.decode().strip()
        if r.returncode or not url.startswith("https://") or "\n" in url:
            raise ValueError("No public silent rendition")
    vf = "fps=30,scale=566:318,select=" + "+".join(
        "eq(n\\,%d)" % n for n in (i - start for i in frames)
    )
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
            *(["-ss", str(start // 30)] if start else []),
            "-i",
            url,
            "-map",
            "0:v:0",
            "-an",
            "-vf",
            vf,
            "-fps_mode",
            "passthrough",
            "-frames:v",
            str(len(frames)),
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        capture_output=True,
        timeout=32,
    )
    size = 566 * 318 * 3
    if z.returncode or len(z.stdout) != size * len(frames):
        raise ValueError("Current public stream unavailable")
    return [
        sha256(z.stdout[i * size : (i + 1) * size]).hexdigest()
        for i in range(len(frames))
    ]


def run():
    specs = json.loads(DATA.read_bytes())
    wanted = [B, H, C, G]
    contract = {
        (str("chr_" + r["action_id"]), s["grip_mode"]): r
        for s in specs
        for r in s["clips"]
        if "chr_" + r["action_id"] in wanted
    }
    h.check(
        set(contract) == {(clip, mode) for clip in wanted for mode in [T, S, D]},
        "Expected twelve explicit contracts",
    )
    previous = {}
    with (h.BASE / "motion444/matrix.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["clip"] in wanted:
                previous[row["clip"]] = row
    h.check(set(previous) == set(wanted), "Historical rows")
    file = OUT / "landmarks.json"
    old = json.loads(file.read_bytes()) if file.exists() else {"events": {}}
    rows = []
    result = {
        "actor_sha256": h.MODEL,
        "contract_sha256": sha256(DATA.read_bytes()).hexdigest(),
        "method": "Manually marked visible joint and object centres, 566x318 px at 30 Hz. X right and Y down from top left. Allow about 10px, up to 18px under armour, cropping or glow. Missing means hidden or unsafe to identify. Camera scale changes. No 3D positions, hand torsion or inferred finger motion.",
        "previous": previous,
        "events": {},
    }
    for key, c in contract.items():
        clip, mode = key
        h.check(
            c["frames"] == dict(zip(wanted, [30, 16, 28, 45]))[clip]
            and not c["root_motion"]
            and not c["loop"],
            "Duration",
        )
        h.check(
            c["events"]
            == ([dict(name="ev_spawn_fx", frame=2, time_ms=67)] if clip == H else []),
            "Event",
        )
        row = dict(
            clip=clip,
            grip_mode=mode,
            hand=c["hand"],
            frames=c["frames"],
            event="ev_spawn_fx@2" if clip == H else "",
            status="open",
            confidence="none",
            source="",
            screen_samples=0,
            source_range="",
            prior_444=previous[clip]["status"],
            observed="",
            limits="",
            page="",
            video="",
        )
        study = dict(contract=c, observations=[])
        match = [t for t in STUDIES if t[:2] == key]
        if not match:
            row["limits"] = (
                "Contract says hand none. Retention and stance failure require a specific unarmed or interrupted-weapon study."
                if c["hand"] == "none"
                else "No sustained low hold verified for this grip."
                if clip == C
                else "No matching dual-wield study. Shield and large-weapon cues are not transferable as hand contacts."
            )
        else:
            ((_, _, rating, game, page, url, crop, observed, limits, keys, marks),) = (
                match
            )
            row.update(
                status="partial"
                if rating.startswith("C") or clip in (G, B)
                else "phase",
                confidence=rating,
                source=game,
                screen_samples=len(marks),
                source_range=str(min(marks)) + "-" + str(max(marks)),
                observed=observed,
                limits=limits,
                page=page,
                video=url,
            )
            cached = old["events"].get(clip, {}).get(mode, {})
            if (
                cached.get("decision", {}).get("video") == url
                and [i["frame"] for i in cached["observations"]] == list(marks)
                and all(i["rgb_sha256"] for i in cached["observations"])
            ):
                hashes = [i["rgb_sha256"] for i in cached["observations"]]
            else:
                try:
                    hashes = decode(url, marks)
                except (ValueError, subprocess.TimeoutExpired):
                    hashes = [None] * len(marks)
            x, y, w, ht, dw, dh = crop
            for (frame, (phase, *points)), digest in zip(
                marks.items(), hashes, strict=True
            ):
                xy = {
                    k: [round(x + px[0] * w / dw, 2), round(y + px[1] * ht / dh, 2)]
                    for k, px in zip(keys.split(), points, strict=True)
                    if px is not None
                }
                h.check(
                    all(0 <= a < 566 and 0 <= b < 318 for a, b in xy.values()),
                    "Point outside",
                )
                study["observations"].append(
                    dict(
                        frame=frame,
                        sec=frame / 30,
                        phase=phase,
                        points=xy,
                        rgb_sha256=digest,
                    )
                )
            print(key, len(marks), sum(bool(a) for a in hashes), flush=True)
        rows.append(row)
        result["events"].setdefault(clip, {})[mode] = dict(**study, decision=row)
    OUT.mkdir(exist_ok=True)
    (OUT / "landmarks.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1), encoding="utf8"
    )
    with (OUT / "matrix.csv").open("w", encoding="utf-8-sig", newline="") as f:
        table = csv.DictWriter(f, fieldnames=list(rows[0]))
        table.writeheader()
        table.writerows(
            sorted(rows, key=lambda r: (wanted.index(r["clip"]), r["grip_mode"]))
        )


if __name__ == "__main__":
    run()
