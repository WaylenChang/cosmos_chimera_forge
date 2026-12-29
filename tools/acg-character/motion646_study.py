"""Extend 607/616 sparse studies with independent arm observations and compare 428 designs."""

import csv
import ast
import sys
import json
import numpy as np
from human_deformation import read
from motion434_screen import fk
import motion429_hands as h
import subprocess
from hashlib import sha256

ROOT = h.BASE


def study(v):
    return json.loads((ROOT / f"motion{v}/landmarks.json").read_bytes())


s = study(607)["sources"]
for name in ["chr_weapon_draw", "chr_weapon_sheathe"]:
    s.append(study(616)["events"][name])


def decode(i):
    src = s[i]
    marks = src["observations"]
    frames = [r["frame"] for r in marks]
    p = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-threads",
            "1",
            "-discard:a",
            "all",
            "-i",
            src["url"],
            "-an",
            "-t",
            str((max(frames) + 2) / 30),
            "-vf",
            "fps=30,scale=566:318",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        check=True,
        stdout=subprocess.PIPE,
        timeout=40,
    )
    stride = 566 * 318 * 3
    data = {j: p.stdout[j * stride : (j + 1) * stride] for j in frames}
    bad = [
        r["frame"] for r in marks if sha256(data[r["frame"]]).hexdigest() != r["sha256"]
    ]
    if bad:
        raise ValueError((i, "Frame identity", bad))
    return data


