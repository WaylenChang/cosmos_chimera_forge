"""Local hand articulation for the 37 reference-only Amemori expansion trials.

The player integration owns export. This module only returns local XYZW rotations.
"""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

import motion429_hands as hands
from human_deformation import read

ART = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = ART / "motion430/extra"
MODEL = ART / "astraArt18/fitting/motion429/amemori_sumiha.glb"


def ease(t, start, end):
    x = np.clip((t - start) / (end - start), 0, 1)
    return x * x * (3 - 2 * x)


def design(style, side, t, height):
    """Return bind-X roll correction, palmar wrist flexion, closure and fan."""
    left = side == "Left"
    one = np.ones_like(t)
    # Left and right share bind +X. The two anatomical distal axes have opposite signs.
    # Several source families invert their forearm rest frame relative to the elbow plane.
    # Static offsets calibrate that inherited frame, not a rapid animated axial spin.
    relaxed = (16, 4, .30, .24)
    upright = (143, 4, .30, .24)
    low = (140, 1, .18, .38)
    air = (133, -5, .105, .68)
    seated = (22, 5, .27, .21)
    hook = (-77, 17, .86, .16)
    ready = (139, 1, .43, .16)

    def mix(a, b, w):
        return tuple(x + (y - x) * w for x, y in zip(a, b))

    if style in ("turn", "back", "low", "walk", "rest", "jump", "sit", "hook"):
        result = dict(turn=upright, back=upright, low=low, walk=relaxed,
                      rest=relaxed, jump=air, sit=seated, hook=hook)[style]
    elif style in ("low_in", "low_out", "jump_in", "jump_out", "sit_in",
                   "sit_out", "run_in", "run_out"):
        base, peak = dict(low=(upright, low), jump=(upright, air),
                          sit=(relaxed, seated), run=(upright, ready))[style.split("_")[0]]
        u = t if style.endswith("_in") else 1 - t
        result = mix(base, peak, ease(u, .03, .50 if style == "jump_in" else .85))
    elif style in ("impact_l", "impact_r", "recoil"):
        impacted = (style == "impact_l") == left
        w = 1 - ease(t, .15, .81)
        if style == "recoil":
            w = ease(t, 0, .32) - ease(t, .56, .94)
        result = mix(upright, (126, -7, .09 if impacted else .15, .58), w)
    elif style == "greet":
        w = ease(height, .20, .40)
        result = mix(relaxed, (54, -19, .045, .92), w) if not left else (13, 6, .27, .26)
    elif style == "no":
        result = mix(relaxed, (77, -22, .07, .81), ease(height, .16, .38))
    elif style == "talk":
        result = mix((11, 4, .34, .19), (-8, -4, .16, .38), ease(height, .29, .42))
    elif style == "brace":
        result = mix((9, -4, .15, .52), (-18, -5, .09, .72) if left else
                     (9, -47, .036, .86), ease(t, .14, .44))
    elif style in ("grip_in", "grip_out"):
        u = t if style == "grip_in" else 1 - t
        w = ease(u, .29 if left else .17, .63 if left else .53)
        # Stay on one side of the wrap from lowered stance through the high reach.
        result = mix((-144, 3, .28, .22), (-135 if left else -146, 9, .76, .20), w)
    elif style == "pull":
        press = ease(t, .20, .48)
        release = ease(t, .49 if left else .51, .73)
        result = mix(mix(hook, (-38, -42, .08, .65), press), relaxed, release)
    elif style == "vault":
        w = ease(t, .08, .35) - ease(t, .58, .87)
        result = mix(upright, (124, -4, .12, .59) if left else
                     (109, -48, .04, .88), w)
    elif style == "fall":
        result = (-38, -5, .105, .86)
    elif style == "run":
        result = (7, 1, .43, .16)
    else:
        raise ValueError(style)
    return tuple(one * k for k in result)


def quat(rotation):
    q = rotation.as_quat()
    q[1:] *= np.cumprod(np.where(np.sum(q[1:] * q[:-1], axis=1) < 0, -1., 1.))[:, None]
    return q


def axis(index, degrees):
    return R.from_rotvec(np.deg2rad(degrees)[:, None] * np.eye(3)[index])


