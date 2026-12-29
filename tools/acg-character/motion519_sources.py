"""519. Manual 2D observations of seven prop interactions on the 428 contract.

Only the numbers and provenance are serialized. Run from the repository root.
A dash means occluded, outside crop, or absent. Each marker is x,y pixels.
"""

from pathlib import Path
import csv
import json
import re
import numpy as np
from human_deformation import read
import motion429_hands as h
from motion429_rig import require

OUT = h.BASE / "motion519"
PLAN = Path("docs/pipeline/characters/skeleton_actions.md")
ROUTES = {
    "chr_backpack_open": (
        "unsling",
        "Search after lowering. No evidence for putting the same backpack back on.",
        "Socket_Back_Pack",
    ),
    "chr_handbook_open": (
        "pages",
        "Open reading loop only. Pick up the page edge, guide across gutter, flatten and settle.",
        "Book, separate covers and flexible page required",
    ),
    "chr_item_use_self": (
        "drink",
        "Frame 24 in the lip-contact plateau. No object release.",
        "Drink bottle, new neck and grip needed",
    ),
    "chr_item_use_other": (
        "horse",
        "Frame 20 at voluntary transfer to a creature. Use the treat close-up for the contact only.",
        "Small edible item. Recipient mouth anchor required",
    ),
    "chr_trap_place": (
        "recover",
        "Frame 22 proposed near device removal on recovery only. Placement unresolved.",
        "Disc target on ground",
    ),
    "chr_field_deploy": (
        "field",
        "Frame 30 at formation. Keep the summoned source anchored through caster recovery.",
        "Empty hand cast. No physical item required",
    ),
    "chr_sup_war_banner_plant": (
        "summon",
        "Frame 20 must coincide with ground contact of a physical banner. No matching hold established.",
        "WarBanner.glb, both hands",
    ),
}