def contracts():
    with (ROOT / "motion607/matrix.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            hit = int(r["hit"])
            yield (
                607,
                r["clip"],
                r["hand"].title(),
                int(r["keys"]),
                ast.literal_eval(r["windows"]),
                {
                    0: "ready",
                    hit - 3: "load or drive",
                    hit: "hit",
                    hit + 3: "follow",
                    int(r["unlock"]): "unlock",
                    int(r["keys"]) - 1: "end",
                },
            )
    yield (
        616,
        "chr_weapon_draw",
        "Right",
        18,
        [(4, 0, 18)],
        {0: "ready", 6: "close and FX", 11: "clear", 17: "guard"},
    )
    yield (
        616,
        "chr_weapon_sheathe",
        "Right",
        18,
        [(5, 40, 66)],
        {0: "guard", 5: "align", 11: "seat", 17: "release"},
    )


def num(a):
    return " ".join(str(round(float(x), 4)) for x in a)


def compare():
    raw, doc, arr = read(h.SRC / "amemori_sumiha.glb")
    assert (
        sha256(raw).hexdigest() == h.MODEL == study(607)["actor"] == study(616)["actor"]
    )
    for v, clip, hand, n, _, keys in contracts():
        path = ROOT / f"motion{v}/body/{clip}_{4 * (n - 1) + 1}.npz"
        q = dict(np.load(path))
        m, _ = fk(doc, arr, q)
        p = "left_" if hand == "Left" else ""
        tip = q[p + "origin"] + q[p + "rotation"][:, :, 1] * (
            0.3796999915 if v == 607 else 0.248
        )
        velocity = np.gradient(tip, axis=0) * 120
        if v == 607:
            assert np.allclose(
                tip[next(f for f, k in keys.items() if k == "hit") * 4],
                q["impact"],
                atol=1e-6,
            )
        for frame, phase in keys.items():
            j = frame * 4
            row = dict(
                clip=clip,
                frame30=frame,
                phase=phase,
                active=hand,
                hip=num(q["hip"][j]),
                tip=num(tip[j]),
                velocity=num(velocity[j]),
                closed=int(q["closed"][j]) if v == 616 else 1,
            )
            for side in ["Left", "Right"]:
                a, b, c = [
                    m[side + k][j, :3, 3] for k in ["UpperArm", "LowerArm", "Hand"]
                ]
                for joint, vec in dict(S=a, E=b, W=c, SW=c - a).items():
                    row[side + joint] = num(vec)
            yield row


# Per 2x inspection tile, screen wing A then B, S/E/W, dash = indeterminate.
# Ordered as seen in each pose. These are sparse research points, never animation curves.
MARKS = [
    [
        [
            21,
            "L? 146 101 124 126 124 146",
            "R? 168 108 177 144 197 162",
            "rear, facing screen-right",
        ],
        [
            24,
            "L? 146 101 124 126 124 146",
            "R? 168 108 177 144 197 162",
            "rear, facing screen-right",
        ],
        [
            27,
            "L? - - 128 149 146 155",
            "R? 181 112 211 101 232 94",
            "rear, reach upper right",
        ],
        [30, "? 154 120 141 134 - -", "? 185 123 - - - -", "turn, light crosses chest"],
        [
            33,
            "? 154 120 141 139 157 136",
            "? 188 125 188 156 167 171",
            "crossing chest and low reach",
        ],
        [
            36,
            "? 154 120 141 139 157 136",
            "? 188 125 188 156 167 171",
            "crossing chest and low reach",
        ],
        [39, "? 152 112 - - 137 123", "? 179 114 187 138 168 143", "turn"],
        [
            42,
            "? 139 144 108 146 88 150",
            "? 161 153 187 166 166 161",
            "backward reach, low torso",
        ],
        [45, "? 153 118 128 109 130 91", "? 184 112 - - - -", "crossed light"],
        [48, "? - - - - 128 76", "? 174 109 140 110 112 101", "light across head"],
        [
            51,
            "? 144 114 120 101 117 83",
            "? - - - - - -",
            "overhead, scarf over far arm",
        ],
        [54, "? 150 164 - - 124 158", "? 170 155 181 143 187 139", "two light trails"],
        [57, "? 147 162 - - 120 155", "? 172 155 183 145 187 139", "two light trails"],
        [60, "? - - - - - -", "? - - 201 143 216 151", "torso crossing trails"],
        [63, "? 159 89 140 84 122 75", "? 181 97 - - - -", "turn, crossed light"],
        [66, "? 164 86 145 78 138 68", "? 181 97 - - - -", "turn"],
        [93, "? - - - - - -", "? 154 139 184 150 - -", "coiled, light"],
        [96, "? - - - - - -", "? 166 133 - - 205 148", "turn, splashes"],
        [99, "? 151 136 133 131 123 134", "? 177 135 199 145 207 143", "turn, streaks"],
        [102, "? - - - - 67 196", "? - - - - - -", "splash masks trunk"],
        [
            105,
            "? 161 157 - - 133 139",
            "? 163 201 197 210 220 218",
            "low forward lean, trails",
        ],
        [108, "L? 160 153 - - 109 133", "R? 178 175 211 192 230 186", "hinged right"],
        [111, "L? 158 152 - - 103 136", "R? 176 175 211 193 233 182", "hinged right"],
        [
            117,
            "L? 161 153 128 143 105 139",
            "R? 179 177 211 193 228 177",
            "hinged right",
        ],
        [
            123,
            "L? 162 144 129 141 106 141",
            "R? 179 161 221 169 246 159",
            "hinged right",
        ],
        [
            129,
            "L? 159 106 130 119 120 126",
            "R? 189 127 220 131 232 119",
            "recovering upright",
        ],
    ],
    [
        [
            24,
            "L? 146 100 126 128 120 148",
            "R? 168 108 181 143 201 161",
            "rear facing right",
        ],
        [
            28,
            "L? 146 100 126 128 - -",
            "R? 168 108 181 143 201 161",
            "scarf over wrist",
        ],
        [32, "L? - - - - 110 170", "R? 179 114 209 96 - -", "rear lifted, scarf"],
        [36, "? 154 120 141 135 - -", "? 188 123 188 156 - -", "crossed streaks"],
        [
            40,
            "? 154 120 141 139 157 136",
            "? 188 125 188 156 167 171",
            "blade high, second low",
        ],
        [44, "? - - - - - -", "R? 161 101 187 109 205 98", "rear, turn toward right"],
        [
            48,
            "L? 147 120 137 154 - -",
            "R? 178 125 213 125 235 125",
            "rear, level extension right",
        ],
        [52, "? - - - - 136 139", "? 180 132 - - - -", "turn through luminous arc"],
        [56, "? - - - - - -", "? - - - - - -", "full occlusion by light"],
        [60, "? - - - - 129 173", "? 189 161 - - - -", "bend, light on shoulders"],
        [
            68,
            "? 168 154 144 158 128 172",
            "? 189 163 - - - -",
            "lean right, second arm foreshortened",
        ],
        [
            76,
            "? 170 154 143 161 126 175",
            "? 190 166 - - - -",
            "lean right, second arm foreshortened",
        ],
    ],
    [
        [
            4,
            "L? 156 101 149 131 145 141",
            "R? 184 101 192 129 201 141",
            "rear close to target",
        ],
        [
            8,
            "? 153 124 - - 141 129",
            "? 176 131 161 151 145 157",
            "turned, light occlusion",
        ],
        [
            16,
            "? 129 121 - - 111 130",
            "? - - - - 112 158",
            "damage numerals cover far shoulder",
        ],
        [
            24,
            "? 117 122 - - 101 129",
            "? 129 129 112 146 97 155",
            "turned left, low wrist",
        ],
    ],
    [
        [5, "L? 174 67 161 84 152 95", "R? 222 70 238 95 248 113", "high rear, armor"],
        [10, "? - - - - 136 46", "? 190 59 - - - -", "lifted, silhouette overlap"],
        [15, "? - - - - - -", "? 214 85 224 114 - -", "arc on left, shoulder obscured"],
        [20, "? 174 72 154 78 139 84", "? 209 89 226 112 - -", "turn, leftward reach"],
        [25, "? 198 94 181 116 158 134", "? 220 96 - - 255 130", "low crossing"],
        [
            30,
            "? 200 95 179 117 163 136",
            "? 230 95 - - 239 119",
            "armor blends, low hands",
        ],
        [
            35,
            "? 187 90 - - 151 122",
            "? 212 96 - - - -",
            "turn, torso blocks inner arm",
        ],
    ],
    [
        [
            0,
            "R? - - - - - -",
            "L? 163 135 161 163 156 190",
            "left profile, far arm hidden",
        ],
        [
            6,
            "R? - - - - - -",
            "L? 171 135 176 163 177 190",
            "left profile, far arm hidden",
        ],
        [
            7,
            "R? 133 144 134 157 143 172",
            "L? 156 140 - - 144 143",
            "rapid turn, overlapping sleeves",
        ],
        [8, "R? 125 145 133 157 152 169", "L? 151 134 - - - -", "blade line appears"],
        [
            9,
            "R? 130 151 106 150 105 162",
            "L? 158 143 174 136 151 132",
            "horizontal line, raised off arm",
        ],
        [
            10,
            "L? 133 164 142 177 152 193",
            "R? 151 151 170 143 188 141",
            "turn, attack arc",
        ],
        [
            12,
            "L? 137 164 144 188 150 201",
            "R? 157 152 179 144 201 142",
            "separated arms",
        ],
        [
            14,
            "L? 138 166 145 189 150 208",
            "R? 158 153 180 144 205 142",
            "separated arms",
        ],
        [
            16,
            "R? 155 149 139 166 120 182",
            "L? 180 148 192 164 180 184",
            "turn, attack continues",
        ],
        [
            18,
            "R? 145 138 122 121 105 103",
            "L? 175 142 197 145 208 137",
            "front oblique, raised blade",
        ],
    ],
    [
        [
            40,
            "R? 128 130 114 150 136 141",
            "L? 156 120 179 118 - -",
            "left-facing, flare at belt",
        ],
        [44, "R? 129 132 120 152 139 144", "L? 157 121 180 118 - -", "flare at belt"],
        [46, "R? 132 134 128 157 146 145", "L? 158 123 - - - -", "flash hides grip"],
        [50, "R? 132 135 131 156 148 144", "L? 157 124 177 118 - -", "flare recedes"],
        [
            54,
            "R? 131 137 123 156 140 151",
            "L? 154 126 179 125 177 149",
            "belt line visible",
        ],
        [
            56,
            "R? 131 136 123 156 140 151",
            "L? 154 126 179 125 176 152",
            "bowed return",
        ],
        [
            58,
            "R? 132 136 123 152 139 156",
            "L? 155 126 179 127 173 151",
            "bowed return",
        ],
        [
            60,
            "R? - - 131 150 122 159",
            "L? 160 126 183 137 176 152",
            "rising, arms uncross",
        ],
        [
            62,
            "R? - - 139 141 124 150",
            "L? 154 124 177 142 174 158",
            "rising, low line",
        ],
        [
            64,
            "R? - - 145 135 129 145",
            "L? 156 116 165 138 169 158",
            "effect replaces blade",
        ],
        [66, "R? - - - - 150 141", "L? 161 111 160 135 165 157", "upright, effect"],
    ],
]
OFFSETS = [(200, 100)] * 3 + [(180, 190), (200, 90), (200, 110)]
OUT = ROOT / "motion646"


def segment(p, q):
    if p is None or q is None:
        return "", ""
    delta = q - p
    return num(delta), round(
        float(np.rad2deg(np.arctan2(-delta[1], delta[0]))), 1
    ) if np.linalg.norm(delta) >= 7 else ""


def wing(row, name, coords, i):
    side, *xy = coords.split()
    assert len(xy) == 6
    S, E, W = [
        None if a == "-" else (np.array([float(a), float(b)]) * 0.5 + OFFSETS[i])
        for a, b in zip(xy[::2], xy[1::2])
    ]
    row[name + "_side"] = side
    for key, x in zip("SEW", [S, E, W]):
        row[name + "_" + key] = num(x) if x is not None else ""
    for k, p, q in [("SE", S, E), ("EW", E, W), ("SW", S, W)]:
        row[name + "_" + k], row[name + "_" + k + "_deg"] = segment(p, q)
    row[name + "_chain"] = int(all(x is not None for x in (S, E, W)))


def observations():
    data = {}
    for i, source in enumerate(s):
        obs = {r["frame"]: r for r in source["observations"]}
        assert list(obs) == [r[0] for r in MARKS[i]]
        if "--verify" in sys.argv:
            decode(i)
        for frame, a, b, note in MARKS[i]:
            pts = obs[frame]["points"]
            belt = np.array(pts["belt"]) if "belt" in pts else None
            head = np.array(pts["head"]) if "head" in pts else None
            region = [
                "empty field",
                "empty field",
                "giant near screen-right",
                "monster beyond hunter, screen-up",
                "own waist at entry, then empty air",
                "own waist, masked blade return",
            ][i]
            anchor = None
            # Coarse target-region landmarks only in frames with clear enemy context.
            if i == 2 and frame == 16:
                anchor = np.array([321, 89])
            if i == 3 and frame in (10, 30):
                anchor = np.array([313, 147]) if frame == 10 else np.array([319, 145])
            if i in (4, 5):
                anchor = belt
            row = dict(
                source=i,
                detail="occluded"
                if (i, frame) == (1, 56)
                else (
                    "coarse"
                    if i in (2, 3)
                    or (
                        i == 0
                        and frame in (30, 39, 45, 48, 54, 57, 60, 93, 96, 99, 102, 105)
                    )
                    or (i == 1 and frame in (36, 52, 60, 68, 76))
                    or (i == 4 and frame in (7, 8, 9))
                    or (i == 5 and frame < 54)
                    else "readable"
                ),
                frame30=frame,
                seconds=round(frame / 30, 5),
                context=note,
                head=num(head) if head is not None else "",
                belt=num(belt) if belt is not None else "",
                belt_head_deg=segment(belt, head)[1],
                target=region,
                target_anchor=num(anchor) if anchor is not None else "",
                belt_target_deg=segment(belt, anchor)[1],
                source_sha256=obs[frame]["sha256"],
                url=source["url"],
            )
            for name, c in zip("AB", [a, b]):
                wing(row, name, c, i)
            data[i, frame] = row
    for _, clip, hand, _, windows, _ in contracts():
        for i, start, end in windows:
            for (source, frame), row in data.items():
                if i == source and start <= frame <= end:
                    yield dict(
                        clip=clip, design_hand=hand, start30=start, end30=end, **row
                    )


def save(name, rows):
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    obs = list(observations())
    designs = list(compare())
    unique = {(r["source"], r["frame30"]): r for r in obs}
    assert (len(obs), len(unique), len(designs)) == (99, 67, 44)
    assert {r["clip"] for r in obs} == {r["clip"] for r in designs}
    print(len(obs), len(unique), sum(map(len, MARKS)), len(designs))
    for _, clip, *_ in contracts():
        subset = [r for r in obs if r["clip"] == clip]
        print(
            clip,
            len(subset),
            sum(max(r["A_chain"], r["B_chain"]) for r in subset),
            sum(r["A_chain"] + r["B_chain"] for r in subset),
        )
    print(
        "outside",
        [
            (i, r[0])
            for i, marks in enumerate(MARKS)
            for r in marks
            if (i, r[0]) not in unique
        ],
    )
    OUT.mkdir(exist_ok=True)
    save("observations.csv", obs)
    save("comparison.csv", designs)