def solve(doc, arr):
    intents = json.loads((OUT / "intent.json").read_bytes())
    order, inv, _ = hands.rig(doc, arr)
    bind = {name: R.from_matrix(np.linalg.inv(v)[:3, :3]) for name, v in inv.items()}
    results = {}
    for c in doc["animations"]:
        name = c["name"]
        if name not in intents:
            continue
        samples = {s["input"] for s in c["samplers"]}
        if len(samples) != 1 or name in results:
            raise ValueError(name)
        time = arr(samples.pop()).ravel().astype(float)
        t = (time - time[0]) / (time[-1] - time[0])
        tracks = {}
        for ch in c["channels"]:
            tgt = ch["target"]
            bone = doc["nodes"][tgt["node"]]["name"]
            tracks[bone, tgt["path"]] = arr(c["samplers"][ch["sampler"]]["output"]).astype(float)
        world = hands.pose(doc["nodes"], order, tracks, len(t))
        updates = {}
        for side, sign in zip(hands.SIDES, (1, -1)):
            hand, fore = side + "Hand", side + "LowerArm"
            h = world[hand][:, 1, 3] - world["Hips"][:, 1, 3]
            roll, flex, close, fan = design(intents[name]["style"], side, t, h)
            # Rotate only around the actual elbow-to-wrist vector. Bind X misses its Y offset.
            v = np.array(doc["nodes"][order[hand][0]]["translation"])
            v *= sign / np.linalg.norm(v)
            adj = R.from_rotvec(np.deg2rad(roll)[:, None] * v)
            updates[fore] = quat(R.from_quat(tracks[fore, "rotation"]) * adj)

            def apply(bone, delta):
                parent = order[bone][1]
                updates[bone] = quat(bind[parent].inv() * delta * bind[bone])

            apply(hand, axis(2, -sign * flex))
            # The ulnar fingers curl progressively. Splay is confined to the MCP joints.
            for i, digit in enumerate(hands.DIGITS[1:]):
                curl = close * (.87 + i * .085)
                for j, link in enumerate(hands.LINKS):
                    bend = (3, 4, 2)[j] + curl * (45, 68, 39)[j]
                    delta = axis(2, -sign * bend)
                    if j == 0:
                        delta = axis(1, -sign * fan * (7.0, 1.5, -3.5, -10.0)[i]) * delta
                    apply(side + digit + link, delta)
            # Thumb starts on the radial side. Oppose across the palm as closure increases.
            opposition = 4 + 22*close - 6*fan - 15*ease(close, .48, .86)
            base = axis(0, 6 + 16*close) * axis(1, sign * opposition)
            apply(side + "ThumbProximal", base * axis(2, -sign * (4 + 16*close)))
            apply(side + "ThumbIntermediate", axis(2, -sign * (6 + 20*close)))
            apply(side + "ThumbDistal", axis(2, -sign * (4 + 16*close)))
        if len(updates) != 34 or any((k, "rotation") not in tracks for k in updates):
            raise ValueError(f"Unexpected hand channels in {name}")
        results[name] = updates
    if len(results) != 37 or results.keys() != intents.keys():
        raise ValueError("Expected the 37 free expansion clips")
    return results


def audit():
    raw, doc, arr = read(MODEL)
    updates = solve(doc, arr)
    order, inv, tips = hands.rig(doc, arr)
    rows = []
    for name, t, data in hands.clips(doc, arr, order):
        if name not in updates:
            continue
        old = hands.pose(doc["nodes"], order, data, len(t))
        for bone, q in updates[name].items():
            if q.shape != (len(t), 4) or not np.isfinite(q).all():
                raise ValueError((name, bone))
            data[bone, "rotation"] = q
        new = hands.pose(doc["nodes"], order, data, len(t))
        output = {}
        info = hands.measure(name, t, data, new, order, inv, tips, output)
        for row in info:
            side = row["side"]
            hand = side + "Hand"
            drift = np.linalg.norm(old[hand][:, :3, 3] - new[hand][:, :3, 3], axis=1)
            row["wrist_origin_error_m"] = float(drift.max())
            if drift.max() > 1e-6:
                raise ValueError(f"Wrist drift {name} {side} {drift.max()}")
            palm = -(new[hand] @ inv[hand])[:, :3, 1]
            for label, key in (("start", 0), ("middle", len(t)//2), ("end", -1)):
                row["palm_" + label] = " ".join(f"{x:.3f}" for x in palm[key])
            rows.append(row)
    if len(rows) != 74:
        raise ValueError("Incomplete audit")
    with (OUT / "geometry.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for key in ["wrist_origin_error_m","wrist_swing_deg","wrist_step_deg","forearm_twist_abs_deg",
                "forearm_step_deg","thumb_index_min_mm","radial_order_min_mm","Index_palmar_min_mm"]:
        print(key, min(r[key] for r in rows), max(r[key] for r in rows))
    for r in rows:
        if r["clip"] in {"chr_emote_greet","chr_emote_no","chr_ledge_hang","chr_turn90_l",
                         "chr_vault_obstacle","chr_land_heavy","chr_climb_enter","chr_sprint"}:
            print(r["clip"],r["side"],r["palm_middle"], round(r["wrist_step_deg"],2))


if __name__ == "__main__":
    audit()