VIEWS = {
    "unsling": (
        {
            "title": "woman unpacking her backpack in the beach",
            "page": "https://www.pexels.com/video/woman-unpacking-her-backpack-in-the-beach-5937573/",
            "url": "https://videos.pexels.com/video-files/5937573/5937573-sd_640_360_25fps.mp4",
            "fps": 25,
            "clip": "chr_backpack_open",
            "grade": "B",
            "by": "Taryn Elliott",
            "crop": "640x360 > x72 y38 w244 h278 > 197x224",
            "view": "Rear three-quarter. Pack transfers from back toward screen right as wearer steps left. Wearer turns right, bends, lowers it vertically to sand and reaches for opening.",
            "limit": "Medium head and bag, low wrists near straps, feet overlap. Separate walk and turn before search. No remount. Preserve only release, shift and lowering.",
            "keys": "frame phase head hip strap_hand pack foot_A foot_B",
        },
        """
80 wear 168,72 177,126 156,108 189,112 150,194 -
100 unsling 139,70 144,127 169,78 175,116 136,192 151,197
120 carry 120,74 122,134 146,96 156,126 115,191 146,198
140 side 101,77 102,133 - 124,130 95,191 116,194
160 cross 85,74 86,132 - - 90,191 85,195
180 plant 71,72 73,128 - - 55,184 95,192
200 turn 62,65 54,124 84,109 - 56,182 59,182
220 bend 63,69 44,124 65,123 75,134 46,182 55,184
240 lower 61,81 35,130 71,132 76,148 38,180 54,181
260 ground 57,98 35,150 70,155 68,170 35,178 -
280 reach 55,122 44,174 66,153 71,171 37,181 -
320 search 50,120 42,173 64,167 71,172 39,178 -
""",
    ),
    "search": (
        {
            "title": "person getting food in backpack",
            "page": "https://www.pexels.com/video/person-getting-food-in-backpack-7815853/",
            "url": "https://videos.pexels.com/video-files/7815853/7815853-sd_640_360_25fps.mp4",
            "fps": 25,
            "clip": "chr_backpack_open",
            "grade": "B",
            "by": "Taryn Elliott",
            "crop": "640x360 > 223x125",
            "view": "Overhead. Arm from upper right parts the opening and reaches down. Lower hand anchors the front. A small packet rises toward upper right.",
            "limit": "Hands and pack medium, packet low. Lost hand inside bag omitted. No shoulders, strap threading, return or stable lower body.",
            "keys": "frame phase upper_hand anchor_hand mouth packet",
        },
        """
0 part 96,41 77,82 83,61 -
24 pull 91,39 70,84 82,61 -
48 reach 104,47 72,81 83,62 -
72 in 83,61 66,81 83,61 -
96 inside - 69,80 83,64 -
120 lift 80,40 64,70 80,66 70,51
144 inspect 78,41 61,65 82,68 68,52
168 out 145,22 125,32 83,68 135,17
""",
    ),
    "pages": (
        {
            "title": "a woman flipping pages of a book",
            "page": "https://www.pexels.com/video/a-woman-flipping-pages-of-a-book-7423633/",
            "url": "https://videos.pexels.com/video-files/7423633/7423633-sd_360_640_30fps.mp4",
            "fps": 29.97,
            "clip": "chr_handbook_open",
            "grade": "A",
            "by": "Gustavo Fring",
            "crop": "360x640 > x0 y94 w330 h408 > 196x242",
            "view": "Frontal three-quarter. Eyes down. Actor-left palm cradles the spine from below, actor-right hand lifts a page on image left and passes it across the gutter to image right. Reading posture returns.",
            "limit": "Head, supporting hand and gutter high, page tip medium. Turning hand hidden behind covers for much of the shot. No closed cover, opening hinge, lower body or foot evidence.",
            "keys": "frame phase head left_shoulder left_palm right_palm gutter sheet_tip",
        },
        """
100 reading 108,67 163,130 83,202 - 61,164 -
120 reading 106,68 163,129 84,204 - 62,167 -
140 edge 108,67 163,128 83,208 - 59,175 101,154
160 prepare 108,69 164,131 89,216 61,173 63,183 103,136
180 pinch 107,68 164,130 88,216 23,162 64,183 69,130
200 lift 107,68 164,130 89,216 32,169 64,184 35,151
220 pass 108,69 164,130 86,212 - 60,182 71,130
240 flat 108,68 164,130 84,211 - 60,176 -
260 settle 108,68 163,129 82,209 - 58,176 -
""",
    ),
    "drink": (
        {
            "title": "a woman drinking from a water bottle",
            "page": "https://www.pexels.com/video/a-woman-drinking-from-a-water-bottle-4859448/",
            "url": "https://videos.pexels.com/video-files/4859448/4859448-sd_640_360_25fps.mp4",
            "fps": 25,
            "clip": "chr_item_use_self",
            "grade": "A",
            "by": "Ketut Subiyanto",
            "crop": "640x360 > x144 y14 w390 h344 > 205x180",
            "view": "Left-facing profile. One hand raises the open sport bottle from lower chest, upper arm follows, base swings upward and spout stays at mouth. Elbow lowers on withdrawal.",
            "limit": "Mouth, cap and body high, near elbow and hand medium, opposite hand hidden. Tall bottle with hinged cap. A small potion bottle needs a new grip, no foot evidence.",
            "keys": "frame phase head shoulder elbow palm mouth spout base",
        },
        """
0 ready 130,58 161,99 181,165 105,171 127,77 85,139 -
25 lift 128,52 162,95 182,169 99,172 116,71 88,126 -
50 approach 135,47 158,99 131,154 84,87 117,62 109,58 52,108
75 lip 136,48 150,97 111,140 79,60 120,57 116,57 45,65
100 sip 137,48 152,97 102,136 79,56 119,56 116,55 44,56
125 hold 137,48 152,97 102,136 79,56 119,56 116,55 44,56
150 hold 137,49 152,97 102,136 80,57 119,57 117,57 45,58
175 hold 137,49 152,97 103,137 82,58 120,57 118,57 47,59
200 finish 138,50 154,98 106,137 84,59 121,59 119,60 48,60
225 away 137,49 152,100 132,153 88,78 127,65 117,66 57,94
250 down 144,54 175,112 - - 130,71 113,165 -
275 rest 144,54 175,112 - - 130,72 111,162 -
""",
    ),
    "treat": (
        {
            "title": "a woman giving a treat to a dog",
            "page": "https://www.pexels.com/video/a-woman-giving-a-treat-to-a-dog-5983277/",
            "url": "https://videos.pexels.com/video-files/5983277/5983277-sd_640_360_30fps.mp4",
            "fps": 29.97,
            "clip": "chr_item_use_other",
            "grade": "B",
            "by": "Martina Tomšič",
            "crop": "640x360 > 240x135",
            "view": "Person on screen right presents a small treat between thumb and index toward the dog at screen left. Dog leans into hand. Hand retracts as its head follows.",
            "limit": "Nose and fingertips medium. Item and exact release hidden at mouth. Lower arms partly occluded. Seated target-height analogy, no force or dosage inference.",
            "keys": "frame phase handler_head wrist fingertips dog_head muzzle",
        },
        """
90 prepare 177,33 142,89 138,72 78,87 113,91
105 offer 174,31 139,88 124,72 79,85 113,89
120 present 173,32 130,88 116,74 74,88 103,87
135 approach 173,32 130,89 115,75 76,87 106,82
150 touch 172,31 131,89 116,77 81,86 115,78
165 take 173,32 130,89 114,76 85,85 117,76
180 withdraw 173,32 131,92 119,74 85,84 118,74
195 clear 174,33 132,92 118,76 84,84 112,80
""",
    ),
    "horse": (
        {
            "clip": "chr_item_use_other",
            "title": "The Legend of Zelda Breath of the Wild / How to Feed Your Horse Unlimited Food",
            "page": "https://www.youtube.com/watch?v=OYIJT2l4w5c",
            "url": "https://www.youtube.com/watch?v=OYIJT2l4w5c&t=79s",
            "fps": 30,
            "grade": "B",
            "by": "public video, normalized 30 Hz grid",
            "crop": "640x360 > x190 y118 w214 h168 > 214x168",
            "view": "Profile, actor on the right facing left. Horse lowers head toward offered apple. The red shape vanishes and the hands lower. Use target height and stance. Earlier demonstration intentionally withdraws food.",
            "limit": "Medium head and torso, low apple and glove. Horse and gear overlap. In-game transfer skips the last gap. Use the dog close-up for fingertip approach, preserving the gameplay recipient as a creature.",
            "keys": "frame phase head hip hand apple muzzle foot",
        },
        """
2394 hold 122,78 123,130 103,116 100,115 124,35 117,158
2398 offer 122,78 123,131 102,116 100,115 143,51 117,158
2402 lower_head 122,79 123,130 103,117 101,117 118,73 117,158
2406 overlap 120,78 123,131 101,116 102,116 110,76 117,158
2410 last_held 118,78 122,128 101,117 102,117 103,83 117,158
2414 item_gone 119,78 122,130 113,124 - 127,77 117,158
2418 draw 122,78 122,130 112,133 - 121,66 117,158
2426 stand 122,78 122,130 112,135 - 137,69 117,158
""",
    ),
    "potion": (
        {
            "clip": "chr_item_use_self",
            "title": "Monster Hunter World / How to Heal and Use Potions",
            "page": "https://www.youtube.com/watch?v=OiVmVAVcE4Q",
            "url": "https://www.youtube.com/watch?v=OiVmVAVcE4Q&t=32s",
            "fps": 30,
            "grade": "C",
            "by": "public video, normalized 30 Hz grid",
            "crop": "640x360 > x160 y150 w320 h180 > 227x128",
            "view": "Rear view, moving hunter turns across frame and green healing particles bloom around upper trunk.",
            "limit": "Low head and pelvis from armor silhouette. No separable bottle or grip, shield and particles hide the arm. Healing cue only. Earlier Zelda infusion footage shows acquisition. No claim of a drinking pose.",
            "keys": "frame phase head hip effect",
        },
        """
982 move 120,44 116,85 -
1004 turn 143,47 139,84 -
1026 step 133,46 128,81 -
1048 burst 116,49 108,87 102,54
1070 trail 99,49 97,90 95,57
""",
    ),
    "recover": (
        {
            "clip": "chr_trap_place",
            "title": "Monster Hunter Wilds / remove a placed trap",
            "page": "https://gamewith.jp/mhwilds/484827",
            "url": "https://img.gamewith.jp/common_movies/ed7b9502d93da9958cc2ed7b7005a0d7.mp4",
            "fps": 30,
            "grade": "B",
            "by": "public video, normalized 30 Hz grid",
            "crop": "640x360 > x120 y90 w310 h270 > 220x191",
            "view": "Rear right. Disc sits low on screen right. Actor faces it, dips toward it, draws disc up against trunk and starts standing. Left-side shield masks the torso.",
            "limit": "Medium disc and helmet, low wrist. Legs clipped or blocked. Recovery only. Item acquisition lies between frames 97 and 103. Do not infer a planting clip by reversing this take.",
            "keys": "frame phase helmet shoulder hand disc",
        },
        """
61 wait 98,52 87,84 124,141 139,157
67 turn 100,54 91,84 123,138 139,157
73 reach 104,69 98,95 121,139 139,157
79 bend 109,94 112,117 132,157 139,157
85 down 117,106 106,128 112,155 139,151
91 hold 119,107 108,129 119,156 139,151
97 last_lit 119,106 104,130 121,154 139,151
103 removed 117,105 109,123 124,144 -
109 draw 110,94 99,111 125,137 -
115 secure 115,76 97,104 121,120 135,133
121 rise 121,61 113,93 124,111 137,105
127 stand 118,53 100,79 116,100 138,97
""",
    ),
    "field": (
        {
            "clip": "chr_field_deploy",
            "title": "Genshin Impact / Kokomi, stationary healing source",
            "page": "https://gamewith.net/genshin-impact/article/show/24455",
            "url": "https://img.gamewith.net/common_movies/edf3f568838461ff8cdaaaf805c1a653.mp4",
            "fps": 30,
            "grade": "A",
            "by": "public video, normalized 30 Hz grid",
            "crop": "640x360 > x156 y40 w322 h296 > 217x199",
            "view": "Rear view. Turn toward image left with knees drawn up, hands direct a watery summon at a point forward and left. Actor spins away and lands while the source remains behind. A small catalyst floats separately.",
            "limit": "Head and field medium, hands and feet low due to spray, costume, camera turn. No handheld implement. Target at frames 16–24 is estimated by the ripple, later by the suspended source. Ground projection and pivot drift unknown.",
            "keys": "frame phase head hip visible_hand leading_foot shadow field",
        },
        """
0 ready 109,82 110,121 98,111 99,147 109,151 -
4 anticipate 110,81 110,118 99,103 98,146 109,151 -
8 rise 109,73 108,106 97,94 112,137 110,160 -
12 turn 101,68 101,105 95,83 105,127 110,160 -
16 form 106,83 110,110 78,99 99,128 110,154 74,96
20 activate 113,70 120,99 92,75 105,126 111,154 83,88
24 spin 116,71 116,101 135,80 119,123 115,154 80,98
28 open 117,72 114,102 136,84 123,124 118,154 83,98
32 recover 114,74 109,107 86,85 118,139 117,154 -
36 land 111,76 108,114 94,86 111,146 116,151 -
40 step 109,78 112,118 132,99 113,147 118,151 -
48 settle 115,77 114,119 128,88 118,144 120,151 48,15
60 persistent 115,80 114,118 122,104 117,145 119,151 49,26
""",
    ),
    "summon": (
        {
            "clip": "chr_sup_war_banner_plant",
            "title": "Genshin Impact / Gorou, Inuzaka All-Round Defense",
            "page": "https://gamewith.net/genshin-impact/article/show/28855",
            "url": "https://img.gamewith.net/common_movies/ba5f60eb1a68ad06325328f0a558ec7e.mp4",
            "fps": 30,
            "grade": "C",
            "by": "public video, normalized 30 Hz grid",
            "crop": "640x360 > x130 y64 w352 h286 > 220x178",
            "view": "Rear aiming stance. Actor crouches with a bow and a banner appears several body lengths ahead. Distinct cast, field, base and cloth phases.",
            "limit": "Banner and field high. Body low through glow and camera transition. The planted flag is summoned remotely. No two-hand shaft grip or butt-on-ground motion. Do not substitute a bow pose for a war banner.",
            "keys": "frame phase head hip visible_hand foot ground_target flag_top",
        },
        """
40 aim 40,91 53,148 70,100 - 97,79 -
45 hold 40,91 53,148 70,100 - 105,79 -
50 draw 43,69 52,128 70,83 76,160 105,79 -
55 rise - 43,67 98,42 36,112 - -
60 turn 63,135 49,168 - - - -
65 field 96,117 73,143 59,154 126,159 116,82 -
70 brace 108,105 103,131 94,128 144,144 106,76 -
75 drop 111,105 109,129 101,125 147,144 107,75 106,34
80 plant_effect 111,106 109,130 101,126 147,144 106,74 106,27
85 base_flash 111,106 109,130 101,126 147,144 106,74 106,10
90 remain 111,106 109,130 101,126 147,144 106,74 106,10
95 return 116,99 116,128 119,128 145,144 106,74 106,11
""",
    ),
}


