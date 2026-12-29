"""Compare sparse, hand-marked 30 Hz projections to 428 FK. Offline, no media output."""

from pathlib import Path
import csv
import numpy as np
import motion429_hands as h
from human_deformation import read
import json
from motion608_body import SOURCE
from motion449_check import order_all


def fk_data(p, doc, order):
    a = dict(np.load(p))
    q = {
        (bone, "rotation"): a[bone]
        for bone in json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
    }
    q["Hips", "translation"] = a["hip"]
    w = h.pose(doc["nodes"], order, q, len(a["time"]))
    return a, {b: x[:, :3, 3] for b, x in w.items()}


def elbow(v):
    a, b, c = v
    return np.degrees(
        np.arccos(
            np.clip(
                (a - b) @ (c - b) / (np.linalg.norm(a - b) * np.linalg.norm(c - b)),
                -1,
                1,
            )
        )
    )


def joints(w, s, f):
    return np.array([w[s + b][f] for b in ("UpperArm", "LowerArm", "Hand")])


OUT = Path(h.BASE) / "motion647"
MEDIA = [
    "893165a8267d8f175e16a6c039f04b72",
    "f8a8315addf17da1f8cc84b39777af8c",
    "4dd5c9e64568bd61489e07ee42548062",
    "7b54a16fdfb053b4963b7031d3f66a86",
    "abd75f27955a9cb0c63b4c920dc0ed76",
    "e62efaf27786cb0a2521fbaa0b861523",
]
# Each listed 428 key is a semantic comparison point only.
MATCH = {
    "line_r": (
        "line_r",
        0,
        "offscreen left, stair side",
        "gun side reassigned",
        [7, 10, 11, 13, 18],
    ),
    "line_l": (
        "line_l",
        0,
        "offscreen left, stair side",
        "same gun, no swap",
        [5, 9, 11, 12, 13, 18],
    ),
    "cone_r": (
        "frost",
        1,
        "mob cluster beyond hand",
        "sweep phase differs",
        [0, 3, 5, 7, 7, 8, 8, 9, 10, 11, 12, 13],
    ),
    "cone_l": (
        "cone_l",
        2,
        "large enemy high in frame",
        "bracing only",
        [0, 4, 6, 8, 9, 10, 11, 12],
    ),
    "arc_r": (
        "yard",
        3,
        "yard ahead, no resolved impact",
        "flight curve by design",
        [0, 2, 5, 8, 10, 13, 14, 15, 17, 22],
    ),
    "arc_l": (
        "arc_l",
        4,
        "small enemy ahead on grass to screen right",
        "mirror and lower grip",
        [8, 10, 12, 13, 14, 15, 16, 17],
    ),
    "line": (
        "yard",
        3,
        "yard ahead, no resolved impact",
        "stack order differs",
        [0, 2, 5, 8, 10, 12, 14, 15, 17, 20, 23],
    ),
    "cone": (
        "frost",
        1,
        "mob cluster beyond hand",
        "sweep phase differs",
        [0, 3, 6, 7, 8, 8, 9, 11, 12, 13, 14, 16],
    ),
    "arc": (
        "arc",
        3,
        "yard wall, no resolved impact",
        "angle by design",
        [0, 9, 12, 15, 17, 18, 19, 21, 24],
    ),
    "burst": (
        "burst",
        5,
        "large enemy high right",
        "designation timing only",
        [0, 3, 6, 10, 12, 14, 15, 16, 16, 17, 17, 18, 19, 20],
    ),
}
# Crop origin (154,66) on a 640 x 360 image. A and B label visible chains.
POINTS = """line_r 25 present 165,132 157,131 150,128 181,134 191,143 198,148 134,117 barrel gun-left-rear sword-right-rear Both_cuffs_clear_elbow_bends_indistinct
line_r 27 sight 165,130 157,128 150,125 182,131 190,140 197,146 129,113 barrel gun-left-rear sword-right-rear Shoulder_outline_overlaps_hair
line_r 28 flash - - - 181,128 - - 97,104 flash unknown unknown Whiteout_no_reliable_arm_chain
line_r 31 recoil 179,125 - 176,131 - - - 161,88 barrel gun-profile unknown Foreshortened_grip_raised_muzzle
line_r 35 settle 173,127 - 173,130 - - - 146,101 barrel gun-profile unknown Tie_end_at_right_is_not_a_confirmed_hand
line_l 35 start 173,127 - 173,130 - - - 146,101 barrel gun-profile unknown Same_take_no_confirmed_switch
line_l 36 present 164,131 157,137 146,131 - - - 126,118 barrel gun-profile unknown Last_visible_cuff_before_flash
line_l 37 flash - - - - - - 114,121 flash unknown unknown First_saturated_sample_after_pivot
line_l 39 shot 147,124 138,125 129,124 - - - 107,118 flash gun-left-rear unknown Glare_hides_support_side
line_l 41 reach 147,124 138,125 131,124 166,124 - - 105,117 flash gun-left-rear unknown Sword_side_partially_hidden_by_coat
line_l 44 recover 146,114 - 134,115 172,115 180,125 183,132 100,113 flash gun-left-rear sword-right-rear Sword_crosses_back_under_right_glove
cone_l 10 turn - - - - - - 190,100 flare unknown unknown Body_and_focus_overlap
cone_l 14 step 129,148 - - 105,136 95,137 90,142 149,197 canopy near-arm far-arm Handling_area_hidden_by_gold_trim
cone_l 16 pivot 100,145 - 69,152 96,123 86,119 73,120 89,176 canopy near-arm far-arm Near_elbow_hidden_by_rotating_focus
cone_l 18 lift 98,144 81,146 60,131 94,128 87,124 81,121 40,117 focus near-arm far-arm Pink_palm_under_turning_implement
cone_l 20 brace 89,148 74,142 63,125 - - - 40,73 focus near-arm unknown Far_side_hidden_by_hair
cone_l 21 brace 83,155 70,150 68,129 - - - 49,76 focus near-arm unknown Upper_arm_hair_overlap
cone_l 23 present - - - - - - 94,101 focus unknown unknown Hair_hides_both_elbows_and_cuffs
cone_l 24 flash - - - - - - 124,136 flash unknown unknown Target_still_above_character_glare_saturates_arms
arc_l 88 overhead 60,103 61,85 58,69 49,114 47,124 43,132 55,41 focus raised-right-rear free-left-rear Far_hand_above_head
arc_l 94 overhead 60,103 61,85 58,69 49,114 46,124 43,133 55,41 focus raised-right-rear free-left-rear Hold_persists
arc_l 97 overhead 60,105 61,86 58,70 49,116 46,127 43,137 55,43 focus raised-right-rear free-left-rear Grip_above_head
arc_l 98 pivot 77,118 80,102 82,88 58,120 57,130 55,138 83,67 focus raised-right-rear free-left-rear Rotation_obscures_shoulder_seam
arc_l 99 change 91,145 - 113,137 78,144 68,145 58,144 81,42 projectile right-rear free-left-rear Camera_change_no_angular_speed_inferred
arc_l 100 depart 108,156 116,160 123,164 87,152 80,153 68,154 96,45 projectile right-rear free-left-rear Focus_below_shoulder_as_projectile_leaves
arc_l 101 return 116,156 121,165 129,171 - - - 105,59 projectile right-rear unknown Opposite_hand_hidden
arc_l 102 return - - - - - - 127,54 projectile unknown unknown Arms_overlap_torso
burst 56 approach 199,230 211,243 - 180,229 - - 147,95 target right-rear left-rear Very_small_silhouette
burst 68 approach 199,244 209,254 - 180,240 - - 153,80 target right-rear left-rear Shaft_and_right_arm_overlap
burst 80 raise 194,237 212,240 - - - - 207,70 marker right-rear unknown Bow_across_back_hides_left_hand
burst 91 aim 118,217 137,229 - - - - 180,116 reticle right-rear unknown Red_sleeve_in_line_with_bow_near_face
burst 100 hold 109,217 106,240 - - - - 180,116 reticle right-rear unknown Neck_and_bow_hide_wrist
burst 106 hold 104,208 97,229 - - - - 180,116 reticle right-rear unknown Glove_blends_with_bow
burst 109 hold 104,208 97,229 - - - - 180,116 reticle right-rear unknown Last_aimed_frame
burst 110 open 94,217 111,226 132,212 - - - 189,167 bow right-rear unknown Open_hand_separates_bow_tilts
burst 111 release 91,224 99,239 120,220 - - - 208,184 bow right-rear unknown Releasing_arm_outward
burst 112 flight 87,228 94,245 112,224 - - - 159,137 projectile right-rear unknown Departing_streak_visible
burst 115 flight 86,229 93,257 - - - - 161,131 projectile right-rear unknown Streak_before_bright_target_star
burst 116 impact 90,231 - - - - - 166,118 impact right-rear unknown First_large_star_at_target
burst 118 follow 119,150 144,175 178,171 - - - 169,111 impact right-rear unknown Bright_flash_arm_silhouette
burst 120 follow 112,168 - - - - - 168,116 impact right-rear unknown Flash_camera_shift_and_bow_occlude_chain
arc 65 carry 115,255 116,279 137,282 - - - 154,84 barrel right-near unknown Grip_touches_lower_overlay
arc 75 sight 108,220 112,235 130,236 - - - 146,116 barrel right-near unknown Battery_above_grip_is_not_a_wrist
arc 80 sight 109,226 109,246 129,245 - - - 143,122 barrel right-near unknown Forearm_foreshortened
arc 82 sight 109,226 108,247 127,246 - - - 142,122 barrel right-near unknown Shaft_crosses_glove
arc 84 drive 134,211 162,220 - - - - 149,172 barrel right-rear unknown HUD_hides_cuff_near_focus
arc 85 free 133,218 - - - - - 168,117 projectile right-rear unknown Bloom_and_indicator_hide_cuff
arc 86 free 133,217 153,221 - - - - 167,117 projectile right-rear unknown Right_elbow_visible_wrist_hidden
arc 88 recover 129,210 141,224 152,240 - - - 165,119 projectile right-rear unknown Gauntlet_blends_into_handle
arc 91 recover 127,211 140,224 153,243 - - - 166,131 projectile right-rear unknown Arm_down_and_rear_after_release
frost 0 carry 163,151 - 171,124 139,150 - - 225,111 focus right-rear left-rear Shoulder_hidden_in_quiver_and_grip_near_head
frost 3 lift 160,158 174,156 169,147 129,161 - - 205,75 focus right-rear left-rear Rear_glove_high_above_elbow
frost 8 lift 131,193 143,201 141,170 82,198 - - 165,98 focus right-rear left-rear Partial_quiver_overlay
frost 13 draw 119,193 141,205 138,171 84,196 - - 127,115 focus right-rear left-rear Cropped_legs_quiver_overlaps_shoulders
frost 14 redirect 121,196 - - - - - 126,176 focus near-grip unknown Focus_overlaps_forearm
frost 15 redirect 119,202 - - - - 145,176 126,246 focus near-grip far-grip Grip_and_elbow_blend_with_shaft
frost 16 hold 117,204 124,231 136,208 - - 145,176 124,264 shaft near-grip far-grip Near_arm_under_staff
frost 23 hold 108,207 117,237 130,213 - - 147,172 113,264 shaft near-grip far-grip Wrist_band_near_torso_opposite_arm_foreshortened
frost 26 turn 115,212 123,237 141,214 - - 168,181 85,267 shaft near-grip far-grip Near_cuff_below_far_grip_side_ambiguous
frost 27 turn 141,211 146,232 170,212 - - 183,193 166,252 focus near-grip far-grip Rapid_turn_increases_overlap
frost 28 sweep 148,217 173,227 187,207 102,220 - - 278,196 shaft right-rear left-rear Forward_wrist_high_and_outside_elbow
frost 29 emission 130,219 143,228 - 84,219 78,234 - 239,193 focus right-rear left-rear Glove_obscured_by_bow_and_practical_glare
frost 32 spread - - - 68,223 51,239 - 240,191 trail unknown left-rear Trailing_arm_enters_left_edge
yard 0 carry 179,136 184,148 176,153 159,135 148,140 150,127 75,60 barrel right-rear left-rear Both_ends_of_diagonal_shaft_visible
yard 2 carry 179,136 184,148 176,153 159,135 148,140 150,127 75,60 barrel right-rear left-rear Both_ends_of_diagonal_shaft_visible
yard 3 pivot 176,146 181,153 188,162 - - - 158,105 barrel right-rear unknown Turning_arm_partly_foreshortened
yard 4 turn 174,145 180,153 184,149 - - - 173,108 barrel right-rear unknown Turning_arm_partly_foreshortened
yard 5 turn 173,145 178,151 186,145 - - - 183,109 barrel right-rear unknown Turning_arm_partly_foreshortened
yard 6 align 174,139 186,144 181,137 - - - 177,89 barrel right-rear unknown Muzzle_Rises_other_arm_occluded
yard 7 flash 173,138 - 176,134 - - - 173,85 barrel right-rear unknown Muzzle_Rises_other_arm_occluded
yard 8 free 173,138 181,136 176,134 - - - 179,53 projectile right-rear unknown Muzzle_Rises_other_arm_occluded
yard 11 settle 172,141 178,150 176,141 - - - 171,102 barrel right-rear unknown Muzzle_Rises_other_arm_occluded
yard 15 return 171,141 176,152 - - - - 166,99 barrel right-rear unknown Grip_and_armor_overlap
yard 17 return 170,141 175,152 - - - - 160,94 barrel right-rear unknown Grip_and_armor_overlap"""