def read_view(key):
    meta, encoded = VIEWS[key]
    keys = meta["keys"].split()
    rows = []
    size = list(map(int, meta["crop"].split(" > ")[-1].split("x")))
    for line in encoded.strip().splitlines():
        f, name, *points = line.split()
        values = [None if p == "-" else list(map(int, p.split(","))) for p in points]
        require(
            len(keys) == len(values) + 2
            and all(
                v is None
                or (len(v) == 2 and all(0 <= p < edge for p, edge in zip(v, size)))
                for v in values
            ),
            "Invalid marker " + key,
        )
        require(not rows or rows[-1][0] < int(f), "Frame order")
        rows.append([int(f), name, *values])
    return dict(**meta, id=meta["clip"], rows=rows)


def table(path, rows):
    with (OUT / path).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    text = PLAN.read_text(encoding="utf8").splitlines()
    with (h.BASE / "motion429/all-actions.csv").open(encoding="utf-8-sig") as stream:
        control = {r["clip"]: r for r in csv.DictReader(stream)}
    raw, doc, arr = read(h.SRC / "amemori_sumiha.glb")
    from hashlib import sha256

    require(sha256(raw).hexdigest() == h.MODEL, "428 control")
    require(
        "Socket_Back_Pack" in [n.get("name") for n in doc["nodes"]],
        "Missing pack socket",
    )
    raw, banner, reader = read(h.BASE / "release-room/routes/media/WarBanner.glb")
    vertices = reader(banner["meshes"][0]["primitives"][0]["attributes"]["POSITION"])
    require(
        np.allclose(vertices.min(0), [-0.28, -0.88, -0.028])
        and np.allclose(vertices.max(0), [0.28, 1.25, 0.028]),
        "WarBanner bounds changed",
    )
    views = {k: read_view(k) for k in VIEWS}
    marks = []
    matrix = []
    for k, v in views.items():
        for f, phase, *row in v["rows"]:
            for name, pt in zip(v["keys"].split()[2:], row):
                if pt is not None:
                    marks.append(
                        dict(
                            clip=v["clip"],
                            view=k,
                            frame=f,
                            seconds=round(f / v["fps"], 6),
                            phase=phase,
                            key=name,
                            x=pt[0],
                            y=pt[1],
                        )
                    )
    for clip, (key, decision, prop) in ROUTES.items():
        (row,) = [s for s in text if s.startswith("| `" + clip + "` |")]
        fields = [s.strip().replace("`", "") for s in row.split("|")[1:-1]]
        j = next(i for i, x in enumerate(fields) if x.isdigit())
        ref = control[clip]
        events = json.loads(ref["event_by_mode"])
        expected = {
            e["name"] + "@" + str(e["frame"])
            for group in events.values()
            for e in group
        }
        event = fields[j + 3]
        require(expected == set(re.findall(r"ev_\w+@\d+", event)), clip + " events")
        (shot,) = [a for a in doc["animations"] if a["name"] == clip]
        times = arr(shot["samplers"][0]["input"]).reshape(-1)
        expected_count = int(fields[j]) + int(
            key in ("unsling", "drink", "horse", "field")
        )
        require(
            all(
                np.array_equal(arr(s["input"]).reshape(-1), times)
                for s in shot["samplers"]
            ),
            clip + " mixed clocks",
        )
        require(
            len(times) == expected_count
            and np.allclose(times, np.arange(len(times)) / 30),
            clip + " time",
        )
        v = views[key]
        require(v["clip"] == clip, "Routing")
        subset = {k: o for k, o in views.items() if o["clip"] == clip}
        frames = [r[0] for r in v["rows"]]
        matrix.append(
            dict(
                clip=clip,
                description=ref["task"],
                frames=int(fields[j]),
                loop=bool(fields[j + 1]),
                root_motion=bool(fields[j + 2]),
                event=event,
                grade=v["grade"],
                primary=key,
                samples=len(frames),
                title=v["title"],
                page=v["page"],
                url=v["url"],
                frames_observed=" ".join(map(str, frames)),
                window_seconds=f"{frames[0] / v['fps']:.6f} to {frames[-1] / v['fps']:.6f}",
                view=v["view"],
                limit=v["limit"],
                others=" | ".join(
                    k + " " + o["grade"] for k, o in subset.items() if k != key
                ),
                all_samples=sum(len(o["rows"]) for o in subset.values()),
                prop=prop,
                hand_modes=ref["hand_by_mode"],
                decision=decision,
                control_keys=len(times),
                duration_428_s=round(float(times[-1]), 6),
                dense_keys=4 * len(times) - 3,
            )
        )
    require(
        len(marks) == 480 and sum(r["all_samples"] for r in matrix) == 99,
        "Observation count",
    )
    table("matrix.csv", matrix)
    table("points.csv", marks)
    (OUT / "observations.json").write_text(
        json.dumps(views, indent=2, ensure_ascii=False), encoding="utf8"
    )
    print(len(matrix), len(views), sum(r["all_samples"] for r in matrix), len(marks))


if __name__ == "__main__":
    main()