def point(s):
    return None if s == "-" else np.array([int(x) for x in s.split(",")])


def pair(v):
    return "" if v is None else "/".join(map(str, v))


def profile(row, label, pts):
    for t, p in zip(["shoulder", "elbow", "wrist"], pts, strict=True):
        row[label + "_" + t] = pair(p)
    for t, i, j in [("upper", 0, 1), ("forearm", 1, 2), ("reach", 0, 2)]:
        v = pts[j] - pts[i] if pts[i] is not None and pts[j] is not None else None
        row[label + "_" + t + "_dxdy"] = pair(v)
        row[label + "_" + t + "_deg"] = (
            round(np.degrees(np.arctan2(-v[1], v[0])), 1)
            if v is not None and np.linalg.norm(v) >= 15
            else ""
        )
    row[label + "_evidence"] = (
        "outline"
        if all(p is not None for p in pts)
        else "partial"
        if any(p is not None for p in pts)
        else "hidden"
    )


def make():
    _, doc, arr = read(SOURCE)
    order, _, _ = h.rig(doc, arr)
    order_all(doc, order)
    rows = []
    for name, (sample, idx, target, decision, keys) in MATCH.items():
        paired = name.endswith(("_r", "_l"))
        version = 608 if paired else 614
        clip = "chr_atk_" + ("ranged_" + name if name != "burst" else "burst_target")
        (p,) = [
            path
            for path in (h.BASE / f"motion{version}/body").glob(clip + "_*.npz")
            if path.stem.rsplit("_", 1)[0] == clip
            and int(path.stem.rsplit("_", 1)[-1]) < 40
        ]
        a, w = fk_data(p, doc, order)
        take = [r.split() for r in POINTS.splitlines() if r.split()[0] == sample]
        if sample == "frost":
            take = [
                r
                for r in take
                if (paired and int(r[1]) <= 29) or (not paired and int(r[1]) >= 3)
            ]
        if sample == "yard" and paired:
            take = [r for r in take if int(r[1]) <= 15]
        assert [int(r[1]) for r in take] == sorted(set(int(r[1]) for r in take))
        assert int(a["spawn_frame"]) in keys
        for r, k in zip(take, keys, strict=True):
            _, f, phase, *rest = r
            primary, other, note = rest[8:]
            row = dict(
                clip=clip,
                study=version,
                url=f"https://img.gamewith.jp/common_movies/{MEDIA[idx]}.mp4",
                f30=int(f),
                seconds=round(int(f) / 30, 4),
                phase=phase,
                side_A=primary,
                side_B=other,
            )
            profile(row, "A", list(map(point, rest[:3])))
            profile(row, "B", list(map(point, rest[3:6])))
            row.update(
                cue=pair(point(rest[6])),
                cue_kind=rest[7],
                target_region=target,
                uncertainty=note.replace("_", " "),
                design_comparison=decision,
                design_key=k,
                design_spawn=int(a["spawn_frame"]),
                design_mode=("left" if name.endswith("_l") else "right")
                if paired
                else "right upper, left lower",
                design_target_m=pair(a["target"].round(3)),
                design_aim=pair(a["aim"][k].round(3)),
            )
            for side in ["Right", "Left"]:
                pts = joints(w, side, k)
                for label, v in zip(
                    ["shoulder", "elbow", "wrist", "reach"],
                    [*pts, pts[2] - pts[0]],
                    strict=True,
                ):
                    row["design_" + side + "_" + label + "_mm"] = pair(
                        np.rint(v * 1000).astype(int)
                    )
                row["design_" + side + "_elbow_deg"] = round(elbow(pts), 1)
            rows.append(row)
        print(
            clip,
            len(take),
            sum(o["A_evidence"] == "outline" for o in rows if o["clip"] == clip),
        )
    OUT.mkdir(exist_ok=True)
    with (OUT / "observations.csv").open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), len({(r["url"], r["f30"]) for r in rows}))


if __name__ == "__main__":
    make()
